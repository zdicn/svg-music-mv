# svg-music-mv

A universal Agent Skill (`SKILL.md`) for turning music + creative inspiration into **deterministic, audio-synced, aesthetically distinctive dynamic SVG music videos (MV)** with interactive browser preview and one-click HD MP4 export.

Compatible with **WorkBuddy**, **Antigravity**, **Claude Code**, **Cursor**, **Codex**, and any agent supporting the open `SKILL.md` format.

## Features

- **20ms Precision 3-Band & Phase-Locked Beat Analysis** (`scripts/analyze_audio.py`): Uses `ffmpeg`/`ffprobe` + Python stdlib to extract autocorrelation BPM, `kick_beats`, `snare_beats`, phase-locked `downbeats`, and 50Hz `bass` / `mid` / `high` curves.
- **Automated Smoke-Test Validator** (`scripts/validate_mv.py`): Verifies `window.renderFrame(t)`, SVG bounding box, audio file paths, and zero JS runtime errors before preview or export.
- **4-Act Narrative Framework** (`references/narrative_guide.md`): Guides agents to craft cohesive 起·承·转·合 visual storytelling with a persistent protagonist motif, pre-drop anticipation, and emotional callbacks.
- **LRC / SRT / VTT Sync** (`scripts/parse_lrc.py`): Converts `.lrc` lyrics or `.srt`/`.vtt` voiceover subtitles into timed `LYRICS` JSON for both MVs and video tutorials.
- **Deterministic `renderFrame(t)` Architecture**: 100% frame-accurate sync between browser preview and MP4 export—no dropped frames.
- **15 Genre & Explainer Archetypes** (`references/visual_styles.md`, `references/svg_fx_cookbook.md`, `examples/`): Poetic Silhouette, Cyber Neon, Bauhaus, Kinetic Typography, Cosmic Orbital, Eastern Ink (`山月行`), Retro Risograph, Liquid Chrome, Brutalist Monochrome, Rock/Punk Zine, Jazz Noir, Orchestral Sacred Light, Shoegaze Dream Pop, Knowledge Explainer & Tech Tutorial, and Kawaii Pop & Anime Split-Panel.
- **Multi-Aspect Parallel MP4 Export** (`scripts/export_mp4.py`): Supports `16:9`, `9:16` (vertical), and `1:1` presets, `--workers N` parallel Chromium rendering, `--draft` mode, and `--cover` poster PNG export.

## Installation

Clone directly into your agent's skills directory:

```bash
git clone https://github.com/zdicn/svg-music-mv.git
```

### Dependencies
- **Audio Analysis & Preview**: `python3` + `ffmpeg` / `ffprobe`
- **MP4 Export**: `pip install playwright && python -m playwright install chromium`
