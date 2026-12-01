# Progress (keep this up to date: ask Claude to update it before finishing a session)

## Done
- Tool `course-video-maker`: script -> narrated portrait/landscape video. Characters with lip-sync, blinking, hair styles,
  random looks per video (`colors: random`, `seed:` to keep one), reel captions, `stage: both|speaker`.
- Boards: points, flow, code (shrinks to fit, runs for real), CSV/Excel table, charts (bar, line, scatter with r, pie,
  histogram), pictures. Long text is shrunk or wrapped, never clipped. Too-long code is cut and flagged.
- `--check` (validates a script in seconds), batch render, `--hd` (1080x1920), `--seed`, voice sampler `voicetest`.
- Sprite support (own character pictures) for more realistic people: see README.
- Languages: English (used), Hindi and Bengali exist but the owner wants English only.
- Tests: all passing at last run (199).

## Reels made (scripts in `course-video-maker/examples/`, publishing text in `course-video-maker/publishing/`)
| Reel | Script | Length | Status |
|---|---|---|---|
| What is correlation (r) | `correlation_reel.txt` | ~65 s | script + title/description ready |
| Mean vs median (funny) | `mean_vs_median_reel.txt` | ~55 s | script + title/description ready |
| Correlation vs causation (funny) | `correlation_vs_causation_reel.txt` | ~45 s | script + title/description/pinned comment ready |
Nothing has been uploaded to YouTube by Claude. The owner uploads and sets the Related video link in YouTube Studio.

## In progress / waiting for the owner
- Run `python -m lessonvideo.voicetest` on the desktop, listen, send the two voice names (one male, one female) so they
  become the defaults. Then re-render all reels with natural voices.
- Confirm the course video ID `whLfm1EyfHw` is the right "Python for Data Analysis" course before linking it.

## Next ideas (owner chose the funny, plain-words, ~40 s style)
Statistics: standard deviation (two cricketers, same average), outliers, probability (coin toss), sample vs population.
Python: loops (script exists: `loops.txt`), lists, if/else, reading a CSV with pandas.

## Known limits
- Characters are cartoon-style. For realistic people, supply sprite pictures (README, "Your own, more realistic characters").
- Code over about 17 lines does not fit the board; split it over two `@code` blocks.
- Hindi/Bengali voices exist; the robotic offline voice (`--tts espeak`) is only a fallback.

## Decision log
- Portrait 9:16 reels for Shorts/Reels; English; both characters on screen; funny, plain words, everyday examples.
- Look changes per video (wall, floor, board, clothes); skin and hair stay the same.
- The audit-dashboard files were removed from this branch on purpose; `main` still has them.
