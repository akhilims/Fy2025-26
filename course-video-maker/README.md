# course-video-maker

Make narrated 2D lesson videos from a plain-text script. Characters talk (mouths move with the voice),
a blackboard shows key points, flow diagrams, code (really run, with its real output), CSV/Excel tables and charts.
Landscape (YouTube) or portrait (Shorts/Reels). English, Hindi (`hi`) and Bengali (`bn`).

## Set up (once, on your own computer)

1. Install Python 3.9+ and **ffmpeg** (Windows: `winget install ffmpeg`, Mac: `brew install ffmpeg`, Linux: `apt install ffmpeg`). Open a new terminal.
2. `pip install -r requirements.txt`
3. Hindi/Bengali text needs a font with that script. Windows has *Nirmala UI*; on Mac/Linux install *Noto Sans Devanagari* / *Noto Sans Bengali*.

## Make a video

```
python -m lessonvideo examples/loops.txt -o loops.mp4
python -m lessonvideo examples/loops.txt -o loops_short.mp4 --orientation portrait
python -m lessonvideo examples/loops_hi.txt -o loops_hi.mp4
```

Options: `--orientation landscape|portrait`, `--language en|hi|bn`, `--tts edge|gtts|espeak`, `--keep-audio FOLDER`.

## Voices

| `tts` | Sound | Needs |
|---|---|---|
| `edge` (default) | natural, many voices incl. Hindi/Bengali | internet, `pip install edge-tts` |
| `gtts` | Google voice | internet |
| `espeak` | robotic, works offline | `espeak-ng` installed |

Each character gets a default voice from the lesson language and `gender`. Set `voice` (an edge-tts name such as
`hi-IN-SwaraNeural`) to choose one. `edge-tts --list-voices` shows all of them.
Only the offline `espeak` voice and a fake test voice were run while building this; run `edge` once on your computer to confirm it.

## Writing a lesson (plain text)

```
title: Python Lesson 1: Loops
language: en            # en, hi or bn
orientation: landscape  # or portrait
tts: edge
character: Ravi | #c8463c | | | | male      # name | color | edge voice | espeak voice | pitch | gender (blanks = default)
character: Mina | #3c6ec8 | | | | female

Ravi (worried, others=worried): Today I must add a hundred bills!   # (mood, others=reaction, pause=seconds)
@points Problem | 100 bills | Slow by hand | Easy to make mistakes
Mina (happy): Python can repeat work for you.
@flow How a loop works | Start | Take next bill | Add to total | More bills? | Show total
@code run Python loop            # "run" executes the code and shows the real output
total = 0
for bill in [120, 250]:
    total = total + bill
print(total)
@end
@table sales.csv highlight=amount Today's sales      # .csv or .xlsx, next to the script
@chart sales.csv day amount bar Sales per day        # bar or line
@clear
```

Moods: `neutral`, `happy`, `worried`, `surprised`. A board stays on screen until the next board or `@clear`.
Up to 6 characters. The same lesson can also be written as JSON (see `lessonvideo/schema.py`).

## Tests

```
python -m pytest
```
