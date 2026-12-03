# course-video-maker

Make narrated 2D lesson videos from a plain-text script. Characters talk (mouths move with the voice),
a blackboard shows key points, flow diagrams, code (really run, with its real output), CSV/Excel tables and charts.
Landscape (YouTube) or portrait (Shorts/Reels), with reel-style subtitles. English, Hindi (`hi`) and Bengali (`bn`).

## Set up (once, on your own computer)

1. Install Python 3.9+ and **ffmpeg** (Windows: `winget install ffmpeg`, Mac: `brew install ffmpeg`, Linux: `apt install ffmpeg`). Open a new terminal.
2. `pip install -r requirements.txt`
3. Hindi/Bengali text needs a font with that script. Windows has *Nirmala UI*; on Mac/Linux install *Noto Sans Devanagari* / *Noto Sans Bengali*.

## Make a video

```
python -m lessonvideo examples/loops.txt -o loops.mp4
python -m lessonvideo examples/loops.txt -o loops_short.mp4 --orientation portrait
python -m lessonvideo examples/loops_hi.txt -o loops_hi.mp4
python -m lessonvideo examples/correlation_reel.txt -o correlation_reel.mp4   # portrait reel with captions
```

Options: `--check` (test the script: data files, code, length; makes nothing), `--hd` (1080x1920 export), several scripts at once with `-d folder`, `--orientation landscape|portrait`, `--language en|hi|bn`, `--tts edge|gtts|espeak`, `--keep-audio FOLDER`.

## Subtitles, scatter plots, hair

- `subtitles: caption` in the script header gives big reel-style captions (the spoken word turns yellow). `bubble` (default) is a speech bubble, `both` shows both, `off` shows none.
- `@chart file.csv xcolumn ycolumn scatter Title` draws a scatter plot. When all dots are in, it adds the trend line and the real `r` from the data.
- Characters have `hair`: `none`, `short`, `long`, `bun`, `ponytail` (default: short for male, long for female) and `hair_color` such as `#aa5500`.
  Character line: `name | color | voice | espeak voice | pitch | gender | hair | hair color | sprite folder`.

### Random looks (a new look for every video)

`colors: random` in the script header gives each video a different matching look: wall, floor, background pattern,
blackboard colour and everyone's clothes. Skin and hair never change. Clothes always stand out from the wall.
The look number is printed when the video is made (`Look #48213`). To get the same look again, add `seed: 48213` to the
script, or run with `--seed 48213`. Without `colors: random`, the colours you wrote in the script are used.
`stage: both` keeps everyone on screen (default); `stage: speaker` shows only who is talking.

### Toon look and scene engine (placeholder art, drawn in code)

`style: toon` draws thick-outlined, flat-colour, full-body characters with big googly eyes. The character line's last field
`kind` picks the type: `boy girl teacher uncle kid`. Scene commands (they apply to the lines after them, like boards):
```
@scene classroom_toon          # or classroom, forest, street
@props bag bag book            # things on the floor (bag, book); @props none removes them
@headline Big news | laugh*6 | green     # box on top: text | emoji (name*count) | colour (white green yellow orange pink red blue black)
@card PIZZA                    # big white card in the middle (the joke's answer)
@label Wait for the end | laugh          # black label near the bottom
@crowd 6                       # children seen from behind (classic look)
@camera zoomin                 # or zoomout, still
@sfx boing                     # ding, pop, whoosh, boing: plays once at the start of the next line
@clear                         # removes board, headline, label and card
```
Emoji names: grin wink sweat laugh wow sad cool love. Demos: `examples/toon_classroom_reel.txt`, `examples/classroom_story_reel.txt`.
`@scene jungle_bus` is a moving scene: trees, an elephant, a giraffe and a monkey scroll past, the bus bounces with its wheels
turning, and the cast of the script rides in the bus windows and talks from there (empty seats get extra passengers).
Demo: `examples/jungle_bus_reel.txt`. Together with `@headline`, `@card`, `@sfx` and `@camera` it needs no other setup.
This art is simple on purpose (a stand-in). Real artwork can replace it later.

### Any scenario from pictures (the general scene engine)

No new Python is needed for a new place. Put pictures (PNG with a transparent background is best) next to the script and use:
```
@layer assets/dunes.png speed=35 y=0.42 h=0.58     # tiled sideways; speed = pixels/second it slides left; y = top (0-1); h = height (0-1)
@item  assets/train.png x=0.5 y=0.52 w=1.0 bob=2:4 # one picture: centre x,y (0-1), width w (0-1), plus motions:
#   bob=amp:freq  up/down   drift=px/s  slide across and wrap round   spin=deg/s  rotate   shake=amp  jitter   pulse=amount  grow/shrink
#   z=front puts it in front of the characters (default is behind)
@layer none   /   @item none      # remove them
```
A scrolling layer must tile: its right edge should continue into its left edge. Demo: `examples/train_desert_reel.txt`
(the pictures were made by `examples/make_demo_assets.py`; replace them with any art). `--check` reports missing pictures.
The planned next step is a catalogue plus a planner prompt so an AI picks pictures and writes these lines from a plain prompt.

### Your own, more realistic characters (sprites)

Draw or generate PNG pictures with transparent backgrounds and put them in a folder, for example `art/priya/`:
`neutral_closed.png`, `neutral_open.png` (required: mouth closed / open), plus optional `happy_*`, `worried_*`, `surprised_*`.
Point the character at the folder in the last field: `Priya | #c04a8a | | | | female | | | art/priya`. The folder is relative to the script.
The mouth picture switches while the character talks. The drawn characters are simple shapes; this is the way to a realistic woman with hair.

## Voices

| `tts` | Sound | Needs |
|---|---|---|
| `edge` (default) | natural, many voices incl. Hindi/Bengali | internet, `pip install edge-tts` |
| `gtts` | Google voice | internet |
| `espeak` | robotic, works offline | `espeak-ng` installed |

Each character gets a default voice from the lesson language and `gender`. Set `voice` (an edge-tts name such as
`hi-IN-SwaraNeural`) to choose one. `edge-tts --list-voices` shows all of them.
Only the offline `espeak` voice and a fake test voice were run while building this; run `edge` once on your computer to confirm it.

### Picking a better English voice

```
python -m lessonvideo.voicetest            # makes voice_samples/*.mp3, one per candidate voice (needs internet)
```
Listen, then put the winner's name in the character line: `character: Priya | #c04a8a | en-US-AvaMultilingualNeural | | | female`.
To slow a voice down or speed it up, add a rate as the last field, for example `-10%`.
A voice name that does not exist is skipped with a message, so the rest still get made.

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
@chart sales.csv day amount bar Sales per day        # bar, line, scatter, pie, hist (hist: repeat the column: score score hist)
@image diagram.png Title                             # any PNG or JPG picture, shown to fit the board
@clear
```

Moods: `neutral`, `happy`, `worried`, `surprised`. A board shows with the line right after it and stays until the next board or `@clear`, so put each `@` line just BEFORE the line that talks about it.
Up to 6 characters. The same lesson can also be written as JSON (see `lessonvideo/schema.py`).

## Story intro for a course recording (landscape 16:9)

A script with no `@` board lines in landscape is a **story intro**: the characters stand in the middle of the screen with
captions. See `examples/intro_story.txt` (about 12 seconds). Put it in front of a screen recording:
```
python -m lessonvideo examples/intro_story.txt --hd -o intro.mp4
python -m lessonvideo.join intro.mp4 my_recording.mp4 -o lesson1.mp4        # intro, recording, (outro)
```
`join` matches everything to the LAST video (your recording): size, frame rate and sound. A video with another shape is
fitted with bars; a video without sound gets silence.

## Find sudden jumps in any video

`python -m lessonvideo.jumps my_lesson.mp4 --sheet frames` lists the moments where the picture changes in one step (a cut, or a zoom
or crop that changes at once) and saves before/at/after pictures of each. Smooth scrolls and eased zooms are not reported.
It works on any video, for example a screen recording of a course lesson.

## Tips

- Keep code lines short (under about 35 characters). The blackboard shrinks long lines to fit and wraps them as a last resort, but short lines look bigger and clearer in a reel.
- Run `python -m lessonvideo your_script.txt --check` first. It tests data files, columns and code in seconds, with no voices or video.

## Tests

```
python -m pytest
```
