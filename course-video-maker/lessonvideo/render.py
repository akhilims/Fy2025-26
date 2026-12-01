"""Turn a Lesson into an MP4: speech for each line, then frames timed to that speech."""
from __future__ import annotations

import math
import os
import random
import subprocess
import tempfile
from dataclasses import dataclass
from typing import List, Optional

from PIL import Image, ImageDraw

from . import audio
from .boards import draw_board, font, set_language, set_theme
from .characters import HAIR_DEFAULT, SKIN, draw_bubble, draw_caption, draw_character, layout
from .scenes import apply_camera, crowd_layer, draw_card, draw_headline, draw_label, set_background
from .jungle import MAX_WINDOWS, draw_bus_scene
from .scenegraph import draw_graph
from .toon import FIG_TOP, ToonSpec, draw_props, draw_toon, toon_spec
from .sprites import draw_sprite
from .schema import Lesson
from .theme import DEFAULT_THEME, pick_look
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
    offsets, acc = [], 0.0
    for length in lengths:
        offsets.append(acc)
        acc += length
    events = [(offsets[i] + 0.05, audio.make_sfx(s.sfx)) for i, s in enumerate(lesson.scenes) if s.sfx]
    if events:
        audio.mix_sfx(os.path.join(work_dir, "narration.wav"), events)
    envelopes = [audio.envelope(c, lesson.fps, audio.duration(c)) for c in clips]
    return Timeline(lengths, envelopes, [audio.duration(c) for c in clips])


def _background(lesson: Lesson) -> Image.Image:
    w, h = lesson.width, lesson.height
    t = lesson.look.theme if lesson.look else DEFAULT_THEME
    im = Image.new("RGB", (w, h), t.wall)
    d = ImageDraw.Draw(im)
    sky_h, floor_y = int(h * 0.35), int(h * (0.93 if lesson.portrait else 0.87))
    d.rectangle([0, 0, w, sky_h], fill=t.sky)
    if t.pattern == "stripes":
        for x in range(0, w, 36):
            d.rectangle([x, sky_h, x + 14, floor_y], fill=tuple(int(v * 0.965) for v in t.wall))
    elif t.pattern == "dots":
        for y in range(sky_h + 24, floor_y, 48):
            for x in range(24 + (y // 48 % 2) * 24, w, 48):
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=tuple(int(v * 0.95) for v in t.wall))
    elif t.pattern == "gradient":
        for y in range(sky_h, floor_y):
            k = (y - sky_h) / max(1, floor_y - sky_h)
            d.line([0, y, w, y], fill=tuple(int(v * (1.0 - 0.10 * k)) for v in t.wall))
    d.rectangle([0, floor_y, w, h], fill=t.floor)
    d.text((w // 2, 14), lesson.title, font=font(18), fill=t.title, anchor="mt")
    return im


def board_rect(width: int, height: int) -> tuple:
    """Where the blackboard sits: on top in portrait, on the right in landscape."""
    if height > width:
        return (int(width * 0.04), int(height * 0.06), int(width * 0.96), int(height * 0.44))
    return (int(width * 0.36), int(height * 0.40), int(width * 0.97), int(height * 0.93))


def frame_for(lesson: Lesson, bg: Image.Image, scene_index: int, frame: int, timeline: Timeline) -> Image.Image:
    scene = lesson.scenes[scene_index]
    w, h = lesson.width, lesson.height
    theme = lesson.look.theme if lesson.look else DEFAULT_THEME
    seed = lesson.look.seed if lesson.look else (lesson.seed or 0)
    im = set_background(scene.set_name, w, h, theme, seed).copy() if scene.set_name else bg.copy()
    d = ImageDraw.Draw(im)
    t = frame / lesson.fps
    length = timeline.lengths[scene_index]
    portrait = lesson.portrait
    if portrait:      # board on top, characters along the bottom, subtitles in between
        area, base_y, max_scale = w, int(h * 0.80), 1.3
    else:             # characters on the left, board on the right
        area, base_y, max_scale = int(w * 0.34), int(h * 0.74), 1.0
    story = not portrait and not lesson.has_boards          # a story intro: no blackboard, characters in the middle
    if story:
        area, base_y, max_scale = int(w * 0.62), int(h * 0.84), 1.35
    in_scene = lesson.has_scene                               # scene mode: background, crowd, overlays
    if in_scene:
        story = not portrait
        area, base_y, max_scale = (w, int(h * 0.64), 1.15) if portrait else (int(w * 0.62), int(h * 0.80), 1.2)
    if scene.board:
        draw_board(im, scene.board, t / length, board_rect(w, h), lesson.base_dir)
        d = ImageDraw.Draw(im)
    cast = [c for c in lesson.characters if lesson.stage == "both" or c.name == scene.speaker]
    centres, scale = layout(len(cast), area, max_scale)
    if story:
        centres = [c + (w - area) // 2 for c in centres]
    env = timeline.envelopes[scene_index]
    speaker_x = area // 2 + ((w - area) // 2 if story else 0)
    toon = lesson.style == "toon"
    bus_scene = scene.set_name == "jungle_bus"
    riders = []
    if toon and in_scene:
        area, base_y, max_scale = ((w, int(h * 0.82), 1.3 if len(cast) <= 2 else 1.12) if portrait
                                   else (int(w * 0.62), int(h * 0.84), 0.9))
        centres, scale = layout(len(cast), area, max_scale)
        if story:
            centres = [c + (w - area) // 2 for c in centres]
        speaker_x = area // 2 + ((w - area) // 2 if story else 0)
    head_top = base_y - int((FIG_TOP if toon else 125) * scale)
    if scene.layers or scene.items:
        draw_graph(im, scene.layers, scene.items, lesson.base_dir, t, "back")
        d = ImageDraw.Draw(im)
    if toon and scene.props:
        draw_props(im, scene.props, seed)
        d = ImageDraw.Draw(im)
    speaker_cx = next((cx for c, cx in zip(cast, centres) if c.name == scene.speaker), speaker_x)
    for c, cx in zip(cast, centres):
        is_speaker = c.name == scene.speaker
        mood = scene.mood if is_speaker else scene.reaction
        mouth = env[frame] if is_speaker and frame < len(env) else 0.0
        phase = sum(map(ord, c.name)) % 7
        blink = (frame + phase * lesson.fps // 3) % (3 * lesson.fps) < max(1, lesson.fps // 8)
        dy = -int(mouth * 3) if is_speaker else int(round(2 * math.sin(2 * math.pi * 0.7 * t + phase)))
        if bus_scene:                                        # the cast sits in the bus windows (drawn after the loop)
            kind = c.kind or ("girl" if c.gender == "female" else "boy")
            clothes = lesson.look.clothes[c.name] if lesson.look else c.color
            gaze = 0 if is_speaker else (1 if speaker_cx > cx else -1)
            if len(riders) < MAX_WINDOWS:
                riders.append((toon_spec(kind, c.skin or SKIN, c.hair_color or HAIR_DEFAULT, clothes), mood, mouth, blink, gaze))
            continue
        if c.sprite:
            draw_sprite(im, d, os.path.join(lesson.base_dir, c.sprite), cx, base_y, scale, c.name, mood, mouth)
        elif toon:
            kind = c.kind or ("girl" if c.gender == "female" else "boy")
            clothes = lesson.look.clothes[c.name] if lesson.look else c.color
            spec = toon_spec(kind, c.skin or SKIN, c.hair_color or HAIR_DEFAULT, clothes)
            gaze = 0 if is_speaker else (1 if speaker_cx > cx else -1)
            draw_toon(im, cx, base_y, scale, spec, mood, mouth, blink, gaze, dy)
        else:
            draw_character(im, cx, base_y, scale, c.name, lesson.look.clothes[c.name] if lesson.look else c.color, mood, mouth, lesson.hair_for(c),
                           c.hair_color or HAIR_DEFAULT, c.gender == "female", c.skin or SKIN, blink, dy)
        if is_speaker:
            speaker_x = cx
    if bus_scene:
        rng = random.Random(f"riders-{seed}")
        while len(riders) < 3:                               # empty seats get a few extra passengers
            kind = rng.choice(("boy", "girl", "kid"))
            riders.append((toon_spec(kind, rng.choice(((226, 180, 140), (205, 150, 110), (240, 200, 165))), HAIR_DEFAULT,
                                     rng.choice(((60, 110, 200), (46, 160, 120), (235, 200, 60)))), "neutral", 0.0, False, 0))
        im = draw_bus_scene(w, h, t, seed, riders)
        d = ImageDraw.Draw(im)
    if scene.layers or scene.items:
        draw_graph(im, scene.layers, scene.items, lesson.base_dir, t, "front")
    if scene.crowd and not bus_scene:
        crowd = crowd_layer(scene.crowd, w, h, seed)
        im.paste(crowd, (0, 0), crowd)
    im = apply_camera(im, scene.camera, t / length)
    if scene.headline:
        draw_headline(im, scene.headline["text"], scene.headline["emoji"], scene.headline.get("color", "white"))
    if scene.card:
        draw_card(im, scene.card["text"])
    if scene.label:
        draw_label(im, scene.label["text"], scene.label["emoji"])
    d = ImageDraw.Draw(im)
    if lesson.subtitles in ("bubble", "both"):
        if portrait:
            draw_bubble(d, speaker_x, scene.text, w, max_w=int(w * 0.9), tail_to=head_top - 6)
        else:
            draw_bubble(d, speaker_x, scene.text, w)
    if lesson.subtitles in ("caption", "both"):
        progress = t / max(0.1, timeline.speech[scene_index])
        top, bottom = (int(h * 0.465), head_top - 14) if portrait else (int(h * 0.05), int(h * 0.37) if not story else head_top - 12)
        if in_scene:
            top, bottom = (int(h * 0.235), head_top - 8) if portrait else (int(h * 0.24), head_top - 8)
        if (toon or bus_scene) and in_scene:     # captions go under the characters, the card stays readable
            top, bottom = (int(h * 0.875), int(h * 0.995)) if portrait else (int(h * 0.87), int(h * 0.99))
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
    lesson.look = None
    if lesson.colors == "random":
        seed = lesson.seed if lesson.seed is not None else random.randrange(1, 10 ** 6)
        lesson.look = pick_look(seed, [c.name for c in lesson.characters])
        log(f"Look #{seed}: {lesson.look.theme.name}, {lesson.look.theme.pattern}. Add 'seed: {seed}' to the script to keep it.")
    t = lesson.look.theme if lesson.look else DEFAULT_THEME
    set_theme(t.board, t.frame)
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
