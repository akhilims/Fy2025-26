"""Random but tasteful looks: background, floor, blackboard and clothes change; skin and hair never do."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

RGB = Tuple[int, int, int]


@dataclass(frozen=True)
class Theme:
    name: str
    sky: RGB
    wall: RGB
    floor: RGB
    board: RGB
    frame: RGB
    title: RGB
    pattern: str = "plain"        # plain, stripes, dots or gradient


@dataclass
class Look:
    seed: int
    theme: Theme
    clothes: Dict[str, RGB]       # character name -> clothes colour


DEFAULT_THEME = Theme("classroom", (255, 214, 160), (245, 232, 205), (140, 95, 60), (28, 70, 52), (120, 80, 40), (90, 50, 20))

THEMES: List[Theme] = [
    DEFAULT_THEME,
    Theme("ocean", (170, 215, 235), (225, 240, 245), (60, 90, 120), (24, 44, 78), (160, 170, 185), (30, 60, 90)),
    Theme("mint", (190, 230, 205), (232, 246, 236), (70, 110, 90), (38, 42, 48), (150, 110, 70), (30, 80, 60)),
    Theme("lavender", (210, 195, 235), (240, 232, 250), (90, 75, 120), (22, 64, 72), (130, 100, 160), (70, 50, 110)),
    Theme("peach", (255, 200, 190), (255, 238, 228), (130, 80, 70), (70, 32, 40), (200, 150, 90), (110, 50, 40)),
    Theme("lemon", (250, 235, 150), (255, 250, 225), (110, 100, 60), (30, 74, 56), (150, 110, 40), (100, 85, 20)),
    Theme("night", (40, 52, 96), (60, 72, 120), (28, 34, 60), (16, 22, 40), (110, 120, 160), (220, 225, 255)),
    Theme("slate", (200, 210, 220), (232, 236, 240), (70, 78, 92), (26, 66, 60), (120, 90, 60), (50, 60, 75)),
]
PATTERNS = ["plain", "stripes", "dots", "gradient"]
CLOTHES: List[RGB] = [(60, 110, 200), (192, 74, 138), (46, 160, 120), (230, 140, 40), (140, 90, 200), (210, 70, 60),
                      (40, 150, 180), (235, 200, 60), (100, 170, 70), (240, 110, 150)]


def distance(a: RGB, b: RGB) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def pick_look(seed: int, names: List[str]) -> Look:
    """The same seed always gives the same look. Clothes stand out from the wall and from each other."""
    rng = random.Random(seed)
    base = rng.choice(THEMES)
    theme = Theme(base.name, base.sky, base.wall, base.floor, base.board, base.frame, base.title, rng.choice(PATTERNS))
    pool = [c for c in CLOTHES if distance(c, theme.wall) >= 100] or list(CLOTHES)
    rng.shuffle(pool)
    chosen: List[RGB] = []
    for colour in pool + CLOTHES:                 # the second list is a fallback when the first runs out
        if len(chosen) == len(names):
            break
        if all(distance(colour, c) >= 90 for c in chosen) and colour not in chosen:
            chosen.append(colour)
    while len(chosen) < len(names):               # more characters than distinct colours: repeat
        chosen.append(CLOTHES[len(chosen) % len(CLOTHES)])
    return Look(seed, theme, dict(zip(names, chosen)))
