import os

import pytest
from PIL import Image

from lessonvideo import boards
from lessonvideo.render import Timeline, _background, frame_for
from lessonvideo.schema import LessonError, parse_lesson
from lessonvideo.textscript import load_script, parse_script
from lessonvideo.theme import CLOTHES, THEMES, distance, pick_look

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
DATA = {"orientation": "portrait", "size": [270, 480], "colors": "random",
        "characters": [{"name": "A", "color": "#c80000"}, {"name": "B", "color": "#0000c8"}],
        "scenes": [{"speaker": "A", "text": "hello there"}]}


def test_same_seed_same_look_different_seed_different_look():
    a, b = pick_look(7, ["A", "B"]), pick_look(7, ["A", "B"])
    assert a == b
    looks = {(l.theme.name, l.theme.pattern, tuple(sorted(l.clothes.items()))) for l in (pick_look(s, ["A", "B"]) for s in range(40))}
    assert len(looks) > 15                                        # plenty of variety


@pytest.mark.parametrize("seed", range(60))
def test_every_look_is_readable(seed):
    look = pick_look(seed, ["A", "B", "C"])
    colours = list(look.clothes.values())
    assert len(set(colours)) == 3                                 # everybody dresses differently
    for c in colours:
        assert distance(c, look.theme.wall) >= 100                # clothes stand out from the wall
    # the floor is dark enough for the white name labels, the blackboard dark enough for chalk
    assert sum(look.theme.floor) / 3 < 150 and sum(look.theme.board) / 3 < 90


def test_more_characters_than_colours_still_works():
    names = [f"C{i}" for i in range(6)]
    assert len(pick_look(3, names).clothes) == 6


def test_every_theme_is_a_real_look():
    assert len({t.name for t in THEMES}) == len(THEMES) >= 8 and len(CLOTHES) >= 10


def test_colors_and_seed_options_are_validated_and_read_from_scripts():
    with pytest.raises(LessonError, match="colors"):
        parse_lesson(dict(DATA, colors="rainbow"))
    with pytest.raises(LessonError, match="seed"):
        parse_lesson(dict(DATA, seed="abc"))
    lesson = parse_script("colors: random\nseed: 42\ncharacter: A | #112233\nA: hi\n")
    assert (lesson.colors, lesson.seed) == ("random", 42)
    assert parse_lesson({k: v for k, v in DATA.items() if k != "colors"}).colors == "fixed"


def frame_with(seed):
    lesson = parse_lesson(DATA)
    lesson.look = pick_look(seed, [c.name for c in lesson.characters])
    boards.set_theme(lesson.look.theme.board, lesson.look.theme.frame)
    tl = Timeline([1.0], [[0.0] * 24], [0.8])
    try:
        return lesson, frame_for(lesson, _background(lesson), 0, 0, tl)
    finally:
        boards.set_theme((28, 70, 52), (120, 80, 40))


def test_look_changes_background_and_clothes_but_never_skin_or_hair():
    (la, a), (lb, b) = frame_with(1), frame_with(2)
    assert la.look.theme != lb.look.theme or la.look.clothes != lb.look.clothes
    assert a.getpixel((2, 300)) != b.getpixel((2, 300)) or a.getpixel((2, 470)) != b.getpixel((2, 470))   # wall or floor
    # A's face (cheek, right of the nose) and hair are identical whatever the seed
    for x, y in ((67 + 28, 384 - 92), (67 + 5, 384 - 160)):
        assert a.getpixel((x, y)) == b.getpixel((x, y)) != a.getpixel((2, 300))


def test_fixed_colours_use_the_colours_written_in_the_script():
    lesson = parse_lesson({k: v for k, v in DATA.items() if k != "colors"})
    assert lesson.look is None
    tl = Timeline([1.0], [[0.0] * 24], [0.8])
    im = frame_for(lesson, _background(lesson), 0, 0, tl)
    assert (200, 0, 0) in {c for _, c in im.getcolors(1 << 22)}


def test_example_reels_use_random_looks():
    for name in ("correlation_reel.txt", "mean_vs_median_reel.txt"):
        assert load_script(os.path.join(EXAMPLES, name)).colors == "random"
