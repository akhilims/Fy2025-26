"""Scene engine with placeholder art: backgrounds, a crowd seen from behind, emoji, caption boxes and camera moves.

All art is drawn in code (original, simple). It is meant to be replaced by real artwork later: the rest of the tool
(layers, timing, sound, captions) does not care where the pictures come from.
"""
from __future__ import annotations

import math
import random
from functools import lru_cache
from typing import Sequence

from PIL import Image, ImageDraw

from .boards import font, wrap
from .schema import CAMERAS, EMOJIS, HEADLINE_COLORS, SETS  # noqa: F401  (re-exported)
from .theme import CLOTHES, Theme
from .jungle import jungle_layers
from .toon import toon_classroom

SS = 2          # crowd and emoji are drawn 2x bigger then shrunk, for smooth edges


def _mix(a, b, k):
    return tuple(int(x * (1 - k) + y * k) for x, y in zip(a, b))


# ---------------------------------------------------------------- backgrounds
def _window(d, x0, y0, x1, y1):
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(45, 85, 165))
    d.rectangle([x0, y0, x1, y1], fill=(170, 215, 240))
    d.rectangle([x0, y0 + (y1 - y0) * 0.62, x1, y1], fill=(120, 190, 110))          # a bit of garden
    for k in range(1, 3):
        x = x0 + (x1 - x0) * k / 3
        d.line([x, y0, x, y1], fill=(45, 85, 165), width=4)
    d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=(45, 85, 165), width=4)


def _classroom(w, h, theme, rng):
    portrait = h > w
    im = Image.new("RGB", (w, h), theme.wall)
    d = ImageDraw.Draw(im)
    floor_y = int(h * (0.74 if portrait else 0.78))
    d.rectangle([0, int(floor_y - h * 0.17), w, floor_y], fill=_mix(theme.wall, (40, 70, 140), 0.55))
    d.rectangle([0, floor_y, w, h], fill=theme.floor)
    for x in range(0, w, max(20, w // 7)):
        d.line([x, floor_y, x - w // 10, h], fill=_mix(theme.floor, (0, 0, 0), 0.25), width=2)
    bx0, by0, bx1, by1 = ((int(w * .14), int(h * .31), int(w * .86), int(h * .58)) if portrait
                          else (int(w * .27), int(h * .14), int(w * .73), int(h * .58)))
    d.rectangle([bx0 - 10, by0 - 10, bx1 + 10, by1 + 10], fill=(140, 95, 55))
    d.rectangle([bx0, by0, bx1, by1], fill=theme.board)
    for _ in range(5):                                       # chalk scribbles
        y = rng.randint(by0 + 20, by1 - 20)
        x = rng.randint(bx0 + 15, bx0 + (bx1 - bx0) // 3)
        d.line([x, y, x + rng.randint(40, (bx1 - bx0) // 2), y + rng.randint(-4, 4)], fill=(225, 225, 215), width=3)
    d.rectangle([bx0 - 14, by1 + 10, bx1 + 14, by1 + 18], fill=(120, 80, 45))
    if portrait:
        _window(d, int(w * .04), int(h * .09), int(w * .27), int(h * .26))
        _window(d, int(w * .73), int(h * .09), int(w * .96), int(h * .26))
    else:
        _window(d, int(w * .04), int(h * .12), int(w * .21), int(h * .5))
        _window(d, int(w * .79), int(h * .12), int(w * .96), int(h * .5))
    return im


def _forest(w, h, theme, rng):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    horizon = int(h * 0.5)
    for y in range(horizon + 1):                              # sky gradient
        d.line([0, y, w, y], fill=_mix((140, 200, 240), (235, 248, 252), y / max(1, horizon)))
    d.ellipse([w * .7, h * .06, w * .7 + w * .16, h * .06 + w * .16], fill=(255, 238, 150))
    for base, colour in ((0.55, (90, 150, 100)), (0.6, (70, 130, 85))):                   # hills
        pts = [(0, h)] + [(x, h * base - 40 * math.sin(x / w * 5 + base * 9)) for x in range(0, w + 20, 20)] + [(w, h)]
        d.polygon(pts, fill=colour)
    d.rectangle([0, int(h * .62), w, h], fill=(95, 165, 80))
    for row, (y, size) in enumerate(((0.60, 0.07), (0.70, 0.10), (0.84, 0.15))):
        for k in range(5 + row):
            cx, cy, r = rng.uniform(0, w), h * y, w * size * rng.uniform(0.8, 1.2)
            d.rectangle([cx - r * .12, cy, cx + r * .12, cy + r * 1.4], fill=(110, 75, 45))
            green = _mix((40, 120, 60), (90, 170, 80), rng.random())
            d.ellipse([cx - r, cy - r * 1.6, cx + r, cy + r * .4], fill=green)
    return im


def _street(w, h, theme, rng):
    im = Image.new("RGB", (w, h), theme.sky)
    d = ImageDraw.Draw(im)
    road_y = int(h * 0.72)
    x = 0
    while x < w:
        bw = rng.randint(int(w * .12), int(w * .26))
        top = rng.randint(int(h * .2), int(h * .5))
        colour = _mix(theme.wall, (90, 100, 130), rng.uniform(0.1, 0.5))
        d.rectangle([x, top, x + bw, road_y], fill=colour)
        for wy in range(top + 18, road_y - 30, 38):
            for wx in range(x + 12, x + bw - 18, 30):
                d.rectangle([wx, wy, wx + 14, wy + 20], fill=(250, 235, 160) if rng.random() < .55 else (110, 130, 160))
        x += bw + rng.randint(2, 10)
    d.rectangle([0, road_y, w, h], fill=(70, 72, 80))
    d.rectangle([0, road_y, w, road_y + int(h * .03)], fill=(170, 170, 170))
    for x in range(0, w, 70):
        d.rectangle([x, int(h * .88), x + 36, int(h * .895)], fill=(240, 240, 240))
    return im


_SETS = {"classroom": _classroom, "forest": _forest, "street": _street, "classroom_toon": toon_classroom,
         "jungle_bus": lambda w, h, theme, rng: jungle_layers(w, h, 0)[0].copy()}


@lru_cache(maxsize=32)
def set_background(name: str, w: int, h: int, theme: Theme, seed: int = 0) -> Image.Image:
    """A placeholder background picture. The same arguments always give the same picture."""
    if name not in _SETS:
        raise ValueError(f"unknown scene {name!r}; choose from {sorted(_SETS)}")
    return _SETS[name](w, h, theme, random.Random(f"{name}-{seed}"))


# ---------------------------------------------------------------- crowd from behind
@lru_cache(maxsize=32)
def crowd_layer(n: int, w: int, h: int, seed: int = 0) -> Image.Image:
    """n children seen from behind along the bottom of the frame (transparent picture, same size as the frame)."""
    rng = random.Random(f"crowd-{seed}-{n}")
    layer = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    unit = w / max(1, n)
    head_y = h * (0.835 if h > w else 0.90)
    kids = sorted(range(n), key=lambda i: rng.random())
    for i in kids:
        cx = (unit * (i + .5) + rng.uniform(-.12, .12) * unit) * SS
        r = unit * rng.uniform(.38, .5) * SS
        cy = head_y * SS + rng.uniform(-.025, .025) * h * SS
        clothes = rng.choice(CLOTHES)
        hair = rng.choice([(30, 22, 20), (45, 30, 25), (60, 40, 30), (25, 20, 25)])
        skin = rng.choice([(226, 180, 140), (205, 150, 110), (240, 200, 165)])
        d.rounded_rectangle([cx - r * 1.35, cy + r * .75, cx + r * 1.35, h * SS + r], radius=int(r * .6), fill=clothes)
        d.rectangle([cx - r * .3, cy + r * .6, cx + r * .3, cy + r * 1.0], fill=skin)
        for sx in (-1, 1):
            d.ellipse([cx + sx * r * .88 - r * .16, cy - r * .1, cx + sx * r * .88 + r * .16, cy + r * .3], fill=skin)
        if rng.random() < .45:                               # a braid with a ribbon
            d.ellipse([cx - r * .22, cy + r * .5, cx + r * .22, cy + r * 1.9], fill=hair)
            d.ellipse([cx - r * .2, cy + r * 1.2, cx + r * .2, cy + r * 1.5], fill=(210, 50, 70))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hair)
        d.arc([cx - r * .7, cy - r * .9, cx + r * .7, cy + r * .5], 250, 290, fill=_mix(hair, (255, 255, 255), .25), width=int(r * .06) or 1)
    return layer.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- emoji
def _heart(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s * .9, cx, cy + s * .1], fill=fill)
    d.ellipse([cx, cy - s * .9, cx + s, cy + s * .1], fill=fill)
    d.polygon([(cx - s * .98, cy - s * .2), (cx + s * .98, cy - s * .2), (cx, cy + s * 1.05)], fill=fill)


@lru_cache(maxsize=64)
def emoji_image(kind: str, px: int) -> Image.Image:
    """A round yellow face (RGBA, px by px). Placeholder emoji drawn in code."""
    if kind not in EMOJIS:
        raise ValueError(f"unknown emoji {kind!r}; choose from {list(EMOJIS)}")
    big = px * 3
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = big / 100.0

    def b(x0, y0, x1, y1):
        return [x0 * f, y0 * f, x1 * f, y1 * f]

    ink, mouth_red, wd = (70, 45, 20), (125, 35, 35), max(2, int(3.2 * f))
    d.ellipse(b(3, 3, 97, 97), fill=(255, 206, 62), outline=(232, 150, 25), width=int(3 * f))
    d.ellipse(b(14, 8, 62, 40), fill=(255, 228, 130, 120))
    open_eyes = kind in ("grin", "sweat", "sad", "wink", "wow")
    if open_eyes:
        for ex in (35, 65):
            if kind == "wink" and ex == 35:
                d.arc(b(26, 38, 44, 52), 200, 340, fill=ink, width=wd)
            elif kind == "wow":
                d.ellipse(b(ex - 9, 30, ex + 9, 54), fill="white", outline=ink, width=int(1.5 * f))
                d.ellipse(b(ex - 4, 38, ex + 4, 48), fill=ink)
            else:
                d.ellipse(b(ex - 5, 34, ex + 5, 52), fill=ink)
    if kind == "laugh":
        for ex in (35, 65):
            d.arc(b(ex - 10, 38, ex + 10, 54), 200, 340, fill=ink, width=wd)
        for ex in (22, 78):
            d.ellipse(b(ex - 4, 52, ex + 4, 66), fill=(110, 190, 250))
    if kind == "cool":
        d.rounded_rectangle(b(18, 34, 47, 54), radius=int(6 * f), fill=(25, 25, 30))
        d.rounded_rectangle(b(53, 34, 82, 54), radius=int(6 * f), fill=(25, 25, 30))
        d.line(b(47, 40, 53, 40), fill=(25, 25, 30), width=wd)
    if kind == "love":
        for ex in (35, 65):
            _heart(d, ex * f, 44 * f, 10 * f, (225, 40, 70))
    if kind in ("grin", "laugh"):
        d.chord(b(26, 50, 74, 86), 0, 180, fill=mouth_red)
        d.rectangle(b(31, 55, 69, 62), fill="white")
    elif kind == "wink":
        d.arc(b(28, 52, 72, 80), 20, 160, fill=ink, width=wd)
        d.ellipse(b(50, 68, 66, 88), fill=(235, 100, 120))
    elif kind in ("sweat", "cool", "love"):
        d.arc(b(28, 50, 72, 82), 20, 160, fill=ink, width=wd)
    elif kind == "wow":
        d.ellipse(b(42, 62, 58, 84), fill=mouth_red)
        for ex in (35, 65):
            d.arc(b(ex - 10, 16, ex + 10, 30), 200, 340, fill=ink, width=wd)
    elif kind == "sad":
        d.arc(b(30, 64, 70, 90), 200, 340, fill=ink, width=wd)
        d.ellipse(b(26, 54, 34, 68), fill=(110, 190, 250))
    if kind == "sweat":
        d.ellipse(b(74, 14, 90, 36), fill=(110, 190, 250))
        d.polygon([(82 * f, 6 * f), (74 * f, 22 * f), (90 * f, 22 * f)], fill=(110, 190, 250))
    return im.resize((px, px), Image.LANCZOS)


# ---------------------------------------------------------------- overlay boxes and camera
def draw_headline(im: Image.Image, text: str, emojis: Sequence[str] = (), color: str = "white") -> None:
    """A headline box. White: emoji row above the box. Any other colour: one coloured box with the text and the emoji under it."""
    if color != "white":
        return _coloured_headline(im, text, emojis, color)
    w, h = im.size
    pad = int(w * 0.04)
    top = int(h * 0.03)
    if emojis:
        size = int(w * 0.115)
        gap = int(size * 0.12)
        x = (w - (len(emojis) * size + (len(emojis) - 1) * gap)) // 2
        for kind in emojis:
            pic = emoji_image(kind, size)
            im.paste(pic, (x, top), pic)
            x += size + gap
        top += size + int(h * 0.01)
    d = ImageDraw.Draw(im)
    max_w = w - 2 * pad - int(w * 0.06)
    size = max(18, int(w * 0.078))
    while True:
        f = font(size, bold=True)
        lines = wrap(d, text, f, max_w)
        if (len(lines) <= 2 and max(d.textlength(l, font=f) for l in lines) <= max_w) or size <= 16:
            break
        size -= 2
    line_h = int(size * 1.25)
    box_h = len(lines) * line_h + int(size * 0.5)
    d.rounded_rectangle([pad, top, w - pad, top + box_h], radius=int(size * 0.35), fill=(255, 255, 255))
    for i, line in enumerate(lines):
        d.text((w // 2, top + int(size * 0.25) + i * line_h + line_h // 2), line, font=f, fill=(15, 15, 15), anchor="mm")


def draw_label(im: Image.Image, text: str, emojis: Sequence[str] = ()) -> None:
    """A black rounded box with white text near the bottom, such as 'Wait for the end'."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    size = max(16, int(w * 0.07))
    f = font(size, bold=True)
    emoji_px = int(size * 1.25) if emojis else 0
    box_w = int(d.textlength(text, font=f)) + 2 * int(size * 0.7) + (emoji_px + int(size * .3)) * bool(emojis)
    box_h = int(size * 1.7)
    x0 = (w - box_w) // 2
    y0 = int(h * (0.915 if h > w else 0.89)) - box_h // 2
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=int(size * 0.4), fill=(10, 10, 10))
    d.text((x0 + int(size * 0.7), y0 + box_h // 2), text, font=f, fill=(255, 255, 255), anchor="lm")
    if emojis:
        pic = emoji_image(emojis[0], emoji_px)
        im.paste(pic, (x0 + box_w - emoji_px - int(size * 0.5), y0 + (box_h - emoji_px) // 2), pic)


def apply_camera(im: Image.Image, mode: str, progress: float) -> Image.Image:
    """A slow zoom in or out over the scene (progress goes 0..1). Overlays are drawn after this, so they stay sharp."""
    if mode == "still":
        return im
    p = max(0.0, min(1.0, progress))
    z = 1.0 + 0.12 * (p if mode == "zoomin" else 1.0 - p)
    if z <= 1.0001:
        return im
    w, h = im.size
    cw, ch = w / z, h / z
    return im.resize((w, h), Image.BICUBIC, box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2))


def _coloured_headline(im: Image.Image, text: str, emojis: Sequence[str], color: str) -> None:
    w, h = im.size
    d = ImageDraw.Draw(im)
    fill, ink = HEADLINE_COLORS[color]
    pad = int(w * 0.05)
    max_w = w - 2 * pad - int(w * 0.07)
    size = max(18, int(w * 0.09))
    while True:
        f = font(size, bold=True)
        lines = wrap(d, text, f, max_w)
        if (len(lines) <= 2 and max(d.textlength(l, font=f) for l in lines) <= max_w) or size <= 16:
            break
        size -= 2
    line_h = int(size * 1.25)
    emoji_px = int(min(w * 0.12, (w - 2 * pad) / max(1, len(emojis)) * 0.92)) if emojis else 0
    top = int(h * 0.065)
    box_h = len(lines) * line_h + int(size * 0.5) + (emoji_px + int(size * 0.2) if emojis else 0)
    d.rounded_rectangle([pad, top, w - pad, top + box_h], radius=int(size * 0.4), fill=fill)
    y = top + int(size * 0.25)
    for line in lines:
        d.text((w // 2, y + line_h // 2), line, font=f, fill=ink, anchor="mm")
        y += line_h
    if emojis:
        gap = int(emoji_px * 0.06)
        x = (w - (len(emojis) * emoji_px + (len(emojis) - 1) * gap)) // 2
        for kind in emojis:
            pic = emoji_image(kind, emoji_px)
            im.paste(pic, (x, y + int(size * 0.05)), pic)
            x += emoji_px + gap


def draw_card(im: Image.Image, text: str) -> None:
    """A big white rounded card with huge black text in the middle of the screen, such as the answer of a joke."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    pad = int(w * 0.07)
    max_w = w - 2 * pad - int(w * 0.08)
    size = max(24, int(w * 0.14))
    while True:
        f = font(size, bold=True)
        lines = wrap(d, text, f, max_w)
        if (len(lines) <= 3 and max(d.textlength(l, font=f) for l in lines) <= max_w) or size <= 20:
            break
        size -= 2
    line_h = int(size * 1.2)
    box_h = len(lines) * line_h + int(size * 0.7)
    top = int(h * (0.42 if h > w else 0.38)) - box_h // 2
    d.rounded_rectangle([pad, top, w - pad, top + box_h], radius=int(size * 0.5), fill=(255, 255, 255), outline=(25, 22, 28),
                        width=max(3, w // 130))
    for i, line in enumerate(lines):
        d.text((w // 2, top + int(size * 0.35) + i * line_h + line_h // 2), line, font=f, fill=(15, 15, 15), anchor="mm")
