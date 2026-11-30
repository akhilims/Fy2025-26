"""Text-to-speech backends. Each one writes an audio file for one dialogue line."""
from __future__ import annotations

import asyncio
import math
import shutil
import struct
import subprocess
import wave

from .schema import Character


class TTSError(RuntimeError):
    pass


class TTSBackend:
    extension = ".wav"

    def synth(self, text: str, character: Character, out_path: str) -> str:
        raise NotImplementedError


class EdgeTTS(TTSBackend):
    """Natural Microsoft voices (needs internet). `pip install edge-tts`."""
    extension = ".mp3"

    def synth(self, text, character, out_path):
        try:
            import edge_tts
        except ImportError as exc:
            raise TTSError("edge-tts is not installed: pip install edge-tts") from exc
        try:
            asyncio.run(edge_tts.Communicate(text, character.voice, rate=character.rate or "+0%").save(out_path))
        except Exception as exc:  # network errors, bad voice name, ...
            raise TTSError(f"edge-tts failed for voice {character.voice!r}: {exc}") from exc
        return out_path


class GTTS(TTSBackend):
    """Google voices (needs internet). `pip install gTTS`."""
    extension = ".mp3"

    def __init__(self, language: str = "en"):
        self.language = language

    def synth(self, text, character, out_path):
        try:
            from gtts import gTTS
        except ImportError as exc:
            raise TTSError("gTTS is not installed: pip install gTTS") from exc
        try:
            gTTS(text, lang=self.language).save(out_path)
        except Exception as exc:
            raise TTSError(f"gTTS failed: {exc}") from exc
        return out_path


class Espeak(TTSBackend):
    """Offline robotic voice. Needs espeak-ng installed."""

    def synth(self, text, character, out_path):
        exe = shutil.which("espeak-ng") or shutil.which("espeak")
        if not exe:
            raise TTSError("espeak-ng not found on PATH")
        cmd = [exe, "-v", character.espeak_voice, "-p", str(character.pitch), "-s", "155", "-w", out_path, text]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise TTSError(f"espeak-ng failed: {result.stderr.strip()}")
        return out_path


class FakeTTS(TTSBackend):
    """Writes a beeping wav whose length follows the word count. Used by the tests."""

    def synth(self, text, character, out_path):
        rate = 22050
        seconds = max(0.5, 0.35 * len(text.split()))
        frames = bytearray()
        for i in range(int(rate * seconds)):
            t = i / rate
            gate = 0.5 + 0.5 * math.sin(2 * math.pi * 4 * t)      # ~4 syllables a second
            frames += struct.pack("<h", int(9000 * gate * math.sin(2 * math.pi * 220 * t)))
        with wave.open(out_path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(bytes(frames))
        return out_path


def get_backend(name: str, language: str = "en") -> TTSBackend:
    backends = {"edge": EdgeTTS, "gtts": lambda: GTTS(language), "espeak": Espeak, "fake": FakeTTS}
    if name not in backends:
        raise TTSError(f"unknown tts backend {name!r}")
    return backends[name]()
