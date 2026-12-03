# Python Course Videos: Improvement Plan

As of 2026-12-03. Live version: https://claude.ai/artifact/WcCv71PjTGkyBDx8GAdXX5

## Overview

Your project already makes good videos. This plan improves five things in it and does not rebuild it. Everything that works today stays: the background recording with Playwright, the real VS Code look, the typing speed, the Chatterbox voice, the Whisper subtitles and the MuseTalk face.

| Point | What you see today | Improvement | Main tools |
| --- | --- | --- | --- |
| 1 | Moving to the next cell looks like a new page | Show the move itself: the page glides to the new cell | Playwright, ffmpeg |
| 2 | Functions are not explained well | After the code is complete, explain it again line by line | Python `ast`, VS Code line highlight, Chatterbox, Whisper |
| 3 | No quick look at what a function does | A 5 to 10 second demo with real values, then remove it and continue | Temporary notebook cell, VS Code Python terminal |
| 4 | Too much zoom | A bit less zoom, chosen from samples | The project's zoom step, ffmpeg |
| 5 | Long blackboard at the start | Start coding quickly; explain when the code needs it | The lesson script, two time limits |

**How to read this plan**

- It contains no code. Your desktop Claude Code writes the code from the prompts near the end.
- Numbers (seconds, zoom values) are starting values. Ask for a short sample and adjust.
- I have not seen the project's code, so a "likely cause" is likely, not confirmed.

## Point 1: a natural move from one cell to the next

Show the move between cells instead of cutting to the next cell, and keep the same notebook, zoom and camera position through the move.

**Likely causes (your desktop Claude should confirm which one applies)**

1. Only one picture is taken per step, so nothing is shown between the end of one cell and the start of the next.
2. Each cell is recorded as its own clip and the clips are joined, which makes a cut.
3. The zoom resets at the cell change: it zooms out and in again in one step.
4. The notebook is redrawn or reloaded for each cell.

**The improvement**

1. Keep one notebook open for the whole lesson. Never reload it.
2. Show the cell change the way it looks live: the new empty cell appears under the old one, the page glides down for about half a second, the cursor blinks in the new cell, then typing starts.
3. Add the in-between pictures. If the project takes pictures step by step, scroll a little, take a picture, and repeat. If it records video, keep recording through the cell change.
4. Carry the camera over. The zoom and position do not reset at a cell change; the view slides from the old cell to the new one.
5. If clips are joined, the first picture of the next clip must be exactly the last picture of the previous clip.
6. Keep the typing as it is. 3.5 characters a second already looks natural.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Playwright (already in your project) | Scrolls the page in small steps and takes the pictures | Scroll 20 pixels and take a picture, 15 times. At 30 pictures a second that is half a second of smooth movement. |
| Playwright video recording (only if the project records video instead of pictures) | Records without gaps | Set the video size to the full window, because the default shrinks it to fit 800×800. Set the frame rate to 30, because the default is 25. |
| VS Code command "Notebook: Insert Code Cell Below" | Adds the next cell in the same open notebook | Cell 4 appears under cell 3 and nothing reloads. |
| ffmpeg | Joins the pictures into a video at a steady 30 pictures a second | 15 pictures become 0.5 seconds of video. |

**Example: before and after**

- Before: cell 3 ends, then the picture cuts to cell 4 already in place, with a different zoom.
- After: the output of cell 3 shows. The empty cell 4 appears below it. The page glides down for half a second. The cursor blinks. Typing starts at the usual speed. The zoom stays the same the whole time.

**How to check:** watch a 30-second sample with two cell changes. It should feel like one screen recording, with no cut.

## Point 2: explain the code again, line by line, after it is written

Type the whole cell or function and run it once, then play a walkthrough: a soft highlight moves down the code and every line is explained in order, with real values. Nothing is skipped, because Python's `ast` checks the coverage before recording.

**The improvement**

1. Keep the short narration while typing, as today.
2. When the cell or function is complete, start the second pass: the walkthrough.
3. Highlight one line (or one statement) at a time and explain it in one or two short sentences.
4. Explain every part:
    - every imported module: what it is for;
    - every function and class: what it does, what it takes, what it gives back, and why we need it;
    - every other line: what it does, using the real values ("price is 50 here, so total becomes 150").
5. For a `.py` file, start with one sentence on what the whole file does, then go function by function, then the main part.
6. Each step lasts as long as its spoken sentence.
7. By default the walkthrough comes after the code has run once, so it can point at the real output. This can be a setting, if you prefer the walkthrough before the run.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Python `ast` (built into Python, nothing to install) | Reads the prepared code text, before it is typed, and lists every import, function, class and statement with its line number. The project compares this list with the explanations. | For a short cell it lists: line 1 import, line 3 function, line 6 statement. If the function on line 3 has no explanation, the project stops and tells you. |
| VS Code line highlight (built in) | Shows which line is being explained: the cursor moves to the line and VS Code highlights it | Setting `editor.renderLineHighlight`, with a clearer highlight colour for recording. |
| Chatterbox (already used) | Speaks the explanation of each line | One audio clip per line. The highlight stays on the line for the length of its clip. |
| Whisper word timestamps (Whisper is already used for subtitles) | Gives the time of each spoken word | The highlight moves at the moment the voice starts the next line. |

Other ways to highlight, if the built-in one is not clear enough: a small VS Code extension that colours the whole line, or drawing the highlight on the video afterwards.

**Example: a walkthrough of four lines**

| Line on screen | What the voice says |
| --- | --- |
| `import math` | "We bring in the math module. It has ready-made maths tools, such as pi." |
| `def area(r):` | "We create a function called area. It takes one input, r, the radius of a circle." |
| `return math.pi * r * r` | "It multiplies pi by r, and by r again, and gives the result back." |
| `print(area(2))` | "We call area with 2. The result is about 12.57, and print shows it." |

**How to check:** in a sample, every line is highlighted in turn, and every function says what it takes, what it gives back and why.

## Point 3: a quick demo of a function, then back to the main line

When a function such as `max` is first needed, pause, show for 5 to 10 seconds what it does with real values, remove the demo, and continue typing exactly where the main code stopped.

**The improvement**

1. In the lesson script, mark the line and the calls to show. Example: before line 8, show `max(3, 9, 5)`.
2. When typing reaches that line, pause the main code.
3. In a notebook: add a temporary cell below, type the call, and run it so the real result appears. In a `.py` file: run the call in the Python terminal.
4. Say one sentence about it.
5. Delete the temporary cell (or clear the terminal), go back to the exact line, and continue typing.
6. Results always come from really running the code, never typed by hand. Use only simple calls that do not change the lesson's variables.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Temporary notebook cell (VS Code notebook commands: insert a cell below, run it, delete it) | Shows the call and its real result, then disappears | `max(3, 9, 5)` gives `9`. After 5 to 10 seconds the cell is deleted and typing continues on line 8. |
| VS Code Python terminal (Python extension command "Run Selection/Line in Python Terminal") | The same for a `.py` file | The call is sent to the terminal, which prints `9`. |
| A small card drawn on the video (optional) | A 3 to 4 second reminder without leaving the code | A box next to the code: `max(3, 9, 5) → 9`. |

**Side effect to know:** in a notebook, the temporary cell uses up a run number, so the next cell may show `[6]` instead of `[5]`. If that bothers you, run the demos in the terminal.

**How to check:** the demo shows a real result, lasts 5 to 10 seconds, and typing continues on the right line.

## Point 4: a bit less zoom

Find the zoom the project uses today, lower it one step, and choose the final value from three short samples.

**The improvement**

1. Find the zoom value the project uses now.
2. Make it one setting, so it is easy to change.
3. Make three 20-second samples of the same part: today's zoom, a bit less, and less again. You pick one.
4. Keep the zoom movement slow and smooth, about 0.6 to 0.8 seconds, with no jump.
5. Do not reset the zoom at a cell change (see point 1).
6. If the text is hard to read with less zoom, make the editor font slightly bigger instead of zooming more.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| The project's own zoom step (crop and enlarge) | Cuts out the area around the active line and enlarges it | On a 1920×1080 video, zoom 1.2 shows an area of 1600×900. Zoom 1.5 shows only 1280×720. |
| ffmpeg crop and scale (if the project needs a tool for this) | Does the same cut-and-enlarge on the finished frames | Cut 1600×900 around the active line and enlarge it to 1920×1080. |
| Playwright pictures at double sharpness (device scale factor 2) | Keeps zoomed text sharp, because the picture has more detail than the video needs | A 1280×720 window gives a 2560×1440 picture (tested). |
| VS Code setting `editor.fontSize` | Bigger text, so less zoom is needed | For example from 14 to 16. |

**Example:** if today's zoom is 1.5, make samples at 1.5, 1.35 and 1.2, and choose the one that feels right.

**How to check:** the zoom is clearly gentler than today, the text is still readable, and no zoom change is sudden.

## Point 5: start coding quickly, explain when the code needs it

Keep the opening short, show the first code within about 20 seconds, and move each explanation to the line where the idea is first used.

**The improvement**

1. Opening of about 10 to 15 seconds: the title, one sentence on what we will build, and your face clip.
2. First code on screen within about 20 seconds.
3. Explain each idea when the code uses it: while typing that line, or in the point 2 walkthrough.
4. Use the blackboard only when it is needed, for at most about 15 seconds, then return to the code.
5. Do not delete today's explanations. Split them and move each part to the line where it belongs.
6. Check every lesson: the time to the first code, and the longest blackboard part.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| The lesson script (the list of parts the project plays) | Puts the code first and attaches each explanation to a line | "What is a loop" moves from the start of the lesson to the line where `for` is first typed. |
| Two time limits as settings: longest opening and longest blackboard part | Stops long openings from coming back | Start with 15 seconds for each. |
| MuseTalk and Chatterbox (already used) | The opening face and voice stay, only shorter | A 10-second opening. |

**Example timeline**

| Time | What is on screen |
| --- | --- |
| 0:00 to 0:10 | Title, one sentence on what we will build, your face |
| 0:10 to 0:20 | VS Code opens and the first line is typed |
| At the line with `for` | A 10-second note on how a loop repeats, then back to the code |
| End | An optional 10-second recap |

**How to check:** the first code appears within about 20 seconds, and no blackboard part is long.

## What I found online, and how it was checked

| Finding | Helps point | Example | How it was checked |
| --- | --- | --- | --- |
| Playwright video recording has a size option and a frame-rate option. By default the size shrinks to fit 800×800 and the frame rate is 25. | 1 | Record at the full window size and at 30 frames a second. | Read in the documentation text inside Playwright 1.65. An earlier version of this plan said there was no frame-rate option. That was wrong. |
| Playwright's newer screencast recording can also show a card or a chapter title on the recording for a set time. | 3, 5 | A card `max(3, 9, 5) → 9` for 4 seconds. | Seen in the Playwright 1.65 interface. Not tested. |
| Playwright pictures at device scale factor 2 are twice as wide and twice as high. | 1, 4 | A 1280×720 window gives a 2560×1440 picture. | Tested. |
| Whisper can give a timestamp for every word. | 2, 3 | The highlight moves on the exact word. | Checked in Whisper's source code. |
| A small VS Code extension can colour a whole line (a "decoration"). | 2 | A soft bar on the explained line. | The option was checked in VS Code's interface file. Not tested. |
| Learning research (Mayer's multimedia principles): highlight what matters, say it while it is on screen, use short parts, and name key terms briefly first. | 2, 5 | The highlighted walkthrough, and a short opening. | Search results only. The pages could not be opened from my environment. |
| VHS, a tool that records scripted terminal sessions. | 3 | Not a fit: it draws its own terminal, so it would not look like your VS Code. | Checked in its README. |

**Sources:** [Playwright screencast docs](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-screencast.md) · [Playwright video docs](https://github.com/microsoft/playwright/blob/main/docs/src/videos.md) · [Whisper transcribe.py](https://github.com/openai/whisper/blob/main/whisper/transcribe.py) · [VS Code API typings](https://github.com/microsoft/vscode/blob/main/src/vscode-dts/vscode.d.ts) · [VHS](https://github.com/charmbracelet/vhs). Search only, not opened: [Mayer's principles (UNH)](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf).

**Not checked:** the project's own code, a real video recording in my test environment (recordings did not save there, so the recording facts come from Playwright's documentation text), and how these changes look in your real lessons.

## Prompts for desktop Claude Code

Give one prompt at a time and judge the sample before going on. Start each prompt with this line:

```text
This is an improvement to my existing course video project. Do not rebuild it. Keep the recording method, typing speed, voice, subtitles and face clip as they are unless this prompt says otherwise.
```

**Point 1: natural move between cells**

```text
Improve how my videos move from one notebook cell to the next. Today it looks like a new page or a cut.
1. First find the cause and tell me: is there only one picture per step, is each cell a separate clip, does the zoom reset at the cell change, or is the notebook reloaded?
2. Keep one notebook open for the whole lesson and add each new cell below the last one.
3. Show the move: the empty cell appears, the page glides down in about half a second (many small scroll steps with a picture after each, or continuous recording), the cursor blinks, then typing starts.
4. Do not reset the zoom or camera position at a cell change. If clips are joined, the first picture of a clip must equal the last picture of the previous clip.
5. Keep the typing speed as it is.
6. Make the scroll time a setting. Show me a 30-second sample with two cell changes before changing all lessons, and tell me what you changed.
```

**Point 2: line-by-line walkthrough**

```text
Add a second explanation after the code is complete. Keep today's narration while typing. When a notebook cell, or a function and then the main part of a .py file, is fully typed and has run once:
1. Go through it line by line. Highlight the line being explained (move the cursor there and use VS Code's line highlight, or another clear highlight).
2. For every imported module say what it is for. For every function or class say what it does, what it takes, what it gives back and why we need it. For every other line say what it does, using the real values from the run. One or two short sentences per line. For a .py file, start with one sentence on what the whole file does.
3. Before recording, use Python's built-in ast module to check that every import, function, class and statement has an explanation. Stop and tell me if one is missing.
4. Each step lasts as long as its spoken sentence.
5. Show me a 30-second sample with one function first.
```

**Point 3: quick function demo**

```text
Add quick function demos. In the lesson script I can mark a line and the calls to show, for example: before line 8, show max(3, 9, 5). When typing reaches that line:
1. Pause the main code.
2. In a notebook, add a temporary cell below, type the call, run it so the real result shows, say one sentence, then delete the temporary cell. In a .py file, run the call in the Python terminal, then clear it.
3. Go back to exactly the line where typing stopped and continue.
4. Keep each demo to about 5 to 10 seconds. Results must come from really running the code. Only simple calls that do not change the lesson's variables.
5. Optional: a small card next to the code showing the call and its result for 3 to 4 seconds.
6. Show me a 30-second sample first.
```

**Point 4: a bit less zoom**

```text
Reduce the zoom a bit. Find the zoom value the project uses now and tell me what it is. Make it one setting. Make three 20-second samples of the same part: today's zoom, a bit less, and less again, so I can choose. Keep the zoom movement smooth and do not reset it at cell changes. If text is hard to read with less zoom, make the editor font slightly bigger instead.
```

**Point 5: code first**

```text
Start the code sooner. Keep the opening to about 10 to 15 seconds: the title, one sentence on what we will build, and my face clip. Show the first code within about 20 seconds. Move the long explanations from the start to the line or cell where each idea is first used. Use the blackboard only when it is needed, for at most about 15 seconds, then return to the code. Do not delete content: split it and move it. Make the two time limits settings. List any lesson that breaks them. Show me the first minute of one lesson first.
```

## Order of work

Do point 1 first, because the zoom in point 4 and the highlight in point 2 depend on a smooth, continuous picture. Then 4, 5, 2 and 3.

| Step | Point | What to look for in the sample |
| --- | --- | --- |
| 1 | Natural move between cells | No new-page feeling; the page glides; the zoom does not reset |
| 2 | A bit less zoom | Gentler than today, text still readable, no sudden change |
| 3 | Code first | First code within about 20 seconds; any blackboard part is short |
| 4 | Line-by-line walkthrough | Every line is highlighted and explained in turn |
| 5 | Quick function demo | Real result, 5 to 10 seconds, typing continues on the right line |

All changes happen in the video project on your desktop. Nothing is written to the course repo `learn-python-course`.
