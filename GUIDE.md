# Complete guide: your funny stats and Python reels

This repo makes short portrait videos (Shorts / Reels). Two cartoon characters, Aman and Priya, talk with moving mouths and
karaoke captions. A blackboard shows points, charts, tables or Python code. **Python makes the video. Claude is only needed
to write the lesson script**, so each new video costs very few tokens.

## 1. Set up on your desktop (once)

1. Install **Python 3.9 or newer** (python.org). Tick "Add Python to PATH".
2. Install **ffmpeg**. Windows: open a terminal and run `winget install Gyan.FFmpeg`. Mac: `brew install ffmpeg`.
   Close the terminal and open a new one. Check with `ffmpeg -version`.
3. Get the code:
   ```
   git clone https://github.com/akhilims/Fy2025-26.git
   cd Fy2025-26
   git checkout claude/github-command-required-silqkt
   cd course-video-maker
   pip install -r requirements.txt
   ```
4. Test it (about 20 seconds). Every test should pass:
   ```
   python -m pytest -q
   ```

Always run the commands below from inside the `course-video-maker` folder.

## 2. Make your first video

```
python -m lessonvideo examples/correlation_vs_causation_reel.txt --hd -o causation.mp4
```
- It makes the voices (natural `edge-tts` voices, needs internet), draws the frames and joins everything into `causation.mp4`.
- `--hd` makes 1080x1920, the right size for Shorts and Reels.
- It prints `Look #11`. Every video gets a new random look (wall, floor, blackboard, clothes). To get the same look again add
  `--seed 11`. Skin and hair never change.
- No internet? Add `--tts espeak` for the robotic offline voice (only a fallback).

**Check a script first, without making a video** (takes seconds, catches mistakes in data files, columns and code):
```
python -m lessonvideo examples/NEW.txt --check
```
It also tells you the estimated length. Make several videos at once: `python -m lessonvideo a.txt b.txt --hd -d videos`.

## 3. Choose better voices (do this once)

```
python -m lessonvideo.voicetest
```
It saves a sample of 10 English voices in `voice_samples/`. Listen, pick one male and one female, and tell Claude the two
names (for example `en-US-AndrewMultilingualNeural` and `en-US-AvaMultilingualNeural`). Claude sets them as the defaults.
You can also set a voice per character in the script. To slow a voice down, add a speed like `-10%`.
Natural voices were never tested by Claude (they were blocked in its sandbox). If one fails, the message says why; send it to Claude.

## 4. How Claude Code on your desktop knows what is done

Claude does not remember old chats. It reads files in the repo instead:
- **`CLAUDE.md`** is read automatically every time you start Claude Code in this folder. It says what the project is, the style
  rules and the steps for a new lesson. It is short on purpose, to save tokens.
- **`PROGRESS.md`** says what is done, what is waiting for you, and what is next. Claude reads it at the start.
- **`course-video-maker/publishing/`** keeps the title, description, tags and pinned comment of every reel.

**Keep it in sync:** at the end of every session say: *"Update PROGRESS.md with what we did and what is next, run the tests,
commit and push."* Next time, start with `git pull` so you have the latest.

Start Claude Code from the repo folder (`cd Fy2025-26` then `claude`).

## 5. Make a new video with little Claude usage

Start a **new session** for each lesson (a long chat re-reads everything and costs more). Paste this, and change the topic:

> Read CLAUDE.md and PROGRESS.md. Write a funny 40 second reel script on **standard deviation** (two cricketers with the same
> average), with a chart if useful. Follow the script rules. Run --check, render with --hd, write the publishing notes, update
> PROGRESS.md, run the tests, commit and push.

Or write the script yourself for free: copy `examples/mean_vs_median_reel.txt` and change the lines.

## 6. Script cheat sheet

```
title: Standard deviation
orientation: portrait          # or landscape
subtitles: caption             # karaoke captions (bubble, both, off)
stage: both                    # both characters on screen (speaker = only who talks)
colors: random                 # new look every video (fixed = colours as written)
seed: 11                       # optional, keeps one look
character: Aman | #3c6ec8 | | | | male | short
character: Priya | #c04a8a | | | | female | long

@chart cricket.csv match runs bar Runs per match
Aman (worried, pause=0.3): My line of speech.
Priya (happy, others=surprised): Her answer. The mood is neutral, happy, worried or surprised.
```
- **A board shows with the line right AFTER its `@` line.** Put the `@` line just before the line that talks about it. It stays until the next board or `@clear`.
- Boards: `@points Title | item | item` · `@flow Title | step | step` · `@table file.csv highlight=column Title` ·
  `@chart file.csv x y bar|line|scatter|pie|hist Title` (for hist repeat the column) · `@image picture.png Title` ·
  `@code run Title` … `@end` (`run` shows the real output).
- Data files (CSV or Excel) sit next to the script. Keep code lines under about 35 characters and code under about 15 lines.
- About 100 to 110 words gives 40 to 45 seconds.
- Hair: `none short long bun ponytail`. Skin colour can be set per character. Your own character pictures: see README.

## 7. Upload

For each reel open `course-video-maker/publishing/<reel>.md` and copy the title, description (the first two lines are what viewers
see), tags and pinned comment. In YouTube Studio set the **Related video** to your course (confirm the video ID first).
Say in a comment that the chart data is made up if someone asks.
Only use the `#Python` hashtag on videos that show Python code.

## 8. If something goes wrong

| Problem | Fix |
|---|---|
| `ffmpeg was not found` | Install ffmpeg, open a new terminal. |
| `edge-tts failed` / no sound | Check internet. Try `--tts gtts`, or `--tts espeak` as a last resort. Send the message to Claude. |
| `--check` says a column is missing | The CSV column name in the script must match exactly. |
| `--check` says the code has too many lines | Split it over two `@code` blocks. |
| Video is too long | Cut words. About 2.6 words per second. |
| Text looks tiny on the blackboard | Shorter lines of code or shorter bullet points. |
| Hindi text shows boxes | Install a Devanagari font (Windows has Nirmala UI). Hindi is optional; you chose English. |

## 9. What is where

```
CLAUDE.md          rules Claude reads automatically
PROGRESS.md        what is done and next
GUIDE.md           this guide
course-video-maker/
  lessonvideo/     the code (script reader, voices, drawing, video)
  examples/        reel scripts and their data (CSV)
  publishing/      titles, descriptions, tags, pinned comments
  tests/           automatic checks (python -m pytest -q)
  README.md        full tool reference
```
The old audit-dashboard files were removed from this branch on purpose. The `main` branch still has them.
