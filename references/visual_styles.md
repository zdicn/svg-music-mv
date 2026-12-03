# SVG MV Aesthetic System & Visual Styles

## Signature Design Philosophy: Editorial Vector Cinema
To avoid generic "AI glowing circles" and achieve a distinctive, gallery-grade MV aesthetic:
1. **3-Layer Depth Architecture**:
   - **Background (Atmosphere)**: Rich multi-stop sky/void gradients, celestial bodies, distant haze.
   - **Midground (Story & Form)**: Layered silhouettes, architectural geometry, morphing ribbons, kinetic motifs.
   - **Foreground (Texture & Framing)**: Subtle analog film grain (`#film-grain`), radial vignette, optional 2.35:1 cinema letterbox bars, and foreground parallax dust/embers.
2. **70 / 20 / 10 Color Discipline**:
   - 70% quiet atmospheric base (deep navy, warm paper, obsidian, or charcoal)
   - 20% secondary tonal structure (muted indigo, slate, ochre, or dusty rose)
   - 10% razor-sharp accent (electric coral, amber gold, acid lime, or cyan) reserved for focal points and chorus peaks.
3. **Multi-Band Audio Choreography**:
   - `bass` -> camera micro-impulse, horizon/sun scale, kick-drum rings
   - `mid` -> vocal/melody ribbons, silhouette sway, lyric glow
   - `high` -> star shimmer, rain/sparkle opacity, crisp accent flashes
   - `beatPulse(t)` -> sharp exponential pop on detected beat onsets
4. **Camera Motion**:
   Never leave the `1920×1080` frame completely static. Use `#camera-rig` for slow cinematic drift, chorus zoom-in, and gentle rotational breathing.

---

## 15 Genre-Covering Visual Archetypes

### 1. Poetic Silhouette (诗意剪影绘本)
- **Genres**: Folk, Ballad, Acoustic, Indie Folk, Healing
- **Palette**: Dusk slate (`#0b1120`), twilight indigo (`#1e293b`), warm amber horizon (`#f59e0b`), obsidian silhouettes (`#05070e`)
- **Motifs**: 3-tier parallax hills/waves, crescent moon halo, lone traveler/boat/bird silhouettes, drifting fireflies or snow.
- **Motion**: Slow sine-wave float, smooth crossfades, gentle breathing scale on `bass`.

### 2. Cyber Neon / Synthwave (赛博霓虹)
- **Genres**: Synthwave, Cyberpunk, Phonk, Electronic, Electro-Rock
- **Palette**: Void (`#05050a`), electric cyan (`#00f5d4`), magenta (`#f72585`), deep violet (`#560bad`)
- **Motifs**: Perspective neon grid floor, scanline-sliced retro sun/portal, sharp geometric shards, laser sweeps.
- **Motion**: Snappy `beatPulse` hits, high-contrast chorus flashes, fast horizontal parallax.

### 3. Bauhaus & Swiss Constructivism (包豪斯与瑞士构成)
- **Genres**: Art Pop, Jazz, Experimental, Indie, Classical Crossover
- **Palette**: Warm archival paper (`#f3efe6`), matte ink (`#141414`), vermilion (`#e63946`), cobalt (`#1d3557`), ochre (`#e9c46a`)
- **Motifs**: Asymmetric Swiss grid dividers, interlocking arcs, rotating semicircles, crisp `stroke-dashoffset` geometric reveals.
- **Motion**: Snappy `easeInOutCubic` / `easeOutBack` mechanical choreography, disciplined negative space.

### 4. Kinetic Editorial Typography (电影感动态歌词排版)
- **Genres**: Hip-Hop, Rap, Pop, Spoken Word
- **Palette**: Carbon (`#09090b`), crisp ivory (`#fafafa`), single high-voltage accent (`#ff4d00` or `#bef264`)
- **Motifs**: Oversized translucent background watermark words, split-screen editorial rules, beat-synced keyword scale pops, minimal reactive waveform spine.
- **Motion**: Crisp vertical slide-ins (`translateY` + `opacity`), tracking/letter-spacing expansion on `mid` vocals.

### 5. Cosmic Orbital & Aurora (宇宙星轨与极光)
- **Genres**: Post-Rock, Ambient, Cinematic OST, Trance, Space EDM
- **Palette**: Deep space (`#020617`), nebula indigo (`#312e81`), aurora teal (`#2dd4bf`), starlight (`#e0f2fe`)
- **Motifs**: Concentric elliptical orbits, flowing aurora curtains (`feGaussianBlur`), deterministic 3-depth starfield, radial waveform rings.
- **Motion**: Continuous orbital rotation (`t * speed`), majestic slow zooms, luminous swells during choruses.

### 6. Eastern Ink & Paper / Ukiyo-e (东方水墨与浮世绘意象)
- **Genres**: Guofeng (古风), Lo-fi Chill, Traditional Fusion, Tea-house Ambient
- **Palette**: Xuan paper (`#ede6d6`), sumi ink (`#1c1917`), cinnabar seal red (`#b91c1c`), misty jade (`#4d7c78`)
- **Motifs**: Misty mountain ridges with `#ink-wash` displacement filter, red seal stamp (`印章`), drifting ink blossoms/cranes, calligraphy-style vertical lyric layout.
- **Motion**: Unhurried organic drift, ink-bleed opacity reveals, gentle breeze sway on `mid`.

### 7. Retro Risograph & Halftone (复古孔版印刷与波普)
- **Genres**: City Pop, Funk, Disco, Indie Rock, Retro Synth
- **Palette**: Cream (`#fbf8f1`), cobalt (`#2563eb`), coral pink (`#fb7185`), mustard (`#facc15`), halftone black (`#18181b`)
- **Motifs**: Offset CMYK/Riso overlapping shapes (`mix-blend-mode: multiply` or screen), halftone dot patterns, vinyl record & palm/cityscape silhouettes, playful starbursts.
- **Motion**: Bouncy groovy `beatPulse` bounce, playful offset jitter on snare/hi-hat (`high`).

### 8. Liquid Chrome & Organic Morph (液态金属与有机流变)
- **Genres**: R&B, Future Bass, Trap Soul, Hyperpop
- **Palette**: Obsidian (`#07070c`), iridescent lavender (`#c084fc`), chrome silver (`#e2e8f0`), prism cyan (`#22d3ee`)
- **Motifs**: Smooth multi-harmonic closed-loop blobs, metallic specular gradients, floating glassmorphic rings, fluid mercury ribbons.
- **Motion**: Elastic sine-harmonic morphing driven by `mid` + `bass`, silky `easeInOutCubic` transitions.

### 9. Brutalist Architectural & Monochrome (粗野主义建筑与单色光影)
- **Genres**: Dark Techno, Industrial, Metal, Dramatic Score
- **Palette**: Concrete black (`#0a0a0a`), raw ash (`#27272a`), stark white (`#f4f4f5`), emergency crimson (`#dc2626`)
- **Motifs**: Monolithic brutalist pillars, sharp diagonal light shafts, stark architectural shadows, minimal red laser horizon.
- **Motion**: Heavy industrial camera thuds on `bass`, strobing light-shaft opacity on `high`, austere pacing.

### 10. Rock / Punk Zine (摇滚与朋克地下拼贴)
- **Genres**: Rock, Punk, Grunge, Alternative, Pop-Punk
- **Palette**: Torn zine paper (`#f4f4f0`), charcoal ink (`#111111`), rebel crimson (`#dc2626`), tape yellow (`#facc15`)
- **Motifs**: Jagged torn-paper edges, thick hand-inked borders, electric guitar distortion waveforms, tilted sticker-block lyrics, RGB chromatic split ghosts.
- **Motion**: Raw `snare_beats` RGB split snaps, high-frequency `high` jagged distortion, aggressive camera punch on `kick_beats`.

### 11. Jazz Noir & Brass (爵士蓝调与午夜铜管)
- **Genres**: Jazz, Blues, Neo-Soul, Lounge
- **Palette**: Midnight navy (`#0f172a`), burgundy (`#4c0519`), warm brass gold (`#d97706`), smoky ivory (`#e7e5e4`)
- **Motifs**: Diagonal spotlight cones, rising translucent smoke ribbons, vinyl record grooves, syncopated piano-key geometry.
- **Motion**: Smooth swing-weighted easing, lazy drifting smoke on `mid`, warm brass-glow swells on horn/vocal peaks.

### 12. Orchestral & Sacred Light (古典交响与圣光弦乐)
- **Genres**: Classical, Orchestral, Epic OST, Choir
- **Palette**: Marble obsidian (`#18181b`), ivory (`#fafaf9`), matte gold leaf (`#d4af37`), cathedral slate (`#3f3f46`)
- **Motifs**: Symmetrical neoclassical arches, concentric celestial dials, 12 parallel resonant strings, sweeping Tyndall light beams.
- **Motion**: Grand slow camera pulls, harmonic string vibrations driven by `mid`, majestic golden radiance swells on `energy`.

### 13. Shoegaze & Dream Pop (盯鞋迷幻与失焦梦境)
- **Genres**: Shoegaze, Dream Pop, Chillwave, Ethereal Indie
- **Palette**: Haze violet (`#2e1065`), faded sakura (`#f472b6`), ice mist (`#7dd3fc`), soft dusk (`#1e1b4b`)
- **Motifs**: Overlapping `radialGradient` bokeh orbs, slow double-exposure silhouette ghosts, drifting dreamy horizon haze.
- **Motion**: Weightless float, gentle phase-shifted double-exposure drift, soft breathing opacity on `energy`.

### 14. Knowledge Explainer & Tech Tutorial (知识科普与幽默图解)
- **Genres**: Video Tutorials, Tech Explainers, Douyin/Bilibili Educational Shorts, Storytelling Narration (Voiceover + BGM)
- **Palette**: Deep slate (`#0f172a`), crisp card (`#1e293b`), highlight cyan (`#38bdf8`), punchline amber (`#fbbf24`), warning coral (`#fb7185`)
- **Motifs**: Progressive node-link diagrams (replacing static mind maps), data-flow packets moving along curved paths, side-by-side comparison cards, witty callout badges / stamp pop-ups (`"重点!"`, `"别踩坑"`).
- **Motion**: Progressive `stroke-dashoffset` line growth synced to `.srt` voiceover timestamps, **Focus Dimming** (dimming inactive nodes to `0.18` opacity), snappy `easeOutBack` punchline pop-ups.

### 15. Kawaii Pop & Anime Split-Panel (萌系马卡龙与二次元分镜切分)
- **Genres**: J-Pop, Vocaloid, Kawaii Future Bass, Anime OP/ED, Cute Vlog/Bilibili Shorts
- **Palette**: Milky cream (`#fff9fb`), strawberry pink (`#ff758f`), mint cyan (`#72efdd`), lemon pop (`#fde047`), thick cartoon ink (`#2b2d42`)
- **Motifs**: Diagonal manga/anime split-screen panels (`<clipPath>` polygons with crisp `stroke-width="8"` borders), thick rounded outlines (`stroke-linejoin="round"`), 4-point star sparkles (`✦`), bouncing hearts/ribbons/cat-ear silhouettes, pastel halftone dots.
- **Motion**: Q-bounce `applyBounce` squash-and-stretch on `kick_beats`, snappy diagonal panel slide-ins on `snare_beats`, twinkling sparkle scale pops on `high`.
