# SVG FX & Animation Cookbook

All examples below are designed to be driven deterministically by time `t` inside `window.renderFrame(t)`.

## 1. Essential `<defs>` Recipes

### Soft Neon Glow Filter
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

### Atmospheric Vignette Overlay
```xml
<radialGradient id="vignette" cx="50%" cy="50%" r="70%">
  <stop offset="55%" stop-color="#000000" stop-opacity="0" />
  <stop offset="100%" stop-color="#000000" stop-opacity="0.65" />
</radialGradient>
<!-- Place near top of SVG: <rect width="1920" height="1080" fill="url(#vignette)" pointer-events="none"/> -->
```

---

## 2. Deterministic Particle System (No Randomness Per Frame!)
Never call `Math.random()` inside `renderFrame(t)`—it causes flickering and breaks MP4 frame consistency. Pre-generate particle seeds once at startup:

```js
function createSeededParticles(count, seed = 42) {
  let s = seed;
  const rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  return Array.from({ length: count }, () => ({
    x0: rand() * 1920,
    y0: rand() * 1080,
    r: 1.5 + rand() * 4,
    speedY: 18 + rand() * 55,
    driftAmp: 10 + rand() * 35,
    driftFreq: 0.4 + rand() * 1.2,
    phase: rand() * Math.PI * 2,
    alpha: 0.25 + rand() * 0.65,
  }));
}

// Inside renderFrame(t):
particles.forEach((p, idx) => {
  const y = ((p.y0 - t * p.speedY) % 1120 + 1120) % 1120 - 20;
  const x = p.x0 + Math.sin(t * p.driftFreq + p.phase) * p.driftAmp;
  const el = particleEls[idx];
  el.setAttribute('cx', x.toFixed(1));
  el.setAttribute('cy', y.toFixed(1));
  el.setAttribute('opacity', (p.alpha * (0.6 + 0.4 * energy)).toFixed(2));
});
```

---

## 3. Audio-Reactive Radial Ring / Waveform
```js
function updateWaveRing(pathEl, cx, cy, baseR, t, energy, bass, points = 64) {
  let d = '';
  for (let i = 0; i <= points; i++) {
    const angle = (i / points) * Math.PI * 2;
    const wave =
      Math.sin(angle * 4 + t * 2.5) * (12 + energy * 35) +
      Math.cos(angle * 7 - t * 3.8) * (6 + bass * 28);
    const r = baseR + bass * 30 + wave;
    const x = cx + Math.cos(angle) * r;
    const y = cy + Math.sin(angle) * r;
    d += (i === 0 ? 'M' : 'L') + x.toFixed(1) + ',' + y.toFixed(1);
  }
  pathEl.setAttribute('d', d + 'Z');
}
```

---

## 4. Stroke-Draw Reveal (`stroke-dashoffset`)
```js
// At init: const len = pathEl.getTotalLength();
// pathEl.style.strokeDasharray = len;
function setPathProgress(pathEl, len, progress) {
  const p = clamp(progress, 0, 1);
  pathEl.style.strokeDashoffset = (len * (1 - p)).toFixed(1);
}
```

---

## 5. Smooth Scene Crossfade
Keep each major scene in a `<g id="scene-1">`, `<g id="scene-2">`, etc., and compute opacity with overlap windows:

```js
function sceneOpacity(t, start, end, fade = 1.2) {
  if (t < start - fade || t > end + fade) return 0;
  const fadeIn = clamp((t - (start - fade)) / fade, 0, 1);
  const fadeOut = clamp((end + fade - t) / fade, 0, 1);
  return Math.min(fadeIn, fadeOut);
}
```
