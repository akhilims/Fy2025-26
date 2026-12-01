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


def set_theme(board, frame) -> None:
    """Blackboard and frame colours for the video being drawn."""
    global BOARD_BG, FRAME
    BOARD_BG, FRAME = tuple(board), tuple(frame)
    _chart_image.cache_clear()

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


_BOLD = ["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf", "segoeuib.ttf"]


@lru_cache(maxsize=None)
def font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.ImageFont:
    names = (_MONO if mono else (_BOLD if bold else []) + _SCRIPT_FONTS.get(_language, []) + _SANS)
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


Rect = Tuple[int, int, int, int]


def fit_font(d: ImageDraw.ImageDraw, texts, max_w: float, size: int, minimum: int = 12, mono: bool = False):
    """Largest font (not above `size`) at which every text fits in max_w."""
    while size > minimum:
        f = font(size, mono)
        if max(d.textlength(t, font=f) for t in texts) <= max_w:
            return f, size
        size -= 1
    return font(minimum, mono), minimum


def wrap(d: ImageDraw.ImageDraw, text: str, f, max_w: float):
    """Split text into lines no wider than max_w. A single word wider than max_w is broken by letters."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip() if cur else word
        if d.textlength(trial, font=f) <= max_w:
            cur = trial
            continue
        if cur:
            lines.append(cur)
        cur = ""
        while d.textlength(word, font=f) > max_w and len(word) > 1:      # very long word: break it
            k = len(word)
            while k > 1 and d.textlength(word[:k], font=f) > max_w:
                k -= 1
            lines.append(word[:k])
            word = word[k:]
        cur = word
    if cur or not lines:
        lines.append(cur)
    return lines


def _ellipsize(d, text: str, f, max_w: float) -> str:
    while len(text) > 1 and d.textlength(text + "…", font=f) > max_w:
        text = text[:-1]
    return text.rstrip() + "…"


def _title(d: ImageDraw.ImageDraw, rect: Rect, board: Dict[str, Any], default: str = "") -> int:
    """Draw the board title (shrunk, then wrapped to two lines if needed). Returns the y where content starts."""
    text = board.get("title", default)
    if not text:
        return rect[1] + 20
    max_w = rect[2] - rect[0] - 40
    f, size = fit_font(d, [text], max_w, 24, 14)
    lines = wrap(d, text, f, max_w)
    if len(lines) > 2:
        lines = [lines[0], _ellipsize(d, " ".join(lines[1:]), f, max_w)]
    step = int(size * 1.25)
    for i, line in enumerate(lines):
        d.text((rect[0] + 20, rect[1] + 12 + i * step), line, font=f, fill=GOLD)
    return rect[1] + 30 + size + (len(lines) - 1) * step


def draw_board(im: Image.Image, board: Dict[str, Any], progress: float, rect: Rect, base_dir: str) -> None:
    """Draw one board onto `im`. progress goes 0..1 over the scene and drives the reveal."""
    d = ImageDraw.Draw(im)
    d.rectangle(rect, fill=BOARD_BG, outline=FRAME, width=8)
    progress = max(0.0, min(1.0, progress))
    {"points": _points, "code": _code, "table": _table, "chart": _chart, "flow": _flow,
     "image": _image}[board["type"]](
        im, d, board, progress, rect, base_dir)


def _points(im, d, board, progress, rect, base_dir):
    y = _title(d, rect, board)
    items = [str(i) for i in board["items"]]
    max_w = rect[2] - rect[0] - 70
    avail = rect[3] - y - 16
    size = 24
    while True:                                  # shrink until every wrapped item fits the board
        f = font(size)
        wrapped = [wrap(d, it, f, max_w) for it in items]
        line_h = int(size * 1.25)
        need = sum(len(w) * line_h + int(size * 0.5) for w in wrapped)
        if need <= avail or size <= 14:
            break
        size -= 1
    shown = min(len(items), int(progress * len(items) * 1.25) + 1)
    for i in range(shown):
        for j, line in enumerate(wrapped[i]):
            d.text((rect[0] + 30 + (0 if j == 0 else 22), y), ("\u2022 " if j == 0 else "") + line, font=f, fill=CHALK)
            y += line_h
        y += int(size * 0.5)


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


def _chunk(d, lines, f, max_w: float):
    """Break lines that are too wide into pieces; continuation pieces are indented by two spaces."""
    out = []
    for line in lines:
        if d.textlength(line, font=f) <= max_w:
            out.append(line)
            continue
        cur = ""
        for ch in line:
            if cur and d.textlength(cur + ch, font=f) > max_w:
                out.append(cur)
                cur = "  " + ch
            else:
                cur += ch
        out.append(cur)
    return out


def fit_code(d, board, rect):
    """Choose font size and lines so the code fits the board.

    Returns (font, line_height, lines, fits, capacity, y). `fits` is False when there are more lines than the board
    can hold even at the smallest font; the lines are then cut and end with an ellipsis (the check warns about it).
    """
    y = _title(d, rect, board, "Python")
    src_lines = board["code"].rstrip("\n").expandtabs(4).split("\n")
    max_w = rect[2] - rect[0] - 40
    room = rect[3] - y - (40 if board.get("run") else 12)
    f, line_h, lines = font(11, True), int(11 * 1.35), src_lines
    for size in range(26, 10, -1):               # first shrink; only when that is not enough, wrap long lines
        f, line_h = font(size, True), int(size * 1.35)
        if size > 13:
            if max(d.textlength(l, font=f) for l in src_lines) > max_w:
                continue
            lines = src_lines
        else:
            lines = _chunk(d, src_lines, f, max_w)
        if len(lines) * line_h <= room:
            break
    capacity = max(1, room // line_h)
    fits = len(lines) <= capacity
    if not fits and capacity >= 2:
        lines = lines[: capacity - 1] + ["…"]
    return f, line_h, lines, fits, capacity, y


def _code(im, d, board, progress, rect, base_dir):
    f, line_h, lines, _, _, y = fit_code(d, board, rect)
    out = _cached_run(board["code"].rstrip("\n")) if board.get("run") else ""
    out_line = "Output: " + out.replace("\n", " | ") if out else ""
    max_w = rect[2] - rect[0] - 40
    text = "\n".join(lines)
    typed = int(len(text) * min(1.0, progress * 1.6))
    for i, line in enumerate(text[:typed].split("\n")):
        d.text((rect[0] + 20, y + i * line_h), line, font=f, fill=CHALK)
    if out_line and progress > 0.75:
        of, _ = fit_font(d, [out_line], max_w, 22, 12)
        shown_out = out_line if d.textlength(out_line, font=of) <= max_w else _ellipsize(d, out_line, of, max_w)
        d.text((rect[0] + 20, rect[3] - 14), shown_out, font=of, fill=GREEN, anchor="ld")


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
    highlight = board.get("highlight")
    cells = [str(c) for c in cols] + [str(v) for c in cols for v in df[c].head(max_rows).tolist()]
    f, size = fit_font(d, cells, col_w - 12, 20, 11)
    lh = int(size * 1.2)

    def cell_lines(text):                         # wrap a cell; more than 3 lines ends with an ellipsis
        ls = wrap(d, text, f, col_w - 12)
        return ls if len(ls) <= 3 else ls[:2] + [_ellipsize(d, " ".join(ls[2:]), f, col_w - 12)]

    header = [cell_lines(str(c)) for c in cols]
    head_h = max(len(h) for h in header) * lh + 8
    want = min(max_rows, len(df), int(math.ceil(progress * 1.3 * min(max_rows, len(df)))))
    rows, heights = [], []
    for r in range(want):
        row = [cell_lines(str(df.iloc[r][c])) for c in cols]
        h = max(len(c) for c in row) * lh + 8
        if y + head_h + sum(heights) + h > rect[3] - 10:         # no room left on the board
            break
        rows.append(row)
        heights.append(h)
    x0 = rect[0] + 20
    if highlight in cols:
        ci = cols.index(highlight)
        d.rectangle([x0 + ci * col_w, y - 4, x0 + (ci + 1) * col_w - 4, y + head_h + sum(heights)], fill=(70, 100, 40))
    for ci, lines in enumerate(header):
        for k, line in enumerate(lines):
            d.text((x0 + ci * col_w + 6, y + k * lh), line, font=f, fill=GOLD)
    d.line([x0, y + head_h - 4, rect[2] - 20, y + head_h - 4], fill=CHALK, width=1)
    ry = y + head_h
    for row, h in zip(rows, heights):
        for ci, lines in enumerate(row):
            for k, line in enumerate(lines):
                d.text((x0 + ci * col_w + 6, ry + k * lh), line, font=f, fill=CHALK)
        ry += h


@lru_cache(maxsize=16)
def _load_image(path: str) -> Image.Image:
    if not os.path.exists(path):
        raise FileNotFoundError(f"image file not found: {path}")
    return Image.open(path).convert("RGBA")


def _image(im, d, board, progress, rect, base_dir):
    """A picture (diagram, photo, screenshot) shown to fit the board, never stretched."""
    y0 = _title(d, rect, board)
    img = _load_image(os.path.join(base_dir, board["file"]))
    box_w, box_h = rect[2] - rect[0] - 30, rect[3] - y0 - 12
    scale = min(box_w / img.width, box_h / img.height, 2.0)
    img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))))
    im.paste(img, (rect[0] + 15 + (box_w - img.width) // 2, y0 + (box_h - img.height) // 2), img)


def _hex(c) -> str:
    return "#%02x%02x%02x" % tuple(c)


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
        ax.scatter(fx[:points], fy[:points], s=80, color="#ffdc78", edgecolors=_hex(BOARD_BG), zorder=3)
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
    elif kind == "pie":
        palette = ["#ffdc78", "#78ffa0", "#78c8ff", "#ff9a78", "#d9a0ff", "#ffa0c8", "#c8e66e", "#a0e6e6"]
        ax.pie(df[y].astype(float).tolist(), labels=df[x].astype(str).tolist(), colors=palette, autopct="%1.0f%%",
               textprops={"color": "#ebebe1", "fontsize": 12}, wedgeprops={"edgecolor": _hex(BOARD_BG), "linewidth": 2})
        ax.set_aspect("equal")
    elif kind == "hist":
        ax.hist(df[x].astype(float).tolist(), bins=8, color="#ffdc78", edgecolor=_hex(BOARD_BG))
        ax.set_xlabel(x.replace("_", " "), color="#ebebe1", fontsize=13)
        ax.set_ylabel("count", color="#ebebe1", fontsize=13)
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
        spine.set_color("#ebebe1" if kind != "pie" else "none")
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
    k = n if board.get("kind") in ("pie", "hist") else max(1, min(n, int(math.ceil(progress * 1.3 * n))))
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
        bw, bh = cell_w - 36, min(70, cell_h - 24)
        d.rounded_rectangle([cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2], 10, outline=CHALK, width=2)
        size = 18
        while True:
            ff = font(size)
            tl = wrap(d, steps[i], ff, bw - 14)
            if len(tl) * int(size * 1.2) <= bh - 6 or size <= 11:
                break
            size -= 1
        for k, tline in enumerate(tl):
            d.text((cx, cy + (k - (len(tl) - 1) / 2) * int(size * 1.2)), tline, font=ff, fill=CHALK, anchor="mm")
        if i > 0:
            px, py = centres[i - 1]
            if py == cy:
                d.line([px + bw // 2, py, cx - bw // 2 - 8, cy], fill=GOLD, width=3)
                d.polygon([(cx - bw // 2, cy), (cx - bw // 2 - 10, cy - 6), (cx - bw // 2 - 10, cy + 6)], fill=GOLD)
            else:
                d.line([px, py + bh // 2, cx, cy - bh // 2 - 8], fill=GOLD, width=3)
                d.polygon([(cx, cy - bh // 2), (cx - 6, cy - bh // 2 - 10), (cx + 6, cy - bh // 2 - 10)], fill=GOLD)
