"""Generate real playable rhythmic workout WAV tracks for immediate out-of-the-box playback."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

AUDIO_DIR = Path(__file__).resolve().parent.parent.parent / "uploads" / "audio"


def _write_rhythmic_wav(
    filepath: Path,
    bpm: int,
    duration_sec: int,
    root_freq: float,
    chord_ratios: list[float],
    kick_amp: float = 0.45,
) -> None:
    if filepath.exists() and filepath.stat().st_size > 1024:
        return
    sample_rate = 22050
    total_samples = sample_rate * duration_sec
    beat_sec = 60.0 / bpm

    frames = bytearray()
    for i in range(total_samples):
        t = i / sample_rate
        beat_pos = (t % beat_sec) / beat_sec
        bar_idx = int(t / (beat_sec * 4)) % 4

        # Subtle kick drum pulse on every beat
        kick = 0.0
        if beat_pos < 0.18:
            env = math.exp(-beat_pos * 24.0)
            freq = 120.0 * math.exp(-beat_pos * 18.0) + 46.0
            kick = kick_amp * env * math.sin(2.0 * math.pi * freq * beat_pos * beat_sec)

        # Warm synth chord progression
        progression = [1.0, 1.122, 1.26, 0.891][bar_idx]
        pad = 0.0
        for r in chord_ratios:
            pad += math.sin(2.0 * math.pi * (root_freq * progression * r) * t)
        pad = (pad / max(len(chord_ratios), 1)) * 0.22 * (0.65 + 0.35 * math.sin(2.0 * math.pi * t / (beat_sec * 2)))

        # Crisp hi-hat tick on off-beats
        hat = 0.0
        if 0.48 <= beat_pos <= 0.52:
            hat = 0.08 * math.sin(2.0 * math.pi * 4200.0 * t) * math.exp(-(beat_pos - 0.48) * 90.0)

        sample = max(-0.95, min(0.95, kick + pad + hat))
        frames.extend(struct.pack("<h", int(sample * 32767)))

    filepath.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(filepath), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))


def ensure_demo_audio_files() -> dict[str, str]:
    """Ensure 3 real playable WAV workout tracks exist in uploads/audio."""
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "running_180bpm.wav": (180, 16, 261.63, [1.0, 1.25, 1.5], 0.45),
        "strength_140bpm.wav": (140, 16, 196.00, [1.0, 1.189, 1.5], 0.55),
        "yoga_80bpm.wav": (80, 16, 220.00, [1.0, 1.25, 1.5, 1.875], 0.12),
    }
    paths: dict[str, str] = {}
    for fname, (bpm, dur, freq, ratios, kick) in specs.items():
        fpath = AUDIO_DIR / fname
        _write_rhythmic_wav(fpath, bpm, dur, freq, ratios, kick)
        paths[fname] = f"/uploads/audio/{fname}"
    return paths
