# Narrative & Sensory Storytelling Guide

A great music video is not a screensaver—it is an **emotional journey** where every visual motif evolves alongside the music. Use this 4-Act structure (**起 · 承 · 转 · 合**) to turn the user's inspiration into a cohesive story.

## 1. Define the Core Narrative Elements
Before writing SVG code, establish:
1. **Protagonist Motif (视觉主角)**: One persistent, recognizable SVG form that anchors the viewer's empathy (e.g., a lone paper boat, a glowing seed, a silhouette walking, a fractured prism, a drifting signal).
2. **World Tension (环境冲突)**: What surrounds or constrains the protagonist at the start? (e.g., dense fog, monochrome brutalist walls, deep ocean night, static noise).
3. **Metamorphosis (蜕变与高潮)**: How does the protagonist transform at the chorus climax? (e.g., the boat ascends into a star-sea, the seed blooms into neon roots, the prism shatters into spectrum rays).

---

## 2. The 4-Act Visual Arc (起 · 承 · 转 · 合)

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
