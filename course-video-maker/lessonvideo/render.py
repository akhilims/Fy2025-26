"""Turn a Lesson into an MP4: speech for each line, then frames timed to that speech."""
from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from typing import List, Optional

from PIL import Image, ImageDraw

from . import audio
from .boards import draw_board, font, set_language
from .characters import HAIR_DEFAULT, draw_bubble, draw_caption, draw_character, layout
from .sprites import draw_sprite
from .schema import Lesson
from .tts import TTSBackend, get_backend


@dataclass
class Timeline:
    lengths: List[float]               # seconds per scene (speech + pause)
    envelopes: List[List[float]]       # mouth openness per frame, per scene
    speech: List[float]                # seconds of actual speech per scene


def build_audio(lesson: Lesson, work_dir: str, backend: TTSBackend, log=print) -> Timeline:
    """Speak every scene, convert to wav, write narration.wav and return the timeline."""
    os.makedirs(work_dir, exist_ok=True)
    clips = []
    for i, scene in enumerate(lesson.scenes):
        character = lesson.resolved(next(c for c in lesson.characters if c.name == scene.speaker))
        raw = os.path.join(work_dir, f"line{i:03d}{backend.extension}")
        log(f"  voice {i + 1}/{len(lesson.scenes)}: {scene.speaker}")
        backend.synth(scene.text, character, raw)
        wav = audio.to_wav(raw, os.path.join(work_dir, f"line{i:03d}.wav"))
        clips.append(audio.read_wav(wav))
    pauses = [s.pause for s in lesson.scenes]
    lengths = audio.concat(clips, pauses, os.path.join(work_dir, "narration.wav"))
    envelopes = [audio.envelope(c, lesson.fps, audio.duration(c)) for c in clips]
    return Timeline(lengths, envelopes, [audio.duration(c) for c in clips])


def _background(lesson: Lesson) -> Image.Image:
    w, h = lesson.width, lesson.height
    im = Image.new("RGB", (w, h), (245, 232, 205))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, int(h * 0.35)], fill=(255, 214, 160))
    d.rectangle([0, int(h * (0.93 if lesson.portrait else 0.87)), w, h], fill=(140, 95, 60))
    d.text((w // 2, 14), lesson.title, font=font(18), fill=(90, 50, 20), anchor="mt")
    return im


def board_rect(width: int, height: int) -> tuple:
    """Where the blackboard sits: on top in portrait, on the right in landscape."""
    if height > width:
        return (int(width * 0.04), int(height * 0.06), int(width * 0.96), int(height * 0.44))
    return (int(width * 0.36), int(height * 0.40), int(width * 0.97), int(height * 0.93))


def frame_for(lesson: Lesson, bg: Image.Image, scene_index: int, frame: int, timeline: Timeline) -> Image.Image:
    scene = lesson.scenes[scene_index]
    w, h = lesson.width, lesson.height
    im = bg.copy()
    d = ImageDraw.Draw(im)
    t = frame / lesson.fps
    length = timeline.lengths[scene_index]
    portrait = lesson.portrait
    if portrait:      # board on top, characters along the bottom, subtitles in between
        area, base_y, max_scale = w, int(h * 0.80), 1.3
    else:             # characters on the left, board on the right
        area, base_y, max_scale = int(w * 0.34), int(h * 0.74), 1.0
    if scene.board:
        draw_board(im, scene.board, t / length, board_rect(w, h), lesson.base_dir)
        d = ImageDraw.Draw(im)
    cast = [c for c in lesson.characters if lesson.stage == "both" or c.name == scene.speaker]
    centres, scale = layout(len(cast), area, max_scale)
    env = timeline.envelopes[scene_index]
    speaker_x = area // 2
    head_top = base_y - int(125 * scale)
    for c, cx in zip(cast, centres):
        is_speaker = c.name == scene.speaker
        mood = scene.mood if is_speaker else scene.reaction
        mouth = env[frame] if is_speaker and frame < len(env) else 0.0
        if c.sprite:
            draw_sprite(im, d, os.path.join(lesson.base_dir, c.sprite), cx, base_y, scale, c.name, mood, mouth)
        else:
            draw_character(d, cx, base_y, scale, c.name, c.color, mood, mouth, lesson.hair_for(c),
                           c.hair_color or HAIR_DEFAULT)
        if is_speaker:
            speaker_x = cx
    if lesson.subtitles in ("bubble", "both"):
        if portrait:
            draw_bubble(d, speaker_x, scene.text, w, max_w=int(w * 0.9), tail_to=head_top - 6)
        else:
            draw_bubble(d, speaker_x, scene.text, w)
    if lesson.subtitles in ("caption", "both"):
        progress = t / max(0.1, timeline.speech[scene_index])
        top, bottom = (int(h * 0.465), head_top - 14) if portrait else (int(h * 0.07), int(h * 0.37))
        draw_caption(d, scene.text, progress, w, top, bottom, max_size=38 if portrait else 34)
    return im


def hd_size(width: int, height: int) -> tuple:
    """Size with the short side at 1080 pixels (1080x1920 portrait, 1920x1080 landscape), both sides even."""
    f = 1080 / min(width, height)
    return int(width * f) // 2 * 2, int(height * f) // 2 * 2


def render_lesson(lesson: Lesson, out_path: str, backend: Optional[TTSBackend] = None, work_dir: Optional[str] = None,
                  log=print, hd: bool = False) -> str:
    ffmpeg = audio.require_ffmpeg()
    backend = backend or get_backend(lesson.tts, lesson.language)
    set_language(lesson.language)
    own_tmp = None
    if work_dir is None:
        own_tmp = tempfile.TemporaryDirectory()
        work_dir = own_tmp.name
    os.makedirs(work_dir, exist_ok=True)
    try:
        log("Making voices...")
        timeline = build_audio(lesson, work_dir, backend, log)
        out_dir = os.path.dirname(os.path.abspath(out_path))
        os.makedirs(out_dir, exist_ok=True)
        log("Drawing frames...")
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{lesson.width}x{lesson.height}", "-r", str(lesson.fps), "-i", "-",
               "-i", os.path.join(work_dir, "narration.wav"),
               *(["-vf", "scale=%d:%d:flags=lanczos" % hd_size(lesson.width, lesson.height)] if hd else []),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out_path]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        bg = _background(lesson)
        try:
            for i in range(len(lesson.scenes)):
                for f in range(int(round(timeline.lengths[i] * lesson.fps))):
                    proc.stdin.write(frame_for(lesson, bg, i, f, timeline).tobytes())
        except BrokenPipeError:
            pass                                 # ffmpeg stopped early; its exit code is reported below
        finally:
            try:
                proc.stdin.close()
            except BrokenPipeError:
                pass
            code = proc.wait()
        if code != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {code}")
        return out_path
    finally:
        if own_tmp is not None:
            own_tmp.cleanup()
