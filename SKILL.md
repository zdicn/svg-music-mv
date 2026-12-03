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
- **Audio file** (`.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg` — e.g., Suno tracks, original songs, or voiceovers)
- **User's inspiration / interpretation** (story, mood, color vibe, visual metaphors, key imagery)
- **Optional visual assets** (user-uploaded character PNG/JPG/SVG illustrations to composite into SVG scenes via `<image>`)
- **Lyrics / Subtitles** (optional `.lrc`, `.srt`, `.vtt`, or plain text)

*(If the track is an instrumental with no lyrics or mood description and your runtime cannot natively hear audio, run Step 2 first and use the extracted `estimated_bpm` + `mood_profile.mood_tags` to ask the user one quick question confirming their preferred visual style.)*

Run the environment check to see what tools are available:
```bash
python scripts/check_env.py
```
*(Run relative to this skill's directory, or reference the skill's `scripts/` path.)*
- `ffmpeg` / `ffprobe` are used for audio analysis and MP4 muxing.
- `playwright` (with Chromium) is required only in Step 5 for MP4 export.

#### Tutorial / Course Mode (When No Audio Is Uploaded)
Never silently leave a tutorial as a silent `silence.wav` video. When the user requests a course, tutorial, or explainer without uploading audio, write a conversational narration script first and **let the user choose** a voiceover option:
1. **Free Zero-Key TTS (`edge-tts`)**: Generates both `.mp3` and `.srt` in one command (`edge-tts --voice zh-CN-XiaoxiaoNeural --file script.txt --write-media voice.mp3 --write-subtitles voice.srt`).
2. **High-Expressiveness Commercial / Local TTS**: MiniMax Speech, Volcengine Doubao, Aliyun CosyVoice, ElevenLabs, OpenAI `gpt-4o-mini-tts`, or local **CosyVoice 2 / Fish Speech / ChatTTS** (run `faster-whisper` on the output audio if `.srt` is not provided).
3. **User Recording**: User records and uploads their own voiceover (transcribe with `faster-whisper` if `.srt` is needed).
- *Optional BGM Mixing*: Mix subtle background music (`12%–18%` volume) or use FFmpeg `sidechaincompress` ducking under the voiceover before running Step 2.

### Step 2: Analyze the Audio (and Optional LRC Lyrics)
Extract exact duration, energy curve, 3-band frequencies (`bass`, `mid`, `high`), and beat/onset timestamps:
```bash
python scripts/analyze_audio.py "<audio_path>" --out "<work_dir>/audio_analysis.json"
```
If the user provides an `.lrc`, `.srt`, or `.vtt` lyric/voiceover subtitle file, convert it to `LYRICS` JSON:
```bash
python scripts/parse_lrc.py "<lyrics_or_subs>" --out "<work_dir>/lyrics.json"
```
This produces `audio_analysis.json` containing:
- `duration`: total seconds
- `estimated_bpm`: autocorrelation tempo estimate (`70–175` BPM)
- `mood_profile`: timbre & rhythm summary (`brightness`, `warmth`, `beat_density_per_sec`, `dynamic_contrast`, `mood_tags`) for non-audio agents
- `beats` / `kick_beats` / `snare_beats` / `downbeats`: 20ms-precision onset timestamps (seconds) plus phase-locked bar-1 `downbeats`
- `energy_step`: sampling interval (default `0.02`s / 50Hz)
- `energy`: normalized `[0..1]` overall energy array
- `bass`: normalized `[0..1]` low-frequency energy (`<=160 Hz`, kick/sub-bass)
- `mid`: normalized `[0..1]` mid-frequency energy (`160–2200 Hz`, vocals/melody)
- `high`: normalized `[0..1]` high-frequency energy (`>=2200 Hz`, hi-hats/air)
- `sections`: suggested structural segments (`intro`, `verse_mid`, `chorus_high`, `outro` hints)

### Step 3: Write & Confirm the MV Script (`storyboard.md`) BEFORE Coding
**Do NOT jump straight into writing `mv.html`.** First, write a concrete, timestamped **MV Screenplay / Shot List** (save as `<work_dir>/storyboard.md` and present a concise summary to the user) so you prove you understood the music and plan every scene before coding:
1. **Song Understanding, Lyric Imagery & Story Pitch**: Read the full lyrics (in their original language and meaning, so upbeat beats on sad lyrics aren't misread as happy) and extract concrete **lyric imagery & verbs** (e.g., rain, train, floating, countdown, looking up). Summarize what **concrete story or everyday-life metaphor** best expresses the song's atmosphere, and define the **Protagonist Motif & Metamorphosis** (following [references/narrative_guide.md](references/narrative_guide.md)). Every shot should visually *enact* or echo the lyric playing in that window—never treat lyrics as passive bottom subtitles only.
2. **Asset & Material Plan**: Explicitly list what visual assets will be used—which props/scenes are hand-coded SVG (with cel-shading & weather), whether `<canvas>` particles or external/user-uploaded character images (`<image>`) are needed, and the **Visual Style & 70/20/10 Palette** from [references/visual_styles.md](references/visual_styles.md).
3. **Technical Implementation & Shot-by-Shot Script** (fast MV pacing—typically **10–18+ shots** for a 3-min upbeat track, **6–10+ shots** for ballads): Specify **Time & Section**, **Lyric/Mood Beat**, **Scene & Camera Framing** (Shot Size `WS/MS/CU`, Angle/POV `Eye-Level/Low/High/POV/Dutch`, Camera Move `Push-In/Pull-Back/Tracking` or `Diagonal Split-Panel` / `Kinetic Lyric Card`), **Transition** (Whip-Pan / Diagonal Color-Bar Wipe / `<clipPath>` Iris Wipe / Match Cut), and **Audio Mapping** (how `kick_beats`, `snare_beats`, `mid`, and `high` drive elements, plus the **0.5s pre-drop breath**).
4. **Confirm with the User**: Ask the user if the script matches their vision (and if they want to upload any character images or adjust scenes) before generating `mv.html`—unless they explicitly asked you to skip confirmation and generate directly.

### Step 4: Build, Validate & Preview the Interactive SVG MV (`mv.html`)
1. Copy or adapt [templates/mv_player.html](templates/mv_player.html) into the user's output folder (e.g., `<work_dir>/mv.html`), alongside a relative or local reference to the audio file.
2. Consult [references/svg_fx_cookbook.md](references/svg_fx_cookbook.md) for reusable `<defs>` (analog `#film-grain`, `#ink-wash`, glow filters, `#halftone` patterns, cinema letterbox, stroke-draw animations, deterministic particles).
3. Embed the `audio_analysis.json` data and implement `window.renderFrame(t)`:
   - Drive `#camera-rig` with `applyCamera(cameraRig, t, bass, energy)` for subtle cinematic motion.
   - Use `beatEnvelope(t, ANALYSIS.kick_beats)` for heavy camera/core impacts (with pre-beat anticipation) and `beatEnvelope(t, ANALYSIS.snare_beats)` for crisp geometric/lyric accents; drive continuous motion with `mid` and `high`.
   - **Dynamic Transitions & Character Playfulness**: Do NOT make every scene cut a plain `0ms` hard cut. Mix **Whip-Pan**, **Diagonal Color-Bar Wipes**, **`<clipPath>` Iris/Split-Panel**, and playful **Character Edge Peek-Ins** (heads/props peeking in from screen edges on hooks) from [references/svg_fx_cookbook.md](references/svg_fx_cookbook.md).
   - Use `sceneProgress(t, start, end)` and `sceneOpacity(t, start, end, fade)` to choreograph the 4-Act story progression.
   - If lyrics are available, render synchronized kinetic typography with entrance/exit animations.
   - Keep `viewBox="0 0 1920 1080"` for crisp 16:9 HD scaling (or `0 0 1080 1920` / `0 0 1080 1080` when targeting `9:16` / `1:1`, shifting the visual center accordingly).
4. Run the smoke-test validator before handing off to the user:
   ```bash
   python scripts/validate_mv.py "<work_dir>/mv.html" --duration <duration_sec>
   ```
5. Instruct the user how to preview `mv.html` in their browser (note: if opening via `file://` restricts anything, start a quick local server `python -m http.server` in `<work_dir>` and share `http://localhost:<port>/mv.html`).
6. **Iterate**: Adjust colors, pacing, SVG motifs, or lyrics timing based on the user's feedback until they approve.

### SVG Engineering Guardrails (Avoid Common Pitfalls)
Follow these rules strictly so both browser preview and Playwright MP4 export stay fast, crisp, and glitch-free:
1. **No CSS `transition` or `@keyframes` on MV elements**: In `?export=1` mode, Playwright jumps directly to `t` and captures immediately—CSS transitions will lag or freeze. Compute every value directly inside `renderFrame(t)`.
2. **Filter Performance**: Never apply `feGaussianBlur` or `feTurbulence` (`#film-grain`, `#ink-wash`) to dozens of moving particles or per-frame animated `<g>` groups. Use `radialGradient` (bright center -> `stop-opacity="0"` edge) for glowing particles, and keep heavy filters on static layers or 1–2 hero elements.
3. **Zero Per-Frame DOM Creation**: Create all particles/lines once at startup; inside `renderFrame(t)`, only mutate attributes (`setAttribute`).
4. **10% Background Bleed**: Because `#camera-rig` pans and zooms, size background `<rect>` and terrain paths with at least 10% bleed (e.g., `x="-150" y="-150" width="2220" height="1380"`) so edges never expose blank bars.
5. **Reliable Fonts**: Prefer clean local/system font stacks (e.g., `"PingFang SC", "Microsoft YaHei", "Noto Serif SC", sans-serif`) rather than slow external font CDNs that delay `networkidle`.
6. **Always Scale Around Element Center**: SVG `scale(s)` scales around `(0, 0)` (top-left), causing off-center graphics to fly diagonally. Always use `translate(cx cy) scale(s) translate(-cx -cy)` or draw the sub-motif centered at `(0, 0)` inside a positioned `<g>`.
7. **Safe Layout Zones (Zero Text/Art Overlap)**: On `1920×1080` (scale proportionally for `9:16` / `1:1`), keep `y < 250` for HUD/headers, `y = 260–840` for visual storytelling (never overlap redundant descriptive captions on top of foreground illustrations—full-screen Title Cards and Kinetic Typography shots are the intentional exceptions), and `y > 850` for subtitles/caption cards above the floating play bar.
8. **Reuse Props Locally, Never Stay in One Scene**: Reuse a prop only across consecutive steps of the *same* local action (e.g., frying in a pan). **NEVER keep an entire 2–4 minute MV in a single static location/angle.**
9. **MV Cut Rhythm (No "Animated PPT")**:
   - **Energetic / Upbeat tracks** (`BPM >= 110`, `punchy-drums`, or `bright-crisp`): Music MVs cut fast! Use **6–10s** shots in verses, accelerating to **2–5s rapid montage cuts** (1–2 bars / 4–8 beats) in choruses and drops—at least **10–18+ dynamic cuts** across a 3-minute song using Whip-Pans, Diagonal Color-Bar Wipes, `<clipPath>` splits, and Edge Peek-Ins.
   - **Slow / Ballad tracks**: **8–15s** per shot (**6–10+ distinct framings/scenes** across the song).

### Long-Duration Videos (>10 min Tutorials / Podcasts)
- **Reduce Analysis Size**: Use `--step 0.05` or `0.1` in `analyze_audio.py` to keep embedded JSON lightweight.
- **Lower FPS for Explainers**: Use `--fps 24` or `--fps 15` in `export_mp4.py` for diagram/tutorial videos to cut render time in half.
- **Split by Chapters**: Render 3–5 minute chapters as separate HTML/MP4 files (with chapter title cards every 2–4 minutes), then merge losslessly with `ffmpeg -f concat -safe 0 -i chapters.txt -c copy final.mp4`.

### External SVG Asset & Model References (Optional)
When intricate anime characters or complex illustrations exceed hand-coded SVG, composite user-uploaded/AI-generated transparent PNGs via `<image>`, or reference specialized open-source SVG generation models to produce clean vector `<g>`/`<path>` assets for `renderFrame(t)`:
- **OmniSVG** (`https://github.com/OmniSVG/OmniSVG`): Text/Image-to-SVG and character-reference illustration generation.
- **StarVector** (`https://github.com/joanrod/star-vector`): Clean code-level image-to-SVG vectorization for icons, logos, and diagrams.
- **SVGDreamer / SVGDreamer++** (`https://github.com/ximinng/SVGDreamer`, `https://github.com/ximinng/SVGDreamerV2`): Diffusion-guided artistic SVG synthesis.

### Step 5: Export to MP4 (After User Approval)
Once the user is satisfied, verify `playwright` and `ffmpeg` are ready (from `check_env.py`), then run:

- **Fast Draft** (720p @ 24fps, recommended for quick check):
  ```bash
  python scripts/export_mp4.py --html "<work_dir>/mv.html" --audio "<audio_path>" --out "<work_dir>/mv_draft.mp4" --draft --fast-jpeg
  ```
- **Final HD** (supports `--aspect 16:9 | 9:16 | 1:1`, `--workers N` parallel rendering, `--fast-jpeg`, and `--cover` poster capture):
  ```bash
  python scripts/export_mp4.py --html "<work_dir>/mv.html" --audio "<audio_path>" --out "<work_dir>/mv_final.mp4" --aspect 16:9 --workers 4 --cover "<work_dir>/cover.png"
  ```

For complete aesthetic benchmarks, inspect [examples/eastern_ink_mv.html](examples/eastern_ink_mv.html), [examples/cyber_neon_mv.html](examples/cyber_neon_mv.html), and [examples/tech_explainer_mv.html](examples/tech_explainer_mv.html).

Report the output file path, resolution, duration, and file size to the user.
