"""Your own character artwork instead of the drawn characters.

Put PNG files in a folder and point the character at it (`sprite` field):
    neutral_closed.png  neutral_open.png          (required: mouth closed / open)
    happy_closed.png    happy_open.png            (optional: also worried_*, surprised_*)
A missing mood falls back to the neutral pictures. Use transparent backgrounds, feet at the bottom.
"""
from __future__ import annotations

import os
from functools import lru_cache

from PIL import Image, ImageDraw

from .boards import font


@lru_cache(maxsize=64)
def _load(path: str) -> Image.Image:
    return Image.open(path).convert("RGBA")


def sprite_for(folder: str, mood: str, mouth_open: bool) -> Image.Image:
    state = "open" if mouth_open else "closed"
    for m in (mood, "neutral"):
        path = os.path.join(folder, f"{m}_{state}.png")
        if os.path.exists(path):
            return _load(path)
    raise FileNotFoundError(f"missing sprite {mood}_{state}.png or neutral_{state}.png in {folder}")


def draw_sprite(im: Image.Image, d: ImageDraw.ImageDraw, folder: str, cx: int, base_y: int, scale: float,
                name: str, mood: str, mouth: float) -> None:
    sp = sprite_for(folder, mood, mouth > 0.35)
    height = int(260 * scale)
    width = max(1, int(sp.width * height / sp.height))
    img = sp.resize((width, height))
    im.paste(img, (cx - width // 2, base_y + int(90 * scale) - height), img)
    d.text((cx, base_y + int(105 * scale)), name, font=font(max(11, int(18 * scale))), fill="white", anchor="mm")
