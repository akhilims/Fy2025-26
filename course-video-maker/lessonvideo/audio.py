"""Audio helpers: normalise clips, measure them, build mouth-movement envelopes."""
from __future__ import annotations

import array
import math
import os
import shutil
import subprocess
import wave
from typing import List, Tuple

RATE = 22050


def require_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError(
            "ffmpeg was not found on PATH. Install it (Windows: winget install ffmpeg, "
            "Mac: brew install ffmpeg, Linux: apt install ffmpeg) and open a new terminal."
        )
    return exe


def _is_plain_wav(path: str) -> bool:
    try:
        with wave.open(path) as w:
            return w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == RATE
    except (wave.Error, EOFError):
        return False


def to_wav(src: str, dst: str) -> str:
    """Convert any audio file to mono 16-bit 22.05 kHz wav (copied if it already is one)."""
    if src.lower().endswith(".wav") and _is_plain_wav(src):
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
        return dst
    ffmpeg = require_ffmpeg()
    result = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", str(RATE),
                             "-sample_fmt", "s16", dst], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg could not convert {src}: {result.stderr.strip()}")
    return dst


def read_wav(path: str) -> array.array:
    with wave.open(path) as w:
        if w.getframerate() != RATE or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path} is not mono 16-bit {RATE} Hz wav")
        data = array.array("h")
        data.frombytes(w.readframes(w.getnframes()))
    return data


def duration(data: array.array) -> float:
    return len(data) / RATE


def envelope(data: array.array, fps: int, seconds: float) -> List[float]:
    """Loudness per video frame, scaled 0..1, used to open and close the mouth."""
    n_frames = int(round(seconds * fps))
    win = int(RATE / fps)
    values = []
    for f in range(n_frames):
        seg = data[f * win:(f + 1) * win]
        values.append(math.sqrt(sum(x * x for x in seg) / len(seg)) if seg else 0.0)
    loud = sorted(values)[int(len(values) * 0.9)] if values else 0.0
    if loud < 200:                       # a silent clip: never move the mouth
        return [0.0] * n_frames
    return [min(1.0, v / loud) for v in values]


def concat(clips: List[array.array], pauses: List[float], out_path: str) -> List[float]:
    """Join clips with silences between them. Returns each scene's length in seconds."""
    full = array.array("h")
    lengths = []
    for clip, pause in zip(clips, pauses):
        full.extend(clip)
        full.extend(array.array("h", [0] * int(pause * RATE)))
        lengths.append(len(clip) / RATE + int(pause * RATE) / RATE)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(full.tobytes())
    return lengths


def make_sfx(name: str) -> array.array:
    """A short synthesised sound effect (placeholder): ding, pop, whoosh or boing."""
    rng = __import__("random").Random(name)
    if name == "ding":
        n = int(0.9 * RATE)
        wave_ = [math.exp(-5 * i / RATE) * (0.6 * math.sin(2 * math.pi * 880 * i / RATE) + 0.3 * math.sin(2 * math.pi * 1760 * i / RATE))
                 for i in range(n)]
    elif name == "pop":
        n = int(0.14 * RATE)
        wave_ = [math.exp(-28 * i / RATE) * math.sin(2 * math.pi * (700 - 3500 * i / RATE) * i / RATE) for i in range(n)]
    elif name == "boing":
        n = int(0.6 * RATE)
        phase, wave_ = 0.0, []
        for i in range(n):
            t = i / RATE
            phase += 2 * math.pi * (260 + 160 * math.sin(2 * math.pi * 9 * t) * math.exp(-3 * t)) / RATE
            wave_.append(math.exp(-4 * t) * math.sin(phase))
    elif name == "whoosh":
        n = int(0.6 * RATE)
        noise = [rng.uniform(-1, 1) for _ in range(n + 40)]
        wave_ = [math.sin(math.pi * i / n) ** 2 * sum(noise[i:i + 24]) / 24 * 3 for i in range(n)]
    else:
        raise ValueError(f"unknown sound effect {name!r}")
    return array.array("h", [int(max(-1.0, min(1.0, v)) * 0.45 * 32767) for v in wave_])


def mix_sfx(wav_path: str, events) -> None:
    """Add sound effects (start second, samples) on top of the narration file, in place."""
    data = read_wav(wav_path)
    for start, sfx in events:
        i0 = int(start * RATE)
        for j, v in enumerate(sfx):
            if i0 + j >= len(data):
                break
            data[i0 + j] = max(-32768, min(32767, data[i0 + j] + v))
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())
