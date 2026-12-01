import os
import shutil
import subprocess

import pytest

from lessonvideo import join
from lessonvideo.render import Timeline, _background, frame_for
from lessonvideo.schema import parse_lesson
from lessonvideo.textscript import load_script

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


def make_video(path, size, seconds, fps, audio=True):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate={fps}"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=330:duration={seconds}"]
    cmd += ["-t", str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p"] + (["-c:a", "aac"] if audio else []) + [str(path)]
    subprocess.run(cmd, check=True)


@needs_ffmpeg
def test_join_matches_the_recording_and_adds_up_the_lengths(tmp_path):
    make_video(tmp_path / "intro.mp4", "640x360", 2, 24)
    make_video(tmp_path / "rec.mp4", "1280x720", 3, 30)
    out = join.join_videos([str(tmp_path / "intro.mp4"), str(tmp_path / "rec.mp4")], str(tmp_path / "out.mp4"))
    info = join.probe(out)
    assert (info["width"], info["height"], info["fps"]) == (1280, 720, 30.0)
    assert info["audio"] and info["duration"] == pytest.approx(5.0, abs=0.3)


@needs_ffmpeg
def test_join_gives_silence_to_a_video_without_sound_and_fits_odd_shapes(tmp_path):
    make_video(tmp_path / "silent_square.mp4", "400x400", 2, 25, audio=False)
    make_video(tmp_path / "rec.mp4", "1280x720", 2, 30)
    out = join.join_videos([str(tmp_path / "silent_square.mp4"), str(tmp_path / "rec.mp4")], str(tmp_path / "o.mp4"))
    info = join.probe(out)
    assert (info["width"], info["height"]) == (1280, 720) and info["audio"] and info["duration"] == pytest.approx(4.0, abs=0.3)


@needs_ffmpeg
def test_join_can_take_a_size_and_three_videos(tmp_path):
    for n in ("a", "b", "c"):
        make_video(tmp_path / f"{n}.mp4", "320x180", 1, 24)
    out = join.join_videos([str(tmp_path / f"{n}.mp4") for n in "abc"], str(tmp_path / "o.mp4"), size=(640, 360), fps=30)
    info = join.probe(out)
    assert (info["width"], info["height"]) == (640, 360) and info["duration"] == pytest.approx(3.0, abs=0.3)


def test_join_errors_are_clear(tmp_path, capsys):
    assert join.main([str(tmp_path / "only_one.mp4")]) == 1
    assert "at least two" in capsys.readouterr().err
    assert join.main([str(tmp_path / "a.mp4"), str(tmp_path / "b.mp4")]) == 1
    assert "cannot read" in capsys.readouterr().err


def test_story_intro_puts_the_characters_in_the_middle_of_the_screen():
    data = {"orientation": "landscape", "size": [480, 270],
            "characters": [{"name": "A", "color": "#c80000"}, {"name": "B", "color": "#0000c8"}],
            "scenes": [{"speaker": "A", "text": "hello"}]}
    tl = Timeline([1.0], [[0.0] * 24], [0.8])
    count = lambda im, colour, x0, x1: sum(1 for x in range(x0, x1) for y in range(270) if im.getpixel((x, y)) == colour)
    story = parse_lesson(data)
    assert not story.has_boards
    im = frame_for(story, _background(story), 0, 0, tl)
    assert count(im, (0, 0, 200), 240, 400) > 50               # B stands right of centre, not squeezed into the left third
    with_board = parse_lesson(dict(data, scenes=[{"speaker": "A", "text": "hi", "board": {"type": "points", "items": ["x"]}}]))
    im2 = frame_for(with_board, _background(with_board), 0, 0, tl)
    assert count(im2, (0, 0, 200), 240, 400) == 0              # with a board the characters stay on the left


def test_intro_example_is_a_short_landscape_story_without_boards():
    lesson = load_script(os.path.join(EXAMPLES, "intro_story.txt"))
    words = sum(len(s.text.split()) for s in lesson.scenes)
    assert not lesson.portrait and not lesson.has_boards and lesson.width * 9 == lesson.height * 16 and 20 <= words <= 40
