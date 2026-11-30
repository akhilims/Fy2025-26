"""Drawing the characters, speech bubbles and layout."""
from __future__ import annotations

from typing import List, Tuple

from PIL import ImageDraw

from .boards import font

SKIN = (255, 220, 185)


def layout(n: int, area_width: int, max_scale: float = 1.0) -> Tuple[List[int], float]:
    """x-centres for n characters across an area, plus a size scale that shrinks as it gets crowded."""
    slot = area_width / n
    centres = [int(slot * i + slot / 2) for i in range(n)]
    return centres, min(max_scale, slot / 100)


def draw_character(d: ImageDraw.ImageDraw, cx: int, base_y: int, scale: float, name: str,
                   color: Tuple[int, int, int], mood: str, mouth: float) -> None:
    """mouth is 0 (closed) .. 1 (wide open)."""
    def s(v: float) -> int:
        return int(v * scale)

    by = base_y
    d.rectangle([cx - s(45), by - s(20), cx + s(45), by + s(90)], fill=color)
    d.ellipse([cx - s(55), by - s(125), cx + s(55), by - s(15)], fill=SKIN, outline=(60, 40, 30), width=3)
    for dx in (-18, 18):
        d.ellipse([cx + s(dx) - s(7), by - s(90), cx + s(dx) + s(7), by - s(74)], fill="white")
        pupil = s(dx) + (s(1) if mood == "surprised" else 0)
        r = s(4) if mood != "surprised" else s(2.5)
        d.ellipse([cx + pupil - r, by - s(82) - r, cx + pupil + r, by - s(82) + r], fill="black")
    if mood == "worried":
        d.line([cx - s(30), by - s(100), cx - s(8), by - s(94)], fill="black", width=3)
        d.line([cx + s(8), by - s(94), cx + s(30), by - s(100)], fill="black", width=3)
        d.ellipse([cx + s(42), by - s(120), cx + s(54), by - s(100)], fill=(120, 190, 255))
    elif mood == "surprised":
        d.line([cx - s(30), by - s(106), cx - s(8), by - s(106)], fill="black", width=3)
        d.line([cx + s(8), by - s(106), cx + s(30), by - s(106)], fill="black", width=3)
    else:
        d.line([cx - s(30), by - s(98), cx - s(8), by - s(98)], fill="black", width=3)
        d.line([cx + s(8), by - s(98), cx + s(30), by - s(98)], fill="black", width=3)
    top = by - s(55)
    if mouth > 0.05:
        d.ellipse([cx - s(14), top, cx + s(14), top + s(4) + s(22) * mouth], fill=(150, 40, 40), outline="black", width=2)
    elif mood == "worried":
        d.arc([cx - s(16), top, cx + s(16), top + s(16)], 200, 340, fill="black", width=3)
    elif mood == "happy":
        d.arc([cx - s(16), top - s(8), cx + s(16), top + s(10)], 20, 160, fill="black", width=3)
    elif mood == "surprised":
        d.ellipse([cx - s(7), top, cx + s(7), top + s(14)], outline="black", width=2)
    else:
        d.line([cx - s(10), top + s(4), cx + s(10), top + s(4)], fill="black", width=3)
    d.text((cx, by + s(105)), name, font=font(max(11, s(18))), fill="white", anchor="mm")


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
