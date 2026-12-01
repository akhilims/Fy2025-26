"""The general scene engine: any picture can be a scrolling LAYER or a moving ITEM. New scenarios need no new code.

    @layer dunes.png speed=40 y=0.45 h=0.55          a picture tiled sideways; speed = pixels per second the scenery slides left
    @item  train.png x=0.5 y=0.6 w=0.9 bob=3:2 drift=60     one picture placed on the screen, with any of these motions:
        bob=amp:freq   up and down       spin=deg/sec  rotate       drift=px/sec  slide across the screen and wrap round
        shake=amp      jitter            pulse=amount  grow and shrink
    z=back (default, behind the characters) or z=front (in front of them) works for both.
Pictures are PNG or JPG files next to the script (transparent PNG is best). Numbers in pixels are for a 540 pixel wide frame
and scale with the real size.
"""
from __future__ import annotations

import math
import os
import random
from functools import lru_cache
from typing import Any, Dict, List, Sequence, Tuple

from PIL import Image

LAYER_KEYS = {"speed", "y", "h", "z"}
ITEM_KEYS = {"x", "y", "w", "bob", "spin", "drift", "shake", "pulse", "z"}
LAYER_DEFAULTS = {"speed": 0.0, "y": 0.0, "h": 1.0, "z": "back"}
ITEM_DEFAULTS = {"x": 0.5, "y": 0.5, "w": 0.3, "bob": None, "spin": 0.0, "drift": 0.0, "shake": 0.0, "pulse": 0.0, "z": "back"}


def parse_options(kind: str, tokens: Sequence[str]) -> Dict[str, Any]:
    """Turn ['speed=40', 'y=0.5'] into numbers. Raises ValueError with a clear message."""
    allowed = LAYER_KEYS if kind == "layer" else ITEM_KEYS
    out: Dict[str, Any] = {}
    for token in tokens:
        key, sep, value = token.partition("=")
        if not sep or key not in allowed:
            raise ValueError(f"{token!r} is not an option of @{kind}; use {', '.join(sorted(allowed))} as name=value")
        if key == "z":
            if value not in ("back", "front"):
                raise ValueError(f"z must be back or front, got {value!r}")
            out[key] = value
        elif key == "bob":
            amp, _, freq = value.partition(":")
            try:
                out[key] = (float(amp), float(freq) if freq else 2.0)
            except ValueError:
                raise ValueError(f"bob must look like bob=3 or bob=3:2.5, got {value!r}")
        else:
            try:
                out[key] = float(value)
            except ValueError:
                raise ValueError(f"{key} must be a number, got {value!r}")
    return out


@lru_cache(maxsize=64)
def _picture(path: str) -> Image.Image:
    if not os.path.exists(path):
        raise FileNotFoundError(f"picture not found: {path}")
    return Image.open(path).convert("RGBA")


@lru_cache(maxsize=256)
def _scaled(path: str, width: int, height: int) -> Image.Image:
    return _picture(path).resize((max(1, width), max(1, height)), Image.LANCZOS)


def draw_layer(im: Image.Image, spec: Dict[str, Any], base_dir: str, t: float) -> None:
    """Tile a picture sideways across the frame, sliding it left at `speed`."""
    w, h = im.size
    path = os.path.join(base_dir, spec["file"])
    pic = _picture(path)
    target_h = max(1, int(float(spec.get("h", 1.0)) * h))
    target_w = max(1, int(pic.width * target_h / pic.height))
    scaled = _scaled(path, target_w, target_h)
    speed = float(spec.get("speed", 0.0)) * (w / 540.0)
    x = -int((speed * t) % target_w) if speed else 0
    y = int(float(spec.get("y", 0.0)) * h)
    while x < w:
        im.paste(scaled, (x, y), scaled)
        x += target_w


def draw_item(im: Image.Image, spec: Dict[str, Any], base_dir: str, t: float) -> None:
    """Place one picture on the screen with its motions."""
    w, h = im.size
    s = w / 540.0
    path = os.path.join(base_dir, spec["file"])
    pic = _picture(path)
    width = max(1, int(float(spec.get("w", 0.3)) * w))
    pulse = float(spec.get("pulse", 0.0))
    if pulse:
        width = max(1, int(width * (1 + pulse * math.sin(2 * math.pi * 1.5 * t))))
    scaled = _scaled(path, width, max(1, int(pic.height * width / pic.width)))
    spin = float(spec.get("spin", 0.0))
    if spin:
        scaled = scaled.rotate(-spin * t, resample=Image.BICUBIC, expand=True)
    cx, cy = float(spec.get("x", 0.5)) * w, float(spec.get("y", 0.5)) * h
    drift = float(spec.get("drift", 0.0))
    if drift:
        span = w + scaled.width
        cx = (cx + drift * s * t + scaled.width / 2) % span - scaled.width / 2
    bob = spec.get("bob")
    if bob:
        cy += float(bob[0]) * s * math.sin(2 * math.pi * float(bob[1]) * t)
    shake = float(spec.get("shake", 0.0))
    if shake:
        rng = random.Random(f"{spec['file']}-{int(t * 24)}")
        cx, cy = cx + rng.uniform(-shake, shake) * s, cy + rng.uniform(-shake, shake) * s
    im.paste(scaled, (int(cx - scaled.width / 2), int(cy - scaled.height / 2)), scaled)


def draw_graph(im: Image.Image, layers: Sequence[Dict[str, Any]], items: Sequence[Dict[str, Any]], base_dir: str,
               t: float, z: str) -> None:
    """Draw everything on the back (z='back') or the front (z='front') in the order it was written."""
    for spec in layers:
        if spec.get("z", "back") == z:
            draw_layer(im, spec, base_dir, t)
    for spec in items:
        if spec.get("z", "back") == z:
            draw_item(im, spec, base_dir, t)
