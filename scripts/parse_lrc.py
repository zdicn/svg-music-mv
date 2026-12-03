#!/usr/bin/env python3
"""Parse standard .lrc lyric files into MV-ready JSON [{start, end, text}]."""

import argparse
import json
import re
import sys
from pathlib import Path

TIME_TAG_RE = re.compile(r"\[(\d{1,3}):(\d{2})(?:[.:](\d{1,3}))?\]")


def parse_timestamp(minutes: str, seconds: str, frac: str | None) -> float:
    m = int(minutes)
    s = int(seconds)
    ms = 0.0
    if frac:
        ms = int(frac) / (10 ** len(frac))
    return round(m * 60.0 + s + ms, 3)


def parse_lrc(text: str, default_last_duration: float = 5.0) -> list[dict]:
    entries: list[tuple[float, str]] = []
    for raw_line in text.splitlines():
        tags = list(TIME_TAG_RE.finditer(raw_line))
        if not tags:
            continue
        lyric = TIME_TAG_RE.sub("", raw_line).strip()
        if not lyric:
            continue
        for match in tags:
            t = parse_timestamp(match.group(1), match.group(2), match.group(3))
            entries.append((t, lyric))

    entries.sort(key=lambda item: item[0])

    result: list[dict] = []
    for i, (start, lyric) in enumerate(entries):
        if i + 1 < len(entries):
            end = max(start + 0.4, entries[i + 1][0] - 0.05)
        else:
            end = start + default_last_duration
        result.append({"start": round(start, 3), "end": round(end, 3), "text": lyric})
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert .lrc file to LYRICS JSON.")
    parser.add_argument("lrc", type=Path, help="Path to .lrc file")
    parser.add_argument("--out", type=Path, default=Path("lyrics.json"), help="Output JSON path")
    args = parser.parse_args()

    if not args.lrc.exists():
        print(f"Error: LRC file not found: {args.lrc}", file=sys.stderr)
        return 1

    text = args.lrc.read_text(encoding="utf-8-sig", errors="replace")
    lyrics = parse_lrc(text)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(lyrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Parsed {len(lyrics)} lyric lines -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
