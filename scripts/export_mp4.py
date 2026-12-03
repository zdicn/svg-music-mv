#!/usr/bin/env python3
"""Render a deterministic SVG MV HTML page frame-by-frame and mux with audio into MP4.

Supports aspect presets (16:9, 9:16, 1:1), cover poster export, and parallel sharded rendering.
"""

import argparse
import concurrent.futures
import functools
import http.server
import json
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ASPECT_PRESETS = {
    "16:9": {"hd": (1920, 1080), "draft": (1280, 720)},
    "9:16": {"hd": (1080, 1920), "draft": (720, 1280)},
    "1:1": {"hd": (1080, 1080), "draft": (720, 720)},
}


def get_audio_duration(audio_path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found on PATH. Please install FFmpeg.")
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(audio_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(json.loads(proc.stdout)["format"]["duration"])


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        pass


def start_local_server(root_dir: Path):
    handler = functools.partial(QuietHandler, directory=str(root_dir))
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def render_shard(
    shard_idx: int,
    start_frame: int,
    end_frame: int,
    total_frames: int,
    url: str,
    width: int,
    height: int,
    fps: int,
    draft: bool,
    fast_jpeg: bool,
    video_out: Path,
    cover_frame: int | None = None,
    cover_out: Path | None = None,
) -> Path:
    from playwright.sync_api import sync_playwright

    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None
    img_codec = "mjpeg" if fast_jpeg else "png"
    ffmpeg_cmd = [
        ffmpeg,
        "-y",
        "-f",
        "image2pipe",
        "-vcodec",
        img_codec,
        "-framerate",
        str(fps),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "veryfast" if draft else "medium",
        "-crf",
        "22" if draft else "18",
        str(video_out),
    ]
    ff_proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    shard_count = end_frame - start_frame
    report_every = max(1, shard_count // 5)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(url, wait_until="networkidle")

            for idx, frame_idx in enumerate(range(start_frame, end_frame)):
                t = frame_idx / fps
                page.evaluate(f"window.renderFrame({t:.5f})")
                frame_bytes = (
                    page.screenshot(type="jpeg", quality=92)
                    if fast_jpeg
                    else page.screenshot(type="png")
                )
                assert ff_proc.stdin is not None
                ff_proc.stdin.write(frame_bytes)

                if cover_out is not None and cover_frame == frame_idx:
                    cover_out.parent.mkdir(parents=True, exist_ok=True)
                    cover_out.write_bytes(page.screenshot(type="png") if fast_jpeg else frame_bytes)

                if (idx + 1) % report_every == 0 or idx + 1 == shard_count:
                    pct = int((idx + 1) * 100 / shard_count)
                    print(f"[Worker {shard_idx}] {pct}% ({idx + 1}/{shard_count} frames)", flush=True)

            browser.close()
    finally:
        if ff_proc.stdin:
            ff_proc.stdin.close()

    stderr_out = ff_proc.stderr.read().decode("utf-8", errors="replace") if ff_proc.stderr else ""
    ret = ff_proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg shard {shard_idx} failed (exit {ret}):\n{stderr_out}")
    return video_out


def mux_video_audio(ffmpeg: str, video_only: Path, audio_path: Path, final_out: Path) -> None:
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(video_only),
        "-i",
        str(audio_path.resolve()),
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(final_out.resolve()),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg mux failed:\n{proc.stderr}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Export SVG MV HTML + audio to MP4.")
    parser.add_argument("--html", type=Path, required=True, help="Path to mv.html")
    parser.add_argument("--audio", type=Path, required=True, help="Path to audio file")
    parser.add_argument("--out", type=Path, default=Path("mv_output.mp4"), help="Output MP4 path")
    parser.add_argument("--aspect", choices=["16:9", "9:16", "1:1"], default="16:9", help="Aspect ratio preset")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--width", type=int, default=0, help="Override video width")
    parser.add_argument("--height", type=int, default=0, help="Override video height")
    parser.add_argument("--duration", type=float, default=0.0, help="Override duration in seconds")
    parser.add_argument("--workers", type=int, default=1, help="Parallel Chromium render workers (default: 1)")
    parser.add_argument("--cover", type=Path, default=None, help="Optional output PNG cover path")
    parser.add_argument("--cover-time", type=float, default=-1.0, help="Timestamp (s) for cover capture (default: 40%% mark)")
    parser.add_argument("--fast-jpeg", action="store_true", help="Pipe JPEG (q=92) instead of PNG for faster export")
    parser.add_argument("--draft", action="store_true", help="Fast 720p @ 24fps draft preset")
    args = parser.parse_args()

    preset_tier = "draft" if args.draft else "hd"
    preset_w, preset_h = ASPECT_PRESETS[args.aspect][preset_tier]
    width = args.width if args.width > 0 else preset_w
    height = args.height if args.height > 0 else preset_h
    fps = 24 if (args.draft and args.fps == 30) else args.fps

    if not args.html.exists():
        print(f"Error: HTML file not found: {args.html}", file=sys.stderr)
        return 1
    if not args.audio.exists():
        print(f"Error: Audio file not found: {args.audio}", file=sys.stderr)
        return 1

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("Error: ffmpeg not found on PATH.", file=sys.stderr)
        return 1

    try:
        import playwright  # noqa: F401
    except ImportError:
        print("Error: playwright is not installed. Run: pip install playwright && python -m playwright install chromium", file=sys.stderr)
        return 1

    duration = args.duration if args.duration > 0 else get_audio_duration(args.audio)
    total_frames = max(1, int(round(duration * fps)))
    workers = max(1, min(args.workers, total_frames))

    cover_frame = None
    if args.cover is not None:
        cover_t = args.cover_time if args.cover_time >= 0 else duration * 0.4
        cover_frame = max(0, min(total_frames - 1, int(round(cover_t * fps))))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    server, port = start_local_server(args.html.resolve().parent)
    url = f"http://127.0.0.1:{port}/{args.html.name}?export=1"

    print(
        f"Exporting {total_frames} frames ({width}x{height} [{args.aspect}] @ {fps}fps, "
        f"{duration:.2f}s, {workers} worker(s)) -> {args.out}"
    )

    try:
        with tempfile.TemporaryDirectory(prefix="svg_mv_") as tmpdir:
            tmp_path = Path(tmpdir)
            shard_size = (total_frames + workers - 1) // workers
            shards = []
            for w in range(workers):
                s = w * shard_size
                e = min(total_frames, s + shard_size)
                if s < e:
                    shards.append((w, s, e, tmp_path / f"shard_{w}.mp4"))

            if len(shards) == 1:
                w, s, e, shard_mp4 = shards[0]
                render_shard(
                    w, s, e, total_frames, url, width, height, fps, args.draft, args.fast_jpeg, shard_mp4,
                    cover_frame=cover_frame, cover_out=args.cover,
                )
                video_only = shard_mp4
            else:
                with concurrent.futures.ProcessPoolExecutor(max_workers=len(shards)) as pool:
                    futures = [
                        pool.submit(
                            render_shard,
                            w, s, e, total_frames, url, width, height, fps, args.draft, args.fast_jpeg, shard_mp4,
                            cover_frame=cover_frame if (cover_frame is not None and s <= cover_frame < e) else None,
                            cover_out=args.cover if (cover_frame is not None and s <= cover_frame < e) else None,
                        )
                        for w, s, e, shard_mp4 in shards
                    ]
                    for fut in concurrent.futures.as_completed(futures):
                        fut.result()

                concat_list = tmp_path / "concat.txt"
                concat_list.write_text(
                    "\n".join(f"file '{shard_mp4.as_posix()}'" for _, _, _, shard_mp4 in shards),
                    encoding="utf-8",
                )
                video_only = tmp_path / "video_only.mp4"
                concat_cmd = [
                    ffmpeg, "-y", "-f", "concat", "-safe", "0",
                    "-i", str(concat_list), "-c", "copy", str(video_only),
                ]
                c_proc = subprocess.run(concat_cmd, capture_output=True, text=True)
                if c_proc.returncode != 0:
                    raise RuntimeError(f"FFmpeg concat failed:\n{c_proc.stderr}")

            mux_video_audio(ffmpeg, video_only, args.audio, args.out)
    finally:
        server.shutdown()

    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"Done! Saved {args.out} ({size_mb:.2f} MB)")
    if args.cover is not None and args.cover.exists():
        print(f"Saved cover poster -> {args.cover}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
