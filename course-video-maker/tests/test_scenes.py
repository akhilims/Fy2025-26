import array
import os
import shutil
import subprocess

import pytest
from PIL import Image, ImageChops, ImageDraw

from lessonvideo import audio
from lessonvideo.render import Timeline, _background, build_audio, frame_for, render_lesson
from lessonvideo.scenes import (CAMERAS, EMOJIS, SETS, apply_camera, crowd_layer, draw_headline, draw_label,
                                emoji_image, set_background)
from lessonvideo.schema import LessonError, parse_lesson
from lessonvideo.textscript import load_script, parse_script
from lessonvideo.theme import DEFAULT_THEME, THEMES
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
HEAD = "character: A | #112233\ncharacter: B | #332211 | | | | female\n"


def differs(a, b):
    return ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox() is not None


@pytest.mark.parametrize("name", SETS)
@pytest.mark.parametrize("size", [(540, 960), (960, 540)])
def test_every_background_draws_at_both_shapes(name, size):
    im = set_background(name, size[0], size[1], DEFAULT_THEME, 1)
    assert im.size == size and len({im.getpixel((x, y)) for x in range(0, size[0], 40) for y in range(0, size[1], 40)}) > 6


def test_backgrounds_differ_by_set_theme_and_seed_but_repeat_for_same_input():
    a = set_background("forest", 270, 480, DEFAULT_THEME, 1)
    assert not differs(a, set_background("forest", 270, 480, DEFAULT_THEME, 1))
    assert differs(a, set_background("forest", 270, 480, DEFAULT_THEME, 2))
    assert differs(set_background("classroom", 270, 480, DEFAULT_THEME, 1), set_background("classroom", 270, 480, THEMES[1], 1))
    assert differs(a, set_background("street", 270, 480, DEFAULT_THEME, 1))


def test_crowd_sits_along_the_bottom_and_is_repeatable():
    layer = crowd_layer(6, 270, 480, 3)
    assert layer.mode == "RGBA" and layer.size == (270, 480)
    box = layer.getchannel("A").getbbox()
    assert box and box[1] > 480 * 0.7 and box[3] == 480                      # only the lower part, down to the edge
    assert not differs(layer, crowd_layer(6, 270, 480, 3)) and differs(layer, crowd_layer(6, 270, 480, 4))
    assert differs(layer, crowd_layer(3, 270, 480, 3))


@pytest.mark.parametrize("kind", EMOJIS)
def test_every_emoji_draws_and_differs(kind):
    pic = emoji_image(kind, 64)
    assert pic.size == (64, 64) and pic.getchannel("A").getbbox()
    assert all(differs(pic, emoji_image(other, 64)) for other in EMOJIS if other != kind)


def test_headline_and_label_boxes_appear_and_wrap_long_text():
    im = Image.new("RGB", (540, 960), (100, 100, 100))
    draw_headline(im, "A very long headline that must wrap onto more than one line to fit the width", ["grin", "sweat"])
    top = im.crop((0, 0, 540, 330))
    colours = {c for _, c in top.getcolors(1 << 20)}
    assert (255, 255, 255) in colours and (15, 15, 15) in colours
    assert im.crop((0, 330, 540, 960)).getcolors(10) == [(540 * 630, (100, 100, 100))]            # nothing below
    im2 = Image.new("RGB", (540, 960), (100, 100, 100))
    draw_label(im2, "Wait for the end", ["laugh"])
    assert (10, 10, 10) in {c for _, c in im2.getcolors(1 << 20)}


def test_camera_zooms_over_the_scene_and_still_does_nothing():
    base = set_background("classroom", 270, 480, DEFAULT_THEME, 1)
    assert apply_camera(base, "still", 0.5) is base
    assert not differs(apply_camera(base, "zoomin", 0.0), base) and differs(apply_camera(base, "zoomin", 1.0), base)
    assert differs(apply_camera(base, "zoomout", 0.0), base) and not differs(apply_camera(base, "zoomout", 1.0), base)
    assert apply_camera(base, "zoomin", 1.0).size == base.size


def test_script_directives_and_persistence():
    text = (HEAD + "@scene classroom\n@crowd 5\n@headline Big news | grin, wow\n@label Wait | laugh\n@camera zoomin\n@sfx pop\n"
            "A: one\nB: two\n@clear\nA: three\n@scene forest\n@crowd 0\n@camera still\nB: four\n")
    s = parse_script(text).scenes
    assert (s[0].set_name, s[0].crowd, s[0].camera, s[0].sfx) == ("classroom", 5, "zoomin", "pop")
    assert s[0].headline == {"text": "Big news", "emoji": ["grin", "wow"], "color": "white"} and s[0].label == {"text": "Wait", "emoji": ["laugh"], "color": "white"}
    assert s[1].sfx is None and s[1].headline is not None and s[1].set_name == "classroom"          # sfx plays once
    assert s[2].headline is None and s[2].label is None and s[2].crowd == 5 and s[2].set_name == "classroom"
    assert (s[3].set_name, s[3].crowd, s[3].camera) == ("forest", 0, "still")


@pytest.mark.parametrize("bad,msg", [("@scene moon\nA: hi\n", "scene set"), ("@crowd 99\nA: hi\n", "crowd"),
                                     ("@camera spin\nA: hi\n", "camera"), ("@sfx boom\nA: hi\n", "sfx"),
                                     ("@headline Hi | smirk\nA: hi\n", "emoji"), ("@crowd many\nA: hi\n", "crowd")])
def test_bad_scene_directives_are_clear_errors(bad, msg):
    with pytest.raises(LessonError, match=msg):
        parse_script(HEAD + bad)


def test_sound_effects_are_made_and_mixed_in_without_changing_the_length(tmp_path):
    for name in ("ding", "pop", "whoosh", "boing"):
        sfx = audio.make_sfx(name)
        assert len(sfx) > 1000 and max(abs(v) for v in sfx) > 3000 and max(abs(v) for v in sfx) < 32767
    with pytest.raises(ValueError):
        audio.make_sfx("explosion")
    path = str(tmp_path / "n.wav")
    audio.concat([array.array("h", [0] * audio.RATE * 2)], [0.0], path)
    audio.mix_sfx(path, [(0.5, audio.make_sfx("ding"))])
    data = audio.read_wav(path)
    assert len(data) == audio.RATE * 2
    assert max(abs(v) for v in data[: int(0.4 * audio.RATE)]) == 0                 # silent before the effect
    assert max(abs(v) for v in data[int(0.5 * audio.RATE): int(0.7 * audio.RATE)]) > 3000


def test_sfx_lines_get_the_sound_at_the_start_of_their_scene(tmp_path):
    lesson = parse_script(HEAD + "A: one two three\n@sfx ding\nB: four five six\n")
    tl = build_audio(lesson, str(tmp_path), FakeTTS(), log=lambda *_: None)
    data = audio.read_wav(str(tmp_path / "narration.wav"))
    second_start = tl.lengths[0]
    plain = audio.read_wav(str(tmp_path / "line001.wav"))
    start = int(second_start * audio.RATE)
    assert [data[start + i] for i in range(0, 4000, 500)] != [plain[i] for i in range(0, 4000, 500)]
    assert [data[i] for i in range(0, 4000, 500)] == [audio.read_wav(str(tmp_path / "line000.wav"))[i] for i in range(0, 4000, 500)]


def scene_frame(extra, frame=0, size=(270, 480), subtitles="bubble"):
    data = {"orientation": "portrait", "size": list(size), "subtitles": subtitles,
            "characters": [{"name": "A", "color": "#c80000"}, {"name": "B", "color": "#0000c8"}],
            "scenes": [dict({"speaker": "A", "text": "hello there"}, **extra)]}
    lesson = parse_lesson(data)
    tl = Timeline([2.0], [[0.5] * 48], [1.6])
    return lesson, frame_for(lesson, _background(lesson), 0, frame, tl)


def test_frames_show_background_crowd_and_overlays():
    _, plain = scene_frame({})
    lesson, full = scene_frame({"set": "classroom", "crowd": 5, "headline": {"text": "Hi", "emoji": ["grin"]},
                                "label": {"text": "Wait", "emoji": []}})
    assert lesson.has_scene and differs(plain, full)
    _, no_crowd = scene_frame({"set": "classroom"})
    assert differs(no_crowd, full)
    assert differs(scene_frame({"set": "forest"})[1], no_crowd)


def test_camera_changes_the_frame_over_time():
    _, a = scene_frame({"set": "classroom", "camera": "zoomin"}, frame=0)
    _, b = scene_frame({"set": "classroom", "camera": "zoomin"}, frame=40)
    _, c = scene_frame({"set": "classroom", "camera": "still"}, frame=40)
    assert differs(a, b) and differs(b, c)


def test_scene_mode_keeps_captions_off_the_overlays():
    lesson, im = scene_frame({"set": "classroom", "headline": {"text": "Hi", "emoji": ["grin"]}}, frame=30, size=(540, 960), subtitles="caption")
    yellow = [y for y in range(960) for x in range(0, 540, 4) if im.getpixel((x, y)) == (255, 214, 0)]
    assert yellow and min(yellow) > 960 * 0.2                                    # caption words start below the headline


@needs_ffmpeg
def test_demo_script_renders_end_to_end_in_both_shapes(tmp_path):
    for orientation in ("portrait", "landscape"):
        lesson = load_script(os.path.join(EXAMPLES, "classroom_story_reel.txt"))
        lesson.set_orientation(orientation)
        lesson.fps, lesson.colors = 6, "fixed"
        lesson.width, lesson.height = (270, 480) if orientation == "portrait" else (480, 270)
        out = str(tmp_path / f"{orientation}.mp4")
        render_lesson(lesson, out, FakeTTS(), log=lambda *_: None)
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip()
        assert probe == f"{lesson.width},{lesson.height}"


def test_demo_script_uses_every_scene_feature():
    lesson = load_script(os.path.join(EXAMPLES, "classroom_story_reel.txt"))
    assert lesson.has_scene and lesson.portrait and not lesson.has_boards
    assert {s.set_name for s in lesson.scenes} == {"classroom"} and lesson.scenes[0].crowd == 6
    assert {s.camera for s in lesson.scenes} == {"zoomin", "zoomout"} and {s.sfx for s in lesson.scenes} == {"pop", "boing", "whoosh", "ding"}
    assert lesson.scenes[0].headline["emoji"] == ["grin", "sweat"] and lesson.scenes[0].label["text"] == "Wait for the end"
