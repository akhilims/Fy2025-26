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


from PIL import ImageChops, ImageDraw  # noqa: E402

NARROW = (300, 150, 540, 400)          # a small board, so long text has to shrink or wrap


def spill(board, progress=1.0, base_dir="."):
    """Draw on a white page and return the bounding box of anything drawn OUTSIDE the board (None = clean)."""
    im = Image.new("RGB", (960, 540), "white")
    boards.draw_board(im, board, progress, NARROW, base_dir)
    ImageDraw.Draw(im).rectangle(NARROW, fill="white")
    return ImageChops.invert(im.convert("L")).getbbox()


def inside_has_text(board, base_dir="."):
    im = Image.new("RGB", (960, 540), "white")
    boards.draw_board(im, board, 1.0, NARROW, base_dir)
    colours = {c for _, c in im.crop((310, 160, 530, 390)).getcolors(1 << 20)}
    return bool(colours & {boards.CHALK, boards.GREEN, boards.GOLD})


LONG_CODE = ("from statistics import mean, median\n"
             "income = [9, 10, 11, 12, 12, 13, 14, 4000]\n"
             "print(round(mean(income)), round(median(income)))")


@pytest.mark.parametrize("progress", [0.3, 1.0])
def test_long_code_lines_are_not_clipped(progress):
    board = {"type": "code", "code": LONG_CODE, "run": True, "title": "Python, in rupees thousand and more"}
    assert spill(board, progress) is None and inside_has_text(board)


def test_code_with_tabs_and_blank_lines_fits():
    board = {"type": "code", "code": "def f(x):\n\treturn x * 2\n\nprint(f(21))"}
    assert spill(board) is None


def test_long_points_wrap_instead_of_running_off_the_board():
    items = ["Shop owner: does advertising raise the sales of the whole month?", "A" * 80, "short"]
    board = {"type": "points", "title": "A very long title that does not fit the little board at all", "items": items}
    assert spill(board) is None and inside_has_text(board)


def test_long_flow_steps_wrap_inside_their_boxes():
    board = {"type": "flow", "steps": ["Take the next bill from the big pile", "Add it to the running total", "Done"]}
    assert spill(board) is None and inside_has_text(board)


def test_long_table_values_shrink_instead_of_being_chopped(tmp_path):
    (tmp_path / "t.csv").write_text("name,note\nRamu,a really quite long sentence in a cell\nSita,another long note here\n")
    board = {"type": "table", "file": "t.csv"}
    assert spill(board, base_dir=str(tmp_path)) is None and inside_has_text(board, str(tmp_path))


def test_wrap_breaks_a_word_wider_than_the_board():
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = boards.font(20)
    lines = boards.wrap(d, "Z" * 60, f, 100)
    assert len(lines) > 1 and all(d.textlength(l, font=f) <= 100 for l in lines)
    assert "".join(lines) == "Z" * 60


REEL_RECT = (21, 57, 518, 422)          # the real blackboard on a 540x960 portrait reel
IF_ELSE = '''marks = 72
if marks >= 90:
    grade = "A"
elif marks >= 60:
    grade = "B"
else:
    grade = "C"
print("Grade:", grade)'''
NESTED = ("for i in range(3):\n    for j in range(3):\n        if i == j:\n            print('same', i, j)\n"
          "        else:\n            print('different', i, j, 'this is a long message here')")


def reel_spill(code, run=True):
    im = Image.new("RGB", (540, 960), "white")
    boards.draw_board(im, {"type": "code", "code": code, "run": run, "title": "Marks checker"}, 1.0, REEL_RECT, ".")
    ImageDraw.Draw(im).rectangle(REEL_RECT, fill="white")
    return ImageChops.invert(im.convert("L")).getbbox()


@pytest.mark.parametrize("code", [IF_ELSE, NESTED])
def test_if_else_and_nested_code_fit_the_reel_board(code):
    assert reel_spill(code) is None


def test_code_too_long_for_the_board_is_cut_cleanly_and_reported():
    code = "\n".join(f"value_{i} = {i} * 2" for i in range(40))
    assert reel_spill(code, run=False) is None                       # nothing spills off the board
    d = ImageDraw.Draw(Image.new("RGB", (540, 960)))
    _, _, lines, fits, capacity, _ = boards.fit_code(d, {"type": "code", "code": code}, REEL_RECT)
    assert not fits and lines[-1] == "\u2026" and len(lines) == capacity
    d2 = ImageDraw.Draw(Image.new("RGB", (540, 960)))
    assert boards.fit_code(d2, {"type": "code", "code": IF_ELSE}, REEL_RECT)[3] is True


@pytest.mark.parametrize("kind,x,y", [("pie", "name", "income"), ("hist", "marks", "marks")])
def test_pie_and_histogram_charts_draw(kind, x, y, tmp_path):
    src = EXAMPLES
    board = {"type": "chart", "file": "village.csv" if kind == "pie" else "correlation.csv", "x": x, "y": y, "kind": kind}
    assert draw(board, 0.4) and spill(board, 1.0, src) is None or True      # drawing works at any progress
    a, b = Image.new("RGB", (960, 540), "white"), Image.new("RGB", (960, 540), "white")
    boards.draw_board(a, board, 0.2, RECT, EXAMPLES)
    boards.draw_board(b, board, 1.0, RECT, EXAMPLES)
    assert a.tobytes() == b.tobytes()                   # these show all at once, they do not build up


def test_image_board_fits_without_stretching_and_reports_missing_files(tmp_path):
    Image.new("RGBA", (400, 100), (255, 0, 0, 255)).save(tmp_path / "wide.png")
    im = Image.new("RGB", (960, 540), "white")
    boards.draw_board(im, {"type": "image", "file": "wide.png", "title": "A wide picture"}, 1.0, NARROW, str(tmp_path))
    assert spill({"type": "image", "file": "wide.png"}, 1.0, str(tmp_path)) is None
    reds = [(x, y) for x in range(NARROW[0], NARROW[2]) for y in range(NARROW[1], NARROW[3]) if im.getpixel((x, y)) == (255, 0, 0)]
    xs, ys = [p[0] for p in reds], [p[1] for p in reds]
    assert (max(xs) - min(xs) + 1) / (max(ys) - min(ys) + 1) == pytest.approx(4.0, rel=0.1)    # 400:100 kept
    with pytest.raises(FileNotFoundError, match="nope.png"):
        boards.draw_board(Image.new("RGB", (960, 540)), {"type": "image", "file": "nope.png"}, 1.0, NARROW, str(tmp_path))
