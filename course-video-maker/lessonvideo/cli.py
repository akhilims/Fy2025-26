from __future__ import annotations

import argparse
import os
import sys

from .check import check_lesson
from .render import render_lesson
from .schema import LANGUAGES, LessonError, load_lesson
from .textscript import load_script
from .tts import TTSError, get_backend


def _load(path: str):
    return load_lesson(path) if path.lower().endswith(".json") else load_script(path)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lessonvideo", description="Make narrated 2D lesson videos from text scripts.")
    p.add_argument("lessons", nargs="+", help="one or more lesson scripts (.txt) or .json files")
    p.add_argument("-o", "--output", help="output video when making one lesson (default: <script name>.mp4)")
    p.add_argument("-d", "--out-dir", default=".", help="folder for the videos when making several (default: here)")
    p.add_argument("--check", action="store_true", help="only check the lessons (data files, code, length); make nothing")
    p.add_argument("--tts", choices=["edge", "gtts", "espeak"], help="override the voice engine in the lesson file")
    p.add_argument("--language", choices=sorted(LANGUAGES), help="en, hi or bn. Overrides the lesson file")
    p.add_argument("--orientation", choices=["landscape", "portrait"],
                   help="landscape 16:9 (YouTube) or portrait 9:16 (Shorts, Reels). Overrides the lesson file")
    p.add_argument("--seed", type=int, help="fix the random look (use the number printed when it was made)")
    p.add_argument("--hd", action="store_true", help="export at 1080x1920 (portrait) or 1920x1080 (landscape)")
    p.add_argument("--keep-audio", metavar="DIR", help="also keep the per-line audio files (one lesson only)")
    args = p.parse_args(argv)
    if args.output and len(args.lessons) > 1:
        print("Error: -o works with one lesson. Use --out-dir for several.", file=sys.stderr)
        return 1
    failed = 0
    for path in args.lessons:
        try:
            lesson = _load(path)
            if args.orientation:
                lesson.set_orientation(args.orientation)
            if args.language:
                lesson.language = args.language
            if args.tts:
                lesson.tts = args.tts
            if args.seed is not None:
                lesson.seed = args.seed
                lesson.colors = "random"
            problems, info = check_lesson(lesson)
            for problem in problems:
                print(f"{path}: {problem}", file=sys.stderr)
            if problems:
                failed += 1
                continue
            print(f"{path}: OK, {info['scenes']} scenes, {info['words']} words, about {info['seconds']} seconds")
            if args.check:
                continue
            out = args.output or os.path.join(args.out_dir, os.path.splitext(os.path.basename(path))[0] + ".mp4")
            render_lesson(lesson, out, get_backend(lesson.tts, lesson.language), work_dir=args.keep_audio, hd=args.hd)
            print(f"Done: {out}")
        except (LessonError, TTSError, FileNotFoundError, RuntimeError) as exc:
            print(f"{path}: Error: {exc}", file=sys.stderr)
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
