import math
import shutil
import subprocess

import pytest
from PIL import Image, ImageDraw

from lessonvideo import jumps

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
FPS, W, H = 15, 320, 180


def page(lines=40):
    """A tall picture that looks like a page of code."""
    im = Image.new("RGB", (W, H * 4), (250, 250, 250))
    d = ImageDraw.Draw(im)
    for i in range(lines):
        d.rectangle([10, 6 + i * 17, 10 + (i * 37) % 200 + 40, 14 + i * 17], fill=(60 + i * 3 % 120, 80, 140))
    return im


def make_video(path, frames):
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "12", str(path)],
                            stdin=subprocess.PIPE)
    for f in frames:
        proc.stdin.write(f.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def view(tall, y, zoom=1.0):
    cw, ch = W / zoom, H / zoom
    return tall.crop((0, int(y), int(cw), int(y + ch))).resize((W, H), Image.LANCZOS) if zoom != 1.0 else tall.crop((0, int(y), W, int(y) + H))


def ease(k):
    return 0.5 - 0.5 * math.cos(math.pi * k)


def typing_frames(tall, y, n):
    """The same view while a few lines get 'typed': small changes only."""
    out = []
    for i in range(n):
        im = tall.copy()
        ImageDraw.Draw(im).rectangle([10, y + 20, 10 + i * 4, y + 28], fill=(30, 30, 30))
        out.append(view(im, y))
    return out


@pytest.fixture(scope="module")
def tall():
    return page()


def test_a_hard_jump_to_the_next_cell_is_found_once(tall, tmp_path):
    frames = typing_frames(tall, 0, 30) + [view(tall, 300)] * 30                     # snaps straight to the next place
    make_video(tmp_path / "cut.mp4", frames)
    found = jumps.find_jumps(jumps.frame_diffs(str(tmp_path / "cut.mp4"), FPS), FPS)
    assert len(found) == 1 and abs(found[0].time - 2.0) < 0.2


def test_a_smooth_scroll_to_the_next_cell_is_not_a_jump(tall, tmp_path):
    glide = [view(tall, 300 * ease(k / 15)) for k in range(1, 16)]                  # one second, eased
    make_video(tmp_path / "glide.mp4", typing_frames(tall, 0, 30) + glide + [view(tall, 300)] * 20)
    assert jumps.find_jumps(jumps.frame_diffs(str(tmp_path / "glide.mp4"), FPS), FPS) == []


def test_a_zoom_that_changes_in_one_step_is_found_but_an_eased_zoom_is_not(tall, tmp_path):
    abrupt = [view(tall, 0, 1.0)] * 30 + [view(tall, 0, 1.6)] * 30
    eased = [view(tall, 0, 1.0)] * 30 + [view(tall, 0, 1.0 + 0.6 * ease(k / 20)) for k in range(1, 21)] + [view(tall, 0, 1.6)] * 10
    make_video(tmp_path / "abrupt.mp4", abrupt)
    make_video(tmp_path / "eased.mp4", eased)
    assert len(jumps.find_jumps(jumps.frame_diffs(str(tmp_path / "abrupt.mp4"), FPS), FPS)) == 1
    assert jumps.find_jumps(jumps.frame_diffs(str(tmp_path / "eased.mp4"), FPS), FPS) == []


def test_typing_alone_is_not_a_jump(tall, tmp_path):
    make_video(tmp_path / "typing.mp4", typing_frames(tall, 0, 60))
    assert jumps.find_jumps(jumps.frame_diffs(str(tmp_path / "typing.mp4"), FPS), FPS) == []


def test_two_frame_jumps_count_once_and_settings_matter():
    diffs = [1.0] * 20 + [30.0, 25.0] + [1.0] * 20
    assert len(jumps.find_jumps(diffs, 15)) == 1
    assert jumps.find_jumps(diffs, 15, min_diff=40) == [] and jumps.find_jumps([1.0] * 40, 15) == []


def test_command_line_reports_and_saves_pictures(tall, tmp_path, capsys):
    make_video(tmp_path / "cut.mp4", typing_frames(tall, 0, 30) + [view(tall, 300)] * 30)
    assert jumps.main([str(tmp_path / "cut.mp4"), "--fps", str(FPS), "--sheet", str(tmp_path / "sheets")]) == 0
    out = capsys.readouterr().out
    assert "1 sudden jump" in out and "00:02" in out and list((tmp_path / "sheets").glob("jump_*.png"))
    make_video(tmp_path / "calm.mp4", typing_frames(tall, 0, 40))
    assert jumps.main([str(tmp_path / "calm.mp4"), "--fps", str(FPS)]) == 0 and "No sudden jumps" in capsys.readouterr().out
    assert jumps.main([str(tmp_path / "missing.mp4")]) == 1
