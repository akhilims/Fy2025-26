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
