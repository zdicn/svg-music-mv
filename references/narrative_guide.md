# Narrative & Sensory Storytelling Guide

A great music video is not a screensaver—it is an **emotional journey** where every visual motif evolves alongside the music. Use this 4-Act structure (**起 · 承 · 转 · 合**) to turn the user's inspiration into a cohesive story.

## 1. Define the Core Narrative Elements
Before writing SVG code, establish:
1. **Protagonist Motif (视觉主角)**: One persistent, recognizable SVG form that anchors the viewer's empathy (e.g., a lone paper boat, a glowing seed, a silhouette walking, a fractured prism, a drifting signal).
2. **World Tension (环境冲突)**: What surrounds or constrains the protagonist at the start? (e.g., dense fog, monochrome brutalist walls, deep ocean night, static noise).
3. **Metamorphosis (蜕变与高潮)**: How does the protagonist transform at the chorus climax? (e.g., the boat ascends into a star-sea, the seed blooms into neon roots, the prism shatters into spectrum rays).

---

## 2. The 4-Act Visual Arc (起 · 承 · 转 · 合) — With Dynamic Scene Cuts
**CRITICAL**: A 4-Act narrative arc is an *emotional structure*, NOT 4 static slides. Within these 4 acts, **change locations, camera framing (Wide / Medium / Close-up / Split-Panel), and visual layouts every 8–20 seconds** on energetic songs (6–10+ scenes total) so the MV feels alive, never like a single-backdrop screensaver.

### Act I · 起 — Setup & Stillness (`intro`)
- **Sensory Goal**: Draw the viewer in with mystery and breathing room.
- **Visuals**: Wide shot, quiet 70% base palette, minimal motion, introduce the **Protagonist Motif** in a restrained state.
- **Audio Sync**: Follow `mid` gently; avoid heavy flashes. Let the first vocal line or melody establish space.

### Act II · 承 — Journey & Rising Tension (`verse_mid`)
- **Sensory Goal**: Build momentum and narrative progression.
- **Visuals**: Introduce parallax movement (camera panning forward, terrain/architecture passing by). Gradually weave in the 20% secondary color.
- **Audio Sync**: Lock subtle environmental pulses to `kick_beats` and discrete accents (lights turning on, particles spawning, geometric rotations) to `snare_beats`.

### Act III · 转 — The Breath & Climax (`pre-drop` -> `chorus_high`)
- **Sensory Goal**: Maximum sensory payoff ("起鸡皮疙瘩的瞬间").
- **The 0.5s Breath (静极而动)**: Right before a major `chorus_high` section, briefly **dim/contract** the scene (zoom out slightly or pull elements inward using anticipation) for 0.3–0.6s.
- **The Drop**: On the exact downbeat, trigger the **Metamorphosis**—shift the background gradient, unleash the 10% accent color, switch to close-up or dramatic wide angle, and let `beatEnvelope()` drive crisp `kick_beats` + `snare_beats` hits.

### Act IV · 合 — Echo & Resolution (`bridge_breath` -> `outro`)
- **Sensory Goal**: Emotional lingering and closure (余韵).
- **Visuals**: **Callback** to Act I's composition, but the world and protagonist are permanently changed (warmer horizon, calmer stars, lingering embers).
- **Audio Sync**: Slow camera pull-back, fade particles gently, end on a clean iconic silhouette or seal.

---

## 3. Coding Narrative Scenes Cleanly
Use `sceneProgress(t, start, end)` (`0.0 -> 1.0`) and `sceneOpacity(t, start, end, fade)` in `renderFrame(t)` so each Act can smoothly crossfade and interpolate its own story state:

```js
const act1 = sceneOpacity(t, 0, 24, 1.5);
const p2 = sceneProgress(t, 22, 58); // 0 -> 1 across Act II
// e.g. protagonist travels from x=280 to x=960 during Act II:
const boatX = lerp(280, 960, easeInOutCubic(p2));
```

---

## 4. Emotional Resonance Playbook ("这不就是我的生活吗")

Exploding particles impress for 3 seconds; **recognition of one's own life** stays forever. When interpreting a user's song, prefer intimate, lived-in metaphors over generic spectacle:

1. **Everyday Life Anchors (生活切片隐喻)**:
   Translate abstract emotions into quiet, universally recognized moments:
   - *Loneliness / Late-night grind*: A single warm desk lamp (`#f59e0b`) in a dark apartment window among dozens of dark grids; a late-night subway window reflecting a lone silhouette over passing city lights.
   - *Missing someone / Distance*: Two streetlights casting shadows that almost touch; a blinking cursor or an uncrossed crosswalk; rain streaks sliding down glass.
   - *Letting go / Time passing*: A `stroke-dashoffset` path gently erasing behind the traveler; dust motes settling in a quiet morning sunbeam.
2. **The Quiet Climax (听觉极繁、视觉极简的反差高潮)**:
   At the most emotionally raw vocal peak, resist adding more particles. Instead, **strip the frame bare**—dim the background, pull elements into vast negative space, and leave the small protagonist alone with a single warm light. Auditory intensity + visual stillness creates unforgettable contrast.
3. **Color Temperature as Memory (色温即记忆)**:
   Use cool slate/indigo (`#0f172a`) for present reality and warm amber/sepia (`#f59e0b`) for memory. In the **Outro**, preserve one tiny warm detail from the memory on the protagonist so the viewer feels quiet acceptance.
4. **Imperfect Human Rhythm (人味呼吸感)**:
   Use `heartbeatPulse(t, bpm)` (`lub-dub` double-beat with a resting pause) for fragile, intimate moments instead of robotic uniform pulsing, and give lyrics a gentle `0.4s–0.8s` breath before full brightness.
5. **State-Changed Callback (首尾呼应的微小改变)**:
   Return to Act I's exact composition in Act IV, changing only **one poignant detail** (e.g., the dark window now has a warm light; the lone bench now catches dawn light; the storm clouds have parted).

---

## 5. Cinematography & Short-Drama Vocabulary (视听语言专业词典)
Use real film/short-drama shot terminology in `storyboard.md` so every cut has clear directorial intent:

- **Shot Sizes (景别)**:
  - **WS / EWS (远景 / 大远景)**: Establish world & atmosphere (opening, loneliness, finale).
  - **MS (中景)**: Everyday interaction, walking side-by-side, dialogue/storytelling workhorse.
  - **CU / ECU (特写 / 大特写)**: Hands touching, vinyl needle, eyes, glowing lamp—maximum emotional punch.
- **Camera Angles & POV (视角)**:
  - **Eye-Level (平视)**: Intimate, relatable "this is my life" realism.
  - **Low Angle (仰拍)**: Heroic, energetic, towering buildings or chorus climax.
  - **High Angle / Top-Down (俯拍 / 上帝视角)**: Fate, city grids, isolation, or spinning vinyl/coffee cup.
  - **POV (主观视角)**: Looking through a train window, phone screen, or doorway.
  - **Dutch Angle (倾斜镜头 `rotate(±4deg)`)**: Unease, rock/punk rebellion, or comedic plot twists.
- **Camera Moves (运镜)**:
  - **Push-In (缓推)**: Build tension or intimacy into a chorus; **Pull-Back (缓拉)**: Reveal bigger world or emotional release in Outro.
  - **Tracking / Parallax Pan (横移跟拍)**: Follow character walking past poles, trees, or city lights.
  - **Whip-Pan (甩镜)** & **Match Cut (匹配剪辑)**: High-energy or seamless narrative transitions.
