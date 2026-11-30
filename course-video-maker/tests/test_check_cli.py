import os

import pytest

from lessonvideo import cli
from lessonvideo.check import check_lesson
from lessonvideo.textscript import load_script, parse_script
from lessonvideo.tts import FakeTTS

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
HEAD = "character: A | #112233\ncharacter: B | #332211\n"


def lesson(text, base=EXAMPLES):
    return parse_script(HEAD + text, base_dir=base)


@pytest.mark.parametrize("name", ["loops.txt", "loops_hi.txt", "correlation_reel.txt", "mean_vs_median_reel.txt"])
def test_all_example_lessons_pass_the_check(name):
    problems, info = check_lesson(load_script(os.path.join(EXAMPLES, name)))
    assert problems == [] and info["scenes"] > 5


def test_estimated_length_is_close_to_the_real_videos():
    _, info = check_lesson(load_script(os.path.join(EXAMPLES, "mean_vs_median_reel.txt")))
    assert 45 <= info["seconds"] <= 62            # the real render of this version is about 55 seconds


def test_check_finds_missing_file_column_and_broken_code():
    text = ("@chart nope.csv a b bar\nA: one\n"
            "@chart village.csv name wages bar\nA: two\n"
            "@chart village.csv name name scatter\nA: three\n"
            "@code run\nprint(1/0)\n@end\nA: four\n"
            "@code run\nwhile True: pass\n@end\nA: five\n")
    problems, _ = check_lesson(lesson(text))
    joined = "\n".join(problems)
    assert "nope.csv" in joined and "wages" in joined and "must be numbers" in joined
    assert "ZeroDivisionError" in joined and "longer than 10 seconds" in joined


def test_check_reports_each_shared_board_once():
    problems, _ = check_lesson(lesson("@chart nope.csv a b bar\nA: one\nA: two\nB: three\n"))
    assert len(problems) == 1


def test_cli_check_only_makes_nothing(tmp_path, capsys):
    script = os.path.join(EXAMPLES, "mean_vs_median_reel.txt")
    assert cli.main([script, "--check", "-d", str(tmp_path)]) == 0
    assert "OK" in capsys.readouterr().out and os.listdir(tmp_path) == []


def test_cli_check_fails_on_problems(tmp_path, capsys):
    bad = tmp_path / "bad.txt"
    bad.write_text(HEAD + "@chart nope.csv a b bar\nA: hi\n")
    assert cli.main([str(bad), "--check"]) == 1
    assert "nope.csv" in capsys.readouterr().err


def test_batch_renders_every_script_and_keeps_going_after_a_bad_one(tmp_path, monkeypatch, capsys):
    import shutil
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    monkeypatch.setattr(cli, "get_backend", lambda *a, **k: FakeTTS())
    good1, good2, bad = tmp_path / "one.txt", tmp_path / "two.txt", tmp_path / "bad.txt"
    for f in (good1, good2):
        f.write_text("size: 400x225\nfps: 6\n" + HEAD + "A: hello there\nB: hi again\n")
    bad.write_text(HEAD + "A (angry): no such mood\n")
    out = tmp_path / "videos"
    code = cli.main([str(good1), str(bad), str(good2), "-d", str(out)])
    assert code == 1
    assert sorted(os.listdir(out)) == ["one.mp4", "two.mp4"]
    assert "bad.txt" in capsys.readouterr().err


def test_output_flag_rejected_for_several_lessons(capsys):
    assert cli.main(["a.txt", "b.txt", "-o", "x.mp4"]) == 1
    assert "one lesson" in capsys.readouterr().err


def test_check_tells_you_to_split_code_that_is_too_long():
    body = "\n".join(f"v{i} = {i}" for i in range(60))
    problems, _ = check_lesson(lesson(f"@code\n{body}\n@end\nA: look at all this code\n"))
    assert len(problems) == 1 and "60 lines" in problems[0] and "Split" in problems[0]


def test_check_accepts_normal_if_else_code():
    code = 'marks = 72\nif marks >= 60:\n    print("pass")\nelse:\n    print("fail")'
    assert check_lesson(lesson(f"@code run\n{code}\n@end\nA: hi\n"))[0] == []


def test_image_and_new_chart_kinds_in_scripts_and_check(tmp_path):
    l = lesson("@image missing.png My diagram\nA: one\n@chart village.csv name income pie Shares\nA: two\n"
               "@chart correlation.csv marks marks hist Marks spread\nA: three\n")
    kinds = [(s.board["type"], s.board.get("kind")) for s in l.scenes]
    assert kinds == [("image", None), ("chart", "pie"), ("chart", "hist")]
    problems, _ = check_lesson(l)
    assert len(problems) == 1 and "missing.png" in problems[0]
