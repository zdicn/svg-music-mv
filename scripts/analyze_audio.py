#!/usr/bin/env python3
"""Analyze an audio file using ffmpeg/ffprobe and output beat & energy JSON.

Zero third-party Python dependencies required (uses stdlib `array` + `math`).
"""

import argparse
import array
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def probe_audio(audio_path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found on PATH. Please install FFmpeg.")
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration:stream=sample_rate,channels,codec_name",
        "-of",
        "json",
        str(audio_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(proc.stdout)
    fmt = data.get("format", {})
    stream = (data.get("streams") or [{}])[0]
    return {
        "duration": float(fmt.get("duration", 0.0)),
        "sample_rate": int(stream.get("sample_rate", 44100)),
        "channels": int(stream.get("channels", 2)),
        "codec": stream.get("codec_name", "unknown"),
    }


def decode_mono_pcm(audio_path: Path, target_sr: int = 11025) -> array.array:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH. Please install FFmpeg.")
    cmd = [
        ffmpeg,
        "-v",
        "error",
        "-i",
        str(audio_path),
        "-ac",
        "1",
        "-ar",
        str(target_sr),
        "-f",
        "s16le",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    samples = array.array("h")
    samples.frombytes(proc.stdout)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def normalize_curve(values: list[float]) -> list[float]:
    if not values:
        return []
    peak = max(values)
    if peak <= 1e-9:
        return [0.0] * len(values)
    return [round(v / peak, 4) for v in values]


def _detect_peaks(flux: list[float], step_sec: float, min_gap_sec: float = 0.24, mult: float = 1.65) -> list[float]:
    if not flux:
        return []
    mean_flux = sum(flux) / len(flux)
    threshold = max(0.035, mean_flux * mult)
    min_gap_steps = max(2, int(min_gap_sec / step_sec))
    last_beat = -min_gap_steps
    peaks: list[float] = []
    for i in range(1, len(flux) - 1):
        if (
            flux[i] > threshold
            and flux[i] >= flux[i - 1]
            and flux[i] > flux[i + 1]
            and (i - last_beat) >= min_gap_steps
        ):
            peaks.append(round(i * step_sec, 3))
            last_beat = i
    return peaks


def compute_features(samples: array.array, sr: int, step_sec: float = 0.02) -> dict:
    hop = max(1, int(sr * step_sec))
    n = len(samples)
    energy_raw: list[float] = []
    bass_raw: list[float] = []
    mid_raw: list[float] = []
    high_raw: list[float] = []

    # 1-pole crossover filters:
    # - Bass: low-pass <= ~160 Hz
    # - High: high-pass >= ~2200 Hz
    # - Mid: band-pass between ~160 Hz and ~2200 Hz
    dt = 1.0 / sr
    alpha_bass = dt / ((1.0 / (2.0 * math.pi * 160.0)) + dt)
    alpha_mid_hi = dt / ((1.0 / (2.0 * math.pi * 2200.0)) + dt)
    lp_bass = 0.0
    lp_2200 = 0.0

    for start in range(0, n, hop):
        end = min(n, start + hop)
        count = end - start
        if count <= 0:
            break
        sum_sq = 0.0
        bass_sq = 0.0
        mid_sq = 0.0
        high_sq = 0.0
        for i in range(start, end):
            x = samples[i] / 32768.0
            sum_sq += x * x
            lp_bass = lp_bass + alpha_bass * (x - lp_bass)
            lp_2200 = lp_2200 + alpha_mid_hi * (x - lp_2200)
            mid_val = lp_2200 - lp_bass
            high_val = x - lp_2200
            bass_sq += lp_bass * lp_bass
            mid_sq += mid_val * mid_val
            high_sq += high_val * high_val
        energy_raw.append(math.sqrt(sum_sq / count))
        bass_raw.append(math.sqrt(bass_sq / count))
        mid_raw.append(math.sqrt(mid_sq / count))
        high_raw.append(math.sqrt(high_sq / count))

    energy = normalize_curve(energy_raw)
    bass = normalize_curve(bass_raw)
    mid = normalize_curve(mid_raw)
    high = normalize_curve(high_raw)

    # Separate Kick (low-freq punch) and Snare/Clap (mid+high crisp transient)
    kick_flux = [0.0] + [max(0.0, bass[i] - bass[i - 1]) for i in range(1, len(bass))]
    snare_flux = [0.0] + [
        max(0.0, (mid[i] - mid[i - 1]) * 0.5 + (high[i] - high[i - 1]) * 0.5)
        for i in range(1, len(mid))
    ]
    combined_flux = [0.0] + [
        max(0.0, (bass[i] - bass[i - 1]) * 0.6 + (energy[i] - energy[i - 1]) * 0.4)
        for i in range(1, len(energy))
    ]

    kick_beats = _detect_peaks(kick_flux, step_sec, min_gap_sec=0.26, mult=1.65)
    snare_beats = _detect_peaks(snare_flux, step_sec, min_gap_sec=0.22, mult=1.75)
    beats = _detect_peaks(combined_flux, step_sec, min_gap_sec=0.26, mult=1.6)

    # Autocorrelation BPM estimation across 70..175 BPM (more robust than median IBI)
    estimated_bpm = 120.0
    n_flux = len(combined_flux)
    min_lag = max(1, int(round((60.0 / 175.0) / step_sec)))
    max_lag = min(n_flux // 2, int(round((60.0 / 70.0) / step_sec)))
    if max_lag > min_lag and n_flux > 20:
        best_lag = min_lag
        best_score = -1.0
        for lag in range(min_lag, max_lag + 1):
            score = sum(combined_flux[i] * combined_flux[i + lag] for i in range(n_flux - lag))
            if score > best_score:
                best_score = score
                best_lag = lag
        if best_score > 1e-6:
            estimated_bpm = round(60.0 / (best_lag * step_sec), 1)

    # Phase-locked beat grid & downbeats (bar 1 every 4 beats)
    downbeats: list[float] = []
    beat_period = 60.0 / max(40.0, estimated_bpm)
    period_steps = max(1, int(round(beat_period / step_sec)))
    if n_flux > period_steps * 4:
        best_phase = 0
        best_phase_score = -1.0
        for phase in range(period_steps):
            s = sum(kick_flux[i] for i in range(phase, n_flux, period_steps))
            if s > best_phase_score:
                best_phase_score = s
                best_phase = phase

        # Pick strongest of the 4 beat positions in a 4/4 bar as Bar 1
        bar_scores = [0.0, 0.0, 0.0, 0.0]
        for b_idx, frame in enumerate(range(best_phase, n_flux, period_steps)):
            bar_scores[b_idx % 4] += kick_flux[frame]
        bar_offset = max(range(4), key=lambda k: bar_scores[k])

        for b_idx, frame in enumerate(range(best_phase, n_flux, period_steps)):
            if b_idx % 4 == bar_offset:
                downbeats.append(round(frame * step_sec, 3))

    return {
        "energy_step": step_sec,
        "energy": energy,
        "bass": bass,
        "mid": mid,
        "high": high,
        "beats": beats,
        "kick_beats": kick_beats,
        "snare_beats": snare_beats,
        "downbeats": downbeats,
        "estimated_bpm": estimated_bpm,
        "mood_profile": compute_mood_profile(energy, bass, mid, high, kick_beats, estimated_bpm, len(energy) * step_sec),
    }


def compute_mood_profile(
    energy: list[float],
    bass: list[float],
    mid: list[float],
    high: list[float],
    kick_beats: list[float],
    bpm: float,
    duration: float,
) -> dict:
    """Summarize audio timbre, rhythm density, and mood hints for non-audio LLMs."""
    n = max(1, len(energy))
    avg_e = sum(energy) / n
    avg_b = sum(bass) / n
    avg_m = sum(mid) / n
    avg_h = sum(high) / n
    total_band = max(1e-6, avg_b + avg_m + avg_h)

    brightness = round(avg_h / total_band, 3)
    warmth = round((avg_b + avg_m * 0.5) / total_band, 3)
    beat_density = round(len(kick_beats) / max(1.0, duration), 2)  # kicks per sec
    e_sorted = sorted(energy)
    dynamic_contrast = round(e_sorted[int(n * 0.9)] - e_sorted[int(n * 0.1)], 3)

    tags: list[str] = []
    tags.append("fast-tempo" if bpm >= 122 else ("mid-tempo" if bpm >= 92 else "slow-tempo"))
    tags.append("punchy-drums" if beat_density >= 1.1 else ("steady-groove" if beat_density >= 0.45 else "ambient-soft"))
    tags.append("bright-crisp" if brightness >= 0.28 else "warm-dark")
    if dynamic_contrast >= 0.45:
        tags.append("dramatic-builds")
    elif avg_e < 0.35:
        tags.append("intimate-quiet")

    return {
        "brightness": brightness,
        "warmth": warmth,
        "beat_density_per_sec": beat_density,
        "dynamic_contrast": dynamic_contrast,
        "mood_tags": tags,
    }


def suggest_sections(energy: list[float], step_sec: float, duration: float) -> list[dict]:
    """Group energy into coarse 8-second windows to hint intro/verse/chorus/outro."""
    if not energy or duration <= 0:
        return []
    win = max(1, int(8.0 / step_sec))
    chunks = []
    for i in range(0, len(energy), win):
        seg = energy[i : i + win]
        avg = sum(seg) / len(seg)
        chunks.append((round(i * step_sec, 1), round(min(duration, (i + len(seg)) * step_sec), 1), avg))

    overall_avg = sum(c[2] for c in chunks) / len(chunks)
    sections = []
    for idx, (s, e, avg) in enumerate(chunks):
        if idx == 0 and avg < overall_avg * 0.9:
            label = "intro"
        elif idx == len(chunks) - 1 and avg < overall_avg * 0.9:
            label = "outro"
        elif avg >= overall_avg * 1.15:
            label = "chorus_high"
        else:
            label = "verse_mid"
        sections.append({"start": s, "end": e, "avg_energy": round(avg, 3), "hint": label})
    return sections


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze audio for SVG MV sync.")
    parser.add_argument("audio", type=Path, help="Path to input audio file")
    parser.add_argument("--out", type=Path, default=Path("audio_analysis.json"), help="Output JSON path")
    parser.add_argument("--step", type=float, default=0.02, help="Energy sampling interval in seconds (default: 0.02)")
    args = parser.parse_args()

    if not args.audio.exists():
        print(f"Error: Audio file not found: {args.audio}", file=sys.stderr)
        return 1

    meta = probe_audio(args.audio)
    samples = decode_mono_pcm(args.audio, target_sr=11025)
    features = compute_features(samples, sr=11025, step_sec=args.step)
    sections = suggest_sections(features["energy"], args.step, meta["duration"])

    result = {
        "file": args.audio.name,
        "duration": round(meta["duration"], 3),
        "source_sample_rate": meta["sample_rate"],
        "source_channels": meta["channels"],
        "codec": meta["codec"],
        **features,
        "sections": sections,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Analyzed {args.audio.name}: {result['duration']}s, ~{result['estimated_bpm']} BPM, {len(result['beats'])} beats -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
