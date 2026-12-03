# Python course videos: five style improvements (spec for the recording pipeline)

Owner: Akhilesh Kumar. Course: "Learn Python from Basic to Advanced" (code in the repo `akhilims/learn-python-course`).
The videos are screen recordings of VS Code: code typed line by line in a notebook (`.ipynb`) or a `.py` file, run, then explained.
This file is the owner's teaching style. The recording pipeline lives on the owner's desktop (it is NOT in this repo or in
`learn-python-course`). An agent that has that code should apply every point below, add tests, and report what changed.

## 1. Continuous look: no "new page" between cells
**Problem:** when the writing moves from one notebook cell to the next, it looks like a new page appears (a cut), not like one
continuous screen recording.
**Wanted:** the same window, the same editor, the same theme, all the time. A new cell appears in place under the previous one, and
the view glides down to it. It must feel like a person typing in one VS Code window.
- Never re-render, reload or re-open the notebook between cells. No fade, no flash, no full-screen redraw.
- Insert the next cell in the existing notebook (VS Code command `notebook.cell.insertCodeCellBelow`, or Esc then B), then type.
- Scroll with an eased motion of at least 0.4 to 0.6 seconds (small wheel steps, or a virtual camera pan if the pipeline
  records at high resolution and crops). Never jump.
- Keep the cursor visible and typing at a human, steady speed. Keep the output area opening in place under its cell.
- Test: from the frame-by-frame difference of a recording, no frame pair may change more than a set share of the screen except
  during a scroll or a run; the scroll must last at least 0.4 s.

## 2. After the code is complete: explain it line by line
**Problem:** when a function is written, the video does not explain well what it does.
**Wanted:** write the whole block first. When the code is complete, do a second pass, a *walkthrough*: move a highlight bar down
the code and explain each line or statement in plain words, in order. Do this in notebooks and in `.py` files.
- Every `import` (what the module is for), every `def` and `class` (what it is, its parameters, what it returns, why we need it)
  and every other line must get a spoken explanation. Nothing is skipped.
- Build the walkthrough as data: a list of `{lines: [start, end], narration: "..."}` per code block, written or generated for
  the lesson, then played while the highlight moves. Dim the other lines while one is explained.
- Narration rules: short (1 to 2 sentences per line), plain words, mention real values ("x is 4 here, so the result is 8").
- Test: every `def`, `class` and `import` is covered by at least one segment, and all lines of the block are covered in order.

## 3. Quick peek: show what a function does with a value, then go on
**Wanted:** when a function is written, or a built-in such as `max` is needed, show a small card for about 3 to 4 seconds that
shows a call with real values and the result, for example `max(3, 9, 5)  ->  9`. Then remove the card and carry on writing at the
main line (for example line 8) where the function is used.
- Source of the card: a marker in the lesson, such as `# peek: max(3, 9, 5)` or a list in a sidecar file. The result is computed by
  really running the call (in a separate process with a time limit, only for safe, pure calls), never typed by hand.
- The card appears next to the function, does not cover the code being written, and disappears by itself. Writing then resumes
  exactly where it was.
- Test: the shown result equals the real result; the card lasts 3 to 4 seconds; the cursor position after the card is unchanged.

## 4. Less zoom
**Problem:** the camera zooms in too much.
**Wanted:** a gentle zoom only.
- Cap the zoom at about 1.15 to 1.25 times (a setting `max_zoom`, default 1.2). Never go beyond it.
- Ease in and out over 0.6 to 0.8 seconds. Do not change zoom more often than about every 6 seconds. Follow the active line
  smoothly instead of jumping.
- Prefer a normal view while typing; zoom slightly only for the line or output being explained.
- Test: the measured zoom in every frame is at most `max_zoom`.

## 5. Start coding fast: no long blackboard at the start
**Problem:** the lesson opens with a long blackboard explanation.
**Wanted:** go to the code almost at once. Explain a concept at the moment the code needs it ("just in time"), beside the code.
- A blackboard or diagram is allowed only as a short card (about 10 to 15 seconds at most) at the moment it is needed, then back to code.
- Setting `intro_max_seconds` (default about 15). Anything longer is moved to the place in the code where it is used.
- Test: the first code appears within the intro limit; blackboard segments are short and come after the first code line.

## Order of work and how to report
1. Read the pipeline code and find where each of the five things is decided (cell switching, zoom, intro, explanation).
2. Make the changes as settings with the defaults above, so the owner can adjust them.
3. Add the tests listed in each point, run all tests, and show one short sample recording for the owner to judge.
4. Report: what was changed, what could not be done and why, and anything that needs the owner's decision.
