import array
import shutil

import pytest

from lessonvideo import audio
from lessonvideo.schema import Character
from lessonvideo.tts import FakeTTS

CHAR = Character("Ravi", (1, 2, 3))


def clip(tmp_path, text):
    path = str(tmp_path / "a.wav")
    FakeTTS().synth(text, CHAR, path)
    return audio.read_wav(path)


def test_fake_tts_length_follows_words(tmp_path):
    short, long_ = clip(tmp_path, "one two"), clip(tmp_path, "one two three four five six")
    assert audio.duration(long_) > audio.duration(short) > 0.4


def test_envelope_has_one_value_per_frame_and_moves(tmp_path):
    c = clip(tmp_path, "hello there my friend how are you")
    env = audio.envelope(c, 24, audio.duration(c))
    assert len(env) == round(audio.duration(c) * 24)
    assert all(0 <= v <= 1 for v in env) and max(env) > 0.9 and min(env) < 0.5


def test_envelope_silent_clip_keeps_mouth_closed():
    silent = array.array("h", [0] * audio.RATE)
    assert set(audio.envelope(silent, 24, 1.0)) == {0.0}


def test_concat_adds_pauses(tmp_path):
    a, b = clip(tmp_path, "one two three"), clip(tmp_path, "four five")
    out = str(tmp_path / "all.wav")
    lengths = audio.concat([a, b], [0.5, 1.0], out)
    assert lengths[0] == pytest.approx(audio.duration(a) + 0.5, abs=0.01)
    assert lengths[1] == pytest.approx(audio.duration(b) + 1.0, abs=0.01)
    assert audio.duration(audio.read_wav(out)) == pytest.approx(sum(lengths), abs=0.01)


def test_to_wav_passes_plain_wav_through(tmp_path):
    src = str(tmp_path / "a.wav")
    FakeTTS().synth("hello", CHAR, src)
    dst = audio.to_wav(src, str(tmp_path / "b.wav"))
    assert audio.read_wav(dst) == audio.read_wav(src)


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_to_wav_converts_other_rates(tmp_path):
    import subprocess
    src = str(tmp_path / "hi.wav")
    FakeTTS().synth("hello world again", CHAR, src)
    other = str(tmp_path / "44k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "44100", other], check=True)
    out = audio.to_wav(other, str(tmp_path / "back.wav"))
    assert audio.duration(audio.read_wav(out)) == pytest.approx(audio.duration(audio.read_wav(src)), abs=0.05)
