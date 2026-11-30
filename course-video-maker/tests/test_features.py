import os

import pytest
from PIL import Image, ImageDraw

from lessonvideo import boards
from lessonvideo.characters import draw_caption, draw_character
from lessonvideo.sprites import draw_sprite, sprite_for
from lessonvideo.textscript import load_script, parse_script

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
CSV = os.path.join(EXAMPLES, "correlation.csv")


def test_example_data_has_the_strengths_the_lesson_claims():
    assert boards.correlation(CSV, "hours", "marks") > 0.9
    assert boards.correlation(CSV, "phone_hours", "sleep") < -0.9
    assert abs(boards.correlation(CSV, "shoe_size", "test_score")) < 0.2


def test_scatter_shows_trend_and_r_only_when_all_dots_are_in():
    board = {"type": "chart", "file": "correlation.csv", "x": "hours", "y": "marks", "kind": "scatter"}
    early, late = Image.new("RGB", (540, 400)), Image.new("RGB", (540, 400))
    boards.draw_board(early, board, 0.2, (10, 10, 530, 390), EXAMPLES)
    boards.draw_board(late, board, 1.0, (10, 10, 530, 390), EXAMPLES)
    assert early.tobytes() != late.tobytes()


def test_caption_highlights_words_as_they_are_spoken():
    def render(p):
        im = Image.new("RGB", (540, 300), "white")
        draw_caption(ImageDraw.Draw(im), "one two three four five six", p, 540, 20, 280)
        return im

    assert render(0.0).tobytes() != render(0.5).tobytes() != render(1.0).tobytes()
    yellow = lambda im: {c: n for n, c in im.getcolors(1 << 20)}.get((255, 214, 0), 0)
    assert yellow(render(0.0)) == 0 < yellow(render(0.5)) < yellow(render(1.0))


def test_long_caption_shrinks_to_fit_band():
    im = Image.new("RGB", (540, 300), "white")
    draw_caption(ImageDraw.Draw(im), " ".join(["word"] * 25), 1.0, 540, 100, 200)
    rows = [y for y in range(300) if any(im.getpixel((x, y)) != (255, 255, 255) for x in range(0, 540, 3))]
    assert min(rows) >= 90 and max(rows) <= 215


def head_pixels(hair):
    im = Image.new("RGB", (300, 400), "white")
    draw_character(im, 150, 250, 1.0, "X", (10, 100, 200), "neutral", 0.0, hair)
    return im.tobytes()


def test_each_hair_style_looks_different():
    looks = {h: head_pixels(h) for h in ("none", "short", "long", "bun", "ponytail")}
    assert len(set(looks.values())) == 5


def make_sprites(folder, moods=("neutral",)):
    os.makedirs(folder, exist_ok=True)
    for mood in moods:
        for state, color in (("closed", (255, 0, 0, 255)), ("open", (0, 255, 0, 255))):
            Image.new("RGBA", (100, 200), color).save(os.path.join(folder, f"{mood}_{state}.png"))


def test_sprites_switch_with_mouth_and_fall_back_to_neutral(tmp_path):
    make_sprites(str(tmp_path), ("neutral", "happy"))
    assert sprite_for(str(tmp_path), "happy", False).getpixel((5, 5)) == (255, 0, 0, 255)
    assert sprite_for(str(tmp_path), "happy", True).getpixel((5, 5)) == (0, 255, 0, 255)
    assert sprite_for(str(tmp_path), "worried", True).getpixel((5, 5)) == (0, 255, 0, 255)


def test_missing_sprite_is_a_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="neutral_closed"):
        sprite_for(str(tmp_path), "neutral", False)


def test_draw_sprite_pastes_picture_at_character_position(tmp_path):
    make_sprites(str(tmp_path))
    im = Image.new("RGB", (400, 400), "white")
    draw_sprite(im, ImageDraw.Draw(im), str(tmp_path), 200, 300, 1.0, "Z", "neutral", 0.0)
    assert im.getpixel((200, 250)) == (255, 0, 0)
    draw_sprite(im, ImageDraw.Draw(im), str(tmp_path), 200, 300, 1.0, "Z", "neutral", 1.0)
    assert im.getpixel((200, 250)) == (0, 255, 0)


def test_character_line_accepts_hair_and_sprite():
    lesson = parse_script("character: A | #112233 | | | | female | bun | #aa5500 | art/a\nA: hi\n")
    c = lesson.characters[0]
    assert (c.hair, c.hair_color, c.sprite) == ("bun", (170, 85, 0), "art/a")


def test_reel_example_is_portrait_with_captions_and_all_scatter_charts():
    lesson = load_script(os.path.join(EXAMPLES, "correlation_reel.txt"))
    assert lesson.portrait and lesson.subtitles == "caption"
    charts = [s.board for s in lesson.scenes if s.board and s.board["type"] == "chart"]
    assert {c["kind"] for c in charts} == {"scatter"}
    assert {(c["x"], c["y"]) for c in charts} == {("hours", "marks"), ("phone_hours", "sleep"), ("shoe_size", "test_score")}
    assert lesson.hair_for(lesson.characters[0]) == "short" and lesson.hair_for(lesson.characters[1]) == "long"


def test_voice_samples_skip_failures_and_keep_going(tmp_path):
    from lessonvideo.voicetest import make_samples

    def synth(text, voice, path):
        if "Bad" in voice:
            raise RuntimeError("no such voice")
        open(path, "wb").write(b"x")

    logs = []
    made = make_samples("hi", str(tmp_path / "s"), ["A-Neural", "Bad-Neural", "C-Neural"], synth, log=logs.append)
    assert [os.path.basename(m) for m in made] == ["A-Neural.mp3", "C-Neural.mp3"]
    assert any("Bad-Neural" in line and "no such voice" in line for line in logs)


def test_speaking_rate_is_validated_and_passed_through():
    from lessonvideo.schema import LessonError, parse_lesson
    ok = parse_lesson({"characters": [{"name": "A", "rate": "-10%"}], "scenes": [{"speaker": "A", "text": "hi"}]})
    assert ok.resolved(ok.characters[0]).rate == "-10%"
    for bad in ("fast", "10", "+5"):
        with pytest.raises(LessonError, match="rate"):
            parse_lesson({"characters": [{"name": "A", "rate": bad}], "scenes": [{"speaker": "A", "text": "hi"}]})
    assert parse_script("character: A | #111111 | | | | | | | | -5%\nA: hi\n").characters[0].rate == "-5%"


def test_mean_median_example_numbers_match_what_the_script_says():
    from statistics import mean, median
    import pandas as pd
    income = pd.read_csv(os.path.join(EXAMPLES, "village.csv"))["income"].tolist()
    assert round(mean(income)) == 510 and median(income) == 12          # "five lakh" vs "twelve thousand"
    assert max(income) == 4000                                           # "forty lakh" billionaire
    code = [s.board for s in load_script(os.path.join(EXAMPLES, "mean_vs_median_reel.txt")).scenes
            if s.board and s.board["type"] == "code"][0]
    assert boards.run_code(code["code"]).split() == ["510", "12"]


def test_mean_median_reel_is_short_portrait_with_a_bar_chart():
    lesson = load_script(os.path.join(EXAMPLES, "mean_vs_median_reel.txt"))
    words = sum(len(s.text.split()) for s in lesson.scenes)
    assert lesson.portrait and lesson.subtitles == "caption" and 90 <= words <= 150
    assert {s.board["type"] for s in lesson.scenes if s.board} == {"chart", "points", "code"}


def board_of(lesson, text):
    scene = next(s for s in lesson.scenes if text in s.text)
    return scene.board and scene.board["type"], scene.board


def test_boards_appear_with_the_line_that_talks_about_them():
    corr = load_script(os.path.join(EXAMPLES, "correlation_reel.txt"))
    assert board_of(corr, "It is called correlation")[0] == "points"
    kind, board = board_of(corr, "Each dot is one student")
    assert kind == "chart" and board["y"] == "marks"
    assert board_of(corr, "my phone")[1]["y"] == "sleep"
    assert board_of(corr, "shoe size and marks")[1]["y"] == "test_score"
    mean = load_script(os.path.join(EXAMPLES, "mean_vs_median_reel.txt"))
    assert board_of(mean, "one giant bar")[0] == "chart"
    assert board_of(mean, "five lakh a month")[0] is None           # the opening line has no board yet
    assert board_of(mean, "five lakh, but the median")[0] == "code"


def test_stage_speaker_shows_only_who_is_talking():
    from lessonvideo.render import Timeline, _background, frame_for
    from lessonvideo.schema import parse_lesson
    data = {"orientation": "portrait", "size": [270, 480],
            "characters": [{"name": "A", "color": "#c80000"}, {"name": "B", "color": "#0000c8"}],
            "scenes": [{"speaker": "B", "text": "hello"}]}
    tl = Timeline([1.0], [[0.0] * 24], [0.8])
    def frame(stage):
        lesson = parse_lesson(dict(data, stage=stage))
        return frame_for(lesson, _background(lesson), 0, 0, tl)
    # A stands on the left when both are on stage, and is absent when only the speaker shows
    count = lambda img, colour, x_max: sum(1 for x in range(x_max) for y in range(480) if img.getpixel((x, y)) == colour)
    assert count(frame("both"), (200, 0, 0), 270) > 500                      # A's red top is on screen
    assert count(frame("speaker"), (200, 0, 0), 270) == 0                    # A is gone
    assert count(frame("both"), (0, 0, 200), 100) == 0                       # B stands on the right...
    assert count(frame("speaker"), (0, 0, 200), 100) > 0                     # ...and moves to the middle alone
    with pytest.raises(Exception, match="stage"):
        parse_lesson(dict(data, stage="everyone"))


HAIR = (40, 28, 24)


def female_pixels():
    im = Image.new("RGB", (300, 400), "white")
    draw_character(im, 150, 250, 1.0, "P", (192, 74, 138), "neutral", 0.0, "long", HAIR, True)
    return im


def test_long_hair_falls_at_the_sides_and_leaves_no_beard():
    im = female_pixels()
    assert im.getpixel((150 - 50, 250 + 10)) == HAIR and im.getpixel((150 + 50, 250 + 10)) == HAIR     # side curtains
    for dy in (-22, -10, 0, 12, 30):                       # straight below the chin: neck and top, never hair
        assert im.getpixel((150, 250 + dy)) != HAIR


def test_characters_have_smooth_edges_not_jagged_ones():
    im = female_pixels()
    shades = {im.getpixel((x, 250 - 60)) for x in range(80, 110)}     # across the hair/face edge
    assert len(shades) > 4                                             # many in-between colours = anti-aliased


def test_male_and_female_look_different_and_skin_colour_can_change():
    def draw(female, skin):
        im = Image.new("RGB", (300, 400), "white")
        draw_character(im, 150, 250, 1.0, "X", (10, 100, 200), "happy", 0.0, "short", HAIR, female, skin)
        return im.tobytes()
    assert draw(True, (226, 180, 140)) != draw(False, (226, 180, 140)) != draw(False, (140, 95, 70))


def test_blink_and_mouth_levels_change_the_picture():
    def draw(**kw):
        im = Image.new("RGB", (300, 400), "white")
        draw_character(im, 150, 250, 1.0, "X", (10, 100, 200), "neutral", kw.get("mouth", 0.0), "short", HAIR,
                       False, (226, 180, 140), kw.get("blink", False))
        return im.tobytes()
    assert draw() != draw(blink=True) and draw() != draw(mouth=1.0) and draw(mouth=0.2) != draw(mouth=1.0)


def test_causation_reel_data_supports_the_story():
    import pandas as pd
    df = pd.read_csv(os.path.join(EXAMPLES, "icecream.csv"))
    r = df.corr()
    assert r.loc["ice_cream", "sunburn"] > 0.9                                   # ice cream and sunburn rise together...
    assert r.loc["temperature", "ice_cream"] > r.loc["ice_cream", "sunburn"]     # ...but the hot sun explains both better
    assert r.loc["temperature", "sunburn"] > r.loc["ice_cream", "sunburn"]
    lesson = load_script(os.path.join(EXAMPLES, "correlation_vs_causation_reel.txt"))
    words = sum(len(s.text.split()) for s in lesson.scenes)
    assert lesson.portrait and lesson.colors == "random" and lesson.stage == "both" and 90 <= words <= 125
    assert board_of(lesson, "ice cream sales go up")[0] == "chart"
    assert board_of(lesson, "hidden culprit is the hot sun")[1]["title"] == "The hidden culprit"
