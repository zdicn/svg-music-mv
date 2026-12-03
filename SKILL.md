---
name: svg-music-mv
description: >-
  Create dynamic, audio-synced SVG music videos (MV) from a user's uploaded audio
  file and creative inspiration/interpretation, preview them interactively in
  the browser, iterate on feedback, and export to high-definition MP4. Use when
  the user wants to turn a song/music track into an animated SVG MV, music
  visualizer, or lyric video.
---

# SVG Music MV Skill

Turn a user's music track and creative interpretation into a polished, time-synced
dynamic SVG music video (`HTML + SVG + JS`) with interactive browser preview and
one-click deterministic MP4 export.

## Core Principles

1. **Deterministic Time-Driven Animation (`renderFrame(t)`)**:
   Never drive MV visuals solely with CSS `@keyframes` or un-seeded `requestAnimationFrame`.
   Every visual element (camera, shapes, particles, lyrics, glow intensity) MUST be a
   pure function of time `t` (in seconds) inside `window.renderFrame(t)`.
   - Live browser playback calls `renderFrame(audio.currentTime)`.
   - MP4 export steps `t = frame / fps` and calls `renderFrame(t)`.
   - Result: **100% audio-visual sync** and **zero dropped frames** in the final MP4.
2. **Play to SVG's Strengths**:
   SVG excels at Motion Graphics, vector silhouettes, geometric storytelling,
   neon/glow filters, morphing waveforms, and kinetic typography. Do not attempt
   photorealistic 3D or frame-by-frame character animation.
3. **Preview First, Export After Approval**:
   Always deliver an interactive HTML MV preview first. Only run the heavy
   frame-by-frame MP4 export after the user is satisfied with the visuals and pacing.

---

## Workflow

### Step 1: Collect Inputs & Check Environment
Ensure you have:
- **Audio file** (`.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg`)
- **User's inspiration / interpretation** (story, mood, color vibe, visual metaphors, key imagery)
- **Lyrics** (optional, with or without timestamps; if omitted, focus on instrumental/visual storytelling)

Run the environment check to see what tools are available:
```bash
python scripts/check_env.py
```
*(Run relative to this skill's directory, or reference the skill's `scripts/` path.)*
- `ffmpeg` / `ffprobe` are used for audio analysis and MP4 muxing.
- `playwright` (with Chromium) is required only in Step 5 for MP4 export.

### Step 2: Analyze the Audio
Extract exact duration, energy curve, bass pulse, and beat/onset timestamps:
```bash
python scripts/analyze_audio.py "<audio_path>" --out "<work_dir>/audio_analysis.json"
```
This produces `audio_analysis.json` containing:
- `duration`: total seconds
- `estimated_bpm`: tempo estimate
- `beats`: list of beat/onset timestamps (seconds)
- `energy_step`: sampling interval (default `0.1`s)
- `energy`: normalized `[0..1]` overall energy array
- `bass`: normalized `[0..1]` low-frequency energy array (great for kick-drum pulses)
- `sections`: suggested structural segments (`intro`, `verse`, `chorus`, `bridge`, `outro` hints)

### Step 3: Propose a Visual Storyboard
Before writing the full MV code, briefly present a **Storyboard** to the user (or proceed directly if they asked for a full draft):
1. **Visual Style**: Pick or blend from [references/visual_styles.md](references/visual_styles.md) (e.g., Cyber Neon, Poetic Silhouette, Minimalist Geometric, Kinetic Typography, Cosmic Waveform).
2. **Color Palette**: 1 background gradient + 2–3 accent colors matching the song's emotion.
3. **Scene Breakdown**: Map the user's imagery/metaphors onto the timestamps from `audio_analysis.json` (e.g., `0:00–0:24` calm intro, `0:24–0:58` rising verse, `0:58–1:32` explosive chorus).

### Step 4: Build the Interactive SVG MV (`mv.html`)
1. Copy or adapt [templates/mv_player.html](templates/mv_player.html) into the user's output folder (e.g., `<work_dir>/mv.html`), alongside a relative or local reference to the audio file.
2. Consult [references/svg_fx_cookbook.md](references/svg_fx_cookbook.md) for reusable `<defs>` (glow filters, linear/radial gradients, clipPaths, stroke-draw animations, particle helpers, smooth scene crossfades).
3. Embed the `audio_analysis.json` data (or load it) and implement `window.renderFrame(t)`:
   - Use `sampleCurve(ANALYSIS.energy, t)` and `sampleCurve(ANALYSIS.bass, t)` to make lights, waveforms, scales, and particles breathe with the music.
   - Use `lerp`, `clamp`, and easing helpers for smooth scene transitions.
   - If lyrics are available, render synchronized kinetic typography with entrance/exit animations.
   - Keep `viewBox="0 0 1920 1080"` for crisp 16:9 HD scaling.
4. Instruct the user how to preview `mv.html` in their browser (note: if opening via `file://` restricts anything, start a quick local server `python -m http.server` in `<work_dir>` and share `http://localhost:<port>/mv.html`).
5. **Iterate**: Adjust colors, pacing, SVG motifs, or lyrics timing based on the user's feedback until they approve.

### Step 5: Export to MP4 (After User Approval)
Once the user is satisfied, verify `playwright` and `ffmpeg` are ready (from `check_env.py`), then run:

- **Fast Draft** (720p @ 24fps, recommended for quick check):
  ```bash
  python scripts/export_mp4.py --html "<work_dir>/mv.html" --audio "<audio_path>" --out "<work_dir>/mv_draft.mp4" --draft
  ```
- **Final HD** (1080p @ 30fps):
  ```bash
  python scripts/export_mp4.py --html "<work_dir>/mv.html" --audio "<audio_path>" --out "<work_dir>/mv_final.mp4" --fps 30 --width 1920 --height 1080
  ```

Report the output file path, resolution, duration, and file size to the user.
