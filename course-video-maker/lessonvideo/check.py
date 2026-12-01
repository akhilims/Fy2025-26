"""Check a lesson without making any audio or video: catches mistakes in seconds, with no Claude needed."""
from __future__ import annotations

import os
import subprocess
import sys
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

from .boards import fit_code, load_table
from .render import board_rect
from .schema import Lesson

WORDS_PER_SECOND = 2.6          # typical speaking speed of the voices


def check_lesson(lesson: Lesson) -> Tuple[List[str], Dict[str, float]]:
    """Return (problems, info). Problems are plain sentences; an empty list means the lesson is ready to render."""
    problems: List[str] = []
    seen = set()
    for i, scene in enumerate(lesson.scenes, 1):
        board = scene.board
        if not board or repr(sorted(board.items())) in seen:
            continue
        seen.add(repr(sorted(board.items())))
        kind = board["type"]
        if kind == "image":
            if not os.path.exists(os.path.join(lesson.base_dir, board["file"])):
                problems.append(f"scene {i}: image file {board['file']} not found")
        elif kind in ("table", "chart"):
            path = os.path.join(lesson.base_dir, board["file"])
            try:
                df = load_table(path)
            except Exception as exc:
                problems.append(f"scene {i}: cannot read {board['file']}: {exc}")
                continue
            wanted = [board[k] for k in ("x", "y", "highlight") if board.get(k)]
            missing = [c for c in wanted if c not in df.columns]
            if missing:
                problems.append(f"scene {i}: {board['file']} has no column {missing} (columns: {list(df.columns)})")
            elif kind == "chart" and board.get("kind") == "scatter":
                for c in (board["x"], board["y"]):
                    try:
                        df[c].astype(float)
                    except (TypeError, ValueError):
                        problems.append(f"scene {i}: scatter column {c!r} must be numbers")
        elif kind == "code":
            d = ImageDraw.Draw(Image.new("RGB", (lesson.width, lesson.height)))
            _, _, shown, fits, capacity, _ = fit_code(d, board, board_rect(lesson.width, lesson.height))
            if not fits:
                n = len(board["code"].rstrip("\n").split("\n"))
                problems.append(f"scene {i}: the code has {n} lines but the board holds about {capacity}. "
                                f"Split it over two @code blocks")
        if kind == "code" and board.get("run"):
            try:
                r = subprocess.run([sys.executable, "-I", "-c", board["code"]], capture_output=True, text=True, timeout=10)
            except subprocess.TimeoutExpired:
                problems.append(f"scene {i}: the code takes longer than 10 seconds to run")
                continue
            if r.returncode != 0:
                last = (r.stderr.strip().splitlines() or ["unknown error"])[-1]
                problems.append(f"scene {i}: the code fails when run: {last}")
    reported = set()
    for i, scene in enumerate(lesson.scenes, 1):                  # pictures used as layers or items must exist
        for spec in tuple(scene.layers) + tuple(scene.items):
            path = os.path.join(lesson.base_dir, spec["file"])
            if spec["file"] not in reported and not os.path.exists(path):
                reported.add(spec["file"])
                problems.append(f"scene {i}: picture {spec['file']} not found")
    words = sum(len(s.text.split()) for s in lesson.scenes)
    seconds = words / WORDS_PER_SECOND + sum(s.pause for s in lesson.scenes)
    return problems, {"scenes": len(lesson.scenes), "words": words, "seconds": round(seconds)}
