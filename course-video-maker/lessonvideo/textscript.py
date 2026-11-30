"""Plain-text lesson scripts, so a lesson can be written without any JSON.

    title: Python Lesson 1: Loops
    tts: edge
    character: Ravi | #c8463c | en-IN-PrabhatNeural | en-us+m3 | 40

    Ravi (worried): Today I must add one hundred bills!
    @points Bills to add | 120 | 250 | 80
    Mina (happy, others=worried): Python can do it for you.
    @code run Python loop
    total = 0
    @end
    @clear

A board stays on screen for the following lines until another board or @clear.
Lines starting with # are comments.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

from .schema import Lesson, LessonError, parse_lesson

_LINE = re.compile(r"^([^:@()|]+?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$")


def _split_bar(s: str) -> List[str]:
    return [p.strip() for p in s.split("|") if p.strip()]


def parse_script(text: str, base_dir: str = ".") -> Lesson:
    data: Dict[str, Any] = {"characters": [], "scenes": []}
    board: Optional[Dict[str, Any]] = None
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        i += 1
        where = f"line {i}"
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            head, _, rest = line[1:].partition(" ")
            rest = rest.strip()
            if head == "clear":
                board = None
            elif head == "points":
                parts = _split_bar(rest)
                if len(parts) < 2:
                    raise LessonError(f"{where}: @points needs 'title | item | item'")
                board = {"type": "points", "title": parts[0], "items": parts[1:]}
            elif head == "flow":
                parts = _split_bar(rest)
                if len(parts) < 2:
                    raise LessonError(f"{where}: @flow needs 'title | step | step'")
                board = {"type": "flow", "title": parts[0], "steps": parts[1:]}
            elif head == "table":
                words = rest.split()
                if not words:
                    raise LessonError(f"{where}: @table needs a file name")
                board = {"type": "table", "file": words[0]}
                for w in words[1:]:
                    if w.startswith("highlight="):
                        board["highlight"] = w.split("=", 1)[1]
                    else:
                        board["title"] = (board.get("title", "") + " " + w).strip()
            elif head == "chart":
                words = rest.split()
                if len(words) < 3:
                    raise LessonError(f"{where}: @chart needs 'file xcolumn ycolumn [bar|line|scatter] [title]'")
                board = {"type": "chart", "file": words[0], "x": words[1], "y": words[2]}
                extra = words[3:]
                if extra and extra[0] in ("bar", "line", "scatter", "pie", "hist"):
                    board["kind"] = extra.pop(0)
                if extra:
                    board["title"] = " ".join(extra)
            elif head == "image":
                words = rest.split()
                if not words:
                    raise LessonError(f"{where}: @image needs a file name")
                board = {"type": "image", "file": words[0]}
                if words[1:]:
                    board["title"] = " ".join(words[1:])
            elif head == "code":
                words = rest.split()
                run = bool(words) and words[0] == "run"
                title = " ".join(words[1:] if run else words)
                body = []
                while i < len(lines) and lines[i].strip() != "@end":
                    body.append(lines[i])
                    i += 1
                if i >= len(lines):
                    raise LessonError(f"{where}: @code has no matching @end")
                i += 1
                board = {"type": "code", "code": "\n".join(body), "run": run}
                if title:
                    board["title"] = title
            else:
                raise LessonError(f"{where}: unknown directive @{head}")
            continue
        m = re.match(r"^(title|tts|language|fps|size|orientation|subtitles|stage|colors|seed)\s*:\s*(.+)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if key == "size":
                try:
                    data["size"] = [int(x) for x in re.split(r"[x, ]+", val)]
                except ValueError:
                    raise LessonError(f"{where}: size must look like 960x540")
            elif key == "fps":
                data["fps"] = int(val)
            else:
                data[key] = val
            continue
        if line.startswith("character:"):
            parts = [p.strip() for p in line[len("character:"):].split("|")]
            c: Dict[str, Any] = {"name": parts[0]}
            keys = ["color", "voice", "espeak_voice", "pitch", "gender", "hair", "hair_color", "sprite", "rate", "skin"]
            for key, val in zip(keys, parts[1:]):
                if val:
                    c[key] = int(val) if key == "pitch" else val
            data["characters"].append(c)
            continue
        m = _LINE.match(line)
        if not m:
            raise LessonError(f"{where}: cannot understand {line!r}. Expected 'Name (mood): text'")
        name, opts, text_line = m.group(1).strip(), m.group(2) or "", m.group(3).strip()
        scene: Dict[str, Any] = {"speaker": name, "text": text_line}
        for opt in [o.strip() for o in opts.split(",") if o.strip()]:
            if opt.startswith("others="):
                scene["reaction"] = opt.split("=", 1)[1]
            elif opt.startswith("pause="):
                scene["pause"] = float(opt.split("=", 1)[1])
            else:
                scene["mood"] = opt
        if board:
            scene["board"] = dict(board)
        data["scenes"].append(scene)
    return parse_lesson(data, base_dir=base_dir)


def load_script(path: str) -> Lesson:
    with open(path, encoding="utf-8") as fh:
        return parse_script(fh.read(), base_dir=os.path.dirname(os.path.abspath(path)))
