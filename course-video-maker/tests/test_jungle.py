import os
import shutil

import pytest
from PIL import Image, ImageChops

from lessonvideo.jungle import MAX_WINDOWS, _scroll, draw_bus_scene, jungle_layers, window_rects
from lessonvideo.render import Timeline, _background, frame_for, render_lesson
from lessonvideo.schema import parse_lesson
from lessonvideo.textscript import load_script
from lessonvideo.toon import toon_spec
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
SK, HR = (226, 180, 140), (40, 28, 24)


def riders(n=3, mouth=0.0, mood="neutral"):
    kinds = ["boy", "girl", "kid", "uncle"]
    return [(toon_spec(kinds[i], SK, HR, (60 + 40 * i, 110, 200)), mood, mouth if i == 0 else 0.0, False, 0) for i in range(n)]


def differs(a, b, box=None):
    return ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox() if box is None else \
        ImageChops.difference(a.crop(box).convert("RGB"), b.crop(box).convert("RGB")).getbbox()


@pytest.mark.parametrize("seed", [0, 1, 5, 11])
def test_moving_layers_wrap_around_without_a_seam(seed):
    base, far, mid, near = jungle_layers(270, 480, seed)
    for layer in (far, mid, near):
        left, right = layer.getchannel("A").crop((0, 0, 1, 480)), layer.getchannel("A").crop((269, 0, 270, 480))
        mismatch = sum(1 for y in range(480) if (left.getpixel((0, y)) > 0) != (right.getpixel((0, y)) > 0))
        assert mismatch <= 14                                           # what leaves on the right comes back on the left


def test_scrolling_is_periodic_and_moves_the_picture():
    layer = jungle_layers(270, 480, 1)[2]
    assert not differs(_scroll(layer, 270), layer) and not differs(_scroll(layer, 0), layer)
    assert differs(_scroll(layer, 40), layer) and differs(_scroll(layer, 40), _scroll(layer, 80))


def test_layers_are_cached_and_repeatable():
    assert jungle_layers(270, 480, 2) is jungle_layers(270, 480, 2)
    assert differs(jungle_layers(270, 480, 2)[2], jungle_layers(270, 480, 3)[2])


@pytest.mark.parametrize("n", range(1, MAX_WINDOWS + 1))
def test_windows_sit_inside_the_bus_and_do_not_overlap(n):
    rects = window_rects(540, 960, n)
    assert len(rects) == n
    for (l, t, r, b), nxt in zip(rects, rects[1:] + [None]):
        assert 540 * 0.03 < l < r < 540 * 0.84 and t < b and b < 960 * 0.78
        assert nxt is None or r < nxt[0]


def test_bus_scene_moves_scenery_wheels_and_bounce():
    a, b = draw_bus_scene(270, 480, 0.0, 1, riders()), draw_bus_scene(270, 480, 0.7, 1, riders())
    assert differs(a, b)
    assert differs(a, b, (0, 120, 270, 270))                            # trees and animals slide past above the bus
    assert differs(a, b, (0, 370, 270, 430))                            # the road dashes slide past below it
    wheel = (int(270 * 0.22) - 14, int(480 * 0.78) - 14, int(270 * 0.22) + 14, int(480 * 0.78) + 14)
    assert differs(a, b, wheel)                                         # the wheel turns (and the bus bounces)


def test_the_speaker_talks_inside_the_first_window_only():
    shut, talking = draw_bus_scene(270, 480, 0.0, 1, riders(mouth=0.0)), draw_bus_scene(270, 480, 0.0, 1, riders(mouth=1.0))
    l, t, r, b = window_rects(270, 480, 3)[0]
    box = differs(shut, talking)
    assert box and box[0] >= l - 1 and box[2] <= r + 1 and box[1] >= t - 1 and box[3] <= b + 1


def test_every_window_shows_a_different_passenger():
    im = draw_bus_scene(270, 480, 0.0, 1, riders(3))
    crops = [im.crop(r).tobytes() for r in window_rects(270, 480, 3)]
    assert len(set(crops)) == 3


def jungle_frame(n_chars, frame=0):
    chars = [{"name": n, "color": "#112233"} for n in "ABCDEF"][:n_chars]
    lesson = parse_lesson({"orientation": "portrait", "size": [270, 480], "style": "toon", "subtitles": "caption",
                           "characters": chars, "scenes": [{"speaker": "A", "text": "hello there", "set": "jungle_bus"}]})
    return lesson, frame_for(lesson, _background(lesson), 0, frame, Timeline([2.0], [[0.5] * 48], [1.6]))


def test_the_cast_rides_in_the_windows_and_empty_seats_get_passengers():
    lesson, one = jungle_frame(1)
    assert lesson.has_scene
    _, three = jungle_frame(3)
    assert differs(one, three)                                           # a different cast looks different
    _, later = jungle_frame(1, frame=40)
    assert differs(one, later)
    spoken = jungle_frame(3, frame=30)[1]                                # by now some words are highlighted
    yellow = [y for y in range(480) for x in range(0, 270, 3) if spoken.getpixel((x, y)) == (255, 214, 0)]
    assert yellow and min(yellow) > 480 * 0.85                            # captions at the bottom, under the road


def test_demo_script_and_end_to_end_render(tmp_path):
    lesson = load_script(os.path.join(EXAMPLES, "jungle_bus_reel.txt"))
    assert lesson.style == "toon" and {s.set_name for s in lesson.scenes} == {"jungle_bus"} and lesson.scenes[0].headline["color"] == "orange"
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    lesson.fps, lesson.width, lesson.height, lesson.colors = 6, 270, 480, "fixed"
    out = str(tmp_path / "jungle.mp4")
    render_lesson(lesson, out, FakeTTS(), log=lambda *_: None)
    assert os.path.getsize(out) > 5000
