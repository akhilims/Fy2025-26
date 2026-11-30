import pytest

from lessonvideo.schema import LessonError
from lessonvideo.textscript import parse_script

HEAD = "title: T\ncharacter: Ravi | #c8463c\ncharacter: Mina | #3c6ec8 | en-IN-NeerjaNeural | en-us+f3 | 70\n"


def test_basic_script():
    lesson = parse_script(HEAD + "Ravi (happy): Hello there.\nMina: Hi!\n")
    assert lesson.title == "T"
    assert [s.speaker for s in lesson.scenes] == ["Ravi", "Mina"]
    assert lesson.scenes[0].mood == "happy"
    assert lesson.characters[1].pitch == 70 and lesson.characters[1].voice == "en-IN-NeerjaNeural"


def test_options_reaction_and_pause():
    lesson = parse_script(HEAD + "Ravi (worried, others=surprised, pause=1.5): Oh no.\n")
    s = lesson.scenes[0]
    assert (s.mood, s.reaction, s.pause) == ("worried", "surprised", 1.5)


def test_board_persists_until_cleared():
    text = HEAD + "@points Bills | a | b\nRavi: one\nMina: two\n@clear\nRavi: three\n"
    scenes = parse_script(text).scenes
    assert scenes[0].board["items"] == ["a", "b"] and scenes[1].board["title"] == "Bills"
    assert scenes[2].board is None


def test_code_block_and_run_flag():
    text = HEAD + "@code run My code\nx = 1\nprint(x)\n@end\nRavi: look\n"
    board = parse_script(text).scenes[0].board
    assert board["type"] == "code" and board["run"] is True
    assert board["code"] == "x = 1\nprint(x)" and board["title"] == "My code"


def test_table_and_chart_directives():
    text = HEAD + "@table s.csv highlight=amount Sales\nRavi: a\n@chart s.csv day amount line Chart\nRavi: b\n"
    scenes = parse_script(text).scenes
    assert scenes[0].board == {"type": "table", "file": "s.csv", "highlight": "amount", "title": "Sales"}
    assert scenes[1].board["kind"] == "line" and scenes[1].board["x"] == "day"


def test_comments_and_blank_lines_ignored():
    assert len(parse_script(HEAD + "# note\n\nRavi: hi\n").scenes) == 1


@pytest.mark.parametrize("bad", ["@code\nx=1\n", "@bogus x\nRavi: hi\n", "just some text\n", "@points only\nRavi: hi\n"])
def test_bad_scripts_raise(bad):
    with pytest.raises(LessonError):
        parse_script(HEAD + bad + "Ravi: hi\n" if bad.startswith("@code") else HEAD + bad)


def test_orientation_header():
    assert parse_script("orientation: portrait\n" + HEAD + "Ravi: hi\n").portrait is True
