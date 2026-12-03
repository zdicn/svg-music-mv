# svg-music-mv

A universal Agent Skill (`SKILL.md`) for turning music + creative inspiration into **deterministic, audio-synced, aesthetically distinctive dynamic SVG music videos (MV)** with interactive browser preview and one-click HD MP4 export.

Compatible with **WorkBuddy**, **Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the open `SKILL.md` format.

## Features

- **20ms Precision 3-Band & Beat Analysis** (`scripts/analyze_audio.py`): Uses `ffmpeg`/`ffprobe` + Python stdlib to extract duration, BPM, `kick_beats`, `snare_beats`, and 50Hz `bass` / `mid` / `high` curves.
- **4-Act Narrative Framework** (`references/narrative_guide.md`): Guides agents to craft cohesive 起·承·转·合 visual storytelling with a persistent protagonist motif, pre-drop anticipation, and emotional callbacks.
- **LRC Lyric Sync** (`scripts/parse_lrc.py`): Converts `.lrc` files into timed `LYRICS` JSON.
- **Deterministic `renderFrame(t)` Architecture**: 100% frame-accurate sync between browser preview and MP4 export—no dropped frames.
- **13 Genre Archetypes & Editorial Cinema Aesthetics** (`references/visual_styles.md`, `references/svg_fx_cookbook.md`, `examples/`): Poetic Silhouette, Cyber Neon, Bauhaus, Kinetic Typography, Cosmic Orbital, Eastern Ink (`山月行`), Retro Risograph, Liquid Chrome, Brutalist Monochrome, Rock/Punk Zine, Jazz Noir, Orchestral Sacred Light, and Shoegaze Dream Pop.
- **Multi-Aspect Parallel MP4 Export** (`scripts/export_mp4.py`): Supports `16:9`, `9:16` (vertical), and `1:1` presets, `--workers N` parallel Chromium rendering, `--draft` mode, and `--cover` poster PNG export.

## Installation

Clone directly into your agent's skills directory:

```bash
git clone https://github.com/zdicn/svg-music-mv.git
```

### Dependencies
- **Audio Analysis & Preview**: `python3` + `ffmpeg` / `ffprobe`
- **MP4 Export**: `pip install playwright && python -m playwright install chromium`
