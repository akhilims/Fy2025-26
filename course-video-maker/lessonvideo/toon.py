"""The 'toon' look: thick outlines, flat colours, big googly eyes, full-body characters, school bags and a classroom.

Everything is original and drawn in code. A character type (`kind`) plus the character's colours gives a boy, girl, teacher,
uncle or small kid, so one script can have a varied cast.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Tuple

from PIL import Image, ImageDraw

from .theme import Theme

RGB = Tuple[int, int, int]
OUT = (25, 22, 28)
SS = 3
KINDS = ("boy", "girl", "teacher", "uncle", "kid")
FIG_W, FIG_H = 220, 300          # design units of one figure; feet at the bottom centre
FIG_TOP = 262                    # height of the head top above the feet


@dataclass(frozen=True)
class ToonSpec:
    kind: str
    skin: RGB
    hair_color: RGB
    shirt: RGB
    trousers: RGB
    vest: Optional[RGB]
    shoes: RGB
    hair: str            # spiky, combed, bun, braids
    mustache: bool
    glasses: bool
    heavy: bool
    scale: float


def toon_spec(kind: str, skin: RGB, hair_color: RGB, clothes: RGB) -> ToonSpec:
    """Turn a character type and colours into a full drawing recipe."""
    dark = tuple(int(v * 0.45) for v in clothes)
    presets = {
        "boy": dict(hair="spiky", trousers=(55, 70, 125), vest=None, shoes=(205, 50, 45), mustache=False, glasses=False, heavy=False, scale=1.0),
        "girl": dict(hair="braids", trousers=(60, 60, 80), vest=None, shoes=(60, 110, 200), mustache=False, glasses=False, heavy=False, scale=1.0),
        "teacher": dict(hair="bun", trousers=dark, vest=None, shoes=(40, 40, 45), mustache=False, glasses=True, heavy=False, scale=1.0),
        "uncle": dict(hair="combed", trousers=(35, 35, 40), vest=dark, shoes=(25, 25, 28), mustache=True, glasses=False, heavy=True, scale=1.05),
        "kid": dict(hair="spiky", trousers=(55, 70, 125), vest=None, shoes=(60, 110, 200), mustache=False, glasses=False, heavy=False, scale=0.8),
    }
    if kind not in presets:
        raise ValueError(f"unknown character kind {kind!r}; choose from {list(KINDS)}")
    return ToonSpec(kind, tuple(skin), tuple(hair_color), tuple(clothes), shoes=presets[kind]["shoes"], **{
        k: v for k, v in presets[kind].items() if k != "shoes"})


@lru_cache(maxsize=512)
def _figure(spec: ToonSpec, mood: str, mouth_level: int, blink: bool, gaze: int, scale100: int) -> Image.Image:
    scale = scale100 / 100.0
    f = scale * SS
    layer = Image.new("RGBA", (int(FIG_W * f), int(FIG_H * f + 10 * f)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = FIG_W / 2 * f, FIG_H * f
    ow = 3.2

    def P(x, y):
        return (ox + x * f, oy + y * f)

    def B(x0, y0, x1, y1):
        return [ox + x0 * f, oy + y0 * f, ox + x1 * f, oy + y1 * f]

    def lw(v):
        return max(1, int(round(v * f)))

    def blob(pts, fill):
        d.polygon([P(*p) for p in pts], fill=fill, outline=OUT, width=lw(ow))

    def limb(a, b, w, colour):
        pa, pb = P(*a), P(*b)
        for width, fill in ((w + 2 * ow, OUT), (w, colour)):
            d.line([pa, pb], fill=fill, width=lw(width))
            r = width / 2 * f
            for p in (pa, pb):
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)

    wide = 1.28 if spec.heavy else 1.0
    for sx in (-1, 1):                                   # legs and shoes
        limb((sx * 17 * wide, -72), (sx * 19 * wide, -14), 19, spec.trousers)
        d.ellipse(B(sx * 22 * wide - 19, -17, sx * 22 * wide + 19, 3), fill=spec.shoes, outline=OUT, width=lw(ow))
    d.rectangle(B(-10, -176, 10, -150), fill=spec.skin, outline=OUT, width=lw(ow))          # neck
    if spec.kind == "girl":                              # a dress
        blob([(-34, -158), (34, -158), (50, -54), (-50, -54)], spec.shirt)
    else:
        d.rounded_rectangle(B(-37 * wide, -164, 37 * wide, -62), radius=lw(14), fill=spec.shirt, outline=OUT, width=lw(ow))
    if spec.vest:
        for sx in (-1, 1):
            blob([(sx * 37 * wide, -162), (sx * 9, -162), (sx * 7, -66), (sx * 37 * wide, -66)], spec.vest)
        for by in (-146, -122, -98):
            d.ellipse(B(-3, by - 3, 3, by + 3), fill=OUT)
    for sx in (-1, 1):                                   # arms and hands
        hand = (sx * (50 * wide + 4), -80)
        limb((sx * 39 * wide, -150), hand, 15, spec.shirt)
        d.ellipse(B(hand[0] - 10, hand[1] - 6, hand[0] + 10, hand[1] + 14), fill=spec.skin, outline=OUT, width=lw(ow))
    for sx in (-1, 1):                                   # ears, then the head
        d.ellipse(B(sx * 52 - 10, -222, sx * 52 + 10, -200), fill=spec.skin, outline=OUT, width=lw(ow))
    d.ellipse(B(-52, -264, 52, -160), fill=spec.skin, outline=OUT, width=lw(ow))
    hc = spec.hair_color
    top = [(54 * math.cos(math.radians(a)), -212 + 56 * math.sin(math.radians(a))) for a in range(195, 346, 10)]
    if spec.hair == "spiky":
        blob([(-50, -226), (-46, -262), (-32, -250), (-24, -278), (-10, -256), (0, -284), (10, -256), (24, -278), (32, -250),
              (46, -262), (50, -226), (34, -240), (0, -244), (-34, -240)], hc)
    elif spec.hair == "combed":
        blob(top + [(50, -222), (30, -236), (-10, -232), (-50, -224)], hc)
    elif spec.hair == "bun":
        d.ellipse(B(-20, -296, 20, -258), fill=hc, outline=OUT, width=lw(ow))
        blob(top + [(48, -218), (30, -238), (0, -232), (-30, -240), (-48, -218)], hc)
    elif spec.hair == "braids":
        for sx in (-1, 1):
            d.ellipse(B(sx * 52 - 9, -230, sx * 52 + 9, -150), fill=hc, outline=OUT, width=lw(ow))
            d.ellipse(B(sx * 52 - 7, -196, sx * 52 + 7, -184), fill=(210, 50, 70), outline=OUT, width=lw(2))
        blob(top + [(48, -218), (30, -238), (0, -232), (-30, -240), (-48, -218)], hc)
    eye_r = 19 if mood == "surprised" else 17
    for sx in (-1, 1):
        cx, cy = sx * 21, -214
        if blink:
            d.line([P(cx - 15, cy), P(cx + 15, cy)], fill=OUT, width=lw(4))
        else:
            d.ellipse(B(cx - eye_r, cy - eye_r, cx + eye_r, cy + eye_r), fill=(255, 255, 255), outline=OUT, width=lw(ow))
            pr = 4.5 if mood == "surprised" else 7.5
            px = cx + gaze * (eye_r - pr - 3)
            d.ellipse(B(px - pr, cy + 1 - pr, px + pr, cy + 1 + pr), fill=OUT)
            d.ellipse(B(px - 2.5, cy - 4, px + 1, cy - 0.5), fill=(255, 255, 255))
        if spec.glasses:
            d.ellipse(B(cx - eye_r - 5, cy - eye_r - 5, cx + eye_r + 5, cy + eye_r + 5), outline=OUT, width=lw(2.6))
        outer_y, inner_y = {"worried": (-240, -251), "surprised": (-251, -251), "happy": (-245, -247)}.get(mood, (-242, -242))
        d.line([P(cx + sx * 17, outer_y), P(cx - sx * 11, inner_y)], fill=OUT, width=lw(4.2))   # brow: outer end to inner end
    d.arc(B(-6, -206, 6, -190), 30, 150, fill=OUT, width=lw(2.6))                                  # nose
    if spec.mustache:
        blob([(-26, -196), (-9, -204), (0, -199), (9, -204), (26, -196), (19, -187), (0, -192), (-19, -187)], OUT)
    my = -176
    if mouth_level > 0:
        h = 8 + 22 * mouth_level / 5.0
        d.ellipse(B(-17, my - 6, 17, my - 6 + h), fill=(150, 30, 40), outline=OUT, width=lw(ow))
        if h > 14:
            d.rectangle(B(-12, my - 3, 12, my + 3), fill=(255, 255, 255))
    elif mood == "happy":
        d.chord(B(-22, my - 10, 22, my + 12), 0, 180, fill=(150, 30, 40), outline=OUT, width=lw(ow))
        d.rectangle(B(-17, my - 9, 17, my - 3), fill=(255, 255, 255))
    elif mood == "worried":
        d.arc(B(-15, my - 2, 15, my + 14), 200, 340, fill=OUT, width=lw(3.2))
    elif mood == "surprised":
        d.ellipse(B(-9, my - 8, 9, my + 12), fill=(150, 30, 40), outline=OUT, width=lw(ow))
    else:
        d.arc(B(-16, my - 12, 16, my + 8), 25, 155, fill=OUT, width=lw(3.2))
    return layer.resize((int(FIG_W * scale), int(FIG_H * scale + 10 * scale)), Image.LANCZOS)


def draw_toon(im: Image.Image, cx: int, base_y: int, scale: float, spec: ToonSpec, mood: str, mouth: float,
              blink: bool = False, gaze: int = 0, dy: int = 0) -> None:
    """Paste a toon character standing with its feet at base_y. gaze is -1 (looks left), 0 or 1 (looks right)."""
    s = scale * spec.scale
    level = int(round(max(0.0, min(1.0, mouth)) * 5))
    pic = _figure(spec, mood, level, blink, gaze, max(10, int(round(s * 100))))
    im.paste(pic, (cx - pic.width // 2, base_y - int(FIG_H * s) + dy), pic)


# ---------------------------------------------------------------- toon props and classroom
def _bag(d, x, y, s, colour=(190, 70, 80)):
    """A school bag standing on the floor, feet at (x, y), width about 70 * s."""
    w, h = 62 * s, 80 * s
    d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=int(14 * s), fill=colour, outline=OUT, width=max(2, int(3 * s)))
    d.rounded_rectangle([x - w / 2 + 6 * s, y - h * 0.5, x + w / 2 - 6 * s, y - 6 * s], radius=int(8 * s),
                        fill=tuple(int(v * 0.88) for v in colour), outline=OUT, width=max(2, int(2.5 * s)))
    d.rectangle([x - 8 * s, y - h * 0.4, x + 8 * s, y - h * 0.28], fill=(235, 190, 80), outline=OUT, width=max(1, int(2 * s)))
    d.arc([x - w * 0.3, y - h - 14 * s, x + w * 0.3, y - h + 14 * s], 180, 360, fill=OUT, width=max(2, int(3.5 * s)))


def _book(d, x, y, s, colour=(60, 120, 200)):
    d.rectangle([x - 34 * s, y - 14 * s, x + 34 * s, y], fill=colour, outline=OUT, width=max(2, int(3 * s)))
    d.rectangle([x - 30 * s, y - 10 * s, x + 30 * s, y - 4 * s], fill=(245, 240, 225))


PROPS = ("bag", "book")


def draw_props(im: Image.Image, names, seed: int) -> None:
    """Scatter the named props on the floor (the same seed always puts them in the same places)."""
    if not names:
        return
    w, h = im.size
    d = ImageDraw.Draw(im)
    rng = random.Random(f"props-{seed}-{len(names)}")
    s = w / 540.0
    floor_y = h * (0.855 if h > w else 0.86)
    for i, name in enumerate(names):
        x = w * (0.12 + 0.76 * (i + rng.uniform(0.2, 0.8)) / max(1, len(names)))
        y = floor_y + rng.uniform(-0.03, 0.02) * h
        (_bag if name == "bag" else _book)(d, x, y, s * rng.uniform(0.85, 1.1))


def toon_classroom(w: int, h: int, theme: Theme, rng: random.Random) -> Image.Image:
    """Warm yellow wall, a big blackboard with a thick brown frame, and a tiled floor, all outlined."""
    portrait = h > w
    wall = (240, 200, 120) if theme.name == "classroom" else tuple(int(v * 0.95) for v in theme.wall)
    im = Image.new("RGB", (w, h), wall)
    d = ImageDraw.Draw(im)
    lw = max(2, w // 150)
    floor_y = int(h * (0.80 if portrait else 0.80))
    d.rectangle([0, int(h * 0.04), w, int(h * 0.08)], fill=(150, 100, 60))                          # a beam
    d.rectangle([0, int(floor_y - h * 0.12), w, floor_y], fill=(70, 120, 170))                      # blue lower wall
    d.line([0, int(floor_y - h * 0.12), w, int(floor_y - h * 0.12)], fill=OUT, width=lw)
    d.rectangle([0, floor_y, w, h], fill=(238, 228, 205))
    tile = max(40, w // 6)
    for x in range(-tile, w + tile, tile):
        d.line([x + (floor_y - h) // 3, h, x + tile // 3, floor_y], fill=(170, 160, 140), width=lw)
    for k in range(1, 4):
        y = floor_y + (h - floor_y) * k // 4
        d.line([0, y, w, y], fill=(170, 160, 140), width=lw)
    d.line([0, floor_y, w, floor_y], fill=OUT, width=lw)
    bx0, by0, bx1, by1 = ((int(w * .02), int(h * .26), int(w * .98), int(h * .55)) if portrait
                          else (int(w * .22), int(h * .12), int(w * .78), int(h * .58)))
    d.rectangle([bx0 - 14, by0 - 14, bx1 + 14, by1 + 14], fill=(135, 85, 45), outline=OUT, width=lw)
    d.rectangle([bx0, by0, bx1, by1], fill=(48, 50, 55), outline=OUT, width=lw)
    d.polygon([(bx0, by1), (bx0 + (bx1 - bx0) * .3, by0), (bx0 + (bx1 - bx0) * .45, by0), (bx0 + (bx1 - bx0) * .12, by1)],
              fill=(62, 64, 70))                                                                   # a shine on the board
    d.rectangle([bx0 - 14, by1 + 14, bx1 + 14, by1 + 26], fill=(110, 70, 40), outline=OUT, width=lw)
    return im
