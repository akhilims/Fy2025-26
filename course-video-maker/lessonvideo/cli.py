from __future__ import annotations

import argparse
import sys

from .render import render_lesson
from .schema import LANGUAGES, LessonError, load_lesson
from .textscript import load_script
from .tts import TTSError, get_backend


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lessonvideo", description="Make a narrated 2D lesson video from a JSON file.")
    p.add_argument("lesson", help="lesson script (.txt) or .json file")
    p.add_argument("-o", "--output", default="lesson.mp4", help="output video (default: lesson.mp4)")
    p.add_argument("--tts", choices=["edge", "gtts", "espeak"], help="override the voice engine in the lesson file")
    p.add_argument("--language", choices=sorted(LANGUAGES), help="en, hi (Hindi) or bn (Bengali). Overrides the lesson file")
    p.add_argument("--orientation", choices=["landscape", "portrait"],
                   help="landscape 16:9 (YouTube) or portrait 9:16 (Shorts, Reels). Overrides the lesson file")
    p.add_argument("--keep-audio", metavar="DIR", help="also keep the per-line audio files in this folder")
    args = p.parse_args(argv)
    try:
        lesson = load_lesson(args.lesson) if args.lesson.lower().endswith(".json") else load_script(args.lesson)
        if args.orientation:
            lesson.set_orientation(args.orientation)
        if args.language:
            lesson.language = args.language
        if args.tts:
            lesson.tts = args.tts
        backend = get_backend(lesson.tts, lesson.language)
        out = render_lesson(lesson, args.output, backend, work_dir=args.keep_audio)
    except (LessonError, TTSError, FileNotFoundError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Done: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
