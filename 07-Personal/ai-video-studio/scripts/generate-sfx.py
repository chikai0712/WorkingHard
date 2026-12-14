#!/usr/bin/env python3
"""
Synthesize crisp, copyright-free UI transition SFX locally (zero external downloads):
  - public/sfx/whoosh.mp3  (soft scene transition swoosh, 0.28s)
  - public/sfx/pop.mp3     (UI card pop, 0.12s)
  - public/sfx/ding.mp3    (highlight chime, 0.35s)
  - public/sfx/bumper.mp3  (1.4s upbeat micro-bumper chord sting)
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 24000
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "sfx"


def save_mp3(samples: np.ndarray, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) + 1e-8
    norm = (samples / peak * 0.85).astype(np.float32)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = Path(tf.name)
    try:
        sf.write(str(wav_path), norm, SR)
        subprocess.run(
            [FFMPEG, "-y", "-i", str(wav_path), "-c:a", "libmp3lame", "-b:a", "160k", str(out_path)],
            capture_output=True,
            check=True,
        )
    finally:
        wav_path.unlink(missing_ok=True)


def make_whoosh() -> np.ndarray:
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, len(t))
    # Simple moving-average low-pass sweep + soft sine sweep
    env = np.sin(np.pi * t / dur) ** 1.6
    freq = np.linspace(220, 880, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = 0.35 * np.sin(phase)
    kernel = np.ones(11) / 11
    filtered_noise = np.convolve(noise, kernel, mode="same")
    return (filtered_noise * 0.5 + tone) * env


def make_pop() -> np.ndarray:
    dur = 0.12
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 680 * np.exp(-16 * t) + 180
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-28 * t) * np.minimum(1.0, t / 0.008)
    return np.sin(phase) * env


def make_ding() -> np.ndarray:
    dur = 0.42
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.exp(-7.5 * t) * np.minimum(1.0, t / 0.006)
    return (0.65 * np.sin(2 * np.pi * 1046.5 * t) + 0.35 * np.sin(2 * np.pi * 1568.0 * t)) * env


def make_bumper() -> np.ndarray:
    dur = 1.40
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    # Bright Cmaj9 arpeggio sting: C5 -> E5 -> G5 -> D6
    notes = [(0.00, 523.25), (0.11, 659.25), (0.22, 783.99), (0.34, 1174.66)]
    for start, f in notes:
        mask = t >= start
        dt = t[mask] - start
        env = np.exp(-4.2 * dt) * np.minimum(1.0, dt / 0.01)
        sig[mask] += (0.7 * np.sin(2 * np.pi * f * dt) + 0.25 * np.sin(2 * np.pi * f * 2 * dt)) * env
    fade_out = np.clip((dur - t) / 0.15, 0.0, 1.0)
    return sig * fade_out


def main() -> None:
    save_mp3(make_whoosh(), OUT_DIR / "whoosh.mp3")
    save_mp3(make_pop(), OUT_DIR / "pop.mp3")
    save_mp3(make_ding(), OUT_DIR / "ding.mp3")
    save_mp3(make_bumper(), OUT_DIR / "bumper.mp3")
    print(f"Generated 4 SFX files in {OUT_DIR}")


if __name__ == "__main__":
    main()
