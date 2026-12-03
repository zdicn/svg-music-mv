#!/usr/bin/env python3
"""Render a deterministic SVG MV HTML page frame-by-frame and mux with audio into MP4."""

import argparse
import functools
import http.server
import json
import shutil
import socketserver
import subprocess
import sys
import threading
from pathlib import Path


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


def main() -> int:
    parser = argparse.ArgumentParser(description="Export SVG MV HTML + audio to MP4.")
    parser.add_argument("--html", type=Path, required=True, help="Path to mv.html")
    parser.add_argument("--audio", type=Path, required=True, help="Path to audio file")
    parser.add_argument("--out", type=Path, default=Path("mv_output.mp4"), help="Output MP4 path")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--width", type=int, default=1920, help="Video width (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Video height (default: 1080)")
    parser.add_argument("--duration", type=float, default=0.0, help="Override duration in seconds")
    parser.add_argument("--draft", action="store_true", help="Fast 720p @ 24fps draft preset")
    args = parser.parse_args()

    if args.draft:
        args.width, args.height, args.fps = 1280, 720, 24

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
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Error: playwright is not installed. Run: pip install playwright && python -m playwright install chromium", file=sys.stderr)
        return 1

    duration = args.duration if args.duration > 0 else get_audio_duration(args.audio)
    total_frames = max(1, int(round(duration * args.fps)))
    args.out.parent.mkdir(parents=True, exist_ok=True)

    server, port = start_local_server(args.html.resolve().parent)
    url = f"http://127.0.0.1:{port}/{args.html.name}?export=1"

    ffmpeg_cmd = [
        ffmpeg,
        "-y",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-framerate",
        str(args.fps),
        "-i",
        "-",
        "-i",
        str(args.audio.resolve()),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "veryfast" if args.draft else "medium",
        "-crf",
        "22" if args.draft else "18",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(args.out.resolve()),
    ]

    print(f"Exporting {total_frames} frames ({args.width}x{args.height} @ {args.fps}fps, {duration:.2f}s) -> {args.out}")
    ff_proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": args.width, "height": args.height})
            page.goto(url, wait_until="networkidle")

            report_every = max(1, total_frames // 10)
            for frame_idx in range(total_frames):
                t = frame_idx / args.fps
                page.evaluate(f"window.renderFrame({t:.5f})")
                png_bytes = page.screenshot(type="png")
                assert ff_proc.stdin is not None
                ff_proc.stdin.write(png_bytes)

                if (frame_idx + 1) % report_every == 0 or frame_idx + 1 == total_frames:
                    pct = int((frame_idx + 1) * 100 / total_frames)
                    print(f"Progress: {pct}% ({frame_idx + 1}/{total_frames} frames)", flush=True)

            browser.close()
    finally:
        server.shutdown()
        if ff_proc.stdin:
            ff_proc.stdin.close()

    stderr_out = ff_proc.stderr.read().decode("utf-8", errors="replace") if ff_proc.stderr else ""
    ret = ff_proc.wait()
    if ret != 0:
        print(f"FFmpeg failed (exit {ret}):\n{stderr_out}", file=sys.stderr)
        return ret

    size_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"Done! Saved {args.out} ({size_mb:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
