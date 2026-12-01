"""Glue videos together: an animated story intro in front of your screen recording (and an optional outro).

    python -m lessonvideo.join intro.mp4 my_recording.mp4 -o lesson.mp4
Everything is matched to the LAST video (your recording): same size, frame rate and sound format. Videos with a
different shape are shrunk to fit with bars; a video without sound gets silence.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from typing import List, Optional, Tuple

from .audio import require_ffmpeg


def probe(path: str) -> dict:
    """Size, frame rate, duration and whether there is sound, read with ffprobe."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"cannot read {path}: {out.stderr.strip() or 'not a video file'}")
    info = json.loads(out.stdout)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if video is None:
        raise RuntimeError(f"{path} has no video")
    num, _, den = video.get("avg_frame_rate", "30/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    return {"width": int(video["width"]), "height": int(video["height"]), "fps": round(fps, 3) or 30.0,
            "duration": float(info["format"].get("duration", 0)),
            "audio": any(s["codec_type"] == "audio" for s in info["streams"])}


def build_command(paths: List[str], out_path: str, size: Optional[Tuple[int, int]] = None,
                  fps: Optional[float] = None) -> List[str]:
    """The ffmpeg command that joins the videos. Pure function, easy to test."""
    infos = [probe(p) for p in paths]
    w, h = size or (infos[-1]["width"], infos[-1]["height"])
    w, h = w - w % 2, h - h % 2
    rate = fps or infos[-1]["fps"]
    cmd = [require_ffmpeg(), "-y", "-loglevel", "error"]
    for p in paths:
        cmd += ["-i", p]
    silent_index = {}
    for i, info in enumerate(infos):
        if not info["audio"]:                                  # silence the length of that video
            silent_index[i] = len(paths) + len(silent_index)
            cmd += ["-f", "lavfi", "-t", f"{info['duration']:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
    parts, labels = [], ""
    for i in range(len(paths)):
        parts.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
                     f"setsar=1,fps={rate},format=yuv420p[v{i}]")
        src = f"{silent_index[i]}:a" if i in silent_index else f"{i}:a"
        parts.append(f"[{src}]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
        labels += f"[v{i}][a{i}]"
    parts.append(f"{labels}concat=n={len(paths)}:v=1:a=1[v][a]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18",
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out_path]
    return cmd


def join_videos(paths: List[str], out_path: str, size: Optional[Tuple[int, int]] = None,
                fps: Optional[float] = None) -> str:
    if len(paths) < 2:
        raise RuntimeError("give at least two videos to join")
    result = subprocess.run(build_command(paths, out_path, size, fps), capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg could not join the videos: {result.stderr.strip()}")
    return out_path


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lessonvideo.join", description=__doc__.splitlines()[0])
    p.add_argument("videos", nargs="+", help="videos in order: intro, recording, (outro)")
    p.add_argument("-o", "--output", default="joined.mp4")
    p.add_argument("--size", help="output size such as 1920x1080 (default: size of the last video)")
    p.add_argument("--fps", type=float, help="output frame rate (default: that of the last video)")
    args = p.parse_args(argv)
    try:
        size = tuple(int(v) for v in args.size.lower().split("x")) if args.size else None
        join_videos(args.videos, args.output, size, args.fps)  # type: ignore[arg-type]
    except (RuntimeError, ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Done: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
