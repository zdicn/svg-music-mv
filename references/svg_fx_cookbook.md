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
