"""Make a short sample of each candidate voice so you can listen and pick your favourites.

    python -m lessonvideo.voicetest                 # samples into ./voice_samples
    python -m lessonvideo.voicetest "Your own sentence" -o samples
Then put the winners in the script: character: Aman | #3c6ec8 | en-US-AndrewMultilingualNeural
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from typing import Callable, Dict, List

CANDIDATES: Dict[str, List[str]] = {
    "male": ["en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural", "en-US-GuyNeural",
             "en-IN-PrabhatNeural", "en-GB-RyanNeural"],
    "female": ["en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural", "en-US-JennyNeural",
               "en-IN-NeerjaNeural", "en-GB-SoniaNeural"],
}
DEFAULT_TEXT = "Hi, I am your teacher. Correlation tells us how two things move together. Let us look at an example."


def make_samples(text: str, out_dir: str, voices: List[str], synth: Callable[[str, str, str], None],
                 log=print) -> List[str]:
    """Write one sample per voice. A voice that fails is reported and skipped. Returns the files made."""
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for voice in voices:
        path = os.path.join(out_dir, f"{voice}.mp3")
        try:
            synth(text, voice, path)
        except Exception as exc:
            log(f"  skipped {voice}: {exc}")
            continue
        log(f"  made {path}")
        made.append(path)
    return made


def _edge(text: str, voice: str, path: str) -> None:
    import edge_tts
    asyncio.run(edge_tts.Communicate(text, voice).save(path))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="lessonvideo.voicetest", description=__doc__.splitlines()[0])
    p.add_argument("text", nargs="?", default=DEFAULT_TEXT)
    p.add_argument("-o", "--output", default="voice_samples")
    args = p.parse_args(argv)
    voices = CANDIDATES["male"] + CANDIDATES["female"]
    made = make_samples(args.text, args.output, voices, _edge)
    if not made:
        print("No samples were made. Check your internet connection and that edge-tts is installed.", file=sys.stderr)
        return 1
    print(f"Listen to the files in {args.output}/ and use the voice name from the file name in your script.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
