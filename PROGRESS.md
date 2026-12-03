# Progress (keep this up to date: ask Claude to update it before finishing a session)

## Done
- Tool `course-video-maker`: script -> narrated portrait/landscape video. Characters with lip-sync, blinking, hair styles,
  random looks per video (`colors: random`, `seed:` to keep one), reel captions, `stage: both|speaker`.
- Boards: points, flow, code (shrinks to fit, runs for real), CSV/Excel table, charts (bar, line, scatter with r, pie,
  histogram), pictures. Long text is shrunk or wrapped, never clipped. Too-long code is cut and flagged.
- `--check` (validates a script in seconds), batch render, `--hd` (1080x1920), `--seed`, voice sampler `voicetest`.
- Sprite support (own character pictures) for more realistic people: see README.
- Story intro mode (landscape, no boards) and `python -m lessonvideo.join` to glue an intro in front of a screen recording.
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

## Course videos (owner's plan)
- The owner's Python course lessons are 1920x1080 screen recordings (VS Code + Claude Code). Each gets a 5-15 s animated
  story intro (made with this tool, then joined with `lessonvideo.join`).
- The owner has VRM (VRoid, anime style) characters and an NVIDIA RTX 4050 (they think) graphics card. Plan: an anime-look
  version using the VRM files, rendered with three-vrm in headless Chromium or Blender. Waiting for one `.vrm` file
  (the chat upload failed; options: GitHub upload, a private repo, or the owner tests on the desktop). Keep `.vrm` files out of this public repo.
- Wanted: versatile scenes (one or many characters, forest, animals, dashboard, table). Plan = layers: background image,
  props (PNG), 1..N characters, content panel (table/chart/dashboard/code), camera moves, sound. Not built yet. Anime artwork
  must come from the owner (images with a licence that allows video use); Claude cannot draw anime art.

- `ASSETS_CC0.md` written: CC0-only sources, search words, folder and catalogue layout, and the steps for an agent that explores them.

- Scene engine with PLACEHOLDER art drawn in code (`scenes.py`): `@scene classroom|forest|street`, `@crowd N`, `@headline`,
  `@label`, `@camera zoomin|zoomout`, `@sfx ding|pop|whoosh|boing`. Demo: `examples/classroom_story_reel.txt`.
  Owner's verdict: the placeholder look is NOT close to the quality wanted (painted classroom, expressive characters, crowd from
  behind, like popular story reels). The gap is the artwork. Next: `@background`/`@prop` that take real pictures, character
  parts (eyes, mouths) from pictures, crowd figures from pictures. Art must come from an image generator or an artist.
  Do not copy another channel's characters or branding.

- Toon look (`style: toon`, `toon.py`): outlined full-body characters (boy, girl, teacher, uncle, kid), coloured headline box with
  emoji*N, big `@card`, `@props` (bags, books), toon classroom. Demo `examples/toon_classroom_reel.txt`. Closer to the owner's
  reference reels than the classic look, but still simpler than hand-drawn art.

- Moving scene `@scene jungle_bus` (`jungle.py`): parallax scrolling jungle with animals, a bouncing toon bus with turning
  wheels, the cast talking from the windows. Demo `examples/jungle_bus_reel.txt`. The owner's example of a versatile scene.
  The tool is NOT tied to one scene: each new scene/prop/character type must be drawn once (or supplied as pictures), then any
  script can use it. Planned sets: village street, shop, office, home, more props, more character types.

- GENERAL scene engine (`scenegraph.py`): `@layer` (tiled, scrolling picture) and `@item` (placed picture with bob, drift, spin,
  shake, pulse; z=back/front). Any PNG works, so a new scenario needs pictures and script lines, not new Python.
  Demo: `examples/train_desert_reel.txt` + `examples/assets/` (made by `examples/make_demo_assets.py`). The classroom and jungle
  bus are still special hand-coded scenes; they could be rebuilt from pictures. Still to do: asset catalogue + planner prompt
  (an AI turns a plain prompt into these lines using only catalogue pictures), and getting pictures (CC0 packs, SVG, image generator).

- `python -m lessonvideo.jumps video.mp4` (in the tool repo only): finds sudden jumps in any video. Made to locate the "new page"
  jumps in the owner's Python course videos (a separate pipeline on the owner's desktop, not in this repo and NOT in
  `learn-python-course`; never write to the course repo). The five requested course-video improvements are in
  `COURSE_VIDEO_IMPROVEMENTS.md`; we go one by one, point 1 (smooth cell-to-cell look) first.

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
