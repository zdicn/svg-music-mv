#!/usr/bin/env python3
"""Parse .lrc, .srt, or .vtt lyric/subtitle files into MV-ready JSON [{start, end, text}]."""

import argparse
import json
import re
import sys
from pathlib import Path

LRC_TAG_RE = re.compile(r"\[(\d{1,3}):(\d{2})(?:[.:](\d{1,3}))?\]")
SRT_TIME_RE = re.compile(
    r"(?:(\d{1,2}):)?(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(?:(\d{1,2}):)?(\d{2}):(\d{2})[,.](\d{3})"
)


def _lrc_ts(minutes: str, seconds: str, frac: str | None) -> float:
    ms = int(frac) / (10 ** len(frac)) if frac else 0.0
    return round(int(minutes) * 60.0 + int(seconds) + ms, 3)


def _hms_ts(hours: str | None, minutes: str, seconds: str, ms: str) -> float:
    h = int(hours) if hours else 0
    return round(h * 3600.0 + int(minutes) * 60.0 + int(seconds) + int(ms) / 1000.0, 3)


def parse_lrc(text: str, default_last_duration: float = 5.0) -> list[dict]:
    entries: list[tuple[float, str]] = []
    for raw_line in text.splitlines():
        tags = list(LRC_TAG_RE.finditer(raw_line))
        if not tags:
            continue
        lyric = LRC_TAG_RE.sub("", raw_line).strip()
        if not lyric:
            continue
        for match in tags:
            entries.append((_lrc_ts(match.group(1), match.group(2), match.group(3)), lyric))

    entries.sort(key=lambda item: item[0])
    result: list[dict] = []
    for i, (start, lyric) in enumerate(entries):
        end = max(start + 0.4, entries[i + 1][0] - 0.05) if i + 1 < len(entries) else start + default_last_duration
        result.append({"start": round(start, 3), "end": round(end, 3), "text": lyric})
    return result


def parse_srt_vtt(text: str) -> list[dict]:
    blocks = re.split(r"\r?\n\s*\r?\n", text.strip())
    result: list[dict] = []
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines or lines[0].upper().startswith("WEBVTT"):
            continue
        match = None
        time_idx = -1
        for idx, ln in enumerate(lines):
            m = SRT_TIME_RE.search(ln)
            if m:
                match = m
                time_idx = idx
                break
        if not match:
            continue
        start = _hms_ts(match.group(1), match.group(2), match.group(3), match.group(4))
        end = _hms_ts(match.group(5), match.group(6), match.group(7), match.group(8))
        caption = " ".join(lines[time_idx + 1 :]).strip()
        caption = re.sub(r"<[^>]+>", "", caption)
        if caption:
            result.append({"start": start, "end": max(start + 0.3, end), "text": caption})
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert .lrc/.srt/.vtt file to LYRICS JSON.")
    parser.add_argument("subtitle", type=Path, help="Path to .lrc, .srt, or .vtt file")
    parser.add_argument("--out", type=Path, default=Path("lyrics.json"), help="Output JSON path")
    args = parser.parse_args()

    if not args.subtitle.exists():
        print(f"Error: File not found: {args.subtitle}", file=sys.stderr)
        return 1

    text = args.subtitle.read_text(encoding="utf-8-sig", errors="replace")
    suffix = args.subtitle.suffix.lower()
    if suffix in (".srt", ".vtt") or SRT_TIME_RE.search(text):
        items = parse_srt_vtt(text)
    else:
        items = parse_lrc(text)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Parsed {len(items)} entries ({suffix or 'auto'}) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
