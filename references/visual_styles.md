# SVG MV Visual Styles

Choose one primary archetype (or blend two) that best fits the user's song mood and interpretation.

## 1. Poetic Silhouette (诗意剪影绘本)
- **Best for**: Folk, ballad, acoustic, nostalgic, healing, storytelling songs.
- **Palette**: Deep twilight/dusk gradients (`#0f172a` -> `#1e293b` -> `#f59e0b` horizon), warm paper-cut silhouettes (`#090d16`), soft mist layers.
- **Key Motifs**: Layered parallax hills/waves, drifting fireflies/snow, crescent moon/sun halo, lone figure/bird/boat silhouettes, gentle `feGaussianBlur` atmospheric glow.
- **Motion**: Slow organic sine drifts, smooth opacity crossfades, subtle breathing scale on bass.

## 2. Cyber Neon / Synthwave (赛博霓虹)
- **Best for**: Electronic, synthwave, rock, hip-hop, cyberpunk, high-energy tracks.
- **Palette**: Void black (`#05050a`), electric cyan (`#00f5d4`), magenta (`#f72585`), violet (`#7209b7`).
- **Key Motifs**: Perspective neon grid floor, glowing sun/portal with horizontal scanline slices, sharp geometric shards, laser beams, chromatic/glow filters.
- **Motion**: Snappy beat-locked pulses (`bass^2`), high-contrast flash frames on chorus drops, fast horizontal/radial parallax.

## 3. Minimalist Geometric (极简几何构成)
- **Best for**: Indie, lo-fi, ambient, classical crossover, modern pop.
- **Palette**: Bauhaus / Swiss editorial (`#f4f1ea` warm off-white or `#111111` matte charcoal, `#e63946` vermilion, `#1d3557` indigo, `#e9c46a` ochre).
- **Key Motifs**: Clean circles, rotating arcs, intersecting lines, morphing polygons, Swiss-grid dividers, crisp `stroke-dasharray` path reveals.
- **Motion**: Crisp `easeInOutCubic` / `easeOutBack` transitions, rhythmic symmetry, negative-space choreography.

## 4. Kinetic Typography (动态歌词排版)
- **Best for**: Rap, pop, vocal-driven tracks where lyrics carry the main message.
- **Palette**: High-contrast editorial (e.g., `#0a0a0c` + `#ffffff` + single accent `#ff4d00` or `#a3e635`).
- **Key Motifs**: Oversized background watermark words, split-screen lyric reveals, word-by-word scale/opacity pops synced to beats, subtle reactive background mesh/wave.
- **Motion**: Sharp typographic entrances (`translateY` + `opacity` + `letter-spacing`), beat-synced emphasis on keywords.

## 5. Cosmic Waveform (宇宙声波粒子)
- **Best for**: Instrumental, cinematic, post-rock, EDM, space/dreamy themes.
- **Palette**: Deep space (`#030712`), nebula indigo (`#312e81`), starlight (`#e0f2fe`), aurora teal (`#2dd4bf`).
- **Key Motifs**: Radial circular spectrum/ring waves, concentric orbital rings, deterministic starfield with depth, glowing nebula blobs (`feGaussianBlur` with large `stdDeviation`).
- **Motion**: Continuous orbital rotation (`t * speed`), radial expansion driven by `energy` & `bass`.
