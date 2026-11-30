import copy

import pytest

from lessonvideo.schema import LessonError, parse_lesson

BASE = {
    "characters": [{"name": "Ravi", "color": "#c8463c"}, {"name": "Mina", "color": "#3c6ec8"}],
    "scenes": [{"speaker": "Ravi", "text": "Hello", "mood": "happy"}],
}


def make(**changes):
    d = copy.deepcopy(BASE)
    d.update(changes)
    return d


def test_valid_lesson_loads():
    lesson = parse_lesson(BASE)
    assert [c.name for c in lesson.characters] == ["Ravi", "Mina"]
    assert lesson.characters[0].color == (200, 70, 60)
    assert lesson.tts == "edge" and lesson.fps == 24


def test_unknown_speaker_rejected():
    d = make(scenes=[{"speaker": "Nobody", "text": "Hi"}])
    with pytest.raises(LessonError, match="not a defined character"):
        parse_lesson(d)


def test_bad_mood_rejected():
    d = make(scenes=[{"speaker": "Ravi", "text": "Hi", "mood": "angry"}])
    with pytest.raises(LessonError, match="mood"):
        parse_lesson(d)


def test_empty_text_rejected():
    with pytest.raises(LessonError, match="text"):
        parse_lesson(make(scenes=[{"speaker": "Ravi", "text": "  "}]))


def test_too_many_characters():
    chars = [{"name": f"C{i}"} for i in range(7)]
    with pytest.raises(LessonError, match="at most"):
        parse_lesson(make(characters=chars))


def test_duplicate_names_rejected():
    with pytest.raises(LessonError, match="duplicate"):
        parse_lesson(make(characters=[{"name": "A"}, {"name": "A"}]))


def test_bad_color_rejected():
    with pytest.raises(LessonError, match="color"):
        parse_lesson(make(characters=[{"name": "A", "color": "red"}]))


def test_bad_tts_rejected():
    with pytest.raises(LessonError, match="tts"):
        parse_lesson(make(tts="robot"))


@pytest.mark.parametrize("board", [
    {"type": "points"},
    {"type": "code"},
    {"type": "chart", "file": "a.csv", "x": "a"},
    {"type": "flow", "steps": []},
    {"type": "video"},
])
def test_bad_boards_rejected(board):
    with pytest.raises(LessonError):
        parse_lesson(make(scenes=[{"speaker": "Ravi", "text": "Hi", "board": board}]))


def test_no_scenes_rejected():
    with pytest.raises(LessonError, match="scenes"):
        parse_lesson(make(scenes=[]))


def test_orientation_defaults_and_portrait():
    land, port = parse_lesson(BASE), parse_lesson(make(orientation="portrait"))
    assert (land.width, land.height, land.portrait) == (960, 540, False)
    assert (port.width, port.height, port.portrait) == (540, 960, True)


def test_set_orientation_keeps_pixel_count():
    lesson = parse_lesson(make(size=[1280, 720]))
    lesson.set_orientation("portrait")
    assert (lesson.width, lesson.height) == (720, 1280)
    lesson.set_orientation("landscape")
    assert (lesson.width, lesson.height) == (1280, 720)


def test_bad_orientation_and_size_rejected():
    with pytest.raises(LessonError, match="orientation"):
        parse_lesson(make(orientation="square"))
    with pytest.raises(LessonError, match="size"):
        parse_lesson(make(size=[100, 100]))
    with pytest.raises(LessonError, match="size"):
        parse_lesson(make(size="big"))


def test_voice_defaults_follow_language_and_gender():
    lesson = parse_lesson(make(language="hi"))
    ravi, mina = (lesson.resolved(c) for c in lesson.characters)
    assert ravi.voice == "hi-IN-MadhurNeural" and mina.voice == "hi-IN-SwaraNeural"
    assert ravi.espeak_voice == "hi+m3" and mina.espeak_voice == "hi+f3"
    assert ravi.pitch < mina.pitch


def test_explicit_voice_wins_over_default():
    d = make(characters=[{"name": "A", "voice": "en-GB-RyanNeural", "pitch": 10}], scenes=[{"speaker": "A", "text": "x"}])
    a = parse_lesson(d)
    assert (a.resolved(a.characters[0]).voice, a.resolved(a.characters[0]).pitch) == ("en-GB-RyanNeural", 10)


def test_changing_language_changes_resolved_voice():
    lesson = parse_lesson(BASE)
    assert lesson.resolved(lesson.characters[0]).voice == "en-IN-PrabhatNeural"
    lesson.language = "bn"
    assert lesson.resolved(lesson.characters[0]).voice == "bn-IN-BashkarNeural"


def test_bad_language_and_gender_rejected():
    with pytest.raises(LessonError, match="language"):
        parse_lesson(make(language="fr"))
    with pytest.raises(LessonError, match="gender"):
        parse_lesson(make(characters=[{"name": "A", "gender": "robot"}]))


def test_hair_defaults_by_gender_and_validation():
    lesson = parse_lesson(make(characters=[{"name": "A", "gender": "male"}, {"name": "B", "gender": "female"},
                                           {"name": "C", "hair": "bun", "hair_color": "#aa5500"}],
                                  scenes=[{"speaker": "A", "text": "hi"}]))
    assert [lesson.hair_for(c) for c in lesson.characters] == ["short", "long", "bun"]
    assert lesson.characters[2].hair_color == (170, 85, 0)
    with pytest.raises(LessonError, match="hair"):
        parse_lesson(make(characters=[{"name": "A", "hair": "mohawk"}], scenes=[{"speaker": "A", "text": "hi"}]))


def test_subtitles_option():
    assert parse_lesson(BASE).subtitles == "bubble"
    assert parse_lesson(make(subtitles="caption")).subtitles == "caption"
    with pytest.raises(LessonError, match="subtitles"):
        parse_lesson(make(subtitles="karaoke"))


def test_odd_video_sizes_are_made_even():
    lesson = parse_lesson(make(size=[401, 225]))
    assert (lesson.width, lesson.height) == (400, 224)
