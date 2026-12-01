"""One-off helper that draws the demo pictures in examples/assets/ (desert, dunes with cacti, train, sun, cloud).

This is NOT part of the engine. It only shows what a "picture" is: any PNG with a transparent background. You can replace
these files with art from an artist, an image generator or a CC0 pack and the scripts keep working.
Run:  python examples/make_demo_assets.py
"""
import math
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
INK = (25, 22, 28)
SS = 2


def save(im, name):
    im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(os.path.join(OUT, name))


def desert_sky():
    w, h = 540 * SS, 960 * SS
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line([0, y, w, y], fill=tuple(int(a * (1 - k) + b * k) for a, b in zip((120, 195, 240), (255, 226, 170))))
    save(im.convert("RGBA"), "desert_sky.png")


def dunes():
    """A sideways-repeating strip: the right edge continues into the left edge, so it can scroll for ever."""
    w, h = 1080 * SS, 540 * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for base, amp, k, colour in ((0.30, 0.05, 2, (236, 196, 120)), (0.45, 0.06, 3, (222, 174, 98)), (0.62, 0.05, 4, (206, 152, 80))):
        pts = [(0, h)] + [(x, h * base + h * amp * math.sin(2 * math.pi * k * x / w + base * 9)) for x in list(range(0, w, 10)) + [w]] + [(w, h)]
        d.polygon(pts, fill=colour)
    for cx, size in ((0.12, 1.0), (0.38, 0.8), (0.55, 1.1), (0.83, 0.9)):         # cacti, each far from the picture edge
        x, y = cx * w, h * 0.60
        s = SS * size
        d.rounded_rectangle([x - 9 * s, y - 70 * s, x + 9 * s, y], radius=int(9 * s), fill=(70, 150, 80), outline=INK, width=int(3 * SS))
        d.rounded_rectangle([x - 30 * s, y - 50 * s, x - 18 * s, y - 20 * s], radius=int(6 * s), fill=(70, 150, 80), outline=INK, width=int(3 * SS))
        d.rounded_rectangle([x + 18 * s, y - 56 * s, x + 30 * s, y - 28 * s], radius=int(6 * s), fill=(70, 150, 80), outline=INK, width=int(3 * SS))
    save(im, "dunes.png")


def train():
    w, h = 1000 * SS, 300 * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow = int(4 * SS)
    for i, x in enumerate((20, 330)):                                           # two carriages
        d.rounded_rectangle([x * SS, 70 * SS, (x + 290) * SS, 245 * SS], radius=18 * SS, fill=(222, 72, 60) if i == 0 else (70, 140, 222), outline=INK, width=ow)
        for k in range(3):
            d.rounded_rectangle([(x + 22 + k * 88) * SS, 96 * SS, (x + 88 + k * 88) * SS, 160 * SS], radius=8 * SS, fill=(190, 228, 246), outline=INK, width=ow)
        d.rectangle([x * SS, 200 * SS, (x + 290) * SS, 214 * SS], fill=(40, 40, 46))
    d.rectangle([640 * SS, 110 * SS, 960 * SS, 245 * SS], fill=(52, 60, 70), outline=INK, width=ow)            # the engine
    d.rectangle([780 * SS, 40 * SS, 940 * SS, 160 * SS], fill=(64, 74, 88), outline=INK, width=ow)
    d.rectangle([800 * SS, 62 * SS, 860 * SS, 120 * SS], fill=(190, 228, 246), outline=INK, width=ow)
    d.rectangle([660 * SS, 50 * SS, 700 * SS, 110 * SS], fill=(40, 40, 46), outline=INK, width=ow)             # chimney
    d.polygon([(960 * SS, 245 * SS), (990 * SS, 270 * SS), (960 * SS, 270 * SS)], fill=(200, 60, 50), outline=INK)
    d.ellipse([936 * SS, 170 * SS, 956 * SS, 190 * SS], fill=(255, 238, 160), outline=INK, width=ow)
    for cx in (110, 240, 430, 560, 720, 880):
        d.ellipse([(cx - 26) * SS, 224 * SS, (cx + 26) * SS, 276 * SS], fill=(36, 36, 42), outline=INK, width=ow)
        d.ellipse([(cx - 12) * SS, 238 * SS, (cx + 12) * SS, 262 * SS], fill=(200, 200, 208), outline=INK, width=ow)
    save(im, "train.png")


def sun():
    s = 200 * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([s / 2 + math.cos(a) * 70 * SS, s / 2 + math.sin(a) * 70 * SS, s / 2 + math.cos(a) * 96 * SS, s / 2 + math.sin(a) * 96 * SS],
               fill=(255, 190, 40), width=int(8 * SS))
    d.ellipse([s / 2 - 60 * SS, s / 2 - 60 * SS, s / 2 + 60 * SS, s / 2 + 60 * SS], fill=(255, 226, 90), outline=INK, width=int(4 * SS))
    save(im, "sun.png")


def cloud():
    w, h = 300 * SS, 130 * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, y, r in ((70, 70, 42), (130, 50, 52), (190, 66, 44), (110, 86, 40), (170, 90, 36)):
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=(255, 255, 255), outline=INK, width=int(3 * SS))
    for x, y, r in ((70, 70, 38), (130, 50, 48), (190, 66, 40), (110, 86, 36), (170, 90, 32)):
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=(255, 255, 255))
    save(im, "cloud.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for make in (desert_sky, dunes, train, sun, cloud):
        make()
    print("pictures written to", OUT)
