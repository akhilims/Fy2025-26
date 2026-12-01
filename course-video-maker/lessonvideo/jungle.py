"""A moving jungle scene: scrolling layers (hills, trees with animals, bushes), a road, and a toon bus with the cast in its windows.

The scenery slides past in layers moving at different speeds (parallax), the wheels turn and the bus bounces. Drawn in code
(placeholder art); the cast of the script sits in the bus windows and talks from there.
"""
from __future__ import annotations

import math
import random
from functools import lru_cache
from typing import List, Sequence, Tuple

from PIL import Image, ImageChops, ImageDraw

from .toon import OUT, ToonSpec, draw_toon

BUS_COLORS = [(240, 190, 40), (222, 72, 60), (70, 140, 222), (92, 170, 96)]
SPEEDS = (14.0, 55.0, 130.0)            # far hills, trees and animals, bushes: pixels per second at 540 pixels wide
MAX_WINDOWS = 4


def _lw(w: int) -> int:
    return max(2, w // 150)


# ---------------------------------------------------------------- animals (toon, outlined)
def _elephant(d, x, gy, s, lw):
    grey = (150, 156, 168)
    for lx in (-42, -18, 22, 44):
        d.rounded_rectangle([x + (lx - 11) * s, gy - 34 * s, x + (lx + 11) * s, gy], radius=int(5 * s), fill=grey, outline=OUT, width=lw)
    d.ellipse([x - 62 * s, gy - 92 * s, x + 54 * s, gy - 20 * s], fill=grey, outline=OUT, width=lw)
    d.ellipse([x + 34 * s, gy - 104 * s, x + 90 * s, gy - 52 * s], fill=grey, outline=OUT, width=lw)           # head
    d.line([x + 82 * s, gy - 70 * s, x + 100 * s, gy - 26 * s], fill=OUT, width=int(20 * s) + 2 * lw)           # trunk
    d.line([x + 82 * s, gy - 70 * s, x + 100 * s, gy - 26 * s], fill=grey, width=int(20 * s))
    d.ellipse([x + 24 * s, gy - 96 * s, x + 56 * s, gy - 52 * s], fill=(176, 160, 172), outline=OUT, width=lw)  # ear
    d.ellipse([x + 62 * s, gy - 88 * s, x + 70 * s, gy - 80 * s], fill=OUT)


def _giraffe(d, x, gy, s, lw):
    yellow = (240, 200, 90)
    d.rectangle([x + 24 * s, gy - 190 * s, x + 44 * s, gy - 70 * s], fill=yellow, outline=OUT, width=lw)          # neck
    d.ellipse([x + 14 * s, gy - 214 * s, x + 68 * s, gy - 180 * s], fill=yellow, outline=OUT, width=lw)           # head
    d.ellipse([x + 46 * s, gy - 202 * s, x + 52 * s, gy - 196 * s], fill=OUT)
    for lx in (-30, 24):
        d.rectangle([x + lx * s, gy - 60 * s, x + (lx + 12) * s, gy], fill=yellow, outline=OUT, width=lw)
    d.ellipse([x - 40 * s, gy - 96 * s, x + 52 * s, gy - 46 * s], fill=yellow, outline=OUT, width=lw)
    for sx, sy in ((-20, -76), (4, -66), (24, -84), (30, -150), (36, -120)):
        d.ellipse([x + (sx - 6) * s, gy + (sy - 6) * s, x + (sx + 6) * s, gy + (sy + 6) * s], fill=(190, 130, 50))


def _monkey(d, x, y, s, lw):
    brown = (130, 85, 50)
    d.arc([x - 50 * s, y - 20 * s, x - 6 * s, y + 40 * s], 100, 300, fill=OUT, width=int(6 * s) + lw)             # tail
    d.ellipse([x - 20 * s, y - 14 * s, x + 20 * s, y + 34 * s], fill=brown, outline=OUT, width=lw)
    d.ellipse([x - 18 * s, y - 44 * s, x + 18 * s, y - 8 * s], fill=brown, outline=OUT, width=lw)
    d.ellipse([x - 11 * s, y - 32 * s, x + 11 * s, y - 10 * s], fill=(235, 205, 160))
    for ex in (-5, 5):
        d.ellipse([x + (ex - 2.5) * s, y - 26 * s, x + (ex + 2.5) * s, y - 20 * s], fill=OUT)
    for ex in (-22, 22):
        d.ellipse([x + (ex - 7) * s, y - 34 * s, x + (ex + 7) * s, y - 20 * s], fill=brown, outline=OUT, width=lw)


# ---------------------------------------------------------------- layers
@lru_cache(maxsize=8)
def jungle_layers(w: int, h: int, seed: int) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """(static sky and grass, far hills, trees and animals, bushes). The three moving layers wrap around sideways."""
    rng = random.Random(f"jungle-{seed}")
    lw = _lw(w)
    base = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(base)
    for y in range(int(h * 0.58)):
        k = y / (h * 0.58)
        d.line([0, y, w, y], fill=tuple(int(a * (1 - k) + b * k) for a, b in zip((130, 200, 240), (235, 248, 250))))
    d.ellipse([w * 0.72, h * 0.05, w * 0.72 + w * 0.17, h * 0.05 + w * 0.17], fill=(255, 238, 150), outline=OUT, width=lw)
    d.rectangle([0, int(h * 0.58), w, h], fill=(86, 160, 78))

    far = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    df = ImageDraw.Draw(far)
    for base_y, amp, k, colour in ((0.43, 0.03, 2, (118, 176, 126)), (0.50, 0.025, 3, (86, 150, 104))):
        pts = [(0, h * 0.6)] + [(x, h * base_y + h * amp * math.sin(2 * math.pi * k * x / w + base_y * 7)) for x in list(range(0, w, 12)) + [w]] + [(w, h * 0.6)]
        df.polygon(pts, fill=colour)

    mid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mid)
    gy = h * 0.575
    slots = 6
    kinds = ["tree", "tree", "elephant", "tree", "giraffe", "tree"]
    rng.shuffle(kinds)
    for i, kind in enumerate(kinds):
        x0 = (i + rng.uniform(0.25, 0.75)) * w / slots
        th = h * rng.uniform(0.17, 0.24)                          # one height per tree, the same in every copy
        for dx in (-w, 0, w):                                   # drawn again one screen to each side so the wrap-around is seamless
            x = x0 + dx
            if kind == "elephant":
                _elephant(dm, x, gy + 6, w / 540 * 1.0, lw)
            elif kind == "giraffe":
                _giraffe(dm, x, gy + 4, w / 540 * 1.0, lw)
            else:
                dm.rectangle([x - w * 0.018, gy - th, x + w * 0.018, gy + 4], fill=(110, 75, 45), outline=OUT, width=lw)
                for cx, cy, r in ((0, -th, 0.1), (-0.07, -th * 0.86, 0.075), (0.07, -th * 0.86, 0.075)):
                    colour = (52, 130, 72) if cx else (66, 150, 82)
                    dm.ellipse([x + (cx - r) * w, cy + gy - r * w, x + (cx + r) * w, cy + gy + r * w], fill=colour, outline=OUT, width=lw)
                dm.line([x - w * 0.05, gy - th * 0.7, x - w * 0.05, gy - th * 0.35], fill=(40, 105, 60), width=lw + 1)       # a vine
    mx = (kinds.index("tree") + 0.5) * w / slots
    _monkey(dm, mx, gy - h * 0.16, w / 540 * 0.9, lw)

    near = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dn = ImageDraw.Draw(near)
    for i in range(7):
        x0 = (i + rng.uniform(0.1, 0.9)) * w / 7
        r = w * rng.uniform(0.05, 0.09)
        for dx in (-w, 0, w):
            x = x0 + dx
            dn.ellipse([x - r, h * 0.9 - r * 0.6, x + r, h * 0.9 + r * 0.6], fill=(40, 120, 62), outline=OUT, width=lw)
            dn.ellipse([x - r * 0.3, h * 0.885 - r * 0.2, x + r * 0.1, h * 0.885 + r * 0.1], fill=(235, 90, 110))
    return base, far, mid, near


def _scroll(layer: Image.Image, pixels: float) -> Image.Image:
    return ImageChops.offset(layer, int(-pixels) % layer.width, 0)


# ---------------------------------------------------------------- the bus
def _wheel(d, cx, cy, r, angle, lw):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(38, 38, 44), outline=OUT, width=lw)
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], fill=(200, 200, 208), outline=OUT, width=lw)
    for k in range(4):
        a = angle + k * math.pi / 2
        d.line([cx, cy, cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55], fill=OUT, width=lw)


def window_rects(w: int, h: int, n: int) -> List[Tuple[int, int, int, int]]:
    """Where the n passenger windows are (left, top, right, bottom), left to right."""
    ww, wh = int(w * 0.17), int(h * 0.105)
    left, right = int(w * 0.08), int(w * 0.80)
    gap = (right - left - n * ww) / max(1, n - 1) if n > 1 else 0
    top = int(h * 0.595)
    return [(int(left + i * (ww + gap)), top, int(left + i * (ww + gap)) + ww, top + wh) for i in range(n)]


def draw_bus_scene(w: int, h: int, t: float, seed: int,
                   riders: Sequence[Tuple[ToonSpec, str, float, bool, int]]) -> Image.Image:
    """One frame of the whole moving scene. riders: (spec, mood, mouth, blink, gaze) for each window, left to right."""
    base, far, mid, near = jungle_layers(w, h, seed)
    s = w / 540.0
    im = base.copy()
    for layer, speed in zip((far, mid), SPEEDS):
        moved = _scroll(layer, speed * s * t)
        im.paste(moved, (0, 0), moved)
    d = ImageDraw.Draw(im)
    lw = _lw(w)
    road_top, road_bot = int(h * 0.765), int(h * 0.885)
    d.rectangle([0, road_top, w, road_bot], fill=(74, 74, 84))
    d.line([0, road_top, w, road_top], fill=OUT, width=lw)
    dash_off = (-SPEEDS[2] * s * t) % 80
    for x in range(-80, w + 80, 80):
        d.rectangle([x + dash_off, int(h * 0.825), x + dash_off + 40, int(h * 0.835)], fill=(240, 240, 235))
    bounce = int(round(2.2 * s * math.sin(2 * math.pi * 2.3 * t)))
    colour = BUS_COLORS[seed % len(BUS_COLORS)]
    bx0, bx1, by0, by1 = int(w * 0.03), int(w * 0.97), int(h * 0.555) + bounce, int(h * 0.78) + bounce
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(w * 0.05), fill=colour, outline=OUT, width=lw + 1)
    d.rectangle([bx0 + 6, int(h * 0.725) + bounce, bx1 - 6, int(h * 0.745) + bounce], fill=tuple(int(v * 0.72) for v in colour))
    d.rounded_rectangle([int(w * 0.84), by0 + int(h * 0.04), bx1 - 8, int(h * 0.70) + bounce], radius=int(w * 0.02),
                        fill=(170, 215, 240), outline=OUT, width=lw)                                   # the windscreen at the front
    d.ellipse([bx1 - 22 * s, int(h * 0.73) + bounce, bx1 - 4, int(h * 0.75) + bounce], fill=(255, 240, 160), outline=OUT, width=lw)
    # passengers: each is drawn on its own window picture so only the part inside the window shows
    for (rx, ry, rr, rb), (spec, mood, mouth, blink, gaze) in zip(window_rects(w, h, len(riders)), riders):
        ry, rb = ry + bounce, rb + bounce
        win = Image.new("RGB", (rr - rx, rb - ry), (232, 226, 205))
        sc = 0.78 * (w / 540.0)
        draw_toon(win, win.width // 2, int((rb - ry) * 0.64 + 212 * sc * spec.scale), sc, spec, mood, mouth, blink, gaze)
        im.paste(win, (rx, ry))
        d.rectangle([rx, ry, rr, rb], outline=OUT, width=lw + 1)
    for cx in (int(w * 0.22), int(w * 0.76)):                                                         # wheels
        _wheel(d, cx, int(h * 0.78) + bounce, int(w * 0.058), -SPEEDS[2] * s * t / (w * 0.058) * 1.0, lw)
    moved = _scroll(near, SPEEDS[2] * s * t * 1.15)
    im.paste(moved, (0, 0), moved)
    return im
