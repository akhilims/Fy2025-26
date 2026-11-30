"""Drawing the characters, speech bubbles and layout."""
from __future__ import annotations

import math
from functools import lru_cache
from typing import List, Tuple

from PIL import Image, ImageDraw

from .boards import font

SKIN = (226, 180, 140)
HAIR_DEFAULT = (40, 28, 24)


def layout(n: int, area_width: int, max_scale: float = 1.0) -> Tuple[List[int], float]:
    """x-centres for n characters across an area, plus a size scale that shrinks as it gets crowded."""
    slot = area_width / n
    centres = [int(slot * i + slot / 2) for i in range(n)]
    return centres, min(max_scale, slot / 100)


SS = 3                                   # drawn 3x bigger, then shrunk: smooth edges


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _hair_top(rx: float, ry: float):
    """Points along the rounded top of a head of hair, left to right."""
    return [(rx * math.cos(math.radians(a)), -72 + ry * math.sin(math.radians(a))) for a in range(190, 351, 10)]


@lru_cache(maxsize=1024)
def _character_image(color, mood, mouth_level, hair, hair_color, female, skin, blink, scale100) -> Image.Image:
    """One character as a transparent picture. Design units: x in -100..100, y in -195..95, head centre at (0, -70)."""
    scale = scale100 / 100.0
    f = scale * SS
    layer = Image.new("RGBA", (int(200 * f), int(290 * f)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = 100 * f, 195 * f

    def tint(draw_fn):
        """Draw see-through shapes: made on their own sheet, then blended over the character."""
        sheet = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(sheet))
        layer.alpha_composite(sheet)

    def box(x0, y0, x1, y1):
        return [ox + x0 * f, oy + y0 * f, ox + x1 * f, oy + y1 * f]

    def pts(seq):
        return [(ox + x * f, oy + y * f) for x, y in seq]

    def lw(w):
        return max(1, int(round(w * f)))

    skin_d, ink = _shade(skin, 0.82), (45, 30, 25)
    lip = (196, 82, 98) if female else _shade(skin, 0.62)
    hair_hi = _shade(hair_color, 1.9) + (150,)

    # shoulders, neck and neckline
    d.polygon(pts([(-16, -9), (16, -9), (46, -2), (64, 16), (68, 40), (68, 95), (-68, 95), (-68, 40), (-64, 16), (-46, -2)]),
              fill=color)
    for sx in (-1, 1):                           # arms hanging at the sides, a little darker than the top
        d.rounded_rectangle(box(min(sx * 46, sx * 76), 8, max(sx * 46, sx * 76), 100), radius=int(14 * f),
                            fill=_shade(color, 0.86), outline=_shade(color, 0.7), width=lw(1.2))
    tint(lambda o: o.polygon(pts([(-30, 8), (30, 8), (22, 95), (-22, 95)]), fill=(255, 255, 255, 16)))   # light on the chest
    d.rounded_rectangle(box(-15, -34, 15, 6), radius=int(6 * f), fill=skin_d)
    if female:
        d.pieslice(box(-26, -32, 26, 30), 0, 180, fill=skin_d)
    else:
        d.polygon(pts([(-13, -12), (13, -12), (0, 17)]), fill=skin_d)
        for sx in (-1, 1):
            d.polygon(pts([(sx * 21, -10), (sx * 1, 19), (sx * 25, 14)]), fill=(246, 246, 246), outline=(210, 210, 210))
        for by in (34, 56, 78):
            d.ellipse(box(-2, by - 2, 2, by + 2), fill=_shade(color, 0.7))

    # hair behind the head
    if hair == "long":
        d.ellipse(box(-58, -134, 58, -30), fill=hair_color)
        for sx in (-1, 1):                       # two curtains of hair that fall over the shoulders
            d.ellipse(box(min(sx * 27, sx * 72), -112, max(sx * 27, sx * 72), 66), fill=hair_color)
    elif hair == "ponytail":
        d.ellipse(box(-58, -134, 58, -30), fill=hair_color)
        d.ellipse(box(42, -112, 92, 2), fill=hair_color)
        d.ellipse(box(40, -112, 54, -98), fill=(200, 60, 60))
    elif hair == "bun":
        d.ellipse(box(-58, -134, 58, -30), fill=hair_color)
        d.ellipse(box(-26, -176, 26, -124), fill=hair_color)
    elif hair == "short":
        d.ellipse(box(-57, -132, 57, -52), fill=hair_color)
    if hair != "long":                           # ears
        for sx in (-1, 1):
            d.ellipse(box(min(sx * 44, sx * 57), -78, max(sx * 44, sx * 57), -55), fill=skin_d)

    # face
    outline = []                                 # a face that narrows towards the chin
    for k in range(120):
        a = 2 * math.pi * k / 120
        narrow = 1 - 0.2 * max(0.0, math.sin(a))
        outline.append((50 * math.cos(a) * narrow, -70 + 56 * math.sin(a)))
    d.polygon(pts(outline), fill=skin, outline=skin_d, width=lw(1.2))
    tint(lambda o: o.ellipse(box(-30, -34, 30, -18), fill=(0, 0, 0, 14)))                  # soft shadow under the jaw
    tint(lambda o: o.ellipse(box(-22, -120, 22, -100), fill=(255, 255, 255, 34)))          # light on the forehead
    for sx in (-1, 1):                           # blush
        tint(lambda o, sx=sx: o.ellipse(box(min(sx * 20, sx * 40), -58, max(sx * 20, sx * 40), -43),
                                        fill=(228, 104, 110, 95 if female else 55)))

    # eyes and brows
    for sx in (-1, 1):
        x = sx * 19
        if blink:
            d.line(pts([(x - 9, -80), (x, -78), (x + 9, -80)]), fill=ink, width=lw(2.2), joint="curve")
        else:
            top = -91 if mood == "surprised" else -86
            d.ellipse(box(x - 9, top, x + 9, -73), fill=(255, 255, 255), outline=(150, 120, 110), width=lw(0.8))
            d.ellipse(box(x - 5, -85 if mood == "surprised" else -84, x + 5, -75), fill=(78, 50, 34))
            d.ellipse(box(x - 2.6, -82, x + 2.6, -76.5), fill=(8, 6, 6))
            d.ellipse(box(x + 0.5, -83, x + 3, -80.5), fill=(255, 255, 255))
            d.arc(box(x - 9.5, top - 1, x + 9.5, -72), 195, 345, fill=ink, width=lw(2))
            if female:                           # lashes at the outer corner
                d.line(pts([(x + sx * 8, -80), (x + sx * 13, -85)]), fill=ink, width=lw(1.8))
                d.line(pts([(x + sx * 6, -83), (x + sx * 10, -89)]), fill=ink, width=lw(1.8))
        up = {"worried": (-93, -96, -102), "surprised": (-101, -107, -102)}.get(mood, (-94, -98, -95) if mood != "happy" else (-96, -100, -97))
        outer, mid, inner = up
        brow = [(sx * 30, outer), (sx * 19, mid), (sx * 8, inner)]
        d.line(pts(brow), fill=_shade(hair_color, 1.1), width=lw(2.6 if female else 3.8), joint="curve")

    # nose
    d.line(pts([(-1, -70), (-4, -55), (1, -52)]), fill=_shade(skin, 0.7), width=lw(1.8), joint="curve")
    tint(lambda o: (o.ellipse(box(-6, -54, -2.5, -50), fill=_shade(skin, 0.55) + (170,)),
                    o.ellipse(box(2.5, -54, 6, -50), fill=_shade(skin, 0.55) + (170,))))

    # mouth
    if mouth_level > 0:
        h = 5 + 22 * mouth_level / 5.0
        d.ellipse(box(-13, -39, 13, -39 + h), fill=(112, 26, 38), outline=lip, width=lw(2.2))
        if h > 9:
            d.chord(box(-11, -38, 11, -38 + min(h, 14)), 180, 360, fill=(250, 250, 250))
            d.ellipse(box(-7, -39 + h - 8, 7, -39 + h - 1), fill=(205, 92, 104))
    elif mood == "happy":
        d.arc(box(-16, -48, 16, -26), 18, 162, fill=lip, width=lw(2.8))
        if female:
            tint(lambda o: o.chord(box(-12, -40, 12, -30), 0, 180, fill=lip + (170,)))
    elif mood == "worried":
        d.arc(box(-14, -38, 14, -22), 200, 340, fill=lip, width=lw(2.8))
    elif mood == "surprised":
        d.ellipse(box(-6, -41, 6, -27), fill=(112, 26, 38), outline=lip, width=lw(2))
    else:
        d.line(pts([(-10, -35), (0, -34), (10, -35)]), fill=lip, width=lw(3 if female else 2.4), joint="curve")

    # hair in front
    if hair == "none":
        pass
    elif female or hair in ("long", "ponytail", "bun"):
        d.polygon(pts(_hair_top(58, 62) + [(54, -84), (42, -101), (16, -109), (-14, -108), (-38, -99), (-54, -84)]),
                  fill=hair_color)
        tint(lambda o: o.arc(box(-40, -128, 40, -98), 205, 335, fill=hair_hi, width=lw(2.4)))
    else:
        d.polygon(pts(_hair_top(55, 59) + [(52, -88), (45, -103), (0, -112), (-45, -103), (-52, -88)]), fill=hair_color)
        for sx in (-1, 1):                       # sideburns
            d.rectangle(box(min(sx * 46, sx * 52), -92, max(sx * 46, sx * 52), -72), fill=hair_color)
        tint(lambda o: o.arc(box(-38, -126, 38, -100), 205, 335, fill=hair_hi, width=lw(2.4)))

    if mood == "worried":                        # a sweat drop
        d.polygon(pts([(52, -116), (46, -102), (58, -102)]), fill=(130, 200, 255))
        d.ellipse(box(46, -105, 58, -93), fill=(130, 200, 255))
    return layer.resize((int(200 * scale), int(290 * scale)), Image.LANCZOS)


def draw_character(im: Image.Image, cx: int, base_y: int, scale: float, name: str, color: Tuple[int, int, int],
                   mood: str, mouth: float, hair: str = "none", hair_color: Tuple[int, int, int] = HAIR_DEFAULT,
                   female: bool = False, skin: Tuple[int, int, int] = SKIN, blink: bool = False, dy: int = 0) -> None:
    """Paste one character onto im. mouth is 0 (closed) .. 1 (wide open). dy nudges it up or down a few pixels."""
    level = int(round(max(0.0, min(1.0, mouth)) * 5))
    img = _character_image(tuple(color), mood, level, hair, tuple(hair_color), female, tuple(skin), blink,
                           int(round(scale * 100)))
    im.paste(img, (cx - int(100 * scale), base_y - int(195 * scale) + dy), img)
    ImageDraw.Draw(im).text((cx, base_y + int(105 * scale)), name, font=font(max(11, int(18 * scale))), fill="white",
                            anchor="mm")


def draw_bubble(d: ImageDraw.ImageDraw, cx: int, text: str, width_limit: int, y0: int = 36, max_w: int = 350,
                tail_to: int = 0) -> None:
    """Speech bubble. If tail_to is given, the bubble sits above that y so its tail ends there."""
    f = font(22)
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) > max_w - 30 and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    lines.append(cur)
    h = 30 + 28 * len(lines)
    if tail_to:
        y0 = tail_to - 26 - h
    x0 = max(15, min(width_limit - max_w - 15, cx - max_w // 2))
    d.rounded_rectangle([x0, y0, x0 + max_w, y0 + h], 18, fill="white", outline="black", width=3)
    tail_x = max(x0 + 24, min(x0 + max_w - 24, cx))
    d.polygon([(tail_x - 12, y0 + h), (tail_x + 12, y0 + h), (tail_x, y0 + h + 26)], fill="white", outline="black")
    d.line([tail_x - 10, y0 + h, tail_x + 10, y0 + h], fill="white", width=4)
    for i, line in enumerate(lines):
        d.text((x0 + 16, y0 + 16 + 28 * i), line, font=f, fill="black")


def draw_caption(d: ImageDraw.ImageDraw, text: str, progress: float, width: int, y_top: int, y_bottom: int,
                 max_size: int = 38) -> None:
    """Reel-style subtitle: big outlined text centred in a band; words turn yellow as they are spoken."""
    words = text.split()
    avail_w = width - 2 * int(width * 0.06)
    size = max_size
    while True:
        f = font(size)
        lines, cur = [], []
        for w in words:
            if cur and d.textlength(" ".join(cur + [w]), font=f) > avail_w:
                lines.append(cur)
                cur = [w]
            else:
                cur.append(w)
        lines.append(cur)
        if len(lines) * int(size * 1.3) <= y_bottom - y_top or size <= 16:
            break
        size -= 2
    line_h = int(size * 1.3)
    y = y_top + max(0, (y_bottom - y_top - len(lines) * line_h) // 2)
    spoken = int(round(max(0.0, min(1.0, progress)) * len(words)))
    idx = 0
    for line in lines:
        x = (width - d.textlength(" ".join(line), font=f)) / 2
        for w in line:
            d.text((x, y), w, font=f, fill=(255, 214, 0) if idx < spoken else (255, 255, 255),
                   stroke_width=max(2, size // 12), stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=f)
            idx += 1
        y += line_h
