# SVG FX & Animation Cookbook

All recipes below are deterministic functions of time `t` inside `window.renderFrame(t)`.

## 1. Filmic & Stylistic `<defs>`

### Analog Film Grain (Instant Editorial Texture)
```xml
<filter id="film-grain" x="0%" y="0%" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.78" numOctaves="3" stitchTiles="stitch" result="noise" />
  <feColorMatrix type="saturate" values="0" in="noise" result="gray" />
  <feComponentTransfer in="gray" result="faint">
    <feFuncA type="linear" slope="0.06" />
  </feComponentTransfer>
  <feBlend in="SourceGraphic" in2="faint" mode="overlay" />
</filter>
```

### Eastern Ink / Organic Watercolor Edge (`#ink-wash`)
```xml
<filter id="ink-wash" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="7" result="turb" />
  <feDisplacementMap in="SourceGraphic" in2="turb" scale="14" xChannelSelector="R" yChannelSelector="G" />
</filter>
```

### Soft & Heavy Neon Glow
```xml
<filter id="glow-soft" x="-40%" y="-40%" width="180%" height="180%">
  <feGaussianBlur stdDeviation="8" result="blur" />
  <feMerge>
    <feMergeNode in="blur" />
    <feMergeNode in="SourceGraphic" />
  </feMerge>
</filter>

<filter id="glow-heavy" x="-60%" y="-60%" width="220%" height="220%">
  <feGaussianBlur stdDeviation="24" result="blur1" />
  <feGaussianBlur stdDeviation="8" result="blur2" />
  <feMerge>
    <feMergeNode in="blur1" />
    <feMergeNode in="blur2" />
    <feMergeNode in="SourceGraphic" />
  </feMerge>
</filter>
```

### Halftone Dot Pattern (Risograph / Pop)
```xml
<pattern id="halftone" width="14" height="14" patternUnits="userSpaceOnUse">
  <circle cx="7" cy="7" r="2.6" fill="#ffffff" opacity="0.14" />
</pattern>
```

### Cinema 2.35:1 Letterbox Overlay
```xml
<g id="letterbox" pointer-events="none">
  <rect x="0" y="0" width="1920" height="110" fill="#000000" />
  <rect x="0" y="970" width="1920" height="110" fill="#000000" />
</g>
```

---

## 2. Camera Choreography (`#camera-rig`)
Wrap your main visual layers inside `<g id="camera-rig">` and drive subtle zoom, pan, and beat-hit impulse:

```js
function applyCamera(rigEl, t, bass, energy) {
  const zoom = 1.0 + 0.035 * Math.sin(t * 0.22) + bass * 0.022;
  const panX = Math.sin(t * 0.17) * 18;
  const panY = Math.cos(t * 0.13) * 12;
  const tilt = Math.sin(t * 0.11) * 0.6;
  rigEl.setAttribute(
    'transform',
    `translate(960 540) rotate(${tilt.toFixed(3)}) scale(${zoom.toFixed(4)}) translate(${(-960 + panX).toFixed(2)} ${(-540 + panY).toFixed(2)})`
  );
}
```

---

## 3. Beat Impulse Envelope (`beatEnvelope` with Anticipation)
Returns a slight `-0.12` pre-beat anticipation dip right before impact, snaps to `1.0` on the beat, and decays exponentially:

```js
function beatEnvelope(t, beats, { decay = 0.16, anticipation = 0.035 } = {}) {
  let val = 0;
  for (let i = 0; i < beats.length; i++) {
    const dt = t - beats[i];
    if (dt >= -anticipation && dt < 0) {
      const dip = -0.12 * (1 + dt / anticipation);
      if (dip < val) val = dip;
    } else if (dt >= 0 && dt < decay * 3.5) {
      const hit = Math.exp(-dt / decay);
      if (hit > val) val = hit;
    }
  }
  return val;
}
```

### Organic Heartbeat (`heartbeatPulse` — `lub-dub`)
For intimate, quiet, or emotional scenes where a mechanical beat feels too harsh:
```js
function heartbeatPulse(t, bpm = 68) {
  const cycle = 60 / bpm;
  const p = (t % cycle) / cycle;
  const lub = Math.exp(-Math.pow((p - 0.08) / 0.035, 2));
  const dub = 0.65 * Math.exp(-Math.pow((p - 0.22) / 0.04, 2));
  return Math.min(1, lub + dub);
}
```

---

## 4. Deterministic Particle System (No Per-Frame Randomness)
```js
function createSeededParticles(count, seed = 42) {
  let s = seed;
  const rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  return Array.from({ length: count }, () => ({
    x0: rand() * 1920,
    y0: rand() * 1080,
    r: 1.5 + rand() * 4.5,
    speedY: 16 + rand() * 52,
    driftAmp: 10 + rand() * 32,
    driftFreq: 0.4 + rand() * 1.1,
    phase: rand() * Math.PI * 2,
    alpha: 0.2 + rand() * 0.65,
  }));
}
```

---

## 5. Organic Liquid Blob / Morphing Ring
```js
function updateMorphBlob(pathEl, cx, cy, baseR, t, mid, bass, points = 48) {
  let d = '';
  for (let i = 0; i <= points; i++) {
    const a = (i / points) * Math.PI * 2;
    const r =
      baseR +
      bass * 28 +
      Math.sin(a * 3 + t * 1.6) * (18 + mid * 36) +
      Math.cos(a * 5 - t * 2.3) * (10 + mid * 22);
    const x = cx + Math.cos(a) * r;
    const y = cy + Math.sin(a) * r;
    d += (i === 0 ? 'M' : 'L') + x.toFixed(1) + ',' + y.toFixed(1);
  }
  pathEl.setAttribute('d', d + 'Z');
}
```

---

## 6. Stroke-Draw Reveal (`stroke-dashoffset`)
```js
function setPathProgress(pathEl, totalLen, progress) {
  const p = clamp(progress, 0, 1);
  pathEl.style.strokeDashoffset = (totalLen * (1 - p)).toFixed(1);
}
```

---

## 7. Rock & Punk: RGB Chromatic Split & Distortion Wave
Use `<use href="#hero-motif">` for zero-duplication RGB split on `snare_beats` hits:
```xml
<g id="hero-split-r" opacity="0"><use href="#hero-motif" fill="#ef4444" /></g>
<g id="hero-split-c" opacity="0"><use href="#hero-motif" fill="#06b6d4" /></g>
```
```js
const snareHit = Math.max(0, beatEnvelope(t, ANALYSIS.snare_beats, { decay: 0.1, anticipation: 0 }));
const offset = (snareHit * 14).toFixed(1);
splitR.setAttribute('transform', `translate(-${offset}, 0)`);
splitC.setAttribute('transform', `translate(${offset}, 0)`);
splitR.setAttribute('opacity', (snareHit * 0.75).toFixed(2));
splitC.setAttribute('opacity', (snareHit * 0.75).toFixed(2));
```

### Jagged Guitar Distortion Wave
```js
function updateDistortionWave(pathEl, yBase, t, high, kick) {
  let d = '';
  for (let x = 0; x <= 1920; x += 32) {
    const spike = ((x / 32) % 2 === 0 ? 1 : -1) * (12 + high * 90 + kick * 65);
    const mod = Math.sin(x * 0.015 + t * 18) * spike;
    d += (x === 0 ? 'M' : 'L') + x + ',' + (yBase + mod).toFixed(1);
  }
  pathEl.setAttribute('d', d);
}
```

---

## 8. Orchestral 12-String Resonance & Shoegaze Zero-Filter Bokeh
For **Shoegaze / Dream Pop**, never blur 30 circles with `feGaussianBlur`—use one `radialGradient`:
```xml
<radialGradient id="bokeh-orb">
  <stop offset="0%" stop-color="#f472b6" stop-opacity="0.45" />
  <stop offset="70%" stop-color="#7dd3fc" stop-opacity="0.18" />
  <stop offset="100%" stop-color="#7dd3fc" stop-opacity="0" />
</radialGradient>
```
For **Orchestral**, vibrate 12 parallel horizontal strings (`y0 + idx * 24`) using `Math.sin(t * (6 + idx * 0.7)) * (4 + mid * 28)` at the midpoint control of a quadratic Bézier `M0,y Q960,yMid 1920,y`.

---

## 9. Scene Transitions & Match Cuts
Never rely solely on slow crossfades. Always cull hidden scenes (`opacity <= 0.005` -> `display: none`) via `setSceneState(sceneEl, opacity)`.

### A. Beat Smash Cut + Flash (`flashCut`)
Place `<rect id="flash-rect" x="-150" y="-150" width="2220" height="1380" fill="#ffffff" opacity="0" pointer-events="none"/>` near the top of `<svg>`, then:
```js
const f = flashCut(t, [48.0, 96.5], 0.14);
flashRect.setAttribute('opacity', (f * 0.85).toFixed(2));
```

### B. `<clipPath>` Iris / Shutter Wipe
```xml
<clipPath id="iris-wipe">
  <circle id="iris-circle" cx="960" cy="540" r="0" />
</clipPath>
<!-- Apply to incoming scene: <g id="scene-2" clip-path="url(#iris-wipe)"> -->
```
```js
const w = wipeProgress(t, 32.0, 0.75);
irisCircle.setAttribute('r', (w * 1250).toFixed(1));
```

### C. Match Cut (Camera Dive)
Before the cut (`t = 31.2 -> 32.0`), zoom `#camera-rig` into a central glowing circle (e.g., moon/window) until it fills the viewport; at `t = 32.0`, hard-cut to Scene 2 where that same circle becomes the new scene's sun or spotlight.

### D. Atmospheric Occlusion (Fog / Ink Sweep)
Sweep an oversized soft gradient blob across `x: -600 -> 2520` over `1.0s`; swap Scene 1 -> Scene 2 at the exact midpoint (`0.5s`) when the blob covers the frame.

---

## 10. Hybrid `<canvas>` Particles & Optional Libraries
Keep the default MV **zero-dependency & offline-safe**. When a scene calls for heavy particles or arbitrary morphing, use these deterministic patterns:

### A. Zero-Dependency Hybrid `<canvas>` + SVG Layer (1,000+ Rain / Snow / Stars)
Place `<canvas id="bg-particles" width="1920" height="1080" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;"></canvas>` *behind* `<svg id="mv-svg">`, and draw deterministic particles inside `renderFrame(t)`:
```js
const ctx = document.getElementById('bg-particles').getContext('2d');
function drawCanvasParticles(t, energy, high) {
  ctx.clearRect(0, 0, 1920, 1080);
  ctx.fillStyle = `rgba(226, 232, 240, ${(0.35 + high * 0.45).toFixed(2)})`;
  for (let i = 0; i < stars.length; i++) {
    const p = stars[i];
    const y = ((p.y0 + t * p.speedY) % 1080 + 1080) % 1080;
    const x = p.x0 + Math.sin(t * p.driftFreq + p.phase) * p.driftAmp;
    ctx.beginPath();
    ctx.arc(x, y, p.r * (1 + energy * 0.3), 0, Math.PI * 2);
    ctx.fill();
  }
}
```

### B. Optional Libraries (Deterministic Integration)
- **`flubber`** (arbitrary SVG path morphing, e.g., boat -> bird):
  `const morph = flubber.interpolate(pathA, pathB, { maxSegmentLength: 4 });` -> inside `renderFrame(t)`: `heroPath.setAttribute('d', morph(progress));`
- **`rough.js`** (hand-drawn Rock Zine / storybook ink):
  Generate static sketchy paths once at startup via `rough.svg(svgEl).path(...)`, then animate transforms/opacity in `renderFrame(t)`.
- **`GSAP`** (complex multi-element choreography):
  Create `const tl = gsap.timeline({ paused: true });` at startup, then inside `renderFrame(t)` call `tl.seek(t);` (never let GSAP auto-play during `?export=1`).
- *Offline tip*: If using any external library, prefer bundling/inlining it or verifying network availability before export.

---

## 11. Tutorial & Knowledge Explainer FX

### A. Data / Signal Packet Moving Along Any `<path>` (`getPointAtLength`)
```js
// At init: const flowLen = flowPath.getTotalLength();
function moveAlongPath(dotEl, pathEl, totalLen, progress) {
  const pt = pathEl.getPointAtLength(clamp(progress, 0, 1) * totalLen);
  dotEl.setAttribute('cx', pt.x.toFixed(1));
  dotEl.setAttribute('cy', pt.y.toFixed(1));
}
```

### B. Focus Dimming (Spotlight Current Concept)
Keep viewers focused by smoothly dimming inactive diagram blocks to `0.18` when explaining a specific step:
```js
function focusDim(el, activeFactor) {
  // activeFactor: 0 (inactive) -> 1 (focused)
  el.setAttribute('opacity', lerp(0.18, 1.0, clamp(activeFactor, 0, 1)).toFixed(2));
}
```

---

## 12. Kinetic Text & Title FX (SVG Typography)

### A. Stroke-Draw Title (Neon / Handwriting Reveal)
```xml
<text id="hero-title" x="960" y="540" text-anchor="middle" font-size="96" font-weight="800"
      fill="#ffffff" fill-opacity="0" stroke="#38bdf8" stroke-width="2"
      stroke-dasharray="900" stroke-dashoffset="900">SONG TITLE</text>
```
```js
const p = sceneProgress(t, 0.5, 3.0);
heroTitle.setAttribute('stroke-dashoffset', (900 * (1 - easeInOutCubic(p))).toFixed(1));
heroTitle.setAttribute('fill-opacity', clamp((p - 0.65) / 0.35, 0, 1).toFixed(2));
```

### B. `<clipPath>` Mask Slide-In (Editorial Subtitle)
```xml
<clipPath id="lyric-box"><rect x="260" y="870" width="1400" height="80" /></clipPath>
<g clip-path="url(#lyric-box)"><text id="slide-lyric" x="960" y="935" text-anchor="middle" ...></text></g>
```
```js
const enter = easeOutBack(sceneProgress(t, line.start, line.start + 0.35));
slideLyric.setAttribute('transform', `translate(0, ${lerp(75, 0, enter).toFixed(1)})`);
```

### C. Gradient Sweep (Karaoke / Metallic Highlight)
```xml
<linearGradient id="sweep-grad" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop id="sweep-a" offset="0%" stop-color="#fbbf24" />
  <stop id="sweep-b" offset="0%" stop-color="#64748b" />
</linearGradient>
```
```js
const pct = `${(sceneProgress(t, line.start, line.end) * 100).toFixed(1)}%`;
sweepA.setAttribute('offset', pct);
sweepB.setAttribute('offset', pct);
```

### D. Curved Orbit Text (`<textPath>`)
```xml
<path id="orbit-text-path" d="M 960,540 m -320,0 a 320,320 0 1,1 640,0 a 320,320 0 1,1 -640,0" fill="none" />
<text font-size="22" letter-spacing="8" fill="#e2e8f0">
  <textPath id="orbit-tp" href="#orbit-text-path" startOffset="0%">SIDE A • ANALOG DREAMS •</textPath>
</text>
```
```js
orbitTp.setAttribute('startOffset', `${((t * 4) % 100).toFixed(2)}%`);
```

### E. Punchline Stamp Pop-Up (Tutorial Humor Callout)
```js
const s = lerp(1.55, 1.0, easeOutBack(sceneProgress(t, popStart, popStart + 0.25)));
stampGroup.setAttribute('transform', `translate(960 320) scale(${s.toFixed(3)}) rotate(-4)`);
```

---

## 13. Popular Motion & Viral FX Library (流行特效积木)

### A. Squash & Stretch Jump (Q弹跳跃与挤压拉伸)
Preserves visual volume (`sx * sy ≈ 1`) when icons, characters, or lyrics bounce on beats:
```js
function applyBounce(el, cx, cy, t, jumpStart, jumpDur = 0.5, height = 90) {
  const p = sceneProgress(t, jumpStart, jumpStart + jumpDur);
  const arc = Math.sin(p * Math.PI); // 0 -> 1 -> 0
  const yOff = -arc * height;
  const sy = p < 0.15 ? lerp(0.78, 1.18, p / 0.15) : lerp(1.15, 1.0, (p - 0.15) / 0.85);
  const sx = 1 / sy;
  el.setAttribute('transform', `translate(${cx} ${(cy + yOff).toFixed(1)}) scale(${sx.toFixed(3)} ${sy.toFixed(3)}) translate(${-cx} ${-cy})`);
}
```

### B. Deterministic Glitch Jitter (故障抖动 / 反转瞬态)
Zero `Math.random()`—uses high-frequency sine hash so MP4 export matches preview:
```js
function glitchOffset(t, triggerStart, triggerDur = 0.28) {
  if (t < triggerStart || t > triggerStart + triggerDur) return { dx: 0, dy: 0, active: false };
  const h1 = Math.sin(t * 173.3) * 43758.5453;
  const h2 = Math.sin(t * 291.7) * 19341.1234;
  return {
    dx: ((h1 - Math.floor(h1)) - 0.5) * 36,
    dy: ((h2 - Math.floor(h2)) - 0.5) * 12,
    active: true,
  };
}
```

### C. Whip-Pan Transition (高速甩镜切换)
Sweep outgoing Scene 1 left (`0 -> -1920`) and incoming Scene 2 from right (`1920 -> 0`) in `0.32s` using `easeInOutCubic`:
```js
const w = easeInOutCubic(sceneProgress(t, cutTime, cutTime + 0.32));
scene1.setAttribute('transform', `translate(${(-w * 1920).toFixed(1)}, 0)`);
scene2.setAttribute('transform', `translate(${((1 - w) * 1920).toFixed(1)}, 0)`);
```

### D. Card-Flip Switch (SVG 翻牌切换)
Flip between Front (old concept) and Back (new concept) by scaling X through `0`:
```js
const p = easeInOutCubic(sceneProgress(t, flipTime, flipTime + 0.45));
const sx = Math.abs(Math.cos(p * Math.PI));
cardFront.style.display = p < 0.5 ? 'block' : 'none';
cardBack.style.display = p >= 0.5 ? 'block' : 'none';
cardGroup.setAttribute('transform', `translate(960 540) scale(${sx.toFixed(3)}, 1) translate(-960 -540)`);
```

### E. Radial Speed Lines (高能爆发速度线)
Create 36 radial `<line>` elements around `(960, 540)` at startup (inner radius `380..520` to outer `1200`), then toggle opacity & length jitter with `beatEnvelope(t)` or `high` during chorus/punchline moments.

---

## 14. Anime Diagonal Split-Panel & Kawaii Sparkles

### A. Diagonal Comic / Anime Split-Screen (`<clipPath>` Polygons)
Divide the frame into dynamic angled panels that slide in on `snare_beats`:
```xml
<clipPath id="panel-left"><polygon points="0,0 1080,0 840,1080 0,1080" /></clipPath>
<clipPath id="panel-right"><polygon points="1100,0 1920,0 1920,1080 860,1080" /></clipPath>
<g clip-path="url(#panel-left)"><g id="panel-left-content">...</g></g>
<g clip-path="url(#panel-right)"><g id="panel-right-content">...</g></g>
<line x1="1090" y1="-20" x2="850" y2="1100" stroke="#2b2d42" stroke-width="12" />
```
```js
const slideL = easeOutBack(sceneProgress(t, cutTime, cutTime + 0.35));
panelLeftContent.setAttribute('transform', `translate(${lerp(-900, 0, slideL).toFixed(1)}, 0)`);
```

### B. Kawaii 4-Point Sparkle (`✦`) Twinkle
```xml
<!-- Reusable 4-point star centered at (0,0) -->
<path id="sparkle-star" d="M0,-24 Q4,-4 24,0 Q4,4 0,24 Q-4,4 -24,0 Q-4,-4 0,-24 Z" fill="#fde047" stroke="#2b2d42" stroke-width="3" stroke-linejoin="round" />
```
Animate scale with `0.6 + 0.7 * high + 0.4 * Math.sin(t * 5 + phase)` for bubbly sparkle pops.

---

## 15. Data Bar Race & Score Counter (Tech/Data Battle Shorts)
Great for Douyin-style "Model/Product PK" and data-storytelling videos:
```js
function updateDataBar(barRect, labelEl, x0, maxW, value, targetVal, t, start, dur = 0.8) {
  const p = easeInOutCubic(sceneProgress(t, start, start + dur));
  const cur = lerp(0, value, p);
  barRect.setAttribute('width', (maxW * (cur / targetVal)).toFixed(1));
  labelEl.textContent = Math.round(cur).toLocaleString();
}
```

---

## 16. UI Storytelling, Caution Tape & User Character Images

### A. Universal High-Contrast Subtitles (`paint-order: stroke`)
Readable over both bright grid paper and dark neon scenes:
```xml
<text id="lyric-text" x="960" y="960" text-anchor="middle" font-size="44" font-weight="800"
      fill="#ffffff" stroke="#1e1b4b" stroke-width="10" stroke-linejoin="round" style="paint-order: stroke;"></text>
```

### B. Hazard / Caution Tape Framing (`<pattern>`)
```xml
<pattern id="hazard-stripe" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <rect width="20" height="40" fill="#facc15" />
  <rect x="20" width="20" height="40" fill="#18181b" />
</pattern>
<!-- Place angled bar: <g transform="rotate(-3 960 90)"><rect x="-100" y="60" width="2120" height="56" fill="url(#hazard-stripe)"/></g> -->
```

### C. Compositing User-Uploaded Character Images (`<image>`) & Polaroid Frame
Embed user-provided character art (PNG/JPG) into SVG scenes so it inherits camera motion, bounce, and Polaroid/clipPath framing:
```xml
<g id="polaroid-1" transform="translate(520 500) rotate(-6)">
  <rect x="-170" y="-200" width="340" height="410" rx="8" fill="#ffffff" filter="url(#soft-shadow)" />
  <image href="char_a.png" x="-150" y="-180" width="300" height="300" preserveAspectRatio="xMidYMid slice" />
  <text x="0" y="175" text-anchor="middle" font-size="26" font-weight="800" fill="#18181b">WHO'S NEXT?</text>
</g>
```

---

## 17. 2D Vector Craft & Character / Prop / Scene / Weather Harmony

### A. Cel-Shading, Rim Light & Unified Outlines (No Flat Circles)
Never draw props as bare single-fill `<circle>`/`<ellipse>`. Layer:
1. **Base organic Bézier silhouette** (with consistent `stroke="#2b2118" stroke-width="4" stroke-linejoin="round"` for illustrated styles)
2. **Crescent cel-shadow** on the opposite side of the scene's light source (`opacity="0.22"`)
3. **Crisp rim highlight arc + specular dot** facing the light source (`stroke="#ffffff" stroke-linecap="round" opacity="0.65"`)
4. **Micro-details**: rivets on pans, seeds on cut fruit, sizzle sparks, or minimal expressive eyes/sweat-drops for humorous scenes.

### B. Shared World Physics (Characters + Props + Weather)
Make characters, props, and weather feel like they inhabit **one unified world**:
- **Unified Wind Phase**: Drive tree sway, character scarf/hair, and drifting rain/petals with the same wind phase `Math.sin(t * 1.8)` so everything responds to the same breeze.
- **Unified Light & Reflections**: When a warm lamp turns on or lightning flashes (`flashCut`), tint both the character rim-light and nearby prop/ground reflections in the same frame.
- **Weather Layers**: Put distant mist/rain behind the character (`opacity: 0.25`) and fast foreground rain/petals in front (`opacity: 0.55`) for instant 2.5D depth.

---

## 18. Character Edge Peek-In & Diagonal Color-Bar Wipe

### A. Big-Head / Character Edge Peek-In (大头从屏幕边缘探出)
Pop a character's head/bust from the left, right, or bottom edge on `snare_beats` or vocal hooks using `easeOutBack`:
```js
// Side peek from left edge (x: -260 -> 40) with playful tilt
function applyEdgePeek(el, t, start, dur = 2.4) {
  if (t < start || t > start + dur) { el.style.display = 'none'; return; }
  el.style.display = 'block';
  const enter = easeOutBack(sceneProgress(t, start, start + 0.35));
  const exit = easeInOutCubic(sceneProgress(t, start + dur - 0.3, start + dur));
  const x = lerp(-260, 40, enter * (1 - exit));
  const tilt = lerp(-18, 6, enter) + Math.sin(t * 4) * 2;
  el.setAttribute('transform', `translate(${x.toFixed(1)} 720) rotate(${tilt.toFixed(2)})`);
}
```

### B. Diagonal Color-Bar Wipe (斜向色条动态切场景)
Sweep 2–3 angled color bars across the viewport over `0.45s`; switch the underlying Scene A -> Scene B at `p = 0.5`:
```xml
<g id="wipe-bars" transform="rotate(-14 960 540)" pointer-events="none">
  <rect id="wipe-b1" x="-2600" y="-400" width="2400" height="1900" fill="#ff758f" />
  <rect id="wipe-b2" x="-2850" y="-400" width="2400" height="1900" fill="#fde047" />
</g>
```
```js
const wp = easeInOutCubic(sceneProgress(t, cutTime - 0.22, cutTime + 0.23));
wipeB1.setAttribute('x', lerp(-2600, 2200, wp).toFixed(1));
wipeB2.setAttribute('x', lerp(-2850, 2200, clamp(wp * 1.12 - 0.08, 0, 1)).toFixed(1));
```
