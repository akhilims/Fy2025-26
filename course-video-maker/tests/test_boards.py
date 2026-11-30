import os

import pytest
from PIL import Image

from lessonvideo import boards
from lessonvideo.characters import layout

HERE = os.path.dirname(__file__)
EXAMPLES = os.path.join(HERE, "..", "examples")
RECT = (300, 200, 920, 500)


def draw(board, progress=1.0):
    im = Image.new("RGB", (960, 540), "white")
    before = im.tobytes()
    boards.draw_board(im, board, progress, RECT, EXAMPLES)
    return before != im.tobytes()


@pytest.mark.parametrize("board", [
    {"type": "points", "title": "T", "items": ["a", "b", "c"]},
    {"type": "flow", "title": "F", "steps": ["a", "b", "c", "d", "e"]},
    {"type": "code", "code": "print(1)\nprint(2)", "title": "C"},
    {"type": "table", "file": "sales.csv", "highlight": "amount"},
    {"type": "chart", "file": "sales.csv", "x": "day", "y": "amount", "kind": "bar"},
    {"type": "chart", "file": "sales.csv", "x": "day", "y": "amount", "kind": "line"},
])
@pytest.mark.parametrize("progress", [0.0, 0.5, 1.0])
def test_every_board_draws(board, progress):
    assert draw(board, progress)


def test_points_reveal_over_time():
    board = {"type": "points", "items": ["one", "two", "three", "four"]}
    a = Image.new("RGB", (960, 540), "white")
    b = Image.new("RGB", (960, 540), "white")
    boards.draw_board(a, board, 0.0, RECT, ".")
    boards.draw_board(b, board, 1.0, RECT, ".")
    assert a.tobytes() != b.tobytes()


def test_run_code_returns_real_output():
    assert boards.run_code("print(2 + 3)") == "5"
    assert "ZeroDivisionError" in boards.run_code("1/0")
    assert boards.run_code("pass") == "(no output)"


def test_run_code_times_out():
    assert boards.run_code("while True: pass", timeout=0.5) == "(timed out)"


def test_code_board_shows_output_only_late():
    board = {"type": "code", "code": "print(850)", "run": True}
    early, late = Image.new("RGB", (960, 540)), Image.new("RGB", (960, 540))
    boards.draw_board(early, board, 0.3, RECT, ".")
    boards.draw_board(late, board, 1.0, RECT, ".")
    assert early.tobytes() != late.tobytes()


def test_missing_data_file_gives_clear_error():
    with pytest.raises(FileNotFoundError, match="nope.csv"):
        boards.load_table(os.path.join(EXAMPLES, "nope.csv"))


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_layout_fits_and_shrinks(n):
    centres, scale = layout(n, 326)
    assert len(centres) == n and centres == sorted(centres)
    assert 0 < centres[0] and centres[-1] < 326
    assert scale <= 1.0 and (n <= 3 or scale < 1.0)


def test_hindi_font_is_used_for_hindi_and_missing_font_is_reported(monkeypatch):
    try:
        if not boards.has_script_font("hi"):
            with pytest.raises(RuntimeError, match="font"):
                boards.set_language("hi")
            return
        boards.set_language("hi")
        im = Image.new("RGB", (400, 80), "white")
        from PIL import ImageDraw
        ImageDraw.Draw(im).text((10, 10), "नमस्ते", font=boards.font(32), fill="black")
        assert im.getbbox() is not None and im.convert("L").getextrema()[0] < 100
    finally:
        boards.set_language("en")
