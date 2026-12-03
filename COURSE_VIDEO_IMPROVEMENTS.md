# Python Course Videos: Improvement Plan

As of 2026-12-03. Live, editable version: https://claude.ai/artifact/WcCv71PjTGkyBDx8GAdXX5 (this file is a copy for Claude Code on the desktop).

## Overview

The goal is for every lesson to look like one continuous screen recording by a person: smooth moves between cells, gentle zoom, code first, and every line explained after it is written. The recording pipeline (Playwright driving VS Code in the background, Chatterbox voice, Whisper subtitles, MuseTalk face) lives on the owner's desktop; this plan changes only that pipeline, never the course repo `learn-python-course`.

| Point | Problem today | Fix in one line |
| --- | --- | --- |
| 1. Smooth recording | Moving to the next cell looks like a new page | Record continuously, type and scroll like a person, zoom with a backend virtual camera |
| 2. Line-by-line walkthrough | Functions are not explained well | After the code is written, highlight and explain every line, checked with Python's `ast` |
| 3. Quick function demo | No quick look at what a function does | Run a 5 to 10 second demo with real values, delete it, return to the main line |
| 4. Less zoom | Zoom is too strong | At most 1.2x, eased, rare, and none while typing |
| 5. Code first | Long blackboard at the start | Code within about 20 seconds; explain each idea when the code uses it |

**How to use it:** give desktop Claude Code one point at a time, using the prompts near the end. Ask for a 30-second sample after each point and judge it before it changes all lessons. Suggested order: 1, 4, 5, 2, 3.

## Point 1: smooth, human-like recording between cells

Record continuously while a person-like script types, scrolls and runs in one open notebook, and do all zooming afterwards with a virtual camera. The jump today most likely comes from one snapshot per step, a zoom or crop that changes in one step, or the notebook being re-rendered for each cell (not verified: the pipeline code was not available to check).

**1. Record continuously.** Capture a steady 30 frames a second while the actions happen: Playwright's screencast or video recording, the Chrome DevTools screencast, or ffmpeg on a virtual display. Never one picture per step.

**2. How Playwright types (the code exists before it is typed).** The lesson's code is prepared first as text (the `.ipynb` / `.py` lesson files, or code Claude writes). VS Code starts with an empty cell, and Playwright sends key presses, for example `page.keyboard.type(ch, delay=random.randint(40, 90))`, then `Shift+Enter` to run. The original file is only the source, never opened in the editor during recording.

**3. A recording profile for VS Code.** VS Code's typing helpers can double brackets, change indentation or accept a suggestion by mistake when code is typed by a script. Use a separate profile with these settings:

```json
"editor.autoClosingBrackets": "never",
"editor.autoClosingQuotes": "never",
"editor.autoIndent": "none",
"editor.formatOnType": false,
"editor.acceptSuggestionOnEnter": "off",
"editor.quickSuggestions": { "other": false, "comments": false, "strings": false },
"editor.fontSize": 19
```

**4. Type like a person.** Today's 3.5 characters a second is natural (about 40 words a minute). What makes it human is variation:

- Vary each key slightly (about 0.2 to 0.4 s), never one fixed delay.
- Pause briefly after commas and brackets, about 0.4 to 0.6 s at line ends, and a little more before running a cell.
- Type familiar parts (`print(`, `import`) a bit faster and the lesson's new idea slower; a range of about 4 to 6 characters a second for simple lines keeps long lessons moving (a 400-character function takes about 2 minutes at 3.5 a second).
- If a sentence is longer than the typing, pause at the line end instead of slowing everything.

**5. One notebook, cells in place.** Add each new cell below the last one (`notebook.cell.insertCodeCellBelow`, or Esc then B); never reload or re-render the page. Show the empty cell and blinking cursor, then the typing, then the cell running and its output opening below it.

**6. Smooth scroll.** When the next cell is below the screen, glide down with small eased wheel steps over about 0.5 seconds. Never jump.

**7. Zoom in the backend with a virtual camera.** Record larger than the final video (for example 2560x1440 for a 1080p video), save where the active line is at each moment, then crop and scale each frame around it, eased over 0.6 to 0.8 s. The zoom stays sharp because the source is bigger. Never change VS Code's or the browser's own zoom during recording: that rearranges the text and looks like a jump.

**8. Pace to the voice.** Keep Chatterbox, Whisper and MuseTalk as they are. Make each sentence's audio first, measure it, then stretch the typing and pauses so each step lasts as long as its sentence, and add the audio at the end.

**Why not OBS.** OBS can zoom with add-ons, but it records a visible screen (the PC is busy), its zoom follows the mouse or hotkeys, and the zoom is baked in. The pipeline already runs hidden with Playwright, so the backend camera is simpler, follows the exact line, can be changed and re-rendered without re-recording, and keeps the PC free.

**If snapshots must stay:** build the missing in-between frames, for example by taking one tall picture of the notebook and moving an eased crop window down it. This is less natural than real continuous capture.

## Point 2: line-by-line walkthrough after the code

Type the whole cell or function and run it once, then play a walkthrough: a soft highlight moves down the code and every line is explained in order, with real values. Nothing is skipped, because Python's `ast` checks the coverage before recording.

1. **Write first, explain after.** The walkthrough starts only when the block is complete and has run once.
2. **Highlight one line at a time.** A soft bar on the explained line, the other lines dimmed slightly. Draw it in the backend as an overlay, from the saved line positions (like the virtual camera), not with VS Code's selection, which can flicker.
3. **What gets explained:**
    - every `import`: what the module is for;
    - every `def` and `class`: what it does, its inputs, what it returns, why we need it;
    - every other line: what it does in plain words, with real values ("price is 50 here, so total becomes 150");
    - one or two short sentences per line.
4. **Walkthrough as data.** For each block, a list of `{"lines": [3, 4], "say": "..."}`. Claude writes it, the pipeline checks it, Chatterbox voices it, and each step lasts as long as its sentence.
5. **Gentle camera.** At most 1.2x on the explained line, eased (point 4).
6. **Notebooks and `.py` files.** Cell by cell in a notebook; function by function, then the main part, in a `.py` file.

**What `ast` is.** `ast` (Abstract Syntax Tree) is built into Python, nothing to install. It reads code without running it and lists its parts with line numbers:

```python
import ast

code = '''
import math

def area(r):
    return math.pi * r * r

print(area(2))
'''

for part in ast.parse(code).body:
    print(part.lineno, type(part).__name__)
# 2 Import
# 4 FunctionDef
# 7 Expr
```

**Why it works although the code is typed.** The code exists as text before it is typed. Before recording, `ast` reads that prepared text (never the screen), lists every import, function, class and line, and compares the list with the walkthrough. A missing explanation stops the pipeline with a report, so the video never skips a part.

## Point 3: quick function demo, then back to the main line

When a function such as `max` is first needed, show a 5 to 10 second demo that really runs it with values, remove the demo, and continue typing exactly where the main code stopped (for example line 8).

1. **Mark it in the lesson data:** `{"before_line": 8, "try": ["max(3, 9, 5)", "max([4, 1, 7])"], "say": "max gives the biggest value"}`.
2. **Show it for real:**
    - notebook: add a temporary cell below, type `max(3, 9, 5)`, run it so `9` appears, say one sentence, delete the temporary cell;
    - `.py` file: open the terminal, start `python`, type the call, show the result, close the terminal.
3. **Return exactly** to the cell and line where typing stopped; the pipeline remembers them before the demo.
4. **Short and real:** one or two calls, about 5 to 10 seconds. Results always come from running the code, never typed by hand. Only simple calls that do not change the lesson's variables.
5. **Quick card mode** for small reminders: a box drawn next to the code in the backend, `max(3, 9, 5) -> 9`, for 3 to 4 seconds. Use the real demo for new functions and the card for reminders.

**Side effect:** in a notebook the temporary cell uses up a run number, so the next cell may show `[6]` instead of `[5]`. If that bothers you, run demos in the terminal only.

## Point 4: gentler, rarer zoom

Zoom at most about 1.2x, never while typing, eased over 0.6 to 0.8 seconds, and no more than one zoom change about every 6 seconds. The virtual camera from point 1 already removes the jumps; this point makes the zoom smaller and rarer.

- **Maximum 1.15 to 1.2x** (a setting `max_zoom`).
- **Normal full view while typing;** a slight zoom only for an explanation or an output.
- **Calm camera:** it moves only when the active line leaves the middle of the screen, then glides.
- **Keep context:** a few lines above and below the explained line stay visible.
- **Readable without zoom:** `editor.fontSize` about 18 to 20 in the recording profile, and high-resolution recording.
- **Check:** no frame has more zoom than `max_zoom`.

## Point 5: start coding fast, explain just in time

Open in about 10 to 15 seconds and show the first code within about 20 seconds; explain each idea at the moment the code uses it.

- **Short opening:** the title, one sentence on what we will build, the lesson's one or two key terms, and the MuseTalk face if wanted (setting `intro_max_seconds`).
- **Just in time:** each idea is explained while typing it or in the point 2 walkthrough, not all at the start.
- **Blackboard only when it helps** (for example a loop diagram): at most about 10 to 15 seconds (setting `board_max_seconds`), ideally a small panel beside the code rather than a full-screen switch, then back to the code.
- **Move existing intros, don't delete them:** split today's long blackboard text and attach each part to the line where that idea first appears.
- **Optional recap** at the end, at most about 10 seconds.
- **Check every lesson:** time to the first code, and no blackboard part longer than the limit.

## Better options found online

The biggest find: Playwright's `recordVideo` scales the video down to fit 800x800 pixels by default and has no frame-rate option, which can blur code; its newer screencast API records at a size and frame rate you choose. Check which one the pipeline uses.

| Point | Better option | Why it helps | How sure |
| --- | --- | --- | --- |
| 1 | `page.screencast.start(path=..., size=..., fps=30, quality=...)` instead of `recordVideo` | Screencast has `fps` (default 25, added in v1.64) plus `size` and `quality`; `recordVideo` defaults to the viewport scaled to fit 800x800 and has no frame-rate option | Checked in Playwright's docs source |
| 1 | Save at a constant frame rate (for example ffmpeg's `fps=30` filter) | A write-up says the browser screencast skips frames when nothing repaints; a constant rate keeps timing with the voice exact | Search result only |
| 1, 2, 3 | Whisper `word_timestamps=True` | Gives the time of every spoken word, so typing, the line highlight and demo cards can start exactly on the word that names them | Checked in Whisper's source |
| 2 | A tiny VS Code extension in the recording profile that highlights the explained line (a whole-line decoration, `isWholeLine`) | The highlight is part of VS Code and scrolls with the code; an alternative to the backend overlay | `isWholeLine` checked in VS Code's API typings; the method names still to check |
| 3 | VHS by Charm for separate terminal clips (`Type`, `Sleep`, `Set TypingSpeed`, `Output demo.mp4`) | Scripted, repeatable terminal recordings at a set frame rate | Checked in its README; it draws its own terminal, not VS Code's, so it looks different |
| 2, 5 | Mayer's multimedia learning principles: signaling (highlight what matters), temporal contiguity (narration at the same time as the matching visual), segmenting (short parts), pre-training (name key terms briefly first) | Supports the highlighted walkthrough, explaining just in time, and a short opening that names the lesson's one or two key terms | Search results only |

**Sources opened:** [Playwright screencast docs](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-screencast.md) · [Playwright video docs](https://github.com/microsoft/playwright/blob/main/docs/src/videos.md) · [Whisper transcribe.py](https://github.com/openai/whisper/blob/main/whisper/transcribe.py) · [VS Code API typings](https://github.com/microsoft/vscode/blob/main/src/vscode-dts/vscode.d.ts) · [VHS](https://github.com/charmbracelet/vhs). **Found by search only (not opened):** [screencast frame-rate write-up](https://dev.to/mutsuntsai/replacing-playwrights-hardcoded-vp8-encoder-a-deep-dive-into-pagescreencast-43ee) · [Mayer's principles (UNH)](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf).

## Prompts for desktop Claude Code

Paste one prompt at a time, in the order below, and judge each 30-second sample before going on.

**Point 1: smooth recording**

```text
In my Python course video pipeline, cell changes and zooms look like sudden jumps, not like a human screen recording. Fix it:
1. Find how frames are captured and where the pipeline moves from one notebook cell to the next.
2. Record continuously at 30 fps. Prefer Playwright's page.screencast.start(path, size, fps=30, quality) over recordVideo (recordVideo scales to fit 800x800 by default and has no frame-rate option). Save at a constant 30 fps. If continuous capture is impossible, generate the in-between frames.
3. Keep one notebook open. Add each new cell below the last one, never reload or re-render, and type character by character with small random delays (about 0.2 to 0.4 s, longer pauses at commas and line ends).
4. Use a recording VS Code profile with autoClosingBrackets/Quotes never, autoIndent none, formatOnType false, acceptSuggestionOnEnter off, quickSuggestions off, fontSize about 19.
5. Scroll to the next cell smoothly with easing over about 0.5 s. Never jump.
6. Zoom only as a backend virtual camera: record larger than the final video (for example 2560x1440 for 1080p), save the active line position over time, crop and scale around it, at most 1.2x, eased over 0.6 to 0.8 s. Never change VS Code's or the browser's zoom.
7. Keep Chatterbox, Whisper and MuseTalk. Use Whisper word_timestamps=True to time typing to the narration.
8. Make zoom limit, scroll time and typing speed settings. Render a 30-second sample from one lesson and show me before changing all lessons. Tell me what you changed.
```

**Point 2: line-by-line walkthrough**

```text
Add a line-by-line walkthrough. After each notebook cell, or each function and main block of a .py file, is fully typed and run once:
1. A soft highlight moves down the code one line or statement at a time, other lines dimmed slightly, and the narration for that line plays. Draw it as a backend overlay from saved line positions (or, if simpler, a small VS Code extension using a whole-line decoration), never VS Code's selection.
2. Explain every import (what the module is for), every def or class (what it does, parameters, return value, why we need it) and every other line (what it does, with real values from the run). One or two short sentences per line.
3. Store each walkthrough as a list of {"lines": [start, end], "say": "..."}; voice it with Chatterbox; each step lasts as long as its audio.
4. Before recording, check with Python's ast module that every import, def, class and line is covered in order. If anything is missing, stop and tell me.
5. Zoom at most 1.2x, eased. Highlight colour, dimming and pause are settings.
6. Render a 30-second sample with one function and show me first.
```

**Point 3: quick function demo**

```text
Add quick function demos. Allow lesson entries like {"before_line": 8, "try": ["max(3, 9, 5)"], "say": "..."}. When typing reaches that line:
1. Notebook: add a temporary cell below, type the calls, run them so the real output shows, play the narration, delete the cell. .py file: open the terminal, start python, type the calls, show the results, close it.
2. Return the cursor to exactly the cell and line where typing stopped and continue.
3. About 5 to 10 seconds per demo; results always from really running the code; only simple calls that do not change the lesson's variables.
4. Also a card mode: a small box drawn next to the code showing call -> result for 3 to 4 seconds.
5. Demo length and mode are settings. Show me a 30-second sample first.
```

**Point 4: gentler zoom**

```text
Make the zoom gentler: maximum 1.2x (setting max_zoom), no zoom while typing, zoom only for explanations and outputs, eased over 0.6 to 0.8 s, at least 6 s between zoom changes, move only when the active line leaves the middle of the screen, keep a few lines of context, editor.fontSize about 19 in the recording profile. Check that no frame exceeds max_zoom. Show me a 30-second sample first.
```

**Point 5: code first**

```text
Start coding quickly: opening at most about 10 to 15 s (setting intro_max_seconds) with the title, one sentence on what we will build, the lesson's one or two key terms, and my MuseTalk face if used. First code within about 20 s. Split today's long intro explanations and attach each part to the line or cell where that idea is first used. A blackboard or diagram only when it really helps, at most about 10 to 15 s (setting board_max_seconds), preferably a small panel beside the code. Optional recap at most 10 s. Check every lesson's time to first code and blackboard lengths and report any that break the rules. Show me the first minute of one lesson first.
```

## Order of work and how to check

Do point 1 first, because points 2, 3 and 4 build on its recording and virtual camera; judge one 30-second sample after every step.

| Step | Point | What to look for in the sample |
| --- | --- | --- |
| 1 | Smooth recording | No new-page feeling between cells; scrolls glide; typing has natural pauses; code text is sharp |
| 2 | Gentler zoom | Zoom is slight (at most 1.2x), slow, rare, and never during typing |
| 3 | Code first | First code within about 20 seconds; any blackboard is short and comes when needed |
| 4 | Line-by-line walkthrough | Every line is highlighted in turn; each function says what it takes, returns and why |
| 5 | Quick function demo | The demo shows real results, lasts 5 to 10 seconds, and typing resumes on the right line |

**Automatic jump check.** The jump finder in this repo (folder `course-video-maker`) lists every moment where the picture changes in one step, and ignores smooth scrolls and eased zooms:

```bash
python -m lessonvideo.jumps sample.mp4 --sheet frames
```

It was tested only on synthetic videos, so its thresholds may need tuning on a real lesson. "No sudden jumps found" on a sample means point 1 and point 4 are working.

**Keep the course repo clean.** All changes happen in the pipeline on the owner's desktop; nothing is written to `learn-python-course`.
