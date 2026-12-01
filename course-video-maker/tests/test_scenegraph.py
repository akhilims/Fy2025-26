import os
import shutil

import pytest
from PIL import Image, ImageChops

from lessonvideo import scenegraph as sg
from lessonvideo.check import check_lesson
from lessonvideo.render import Timeline, _background, frame_for, render_lesson
from lessonvideo.schema import LessonError, parse_lesson
from lessonvideo.textscript import load_script, parse_script
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
HEAD = "character: A | #112233\n"


def differs(a, b, box=None):
    a, b = a.convert("RGB"), b.convert("RGB")
    if box:
        a, b = a.crop(box), b.crop(box)
    return ImageChops.difference(a, b).getbbox() is not None


@pytest.fixture
def pics(tmp_path):
    strip = Image.new("RGBA", (100, 50), (0, 0, 0, 0))            # a strip with a red block and a green block
    strip.paste((220, 0, 0, 255), (10, 10, 40, 50))
    strip.paste((0, 200, 0, 255), (60, 20, 90, 50))
    strip.save(tmp_path / "strip.png")
    box = Image.new("RGBA", (60, 30), (0, 0, 255, 255))
    box.paste((255, 255, 0, 255), (0, 0, 30, 30))                  # left half yellow: shows rotation and flips
    box.save(tmp_path / "box.png")
    return str(tmp_path)


def canvas(size=(270, 480)):
    return Image.new("RGB", size, (200, 200, 200))


def test_options_are_parsed_into_numbers_and_bad_ones_are_clear_errors():
    assert sg.parse_options("layer", ["speed=40", "y=0.5", "h=0.6", "z=front"]) == {"speed": 40.0, "y": 0.5, "h": 0.6, "z": "front"}
    assert sg.parse_options("item", ["bob=3", "drift=-20"]) == {"bob": (3.0, 2.0), "drift": -20.0}
    assert sg.parse_options("item", ["bob=3:4.5"])["bob"] == (3.0, 4.5)
    for kind, bad in (("layer", "colour=red"), ("layer", "speed"), ("item", "w=wide"), ("item", "z=middle"), ("item", "bob=x"), ("layer", "spin=3")):
        with pytest.raises(ValueError):
            sg.parse_options(kind, [bad])


def test_layer_tiles_across_the_frame_and_scrolls_without_a_gap(pics):
    spec = {"file": "strip.png", "h": 0.2, "y": 0.5, "speed": 0}
    still = canvas()
    sg.draw_layer(still, spec, pics, 0.0)
    rows = ImageChops.difference(still, canvas()).getbbox()
    assert rows and rows[1] >= 0.5 * 480 - 1 and rows[3] <= 0.7 * 480 + 1 and rows[0] <= 20 and rows[2] == 270      # tiles fill the width (the picture has a clear margin on its left)
    tile_w = int(100 * (0.2 * 480) / 50)
    moving = {"file": "strip.png", "h": 0.2, "y": 0.5, "speed": 30}
    a, b, c = canvas(), canvas(), canvas()
    sg.draw_layer(a, moving, pics, 0.0)
    sg.draw_layer(b, moving, pics, 1.0)
    sg.draw_layer(c, moving, pics, tile_w / (30 * 270 / 540))                      # exactly one tile later it looks the same again
    assert differs(a, b) and not differs(a, c)
    box = ImageChops.difference(b, canvas()).getbbox()
    assert box[0] < 60 and box[2] >= 250                                                 # still covers the whole width after scrolling


@pytest.mark.parametrize("motion,a,b", [("bob=10:1", 0.0, 0.25), ("drift=60", 0.0, 1.0), ("spin=90", 0.0, 1.0), ("shake=6", 0.0, 0.5),
                                        ("pulse=0.3", 0.0, 0.17)])
def test_every_motion_changes_the_picture_over_time(pics, motion, a, b):
    spec = {"file": "box.png", "x": 0.5, "y": 0.5, "w": 0.3, **sg.parse_options("item", [motion])}
    one, two = canvas(), canvas()
    sg.draw_item(one, spec, pics, a)
    sg.draw_item(two, spec, pics, b)
    assert differs(one, two)


def test_still_items_stay_put_and_sit_where_asked(pics):
    spec = {"file": "box.png", "x": 0.25, "y": 0.75, "w": 0.3}
    one, two = canvas(), canvas()
    sg.draw_item(one, spec, pics, 0.0)
    sg.draw_item(two, spec, pics, 3.7)
    assert not differs(one, two)
    box = ImageChops.difference(one, canvas()).getbbox()
    assert abs((box[0] + box[2]) / 2 - 0.25 * 270) <= 2 and abs((box[1] + box[3]) / 2 - 0.75 * 480) <= 2
    assert abs((box[2] - box[0]) - 0.3 * 270) <= 2


def test_drift_wraps_round_the_screen_and_negative_goes_left(pics):
    right = {"file": "box.png", "x": 0.5, "y": 0.5, "w": 0.2, "drift": 100}
    left = dict(right, drift=-100)
    def centre(spec, t):
        im = canvas()
        sg.draw_item(im, spec, pics, t)
        box = ImageChops.difference(im, canvas()).getbbox()
        return None if box is None else (box[0] + box[2]) / 2
    assert centre(right, 0.2) > centre(right, 0.0) and centre(left, 0.2) < centre(left, 0.0)
    seen = [centre(right, k * 0.15) for k in range(60)]                                     # nine seconds of drifting
    seen = [c for c in seen if c is not None]
    assert max(seen) > 200 and min(seen) < 60                                           # it left on the right and came back on the left


def test_back_items_go_behind_the_characters_and_front_items_in_front(pics):
    def frame(z):
        lesson = parse_lesson({"orientation": "portrait", "size": [270, 480], "style": "toon",
                               "characters": [{"name": "A", "color": "#c80000"}],
                               "scenes": [{"speaker": "A", "text": "hi there", "items": [{"file": "box.png", "x": 0.5, "y": 0.6, "w": 0.9, "z": z}]}]})
        lesson.base_dir = pics
        return frame_for(lesson, _background(lesson), 0, 0, Timeline([1.0], [[0.0] * 24], [0.8]))
    back, front = frame(" back".strip()), frame("front")
    assert differs(back, front)
    blue = lambda im: sum(1 for x in range(0, 270, 2) for y in range(480) if im.getpixel((x, y)) == (0, 0, 255))
    assert blue(front) > blue(back)                                                       # nothing hides the picture in front


def test_script_directives_persist_and_none_clears(pics):
    text = (HEAD + "@layer sky.png\n@layer dunes.png speed=30 y=0.4 h=0.6\n@item train.png x=0.5 y=0.5 w=1 bob=2:4\nA: one\n"
            "@item sun.png w=0.2 z=front\nA: two\n@item none\nA: three\n@layer none\nA: four\n")
    s = parse_script(text).scenes
    assert [l["file"] for l in s[0].layers] == ["sky.png", "dunes.png"] and s[0].layers[1]["speed"] == 30.0
    assert [i["file"] for i in s[0].items] == ["train.png"] and s[0].items[0]["bob"] == (2.0, 4.0)
    assert [i["file"] for i in s[1].items] == ["train.png", "sun.png"] and s[1].items[1]["z"] == "front"
    assert s[2].items == () and len(s[2].layers) == 2 and s[3].layers == () and s[3].items == ()


@pytest.mark.parametrize("bad", ["@layer\nA: hi\n", "@item x.png speed=3\nA: hi\n", "@layer x.png speed=fast\nA: hi\n", "@item x.png z=up\nA: hi\n"])
def test_bad_layer_and_item_lines_are_clear_errors(bad):
    with pytest.raises(LessonError):
        parse_script(HEAD + bad)


def test_layers_alone_make_a_scene_and_check_reports_missing_pictures_once(pics):
    lesson = parse_script(HEAD + "@layer nope.png\n@item nope.png\nA: one\nA: two\n", base_dir=pics)
    assert lesson.has_scene
    problems, _ = check_lesson(lesson)
    assert len(problems) == 1 and "nope.png" in problems[0]
    assert check_lesson(parse_script(HEAD + "@layer strip.png\nA: one\n", base_dir=pics))[0] == []


def test_demo_pictures_exist_and_the_desert_script_passes_check():
    for name in ("desert_sky.png", "dunes.png", "train.png", "sun.png", "cloud.png"):
        assert os.path.exists(os.path.join(EXAMPLES, "assets", name)), name
    lesson = load_script(os.path.join(EXAMPLES, "train_desert_reel.txt"))
    assert check_lesson(lesson)[0] == [] and lesson.scenes[0].layers and lesson.scenes[0].items
    dunes = Image.open(os.path.join(EXAMPLES, "assets", "dunes.png")).convert("RGBA")
    left, right = dunes.getchannel("A").crop((0, 0, 1, dunes.height)), dunes.getchannel("A").crop((dunes.width - 1, 0, dunes.width, dunes.height))
    assert sum(1 for y in range(dunes.height) if (left.getpixel((0, y)) > 0) != (right.getpixel((0, y)) > 0)) <= 4      # tiles seamlessly


def test_desert_scene_changes_over_time_and_renders(tmp_path):
    lesson = load_script(os.path.join(EXAMPLES, "train_desert_reel.txt"))
    lesson.width, lesson.height, lesson.colors, lesson.fps = 270, 480, "fixed", 6
    tl = Timeline([2.0] * len(lesson.scenes), [[0.5] * 12] * len(lesson.scenes), [1.6] * len(lesson.scenes))
    assert differs(frame_for(lesson, _background(lesson), 0, 0, tl), frame_for(lesson, _background(lesson), 0, 8, tl))
    if shutil.which("ffmpeg"):
        out = str(tmp_path / "desert.mp4")
        render_lesson(lesson, out, FakeTTS(), log=lambda *_: None)
        assert os.path.getsize(out) > 5000
