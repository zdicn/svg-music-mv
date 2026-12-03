# svg-music-mv

A universal Agent Skill (`SKILL.md`) for turning music + creative inspiration into **deterministic, audio-synced, aesthetically distinctive dynamic SVG music videos (MV)** with interactive browser preview and one-click HD MP4 export.

Compatible with **WorkBuddy**, **Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the open `SKILL.md` format.

## Features

- **Zero-dependency Audio Analysis** (`scripts/analyze_audio.py`): Uses `ffmpeg`/`ffprobe` + Python stdlib to extract duration, BPM, beat onsets, energy curves, and multi-band frequency envelopes.
- **Deterministic `renderFrame(t)` Architecture**: 100% frame-accurate sync between browser preview and MP4 export—no dropped frames.
- **Curated Aesthetic System** (`references/visual_styles.md`, `references/svg_fx_cookbook.md`): Rich SVG palettes, camera choreography, film grain/glow filters, and genre-specific visual archetypes.
- **Interactive Preview + MP4 Export** (`templates/mv_player.html`, `scripts/export_mp4.py`): Preview in any browser, iterate on feedback, and export 720p draft or 1080p HD MP4 via Playwright + FFmpeg.

## Installation

Clone directly into your agent's skills directory:

```bash
git clone https://github.com/zdicn/svg-music-mv.git
```

### Dependencies
- **Audio Analysis & Preview**: `python3` + `ffmpeg` / `ffprobe`
- **MP4 Export**: `pip install playwright && python -m playwright install chromium`
