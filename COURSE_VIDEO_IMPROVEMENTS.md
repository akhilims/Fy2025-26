# Python Course Videos: Improvement Plan

As of 2026-12-03. Live version: https://claude.ai/artifact/WcCv71PjTGkyBDx8GAdXX5

## Overview

Your project already makes good videos. This plan improves five things in it and does not rebuild it. Everything that works today stays: the background recording (you think it uses Playwright; your desktop Claude should confirm the tool and whether it takes pictures or records video), the real VS Code look, the typing speed, the Chatterbox voice, the Whisper subtitles and the MuseTalk face.

| Point | What you see today | Improvement | Main tools |
| --- | --- | --- | --- |
| 1 | Moving to the next cell looks like a new page | Show the move itself: the page glides to the new cell | Playwright (if the project uses it), ffmpeg |
| 2 | Functions are not explained well | After the code is complete, explain it again line by line | Python `ast`, VS Code line highlight, Chatterbox |
| 3 | No quick look at what a function does | A 5 to 10 second demo with real values, then remove it and continue | Temporary notebook cell, Python prompt in the VS Code terminal |
| 4 | Too much zoom | A bit less zoom, chosen from samples | The project's zoom step |
| 5 | Long blackboard at the start | Start coding quickly; explain when the code needs it | The lesson script, two time limits |

**How to read this plan**

- It contains no code. Your desktop Claude Code writes the code from the prompts near the end.
- Numbers (seconds, zoom values) are starting values. Ask for a short sample and adjust.
- I have not seen the project's code. So every prompt first asks desktop Claude to look and report, and a "likely cause" is likely, not confirmed.
- Every change moves the timing a little. Every prompt asks that the voice, the subtitles and the picture still match afterwards.

## Point 1: a natural move from one cell to the next

Show the move between cells instead of cutting to the next cell, and keep the same notebook and the same zoomed view through the move.

**Likely causes (your desktop Claude should confirm which one applies)**

1. Only one picture is taken per step, so nothing is shown between the end of one cell and the start of the next.
2. Each cell is recorded as its own clip and the clips are joined, which makes a cut.
3. The zoom jumps at the cell change: it zooms out and in again in one step.
4. The notebook is redrawn or reloaded for each cell.

**The improvement**

1. Keep one notebook open for the whole lesson. Never reload it.
2. Show the cell change the way it looks live: the new empty cell appears under the old one, the page glides down for about half a second, the cursor blinks in the new cell, then typing starts. The glide time is a setting.
3. Add the in-between pictures. If the project takes pictures step by step, scroll a little, wait a moment, take a picture, and repeat. If it records video, keep recording through the cell change.
4. Keep the zoomed view. If the zoom jumps at a cell change today, keep the zoom the same or make it a smooth move.
5. If clips are joined, the first picture of the next clip must be exactly the last picture of the previous clip.
6. Keep the typing as it is. 3.5 characters a second already looks natural.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Playwright (if the project uses it) | Scrolls the page in small steps and takes a picture after each step | 15 small steps with a picture after each. At 30 pictures a second that is half a second of smooth movement. |
| VS Code scroll settings | Make the scroll steps small and even. In a test of VS Code's editor part, every wheel step moved a fixed 50 pixels, whatever number was sent | Lower the wheel sensitivity (0.4 gave 20 pixels a step in the test; for notebooks the setting is `workbench.list.mouseWheelScrollSensitivity`), or turn on VS Code's own smooth scrolling. Wait a moment before each picture, because the page moves a little after the scroll command. |
| Playwright video recording (only if the project records video instead of pictures) | Records without gaps | Set the video size to the full window, because the default shrinks it to fit 800×800. Keep the frame rate the project already uses; Playwright's default is 25. The frame-rate option is in Playwright 1.65; an older version may not have it. |
| VS Code command "Notebook: Insert Code Cell Below" | Adds the next cell in the same open notebook | Cell 4 appears under cell 3 and nothing reloads. |
| ffmpeg | Joins the pictures into a video at one steady frame rate | At 30 pictures a second, 15 pictures become 0.5 seconds of video. |

**Example: before and after**

- Before (as you describe it): cell 3 ends, then cell 4 appears like a new page.
- After: the output of cell 3 shows. The empty cell 4 appears below it. The page glides down for half a second. The cursor blinks. Typing starts at the usual speed. The zoom does not jump.

**How to check:** watch a 30-second sample with two cell changes. It should feel like one screen recording, with no cut, and the voice and subtitles still match the picture.

## Point 2: explain the code again, line by line, after it is written

Type the whole cell (or the whole `.py` file) and run it once, then play a walkthrough: a soft highlight moves down the code and every line is explained in order, with real values where the run shows them. Nothing is skipped: before recording, a check makes sure every code line has an explanation.

**The improvement**

1. Keep the short narration while typing, as today.
2. In a notebook: type the cell, run it, explain the output as today, then start the walkthrough. The walkthrough does not repeat the output explanation in full.
3. In a `.py` file: type the whole file and run it, say one sentence on what the file does, then walk through each function, then the main part.
4. Highlight one line at a time and explain it in one or two short sentences.
5. Explain every part:
    - every imported module: what it is for;
    - every function or class the lesson creates: what it does, what it takes, what it gives back, and why we need it;
    - every ready-made function the code uses (such as `max`, `len`, `print`), the first time it appears: what it does, what goes in, what comes back;
    - every other line, including `else`, `except` and `finally` lines: what it does. Real values are used where the run already shows them (the values in the call and the printed output). Nothing new is built to trace values.
6. Comment lines and empty lines are skipped.
7. Desktop Claude writes the explanation for every line and saves it with the lesson. You only review it.
8. Before recording, a check lists every code line that has no explanation. It does not stop the other lessons, and a lesson with no explanations yet is still made the way it is made today.
9. Some cells show wrong code on purpose, to teach an error. The check skips them; the lines are explained, then the error message.
10. Each step lasts as long as its spoken sentence.
11. The walkthrough comes after the run by default. A setting can move it before the run.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Python `ast` (built into Python, nothing to install) | Reads the prepared code text without running it, and lists every import, function, class, statement and function call with its line number. The project compares this list, and every other code line, with the explanations. | For the four lines below it lists: line 1 an import, line 3 a function, line 4 the line inside the function, line 6 a line that calls `print` and `area`. If line 3 has no explanation, the project reports it. |
| The same check, its limits | `ast` cannot read text that is not valid Python | Two course cells are broken on purpose (a wrong indent in lesson 2.0, a missing colon in lesson 2.2). Notebook-only lines that start with `%` or `!` fail too. These are marked "skip the check". |
| VS Code line highlight (built in, setting `editor.renderLineHighlight`) | Shows which line is being explained: the cursor moves to the line and VS Code marks it | In a notebook it shows only while the cursor is inside that cell, and by default it is a thin outline with no fill. If it is hard to see in the sample, add a soft fill colour (`editor.lineHighlightBackground`), with your OK. |
| Chatterbox (already used) | Speaks the explanation of each line, made the same way as today | The highlight stays on a line while its sentence is spoken. |
| Whisper word times (only if needed) | Estimates the time of each spoken word. Whisper calls this option experimental, so it is close, not exact | Used only if the project cannot already tell when each line's sentence starts. |

Other ways to highlight, if the built-in one is not clear enough: a small VS Code extension that colours the whole line, or drawing the highlight on the video afterwards.

**Example: a walkthrough of four lines**

| Line on screen | What the voice says |
| --- | --- |
| `import math` | "We bring in the math module. It has ready-made maths tools, such as pi." |
| `def area(r):` | "We create a function called area. It works out the area of a circle. It takes one input, r, the radius, and gives back the area. We make it a function so we can use it for any circle." |
| `return math.pi * r * r` | "It multiplies pi by r, and by r again, and gives the result back." |
| `print(area(2))` | "We call area with 2. The result is about 12.57. print is a ready-made function that shows it on the screen." |

**How to check:** in a sample, every line is highlighted in turn, every function says what it does, what it takes, what it gives back and why, and the voice, subtitles and highlight match.

## Point 3: a quick demo of a function, then back to the main line

When a ready-made function such as `max` is first needed, pause, show for 5 to 10 seconds what it does with real values, remove the demo, and continue typing exactly where the main code stopped.

**The improvement**

1. Desktop Claude chooses the demos when it prepares a lesson: when a ready-made function is used for the first time in the course, it adds one short demo before that line. Example: before line 8, show `max(3, 9, 5)`. You can add, change or remove a demo by hand.
2. When typing reaches that line, pause the main code.
3. In a notebook: add a temporary cell below, type the call, and run it so the real result appears. Then delete the temporary cell.
4. In a `.py` file: type the call at the Python prompt in the terminal, so the result appears. The file is not changed. Then clear the terminal.
5. Say one sentence about it.
6. Go back to the exact line and continue typing.
7. One short call per demo, typed at the normal speed. If it does not fit in 10 seconds, use a shorter call.
8. Results always come from really running the code, never typed by hand. Use only simple calls that do not change the lesson's variables.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| Temporary notebook cell (VS Code notebook commands: insert a cell below, run it, delete it) | Shows the call and its real result, then disappears | `max(3, 9, 5)` gives `9`. After 5 to 10 seconds the cell is deleted and typing continues on line 8. |
| Python prompt in the VS Code terminal (Python extension command "Python: Start Terminal REPL") | The same for a `.py` file, without changing the file | Typing `max(3, 9, 5)` at the prompt prints `9`. |
| Python extension command "Run Selection/Line in Python Terminal" (another way) | Sends a line that is in the open file to the terminal | The call must first be typed into the file, selected, run, and deleted again. |

Not in this first version: a small card on the video showing `max(3, 9, 5) → 9`. Ask for it later if you want it.

**Side effect to know:** in a notebook, the temporary cell uses up a run number, so the next cell may show `[6]` instead of `[5]`. If that bothers you, run the demos in the terminal instead.

**How to check:** the demo shows a real result, lasts 5 to 10 seconds, and typing continues on the right line.

## Point 4: a bit less zoom

Find out how strongly and how often the video zooms today, lower the zoom a little, and choose the final value from short samples.

**The improvement**

1. Desktop Claude reports the zoom value or values the project uses now, how the zoom is made, and when and how often the video zooms in and out.
2. Make the zoom a setting, so it is easy to change. If there are several zoom values, lower each one by the same share.
3. Make 20-second samples of the same part: today's zoom, a bit less, and less again. Add one sample with today's zoom strength but fewer zoom changes. You pick.
4. Keep each zoom movement smooth, about 0.6 to 0.8 seconds, with no jump.
5. If the zoom jumps at a cell change, see point 1.
6. If the text is hard to read with less zoom, desktop Claude shows you a sample with a slightly bigger editor font. The font is not changed without your OK.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| The project's own zoom step (how it is made is not known yet; desktop Claude will report it) | Shows a smaller part of the screen, enlarged | If it cuts out an area and enlarges it: on a 1920×1080 video, zoom 1.2 shows an area of 1600×900, and zoom 1.5 shows only 1280×720. |
| ffmpeg crop and scale (only if the project needs a tool for this) | Does the same cut-and-enlarge on the finished frames | Cut 1600×900 around the active line and enlarge it to 1920×1080. |
| VS Code setting `editor.fontSize` (only with your OK) | Bigger text, so less zoom is needed | For example from 14 to 16. |

**Example:** if today's zoom is 1.5, make samples at 1.5, 1.35 and 1.2, and choose the one that feels right.

**How to check:** the zoom is clearly gentler than today, the text is still readable, and no zoom change is sudden.

## Point 5: start coding quickly, explain when the code needs it

Cut the long blackboard explanation at the start, show the first code soon after the intro, and move each explanation to the line where the idea is first used.

**The improvement**

1. Desktop Claude first reports what the first two minutes of a lesson contain today, and how long each part is.
2. The intro and the outro with your face stay as they are.
3. Shorten only the blackboard explanation at the start. The first code is on screen within about 20 seconds after the intro.
4. Explain each idea when the code uses it, by voice while the code stays on screen: while typing that line, and later also in the walkthrough from point 2.
5. Use the blackboard only when it is needed, for at most about 15 seconds. Move to it and back smoothly, with no hard cut, and return to the same place in the code.
6. Do not delete today's explanations. Split them and move each part to the line where it belongs.
7. Check every lesson against the two limits: the time from the intro to the first code, and the longest blackboard part.

**Tools and examples**

| Tool | What it does here | Example |
| --- | --- | --- |
| The lesson script (the list of parts the project plays; desktop Claude will report how lessons are stored) | Puts the code first and attaches each explanation to a line | "What is a loop" moves from the start of the lesson to the line where `for` is first typed. |
| Two time limits as settings | Stop long blackboard parts from coming back | First code within 20 seconds after the intro. No blackboard part longer than 15 seconds. |
| MuseTalk and Chatterbox (already used) | The intro face and voice stay as they are | Nothing changes here. |

**Example timeline**

| When | What is on screen |
| --- | --- |
| Start | The intro with your face, as today |
| Within 20 seconds after the intro | VS Code is open and the first line is typed |
| At the line with `for` | The voice explains how a loop repeats while the code stays on screen. A short blackboard note only if needed |
| End | The outro, as today |

**How to check:** the first code appears within about 20 seconds after the intro, and no blackboard part is longer than about 15 seconds.

## What I found online, and how it was checked

| Finding | Helps point | Example | How it was checked |
| --- | --- | --- | --- |
| Playwright video recording has a size option and a frame-rate option. By default the size shrinks to fit 800×800 and the frame rate is 25. | 1 | Record at the full window size and at the project's frame rate. | Read in the documentation text inside Playwright 1.65. An earlier version of this plan said there was no frame-rate option. That was wrong. |
| Inside VS Code, a Playwright wheel step moves a fixed distance, not the number of pixels sent. | 1 | 15 steps moved 750 pixels, not 300. With wheel sensitivity 0.4, each step moved 20 pixels. | Tested on VS Code's editor part, not in a real VS Code notebook. |
| Playwright's screencast recording can show a card or a chapter title for a set time. It shows only in screencast recordings, not in pictures taken step by step. | 3 (a later option) | A card `max(3, 9, 5) → 9` for 4 seconds. | Tested. |
| Playwright pictures at device scale factor 2 are twice as wide and twice as high. | 4 (only if zoomed text looks soft) | A 1280×720 window gives a 2560×1440 picture. | Tested. |
| Whisper can estimate a time for every word. Whisper calls the option experimental. | 2 | The highlight moves close to the right word. | Checked in Whisper's source code. Accuracy not tested. |
| VS Code's line highlight in a notebook shows only while the cursor is in that cell, and has no fill colour by default. | 2 | A soft fill colour makes the explained line clear. | Checked in VS Code's source code and tested on its editor part. |
| A small VS Code extension can colour a whole line (a "decoration"). | 2 | A soft bar on the explained line. | Seen in the list of VS Code extension options. Not tested. |
| Python's `ast` cannot read a cell that is not valid Python. | 2 | Two course cells are broken on purpose and must skip the check. | Tested on the course notebooks, read only. |
| Chatterbox's GitHub page says it is retired since August 2026 and no longer maintained. | All | Your installed copy keeps working, but gets no fixes. Keep a safe copy of the working install and its model files. | Read on its GitHub page. Your installed copy was not tested. |
| Learning research (Mayer's multimedia principles): point at the important part, show a thing while the voice talks about it, use short parts, and introduce key ideas first. | 2, 5 | The highlighted walkthrough, and explaining an idea when the code uses it. | Search results only. The pages could not be opened from my environment. |
| VHS, a tool that records scripted terminal sessions. | 3 | Not a fit: it draws its own terminal, so it would not look like your VS Code. | Checked in its README. |

**Sources:** [Playwright screencast docs](https://github.com/microsoft/playwright/blob/main/docs/src/api/class-screencast.md) · [Playwright video docs](https://github.com/microsoft/playwright/blob/main/docs/src/videos.md) · [Whisper transcribe.py](https://github.com/openai/whisper/blob/main/whisper/transcribe.py) · [VS Code API typings](https://github.com/microsoft/vscode/blob/main/src/vscode-dts/vscode.d.ts) · [VS Code Python extension](https://github.com/microsoft/vscode-python) · [Chatterbox](https://github.com/resemble-ai/chatterbox) · [VHS](https://github.com/charmbracelet/vhs). Search only, not opened: [Mayer's principles (UNH)](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf).

**Not checked:** the project's own code, anything inside a real VS Code window (the tests used VS Code's editor part in a browser), a real video recording in my test environment, and how these changes look in your real lessons.

## Prompts for desktop Claude Code

Use this order: point 1, then 4, then 5, then 2, then 3. Give one prompt at a time and judge the sample before going on. Start each prompt with these lines:

```text
This is an improvement to my existing course video project. Do not rebuild it. Keep the recording method, frame rate, typing speed, voice, subtitles and face clips as they are unless this prompt says otherwise. Do not upgrade any tool without asking me. First look at how the project does this today and tell me in a few lines. After the change, the voice, the subtitles and the picture must still match in time: check this in the sample and tell me the result. Also tell me how much longer or shorter the lesson becomes.
```

**Point 1: natural move between cells**

```text
Improve how my videos move from one notebook cell to the next. Today it looks like a new page or a cut.
1. First find the cause and tell me: is there only one picture per step, is each cell a separate clip, does the zoom jump at the cell change, or is the notebook reloaded?
2. Keep one notebook open for the whole lesson and add each new cell below the last one.
3. Show the move: the empty cell appears, the page glides down in about half a second, the cursor blinks, then typing starts. For the glide use many small scroll steps with a picture after each, or continuous recording.
4. VS Code may move a fixed distance for each wheel step. Measure it. If the steps are too big, lower VS Code's wheel sensitivity or use its smooth scrolling. Wait until the page has moved before each picture.
5. If the zoom jumps at a cell change, keep the zoom the same or make it a smooth move, and tell me which you chose. If clips are joined, the first picture of a clip must equal the last picture of the previous clip.
6. Make the glide time a setting. Show me a 30-second sample with two cell changes before changing all lessons, and tell me what you changed.
```

**Point 2: line-by-line walkthrough**

```text
Add a second explanation after the code is complete. Keep today's narration while typing.
1. When: in a notebook, after a cell is fully typed, has run once and its output has been explained as today. In a .py file, after the whole file is typed and has run once: say one sentence about the file, then explain each function, then the main part. Make "before the run or after the run" a setting; the default is after the run.
2. Go through the code line by line. Move the cursor to the line being explained and keep the cursor inside the cell, so VS Code's normal line highlight shows. If the highlight is hard to see, show me a sample with a soft fill colour before you change it.
3. What to say, in one or two short sentences per line. For every imported module: what it is for. For every function or class the lesson creates: what it does, what it takes, what it gives back and why we need it. For every ready-made function the code uses (for example max, len, print), the first time it appears: what it does, what goes in, what comes back. For every other line, including else, except and finally lines: what it does. Use real values where the run already shows them (the values in the call and the printed output); do not build anything new to trace values. Skip comment lines and empty lines. Do not repeat the output explanation in full.
4. You write the explanation for every line and save it with the lesson. I only review it.
5. Before recording, check that every code line has an explanation. Use Python's built-in ast module to list the imports, functions, classes, statements and function calls. If something is missing, list it for me; do not stop the other lessons. A lesson that has no explanations yet must still be made the way it is made today.
6. Some cells show wrong code on purpose, and some notebook lines start with % or !. The ast module cannot read these. Skip the check for them, explain the lines, then explain the error message.
7. Each step lasts as long as its spoken sentence. Use the way the project already makes and times its audio. Use Whisper word times only if you cannot otherwise tell when each line's sentence starts.
8. Show me a 30-second sample with one function first.
```

**Point 3: quick function demo**

```text
Add quick function demos.
1. First tell me how lessons are stored today and where a demo mark would go.
2. When you prepare a lesson, choose the demos yourself: when a ready-made function is used for the first time in the course (for example max), add one short demo before that line, for example: before line 8, show max(3, 9, 5). I can add, change or remove a demo by hand.
3. When typing reaches that line, pause the main code.
4. In a notebook: add a temporary cell below, type the call, run it so the real result shows, say one sentence, then delete the temporary cell. A temporary cell uses up a run number. Tell me if this shows, and offer to run the demos in the terminal instead.
5. In a .py file: type the call at the Python prompt in the terminal so the real result shows, say one sentence, then clear the terminal. Do not change the file. Tell me if you had to do it another way.
6. Go back to exactly the line where typing stopped and continue.
7. One short call per demo, typed at the normal speed, about 5 to 10 seconds in total. If it does not fit, use a shorter call; do not type faster. Results must come from really running the code. Only simple calls that do not change the lesson's variables.
8. Show me a 30-second sample first.
```

**Point 4: a bit less zoom**

```text
Reduce the zoom a bit.
1. First tell me the zoom value or values the project uses now, how the zoom is made, and when and how often the video zooms in and out.
2. Make the zoom a setting. If there are several zoom values, lower each one by the same share.
3. Make 20-second samples of the same part: today's zoom, a bit less (for example 1.5 becomes 1.35), and less again (for example 1.2). Add one more sample with today's zoom strength but fewer zoom changes. I will choose.
4. Keep each zoom movement smooth, about 0.6 to 0.8 seconds, as a setting.
5. If text is hard to read with less zoom, tell me and show a sample with a slightly bigger editor font. Do not change the font without my OK.
```

**Point 5: code first**

```text
Start the code sooner.
1. First tell me what the first two minutes of a lesson contain today and how long each part is.
2. Leave the intro and the outro with my face as they are. Shorten only the blackboard explanation at the start.
3. Move the long explanations from the start to the line or cell where each idea is first used. Prefer to explain by voice while the code stays on screen. Do not delete content: split it and move it.
4. Use the blackboard only when it is needed. Move to it and back smoothly, with no hard cut, and return to the same place in the code.
5. Make these two limits settings: first code on screen within 20 seconds after the intro, and no blackboard part longer than 15 seconds. List every lesson that breaks one of them.
6. Show me the first minute of one lesson first.
```

## Order of work

Do point 1 first, because the zoom in point 4 and the highlight in point 2 depend on a smooth, continuous picture. Then 4, 5, 2 and 3.

| Step | Point | What to look for in the sample |
| --- | --- | --- |
| 1 | Point 1: natural move between cells | No new-page feeling; the page glides; the zoom does not jump |
| 2 | Point 4: a bit less zoom | Gentler than today, text still readable, no sudden change |
| 3 | Point 5: code first | First code within about 20 seconds after the intro; no blackboard part longer than about 15 seconds |
| 4 | Point 2: line-by-line walkthrough | Every line is highlighted and explained in turn |
| 5 | Point 3: quick function demo | Real result, 5 to 10 seconds, typing continues on the right line |

In every sample, also check that the voice and the subtitles still match the picture.

All changes happen in the video project on your desktop. Nothing is written to the course repo `learn-python-course`.
