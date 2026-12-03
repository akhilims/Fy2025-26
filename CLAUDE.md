# Project: narrated 2D reels from a text script

All code is in `course-video-maker/` (Python). A lesson script (`.txt`) becomes a portrait 9:16 reel: two animated
characters talk, captions highlight each word, a blackboard shows points, flow diagrams, charts, tables, pictures or
code (run for real). Python does the video; Claude is only needed to write the script.
Full guide for the owner: `GUIDE.md`. What is done and next: `PROGRESS.md`. Tool reference: `course-video-maker/README.md`.

## Start of every session
1. Read `PROGRESS.md` (short). It says what is done, what is in progress and what the owner decided.
2. Do only the task asked. Do not re-read the whole code base; the README and examples are enough to write a lesson.

## Making a new lesson (cheapest path, no code changes)
1. Copy `course-video-maker/examples/mean_vs_median_reel.txt` as the pattern. Write the new script in `course-video-maker/examples/`.
2. `python -m lessonvideo examples/NEW.txt --check` (data files, columns, code, length; takes seconds).
3. Render: `python -m lessonvideo examples/NEW.txt --hd -o NEW.mp4` (add `--tts espeak` if edge-tts has no internet).
4. Write the YouTube title, description, tags and pinned comment into `course-video-maker/publishing/NEW.md`.
5. Add a line to `PROGRESS.md`, run `python -m pytest -q`, commit, push.

## Script rules (the owner's style decisions)
- English only. Portrait reels. Both characters on screen (`stage: both`). `colors: random` (skin and hair never change).
- Plain words, one idea per scene, everyday examples, funny. About 40-45 seconds = 100-110 words (--check estimates it).
- A board shows with the line right AFTER its `@` directive. Put `@points/@chart/...` just BEFORE the line that talks about it.
- Keep code lines under about 35 characters and code under about 15 lines. Longer is shrunk, then cut and flagged by --check.
- Chart data goes in a CSV next to the script. Invented demo data is fine, but the numbers the characters say must match it
  (add a test, see `tests/test_features.py`).
- Do not use "billionaire" claims or real people's names. Use made-up characters like Seth Ji.

## Code rules
- Work on branch `claude/github-command-required-silqkt`. Never push to `main`. The old audit-dashboard files were deleted
  on this branch on purpose (owner's request); do not restore them unless asked.
- `python -m pytest -q` must pass before every commit (about 20 s). Add a test for every bug fixed.
- Videos (`*.mp4`, `*.mp3`, `*.wav`) are not committed. Scripts, data, tests and publishing notes are.
- Keep it simple: no new dependencies unless needed (`pillow, edge-tts, pandas, openpyxl, matplotlib, pytest`).

## Not verified yet (say so honestly, do not claim it works)
- Natural voice quality of `edge-tts`: it was blocked in the cloud sandbox, so it was never run. First real run is on the
  owner's computer. Audio has never been listened to by Claude; only frames and timing were checked.
- The owner's two chosen voices (run `python -m lessonvideo.voicetest`, then set them as defaults for Aman and Priya).

## Assets
Backgrounds, props, models and sounds: CC0 only. See `ASSETS_CC0.md` (sources, rules, how an agent explores and records them).
Keep asset files out of this public repo.

## Python course videos (a different tool)
The owner's YouTube course (code in `akhilims/learn-python-course`) is recorded by a separate pipeline on the owner's desktop. Its
requested style changes are in `COURSE_VIDEO_IMPROVEMENTS.md`.

## Token saving
Start a new session per lesson. Do not paste long output. Use `--check` before rendering. Keep this file short.
