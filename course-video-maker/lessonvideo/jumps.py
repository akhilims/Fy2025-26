"""Find sudden jumps in a video: moments where the picture changes in one step instead of moving smoothly.

    python -m lessonvideo.jumps my_lesson.mp4                 # a list of times
    python -m lessonvideo.jumps my_lesson.mp4 --sheet frames  # also saves before/at/after pictures of each jump

A smooth scroll or zoom changes the picture a little in every frame. A cut, or a zoom or crop that changes in one step, changes
it a lot in a single frame. The tool compares every frame with the previous one and reports the frames that change much more
than the frames around them and only for a frame or two (a scroll or zoom changes many frames in a row). It cannot tell a zoom jump from a cut: look at the saved pictures for that.
"""
from __future__ import annotations

import argparse
import os
import statistics
import subprocess
import sys
from dataclasses import dataclass
from typing import List, Optional

from .audio import require_ffmpeg

W, H = 160, 90


@dataclass
class Jump:
    time: float       # seconds into the video
    diff: float       # average change of that frame (0 to 255)
    score: float      # how many times bigger than the frames around it


def frame_diffs(path: str, fps: float = 15.0) -> List[float]:
    """Average absolute change between each frame and the one before it, sampled at `fps` frames a second."""
    import numpy as np
    cmd = [require_ffmpeg(), "-loglevel", "error", "-i", path, "-vf", f"fps={fps},scale={W}:{H},format=gray",
           "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size, prev, diffs = W * H, None, []
    while True:
        raw = proc.stdout.read(size)
        if len(raw) < size:
            break
        frame = np.frombuffer(raw, dtype=np.uint8).astype(np.int16)
        if prev is not None:
            diffs.append(float(np.abs(frame - prev).mean()))
        prev = frame
    proc.stdout.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg could not read {path}")
    return diffs


def _run_length(diffs: List[float], i: int, level: float) -> int:
    """How many frames in a row, around frame i, change by at least `level`. A scroll or zoom is a long run, a cut is 1 or 2."""
    n, a, b = 1, i - 1, i + 1
    while a >= 0 and diffs[a] >= level:
        n, a = n + 1, a - 1
    while b < len(diffs) and diffs[b] >= level:
        n, b = n + 1, b + 1
    return n


def find_jumps(diffs: List[float], fps: float = 15.0, factor: float = 6.0, min_diff: float = 3.0) -> List[Jump]:
    """Frames whose change is at least `factor` times the typical change around them, and at least `min_diff` big."""
    window = max(2, int(fps))
    flagged = []
    for i, d in enumerate(diffs):
        around = diffs[max(0, i - window):i] + diffs[i + 1:i + 1 + window]
        typical = max(statistics.median(around) if around else 0.0, 0.5)
        if d >= min_diff and d / typical >= factor and _run_length(diffs, i, 0.25 * d) < 4:
            flagged.append(Jump(time=(i + 1) / fps, diff=d, score=d / typical))
    merged: List[Jump] = []
    for jump in flagged:                                # a jump that lasts two frames is still one jump
        if merged and jump.time - merged[-1].time <= 2.5 / fps:
            if jump.diff > merged[-1].diff:
                merged[-1] = jump
        else:
            merged.append(jump)
    return merged


def save_sheet(path: str, jump: Jump, out_dir: str, fps: float = 15.0) -> str:
    """Save one picture with the frame before the jump, at the jump and after it, side by side."""
    from PIL import Image
    ffmpeg = require_ffmpeg()
    os.makedirs(out_dir, exist_ok=True)
    frames = []
    for k, t in enumerate((max(0.0, jump.time - 1.5 / fps), jump.time, jump.time + 1.5 / fps)):
        tmp = os.path.join(out_dir, f"_f{k}.png")
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                        "-vf", "scale=480:-2", tmp], check=True)
        frames.append(Image.open(tmp).convert("RGB"))
        os.remove(tmp)
    sheet = Image.new("RGB", (sum(f.width for f in frames) + 20, max(f.height for f in frames)), "white")
    x = 0
    for f in frames:
        sheet.paste(f, (x, 0))
        x += f.width + 10
    name = os.path.join(out_dir, f"jump_{int(jump.time // 60):02d}m{jump.time % 60:05.2f}s.png")
    sheet.save(name)
    return name


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="lessonvideo.jumps", description=__doc__.splitlines()[0])
    p.add_argument("video")
    p.add_argument("--fps", type=float, default=15.0, help="frames a second to compare (default 15)")
    p.add_argument("--factor", type=float, default=6.0, help="how many times bigger than its surroundings counts as a jump")
    p.add_argument("--min-diff", type=float, default=3.0, help="smallest change (0-255) that can count as a jump")
    p.add_argument("--sheet", metavar="DIR", help="save before/at/after pictures of each jump in this folder")
    args = p.parse_args(argv)
    try:
        diffs = frame_diffs(args.video, args.fps)
        jumps = find_jumps(diffs, args.fps, args.factor, args.min_diff)
        if not jumps:
            print(f"No sudden jumps found in {len(diffs)} compared frames.")
            return 0
        print(f"{len(jumps)} sudden jump(s) in {len(diffs) / args.fps:.1f} seconds:")
        for j in jumps:
            line = f"  {int(j.time // 60):02d}:{j.time % 60:05.2f}  change {j.diff:5.1f}  ({j.score:.0f}x the frames around it)"
            if args.sheet:
                line += "  -> " + save_sheet(args.video, j, args.sheet, args.fps)
            print(line)
    except (RuntimeError, FileNotFoundError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
