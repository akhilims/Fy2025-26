"""Blackboard content: points, code (optionally really run), tables, charts, flow diagrams."""
from __future__ import annotations

import math
import os
import subprocess
import sys
from functools import lru_cache
from typing import Any, Dict, Tuple

from PIL import Image, ImageDraw, ImageFont

CHALK = (235, 235, 225)
GOLD = (255, 220, 120)
GREEN = (120, 255, 160)
BOARD_BG = (28, 70, 52)
FRAME = (120, 80, 40)

_SANS = ["DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "segoeui.ttf", "Helvetica.ttc", "LiberationSans-Regular.ttf"]
_MONO = ["DejaVuSansMono.ttf", "consola.ttf", "Menlo.ttc", "Courier New.ttf", "LiberationMono-Regular.ttf"]


# Fonts that can draw Hindi (Devanagari) and Bengali, tried first when the lesson is in that language.
_SCRIPT_FONTS = {
    "hi": ["NotoSansDevanagari-Regular.ttf", "NotoSansDevanagariUI-Regular.ttf", "Nirmala.ttf", "mangal.ttf",
           "FreeSans.ttf", "Lohit-Devanagari.ttf", "Kohinoor.ttc", "DevanagariMT.ttc"],
    "bn": ["NotoSansBengali-Regular.ttf", "NotoSansBengaliUI-Regular.ttf", "Nirmala.ttf", "vrinda.ttf",
           "FreeSerif.ttf", "Lohit-Bengali.ttf", "Bangla MN.ttc"],
}
_language = "en"


def set_language(language: str) -> None:
    """Choose fonts that can show this language's script. Call once before drawing."""
    global _language
    _language = language
    font.cache_clear()
    if language in _SCRIPT_FONTS and not has_script_font(language):
        raise RuntimeError(
            f"No font for language {language!r} was found. Install one (for Hindi: Noto Sans Devanagari, "
            f"Windows already has Nirmala UI) and try again."
        )


def has_script_font(language: str) -> bool:
    for name in _SCRIPT_FONTS.get(language, []):
        try:
            ImageFont.truetype(name, 12)
            return True
        except OSError:
            continue
    return False


@lru_cache(maxsize=None)
def font(size: int, mono: bool = False) -> ImageFont.ImageFont:
    names = (_MONO if mono else _SCRIPT_FONTS.get(_language, []) + _SANS)
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


Rect = Tuple[int, int, int, int]


def _title(d: ImageDraw.ImageDraw, rect: Rect, board: Dict[str, Any], default: str = "") -> int:
    text = board.get("title", default)
    if text:
        d.text((rect[0] + 20, rect[1] + 12), text, font=font(24), fill=GOLD)
        return rect[1] + 54
    return rect[1] + 20


def draw_board(im: Image.Image, board: Dict[str, Any], progress: float, rect: Rect, base_dir: str) -> None:
    """Draw one board onto `im`. progress goes 0..1 over the scene and drives the reveal."""
    d = ImageDraw.Draw(im)
    d.rectangle(rect, fill=BOARD_BG, outline=FRAME, width=8)
    progress = max(0.0, min(1.0, progress))
    {"points": _points, "code": _code, "table": _table, "chart": _chart, "flow": _flow}[board["type"]](
        im, d, board, progress, rect, base_dir)


def _points(im, d, board, progress, rect, base_dir):
    y = _title(d, rect, board)
    items = board["items"]
    shown = min(len(items), int(progress * len(items) * 1.25) + 1)
    step = min(52, (rect[3] - y - 20) // max(1, len(items)))
    for i in range(shown):
        d.text((rect[0] + 30, y + i * step), "• " + str(items[i]), font=font(24), fill=CHALK)


def run_code(code: str, timeout: float = 10.0) -> str:
    """Run the lesson's own code and return what it prints (trusted input: it is your own lesson)."""
    try:
        r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "(timed out)"
    out = (r.stdout + r.stderr).strip()
    return out if out else "(no output)"


@lru_cache(maxsize=64)
def _cached_run(code: str) -> str:
    return run_code(code)


def _code(im, d, board, progress, rect, base_dir):
    y = _title(d, rect, board, "Python")
    code = board["code"].rstrip("\n")
    typed = int(len(code) * min(1.0, progress * 1.6))
    d.multiline_text((rect[0] + 20, y), code[:typed], font=font(24, True), fill=CHALK, spacing=8)
    if board.get("run") and progress > 0.75:
        out = _cached_run(code)
        d.text((rect[2] - 20, rect[3] - 18), "Output: " + out.replace("\n", " | ")[:60], font=font(22),
               fill=GREEN, anchor="rd")


@lru_cache(maxsize=16)
def load_table(path: str):
    import pandas as pd
    if not os.path.exists(path):
        raise FileNotFoundError(f"data file not found: {path}")
    return pd.read_excel(path) if path.lower().endswith((".xlsx", ".xls")) else pd.read_csv(path)


def _table(im, d, board, progress, rect, base_dir):
    df = load_table(os.path.join(base_dir, board["file"]))
    cols = list(df.columns)[: int(board.get("max_cols", 6))]
    max_rows = int(board.get("max_rows", 8))
    y = _title(d, rect, board)
    col_w = (rect[2] - rect[0] - 40) // max(1, len(cols))
    row_h = 30
    highlight = board.get("highlight")
    shown = min(max_rows, len(df), int(math.ceil(progress * 1.3 * min(max_rows, len(df)))))
    x0 = rect[0] + 20
    for ci, c in enumerate(cols):
        if c == highlight:
            d.rectangle([x0 + ci * col_w, y - 4, x0 + (ci + 1) * col_w - 4, y + row_h * (shown + 1)], fill=(70, 100, 40))
        d.text((x0 + ci * col_w + 6, y), str(c)[:14], font=font(20), fill=GOLD)
    d.line([x0, y + 26, rect[2] - 20, y + 26], fill=CHALK, width=1)
    for ri in range(shown):
        for ci, c in enumerate(cols):
            d.text((x0 + ci * col_w + 6, y + row_h * (ri + 1)), str(df.iloc[ri][c])[:14], font=font(20), fill=CHALK)


def correlation(path: str, x: str, y: str) -> float:
    """Pearson correlation r between two columns of a data file."""
    df = load_table(path)
    return float(df[x].astype(float).corr(df[y].astype(float)))


@lru_cache(maxsize=256)
def _chart_image(path: str, x: str, y: str, kind: str, points: int, size: Tuple[int, int]) -> Image.Image:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    df = load_table(path)
    fig = plt.figure(figsize=(size[0] / 100, size[1] / 100), dpi=100, facecolor="none")
    ax = fig.add_subplot(111)
    ax.set_facecolor("none")
    if kind == "scatter":
        fx, fy = df[x].astype(float).tolist(), df[y].astype(float).tolist()
        ax.scatter(fx[:points], fy[:points], s=80, color="#ffdc78", edgecolors="#1c4634", zorder=3)
        pad_x, pad_y = (max(fx) - min(fx)) * 0.08 or 1, (max(fy) - min(fy)) * 0.12 or 1
        ax.set_xlim(min(fx) - pad_x, max(fx) + pad_x)
        ax.set_ylim(min(fy) - pad_y, max(fy) + pad_y)
        if points >= len(fx):          # all dots are in: show the trend line and r
            import numpy as np
            slope, intercept = np.polyfit(fx, fy, 1)
            ends = [min(fx), max(fx)]
            ax.plot(ends, [slope * v + intercept for v in ends], color="#78ffa0", linewidth=3, zorder=2)
            ax.text(0.04, 0.95, f"r = {correlation(path, x, y):+.2f}", transform=ax.transAxes, color="#78ffa0",
                    fontsize=22, fontweight="bold", va="top")
        ax.set_xlabel(x.replace("_", " "), color="#ebebe1", fontsize=13)
        ax.set_ylabel(y.replace("_", " "), color="#ebebe1", fontsize=13)
    else:
        xs, ys = df[x].astype(str).tolist()[:points], df[y].tolist()[:points]
        full = df[y].tolist()
        ax.set_ylim(0, max(full) * 1.15 if full else 1)
        if kind == "line":
            ax.plot(xs, ys, color="#ffdc78", marker="o", linewidth=3)
            ax.set_xlim(-0.5, max(0, len(df) - 1) + 0.5)
        else:
            ax.bar(xs, ys, color="#ffdc78")
            ax.set_xlim(-0.6, len(df) - 0.4)
        ax.set_xticks(range(len(df)))
        ax.set_xticklabels(df[x].astype(str).tolist(), rotation=0)
    for spine in ax.spines.values():
        spine.set_color("#ebebe1")
    ax.tick_params(colors="#ebebe1", labelsize=11)
    fig.tight_layout()
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba()), "raw", "RGBA", 0, 1)
    plt.close(fig)
    return img.copy()


def _chart(im, d, board, progress, rect, base_dir):
    path = os.path.join(base_dir, board["file"])
    n = len(load_table(path))
    y0 = _title(d, rect, board)
    size = (rect[2] - rect[0] - 30, rect[3] - y0 - 10)
    k = max(1, min(n, int(math.ceil(progress * 1.3 * n))))
    img = _chart_image(path, board["x"], board["y"], board.get("kind", "bar"), k, size)
    im.paste(img, (rect[0] + 15, y0), img)


def _flow(im, d, board, progress, rect, base_dir):
    y0 = _title(d, rect, board)
    steps = [str(s) for s in board["steps"]]
    per_row = 3
    rows = math.ceil(len(steps) / per_row)
    cell_w = (rect[2] - rect[0] - 40) // per_row
    cell_h = max(60, (rect[3] - y0 - 20) // rows)
    shown = min(len(steps), int(progress * len(steps) * 1.25) + 1)
    centres = []
    for i in range(len(steps)):
        r, c = divmod(i, per_row)
        cx = rect[0] + 20 + cell_w * c + cell_w // 2
        cy = y0 + cell_h * r + cell_h // 2
        centres.append((cx, cy))
    for i in range(shown):
        cx, cy = centres[i]
        bw, bh = cell_w - 36, min(54, cell_h - 24)
        d.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], 10, outline=CHALK, width=2)
        text = steps[i] if d.textlength(steps[i], font=font(18)) < bw - 10 else steps[i][: max(3, (bw - 10) // 11)] + ".."
        d.text((cx, cy), text, font=font(18), fill=CHALK, anchor="mm")
        if i > 0:
            px, py = centres[i - 1]
            if py == cy:
                d.line([px + bw // 2, py, cx - bw // 2 - 8, cy], fill=GOLD, width=3)
                d.polygon([(cx - bw // 2, cy), (cx - bw // 2 - 10, cy - 6), (cx - bw // 2 - 10, cy + 6)], fill=GOLD)
            else:
                d.line([px, py + bh // 2, cx, cy - bh // 2 - 8], fill=GOLD, width=3)
                d.polygon([(cx, cy - bh // 2), (cx - 6, cy - bh // 2 - 10), (cx + 6, cy - bh // 2 - 10)], fill=GOLD)
