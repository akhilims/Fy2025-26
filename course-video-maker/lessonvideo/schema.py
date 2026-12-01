"""Lesson file loading and validation."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field, replace
from .scenegraph import ITEM_KEYS, LAYER_KEYS
from typing import Any, Dict, List, Optional, Tuple

MOODS = {"neutral", "happy", "worried", "surprised"}
BOARD_TYPES = {"points", "code", "table", "chart", "flow", "image"}
TTS_BACKENDS = {"edge", "gtts", "espeak"}
HAIR_STYLES = {"none", "short", "long", "bun", "ponytail"}
SUBTITLES = {"bubble", "caption", "both", "off"}
STAGES = {"both", "speaker"}
COLOR_MODES = {"fixed", "random"}
SETS = ("classroom", "forest", "street", "classroom_toon", "jungle_bus")
STYLES = ("classic", "toon")
KINDS = ("boy", "girl", "teacher", "uncle", "kid")
PROP_NAMES = ("bag", "book")
HEADLINE_COLORS = {"white": ((255, 255, 255), (15, 15, 15)), "green": ((112, 182, 72), (15, 15, 15)),
                   "yellow": ((250, 212, 52), (15, 15, 15)), "orange": ((246, 150, 40), (15, 15, 15)),
                   "pink": ((242, 120, 175), (15, 15, 15)), "red": ((222, 62, 58), (255, 255, 255)),
                   "blue": ((60, 140, 230), (255, 255, 255)), "black": ((18, 18, 20), (255, 255, 255))}
EMOJIS = ("grin", "wink", "sweat", "laugh", "wow", "sad", "cool", "love")
CAMERAS = ("still", "zoomin", "zoomout")
SFX_NAMES = ("ding", "pop", "whoosh", "boing")
ORIENTATIONS = {"landscape": (960, 540), "portrait": (540, 960)}

# Default voices when a character does not name one: (edge-tts voice, espeak voice) per language and gender.
LANGUAGES = {
    "en": {"male": ("en-IN-PrabhatNeural", "en-us"), "female": ("en-IN-NeerjaNeural", "en-us")},
    "hi": {"male": ("hi-IN-MadhurNeural", "hi"), "female": ("hi-IN-SwaraNeural", "hi")},
    "bn": {"male": ("bn-IN-BashkarNeural", "bn"), "female": ("bn-IN-TanishaaNeural", "bn")},
}
MAX_CHARACTERS = 6


class LessonError(ValueError):
    """Raised when a lesson file is invalid."""


@dataclass
class Character:
    name: str
    color: Tuple[int, int, int]
    voice: Optional[str] = None           # edge-tts voice name; None = default for the language and gender
    espeak_voice: Optional[str] = None    # espeak-ng voice; None = default for the language and gender
    pitch: Optional[int] = None           # espeak pitch, 0-99; None = by gender
    gender: str = "male"                  # "male" or "female", picks the default voice
    hair: Optional[str] = None            # none/short/long/bun/ponytail; None = by gender
    hair_color: Optional[Tuple[int, int, int]] = None
    kind: Optional[str] = None            # toon look only: boy, girl, teacher, uncle or kid (default by gender)
    rate: Optional[str] = None            # edge-tts speaking speed such as "-10%" (slower) or "+10%"
    skin: Optional[Tuple[int, int, int]] = None   # skin colour such as #e2b48c
    sprite: Optional[str] = None          # folder of your own artwork (see README); replaces the drawn character


@dataclass
class Scene:
    speaker: str
    text: str
    mood: str = "neutral"
    reaction: str = "neutral"             # how the other characters look
    board: Optional[Dict[str, Any]] = None
    pause: float = 0.5                    # silence after the line, seconds
    set_name: Optional[str] = None        # placeholder background: classroom, forest, street
    crowd: int = 0                        # children seen from behind along the bottom
    headline: Optional[dict] = None       # {"text": ..., "emoji": [...]} box on top
    label: Optional[dict] = None          # box near the bottom
    camera: str = "still"                 # still, zoomin or zoomout
    sfx: Optional[str] = None             # sound effect at the start of the line
    card: Optional[dict] = None           # big white card in the middle: {"text": ...}
    props: tuple = ()                     # school bags and books on the floor (toon look)
    layers: tuple = ()                    # scrolling pictures (see scenegraph.py)
    items: tuple = ()                     # moving pictures (see scenegraph.py)


@dataclass
class Lesson:
    title: str
    characters: List[Character]
    scenes: List[Scene]
    fps: int = 24
    width: int = 960
    height: int = 540
    tts: str = "edge"
    language: str = "en"                  # en, hi or bn
    subtitles: str = "bubble"             # bubble, caption (reel style), both or off
    colors: str = "fixed"                 # fixed = colours as written; random = new look each video
    seed: Optional[int] = None            # fix the random look so a re-render matches
    look: Optional[object] = None         # set while rendering (see theme.py)
    style: str = "classic"                # classic = shaded characters; toon = thick outlines, googly eyes, full body
    stage: str = "both"                   # both = everyone stays on screen; speaker = only who is talking
    base_dir: str = "."
    names: List[str] = field(default_factory=list)

    def hair_for(self, character: Character) -> str:
        return character.hair or ("long" if character.gender == "female" else "short")

    def resolved(self, character: Character) -> Character:
        """A copy of the character with every voice setting filled in for this lesson's language."""
        edge, espeak = LANGUAGES[self.language][character.gender]
        female = character.gender == "female"
        return replace(
            character,
            voice=character.voice or edge,
            espeak_voice=character.espeak_voice or f"{espeak}+{'f3' if female else 'm3'}",
            pitch=character.pitch if character.pitch is not None else (70 if female else 40),
        )

    @property
    def has_scene(self) -> bool:
        return any(s.set_name or s.layers or s.items for s in self.scenes)

    @property
    def has_boards(self) -> bool:
        return any(s.board for s in self.scenes)

    @property
    def portrait(self) -> bool:
        return self.height > self.width

    def set_orientation(self, orientation: str) -> None:
        """Switch between landscape and portrait, keeping the same pixel count."""
        if orientation not in ORIENTATIONS:
            raise LessonError(f"orientation must be one of {sorted(ORIENTATIONS)}, got {orientation!r}")
        long_side, short_side = max(self.width, self.height), min(self.width, self.height)
        self.width, self.height = (short_side, long_side) if orientation == "portrait" else (long_side, short_side)


def _color(value: Any, who: str) -> Tuple[int, int, int]:
    if isinstance(value, str) and len(value) == 7 and value.startswith("#"):
        try:
            return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]
        except ValueError:
            pass
    raise LessonError(f"{who}: color must look like '#c8463c', got {value!r}")


def _check_board(board: Any, where: str) -> Dict[str, Any]:
    if not isinstance(board, dict) or board.get("type") not in BOARD_TYPES:
        raise LessonError(f"{where}: board.type must be one of {sorted(BOARD_TYPES)}")
    kind = board["type"]
    required = {
        "points": ["items"],
        "code": ["code"],
        "table": ["file"],
        "chart": ["file", "x", "y"],
        "flow": ["steps"],
        "image": ["file"],
    }[kind]
    for key in required:
        if key not in board:
            raise LessonError(f"{where}: {kind} board needs '{key}'")
    if kind in ("points", "flow") and not (isinstance(board[required[0]], list) and board[required[0]]):
        raise LessonError(f"{where}: '{required[0]}' must be a non-empty list")
    return board


def parse_lesson(data: Dict[str, Any], base_dir: str = ".") -> Lesson:
    if not isinstance(data, dict):
        raise LessonError("lesson file must contain a JSON object")
    raw_chars = data.get("characters")
    if not isinstance(raw_chars, list) or not raw_chars:
        raise LessonError("'characters' must be a non-empty list")
    if len(raw_chars) > MAX_CHARACTERS:
        raise LessonError(f"at most {MAX_CHARACTERS} characters are supported, got {len(raw_chars)}")

    characters: List[Character] = []
    for i, c in enumerate(raw_chars):
        if not isinstance(c, dict) or not c.get("name"):
            raise LessonError(f"characters[{i}] needs a 'name'")
        name = str(c["name"])
        if any(x.name == name for x in characters):
            raise LessonError(f"duplicate character name {name!r}")
        gender = c.get("gender", "male" if i % 2 == 0 else "female")
        if gender not in ("male", "female"):
            raise LessonError(f"character {name}: gender must be 'male' or 'female', got {gender!r}")
        hair = c.get("hair")
        if hair is not None and hair not in HAIR_STYLES:
            raise LessonError(f"character {name}: hair must be one of {sorted(HAIR_STYLES)}, got {hair!r}")
        rate = c.get("rate")
        if rate is not None and not re.fullmatch(r"[+-]\d{1,3}%", str(rate)):
            raise LessonError(f"character {name}: rate must look like '-10%' or '+15%', got {rate!r}")
        kind = c.get("kind")
        if kind is not None and kind not in KINDS:
            raise LessonError(f"character {name}: kind must be one of {list(KINDS)}, got {kind!r}")
        characters.append(Character(
            name=name,
            color=_color(c.get("color", "#3c6ec8"), f"character {name}"),
            voice=c.get("voice"),
            espeak_voice=c.get("espeak_voice"),
            pitch=int(c["pitch"]) if c.get("pitch") is not None else None,
            gender=gender,
            hair=hair,
            kind=kind,
            hair_color=_color(c["hair_color"], f"character {name} hair_color") if c.get("hair_color") else None,
            skin=_color(c["skin"], f"character {name} skin") if c.get("skin") else None,
            sprite=c.get("sprite"),
            rate=rate,
        ))
    names = [c.name for c in characters]

    raw_scenes = data.get("scenes")
    if not isinstance(raw_scenes, list) or not raw_scenes:
        raise LessonError("'scenes' must be a non-empty list")
    scenes: List[Scene] = []
    for i, s in enumerate(raw_scenes):
        where = f"scenes[{i}]"
        if not isinstance(s, dict):
            raise LessonError(f"{where} must be an object")
        if s.get("speaker") not in names:
            raise LessonError(f"{where}: speaker {s.get('speaker')!r} is not a defined character")
        if not str(s.get("text", "")).strip():
            raise LessonError(f"{where}: 'text' is empty")
        mood, reaction = s.get("mood", "neutral"), s.get("reaction", "neutral")
        for label, m in (("mood", mood), ("reaction", reaction)):
            if m not in MOODS:
                raise LessonError(f"{where}: {label} {m!r} must be one of {sorted(MOODS)}")
        board = _check_board(s["board"], where) if s.get("board") else None
        pause = float(s.get("pause", 0.5))
        if pause < 0:
            raise LessonError(f"{where}: pause cannot be negative")
        set_name = s.get("set")
        if set_name is not None and set_name not in SETS:
            raise LessonError(f"{where}: scene set must be one of {list(SETS)}, got {set_name!r}")
        try:
            crowd = int(s.get("crowd", 0))
        except (TypeError, ValueError):
            raise LessonError(f"{where}: crowd must be a number")
        if not 0 <= crowd <= 12:
            raise LessonError(f"{where}: crowd must be 0 to 12, got {crowd}")
        camera = s.get("camera", "still")
        if camera not in CAMERAS:
            raise LessonError(f"{where}: camera must be one of {list(CAMERAS)}, got {camera!r}")
        sfx = s.get("sfx")
        if sfx is not None and sfx not in SFX_NAMES:
            raise LessonError(f"{where}: sfx must be one of {list(SFX_NAMES)}, got {sfx!r}")
        boxes = {}
        for key in ("headline", "label"):
            box = s.get(key)
            if box is None:
                continue
            if not isinstance(box, dict) or not str(box.get("text", "")).strip():
                raise LessonError(f"{where}: {key} needs text")
            emoji = list(box.get("emoji", []))
            bad = [e for e in emoji if e not in EMOJIS]
            if bad or len(emoji) > 8:
                raise LessonError(f"{where}: {key} emoji must be up to 8 of {list(EMOJIS)}, got {emoji}")
            colour = box.get("color", "white")
            if colour not in HEADLINE_COLORS:
                raise LessonError(f"{where}: {key} color must be one of {sorted(HEADLINE_COLORS)}, got {colour!r}")
            boxes[key] = {"text": str(box["text"]).strip(), "emoji": emoji, "color": colour}
        graph = {}
        for key, allowed in (("layers", LAYER_KEYS), ("items", ITEM_KEYS)):
            specs = list(s.get(key, ()))
            for spec in specs:
                if not isinstance(spec, dict) or not spec.get("file"):
                    raise LessonError(f"{where}: every entry of {key} needs a 'file'")
                bad = set(spec) - allowed - {"file"}
                if bad:
                    raise LessonError(f"{where}: unknown {key} option {sorted(bad)}")
            graph[key] = tuple(specs)
        card = s.get("card")
        if card is not None and (not isinstance(card, dict) or not str(card.get("text", "")).strip()):
            raise LessonError(f"{where}: card needs text")
        props = tuple(s.get("props", ()))
        bad_props = [p for p in props if p not in PROP_NAMES]
        if bad_props or len(props) > 8:
            raise LessonError(f"{where}: props must be up to 8 of {list(PROP_NAMES)}, got {list(props)}")
        scenes.append(Scene(s["speaker"], str(s["text"]).strip(), mood, reaction, board, pause, set_name, crowd,
                            boxes.get("headline"), boxes.get("label"), camera, sfx,
                            {"text": str(card["text"]).strip()} if card else None, props, graph["layers"], graph["items"]))

    language = str(data.get("language", "en"))
    if language not in LANGUAGES:
        raise LessonError(f"language must be one of {sorted(LANGUAGES)}, got {language!r}")
    subtitles = data.get("subtitles", "bubble")
    if subtitles not in SUBTITLES:
        raise LessonError(f"subtitles must be one of {sorted(SUBTITLES)}, got {subtitles!r}")
    colors = data.get("colors", "fixed")
    if colors not in COLOR_MODES:
        raise LessonError(f"colors must be one of {sorted(COLOR_MODES)}, got {colors!r}")
    try:
        seed = int(data["seed"]) if data.get("seed") is not None else None
    except (TypeError, ValueError):
        raise LessonError(f"seed must be a whole number, got {data.get('seed')!r}")
    style = data.get("style", "classic")
    if style not in STYLES:
        raise LessonError(f"style must be one of {list(STYLES)}, got {style!r}")
    stage = data.get("stage", "both")
    if stage not in STAGES:
        raise LessonError(f"stage must be one of {sorted(STAGES)}, got {stage!r}")
    tts = data.get("tts", "edge")
    if tts not in TTS_BACKENDS:
        raise LessonError(f"tts must be one of {sorted(TTS_BACKENDS)}, got {tts!r}")
    orientation = data.get("orientation", "landscape")
    if orientation not in ORIENTATIONS:
        raise LessonError(f"orientation must be one of {sorted(ORIENTATIONS)}, got {orientation!r}")
    try:
        fps = int(data.get("fps", 24))
        size = data.get("size", list(ORIENTATIONS[orientation]))
        size = [int(v) for v in size]
    except (TypeError, ValueError):
        raise LessonError("fps must be a number and size must be [width, height]")
    if fps < 1 or fps > 60 or len(size) != 2 or min(size) < 200:
        raise LessonError("fps must be 1-60 and size must be [width, height], at least 200 each")
    size = [v - v % 2 for v in size]            # video codecs need even pixel sizes

    return Lesson(
        title=str(data.get("title", "Lesson")), characters=characters, scenes=scenes,
        fps=fps, width=int(size[0]), height=int(size[1]), tts=tts,
        language=language, subtitles=subtitles, colors=colors, seed=seed, style=style, stage=stage, base_dir=base_dir, names=names,
    )


def load_lesson(path: str) -> Lesson:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise LessonError(f"{path} is not valid JSON: {exc}") from exc
    return parse_lesson(data, base_dir=os.path.dirname(os.path.abspath(path)))
