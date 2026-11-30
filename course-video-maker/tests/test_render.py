import json
import os
import shutil
import subprocess

import pytest

from lessonvideo.cli import main
from lessonvideo.render import build_audio, render_lesson
from lessonvideo.schema import parse_lesson
from lessonvideo.textscript import load_script
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")

LESSON = {
    "fps": 12, "size": [480, 270],
    "characters": [{"name": "Ravi", "color": "#c8463c"}, {"name": "Mina", "color": "#3c6ec8"}, {"name": "Sam", "color": "#2e8b57"}],
    "scenes": [
        {"speaker": "Ravi", "text": "Hello there everyone", "mood": "happy"},
        {"speaker": "Mina", "text": "Let us add the bills", "board": {"type": "code", "code": "print(1+1)", "run": True}, "pause": 1.0},
        {"speaker": "Sam", "text": "Done", "mood": "surprised", "reaction": "happy"},
    ],
}


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def test_timeline_matches_speech_plus_pause(tmp_path):
    lesson = parse_lesson(LESSON)
    tl = build_audio(lesson, str(tmp_path), FakeTTS(), log=lambda *_: None)
    for scene, length, speech in zip(lesson.scenes, tl.lengths, tl.speech):
        assert length == pytest.approx(speech + scene.pause, abs=0.01)
    assert len(tl.envelopes[1]) == round(tl.speech[1] * lesson.fps)


@needs_ffmpeg
def test_render_makes_video_as_long_as_audio(tmp_path):
    lesson = parse_lesson(LESSON)
    out = str(tmp_path / "out" / "v.mp4")
    render_lesson(lesson, out, FakeTTS(), work_dir=str(tmp_path / "w"), log=lambda *_: None)
    tl = build_audio(lesson, str(tmp_path / "w2"), FakeTTS(), log=lambda *_: None)
    assert duration(out) == pytest.approx(sum(tl.lengths), abs=0.3)


@needs_ffmpeg
def test_example_script_renders_with_all_board_types(tmp_path):
    lesson = load_script(os.path.join(EXAMPLES, "loops.txt"))
    kinds = {s.board["type"] for s in lesson.scenes if s.board}
    assert kinds == {"points", "flow", "code", "table", "chart"}
    lesson.fps, lesson.width, lesson.height = 6, 480, 270
    out = str(tmp_path / "loops.mp4")
    render_lesson(lesson, out, FakeTTS(), log=lambda *_: None)
    assert duration(out) > 10


def test_cli_reports_bad_lesson(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"characters": [], "scenes": []}))
    assert main([str(bad), "-o", str(tmp_path / "x.mp4")]) == 1
    assert "characters" in capsys.readouterr().err


def test_cli_reports_missing_file(tmp_path, capsys):
    assert main([str(tmp_path / "missing.txt")]) == 1
    assert "Error" in capsys.readouterr().err


@needs_ffmpeg
@pytest.mark.parametrize("orientation,size", [("landscape", (480, 270)), ("portrait", (270, 480))])
def test_render_both_orientations(tmp_path, orientation, size):
    data = dict(LESSON, orientation=orientation, size=list(size))
    out = str(tmp_path / f"{orientation}.mp4")
    render_lesson(parse_lesson(data), out, FakeTTS(), log=lambda *_: None)
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip()
    assert probe == f"{size[0]},{size[1]}"


def test_cli_orientation_flag(tmp_path):
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    path = tmp_path / "l.json"
    path.write_text(json.dumps(dict(LESSON, size=[480, 270])))
    out = tmp_path / "p.mp4"
    # espeak may not exist everywhere, so only check the flag is accepted before voices start
    code = main([str(path), "-o", str(out), "--orientation", "portrait", "--tts", "espeak"])
    assert code in (0, 1)


@needs_ffmpeg
def test_hindi_example_parses_and_renders(tmp_path):
    from lessonvideo import boards
    if not boards.has_script_font("hi"):
        pytest.skip("no Devanagari font installed")
    lesson = load_script(os.path.join(EXAMPLES, "loops_hi.txt"))
    assert lesson.language == "hi" and lesson.scenes[0].text.startswith("नमस्ते")
    lesson.fps, lesson.width, lesson.height = 6, 480, 270
    try:
        render_lesson(lesson, str(tmp_path / "hi.mp4"), FakeTTS(), log=lambda *_: None)
    finally:
        boards.set_language("en")
    assert duration(str(tmp_path / "hi.mp4")) > 10


def video_size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    return tuple(int(v) for v in out.split(","))


def test_hd_size_is_1080_on_the_short_side():
    from lessonvideo.render import hd_size
    assert hd_size(540, 960) == (1080, 1920) and hd_size(960, 540) == (1920, 1080) and hd_size(270, 480) == (1080, 1920)


@needs_ffmpeg
def test_hd_export_makes_a_1080x1920_reel(tmp_path):
    lesson = parse_lesson(dict(LESSON, orientation="portrait", size=[270, 480], fps=6))
    out = str(tmp_path / "hd.mp4")
    render_lesson(lesson, out, FakeTTS(), hd=True, log=lambda *_: None)
    assert video_size(out) == (1080, 1920)


@pytest.mark.parametrize("name", ["correlation_reel.txt", "mean_vs_median_reel.txt"])
def test_reel_examples_are_exact_9_by_16_portrait(name):
    lesson = load_script(os.path.join(EXAMPLES, name))
    assert lesson.portrait and lesson.width * 16 == lesson.height * 9
