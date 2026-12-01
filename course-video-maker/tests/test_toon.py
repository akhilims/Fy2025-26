import os
import shutil

import pytest
from PIL import Image, ImageChops, ImageDraw

from lessonvideo.render import Timeline, _background, frame_for, render_lesson
from lessonvideo.scenes import draw_card, draw_headline, set_background
from lessonvideo.schema import HEADLINE_COLORS, LessonError, parse_lesson
from lessonvideo.textscript import load_script, parse_script
from lessonvideo.theme import DEFAULT_THEME
from lessonvideo.toon import FIG_TOP, KINDS, draw_props, draw_toon, toon_spec
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
SKIN, HAIR, CLOTHES = (226, 180, 140), (40, 28, 24), (60, 110, 200)
HEAD = "character: A | #112233\ncharacter: B | #332211\n"


def differs(a, b):
    return ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox() is not None


def figure(kind="boy", mood="neutral", mouth=0.0, blink=False, gaze=0, scale=1.0):
    im = Image.new("RGB", (300, 400), (240, 240, 240))
    draw_toon(im, 150, 380, scale, toon_spec(kind, SKIN, HAIR, CLOTHES), mood, mouth, blink, gaze)
    return im


def test_every_kind_is_a_different_figure_and_stands_on_its_feet():
    looks = {k: figure(k) for k in KINDS}
    assert all(differs(looks[a], looks[b]) for a in KINDS for b in KINDS if a < b)
    for im in looks.values():
        box = ImageChops.difference(im, Image.new("RGB", im.size, (240, 240, 240))).getbbox()
        assert box and box[3] <= 392 and box[3] >= 372              # feet at the base line
        assert box[0] >= 0 and box[2] <= 300


def test_uncle_has_a_moustache_and_vest_and_kid_is_smaller():
    uncle, teacher = toon_spec("uncle", SKIN, HAIR, CLOTHES), toon_spec("teacher", SKIN, HAIR, CLOTHES)
    assert uncle.mustache and uncle.vest and uncle.heavy and not teacher.mustache and teacher.glasses
    assert toon_spec("kid", SKIN, HAIR, CLOTHES).scale < toon_spec("boy", SKIN, HAIR, CLOTHES).scale
    with pytest.raises(ValueError, match="kind"):
        toon_spec("alien", SKIN, HAIR, CLOTHES)


def test_toon_moods_mouth_blink_and_gaze_change_the_picture():
    base = figure()
    assert all(differs(base, figure(mood=m)) for m in ("happy", "worried", "surprised"))
    assert differs(base, figure(mouth=1.0)) and differs(figure(mouth=0.2), figure(mouth=1.0))
    assert differs(base, figure(blink=True)) and differs(figure(gaze=-1), figure(gaze=1))


def test_toon_figures_are_outlined_with_dark_lines():
    im = figure()
    dark = sum(1 for _, c in (im.getcolors(1 << 20) or []) if c[0] < 60 and c[1] < 60 and c[2] < 70)
    assert dark >= 1 and im.getpixel((150, 380 - 262 - 5))                  # something is drawn at head height


def test_props_are_placed_on_the_floor_and_repeat_for_the_same_seed():
    def draw(seed, names=("bag", "bag", "book")):
        im = Image.new("RGB", (540, 960), (255, 255, 255))
        draw_props(im, names, seed)
        return im
    a = draw(1)
    box = ImageChops.difference(a, Image.new("RGB", a.size, (255, 255, 255))).getbbox()
    assert box and box[1] > 960 * 0.7
    assert not differs(a, draw(1)) and differs(a, draw(2)) and differs(a, draw(1, ("bag",)))


@pytest.mark.parametrize("colour", sorted(HEADLINE_COLORS))
def test_headline_colours_draw_a_box_in_that_colour(colour):
    im = Image.new("RGB", (540, 960), (130, 130, 130))
    draw_headline(im, "The naughtiest student in class", ["laugh"] * 6, colour)
    colours = {c for _, c in im.crop((0, 0, 540, 330)).getcolors(1 << 20)}
    assert HEADLINE_COLORS[colour][0] in colours and HEADLINE_COLORS[colour][1] in colours


def test_card_is_a_big_white_box_with_dark_text():
    im = Image.new("RGB", (540, 960), (50, 50, 60))
    draw_card(im, "Average = ?")
    colours = {c for _, c in im.getcolors(1 << 20)}
    assert (255, 255, 255) in colours and (15, 15, 15) in colours
    assert im.getpixel((5, 5)) == (50, 50, 60)


def test_toon_classroom_is_a_set_and_differs_from_the_plain_one():
    toon = set_background("classroom_toon", 270, 480, DEFAULT_THEME, 1)
    assert toon.size == (270, 480) and differs(toon, set_background("classroom", 270, 480, DEFAULT_THEME, 1))


def test_script_reads_toon_options():
    lesson = parse_script("style: toon\ncharacter: Sir | #3c6ec8 | | | | male | | | | | | uncle\n"
                          "@scene classroom_toon\n@props bag bag book\n@headline Big news | laugh*6 | green\n@card PIZZA\nSir: hi\n@clear\nSir: bye\n"
                          "@props none\nSir: end\n")
    s = lesson.scenes
    assert lesson.style == "toon" and lesson.characters[0].kind == "uncle"
    assert s[0].props == ("bag", "bag", "book") and s[0].card == {"text": "PIZZA"}
    assert s[0].headline == {"text": "Big news", "emoji": ["laugh"] * 6, "color": "green"}
    assert s[1].headline is None and s[1].card is None and s[1].props == ("bag", "bag", "book") and s[2].props == ()


@pytest.mark.parametrize("bad,msg", [("@headline Hi | laugh | purple\nA: hi\n", "color"), ("@headline Hi | laugh*9\nA: hi\n", "emoji"),
                                     ("@props sofa\nA: hi\n", "props"), ("@card\nA: hi\n", None)])
def test_bad_toon_directives(bad, msg):
    if msg is None:
        assert parse_script(HEAD + bad).scenes[0].card is None
        return
    with pytest.raises(LessonError, match=msg):
        parse_script(HEAD + bad)


def test_bad_style_and_kind_are_clear_errors():
    base = {"characters": [{"name": "A"}], "scenes": [{"speaker": "A", "text": "hi"}]}
    with pytest.raises(LessonError, match="style"):
        parse_lesson(dict(base, style="anime"))
    with pytest.raises(LessonError, match="kind"):
        parse_lesson({"characters": [{"name": "A", "kind": "dragon"}], "scenes": base["scenes"]})


def toon_frame(extra, size=(270, 480), n_chars=2):
    chars = [{"name": n, "color": c} for n, c in zip("ABC", ("#c80000", "#0000c8", "#00c800"))][:n_chars]
    lesson = parse_lesson({"orientation": "portrait", "size": list(size), "style": "toon", "subtitles": "caption",
                           "characters": chars, "scenes": [dict({"speaker": "A", "text": "hello there"}, **extra)]})
    tl = Timeline([2.0], [[0.5] * 48], [1.6])
    return lesson, frame_for(lesson, _background(lesson), 0, 30, tl)


def test_toon_frames_show_characters_props_card_and_headline():
    _, bare = toon_frame({"set": "classroom_toon"})
    _, full = toon_frame({"set": "classroom_toon", "props": ["bag", "bag"], "card": {"text": "PIZZA"},
                          "headline": {"text": "Naughty", "emoji": ["laugh"] * 6, "color": "green"}})
    assert differs(bare, full)
    _, classic = toon_frame({"set": "classroom"})
    assert differs(bare, classic)


def test_toon_caption_sits_below_the_characters_and_card_is_not_covered():
    lesson, im = toon_frame({"set": "classroom_toon", "card": {"text": "PIZZA"}}, size=(540, 960))
    yellow = [y for y in range(960) for x in range(0, 540, 3) if im.getpixel((x, y)) == (255, 214, 0)]
    assert yellow and min(yellow) > 960 * 0.85                              # caption is at the very bottom
    white = [y for y in range(960) for x in range(0, 540, 3) if im.getpixel((x, y)) == (255, 255, 255)]
    assert white and max(white) < 960 * 0.6                                  # the card is up in the middle


def test_three_characters_fit_across_the_screen():
    _, im = toon_frame({"set": "classroom_toon"}, size=(540, 960), n_chars=3)
    for name, colour in (("A", (200, 0, 0)), ("B", (0, 0, 200)), ("C", (0, 200, 0))):
        assert any(im.getpixel((x, y)) == colour for x in range(0, 540, 2) for y in range(400, 800, 2)), name


def test_demo_script_is_a_toon_scene_with_three_kinds():
    lesson = load_script(os.path.join(EXAMPLES, "toon_classroom_reel.txt"))
    assert lesson.style == "toon" and [c.kind for c in lesson.characters] == ["uncle", "boy", "kid"]
    assert lesson.scenes[0].headline["color"] == "green" and len(lesson.scenes[0].headline["emoji"]) == 6
    assert lesson.scenes[0].props == ("bag", "bag", "bag") and [s.card["text"] for s in lesson.scenes[:2]] == ["Average = ?", "PIZZA"]


@needs_ffmpeg
def test_toon_demo_renders_end_to_end(tmp_path):
    lesson = load_script(os.path.join(EXAMPLES, "toon_classroom_reel.txt"))
    lesson.fps, lesson.width, lesson.height, lesson.colors = 6, 270, 480, "fixed"
    out = str(tmp_path / "toon.mp4")
    render_lesson(lesson, out, FakeTTS(), log=lambda *_: None)
    assert os.path.getsize(out) > 5000
