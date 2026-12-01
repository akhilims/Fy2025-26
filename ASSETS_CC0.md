# CC0 assets for the story scenes (for the agent to explore and use)

**Rule: use CC0 assets only.** CC0 means "public domain, free for any use, no credit needed". It is the safest licence for a
monetised YouTube course. If a file is not clearly CC0 on its own page, do not download it. Ask the owner instead.
Site terms change, so confirm the licence on each asset's own page, every time.

## 1. Where to look (CC0 sources)

| Source | Good for | How to be sure it is CC0 |
|---|---|---|
| **Kenney** — kenney.nl/assets | 2D and 3D kits: nature, city, vehicles, furniture, characters, UI, sounds | Everything on the site is CC0 (stated on each asset page). |
| **Quaternius** — quaternius.com | low-poly 3D nature, trees, animals, vehicles, buildings, characters | Free packs are CC0 (stated on each pack page). Skip paid or Patreon-only packs. |
| **Poly Haven** — polyhaven.com | skies and backgrounds (HDRIs), textures, 3D models | All assets are CC0. |
| **ambientCG** — ambientcg.com | textures (grass, road, wood, brick) | All assets are CC0. |
| **Sketchfab** — sketchfab.com | many 3D models (animals, buses, rooms) | Use the licence filter **CC0 Public Domain**, then re-check the model page. Also needs "Downloadable". |
| **OpenGameArt** — opengameart.org | 2D sprites, backgrounds, 3D models, music, sound effects | Mixed licences. Filter **Licence = CC0** and re-check each page. |
| **itch.io free assets** — itch.io/game-assets/free | sprite packs, backgrounds, 3D packs | Mixed. Use the **CC0** tag and re-check the licence on the page. |
| **Freesound** — freesound.org | sound effects (door, laugh, ding, bus engine) | Filter **Licence = Creative Commons 0**. |

Not CC0, so **not allowed here** (they have their own terms; ask the owner first): Mixamo, VRoid Hub avatars, Pexels, Pixabay,
Unsplash, most Sketchfab models, anything labelled CC-BY or non-commercial.

## 2. What to find first (search words)

| Scene | Look for | Prefer |
|---|---|---|
| Moving bus with people | `bus`, `city bus`, `road`, `street`, `city kit` | side-view PNG or `.glb`; a seamless road or city strip |
| Forest | `forest`, `trees`, `nature kit`, `pine`, `bushes`, `forest hdri` | low-poly pack from Quaternius or Kenney |
| Animals | `deer`, `fox`, `bird`, `dog`, `cat`, `cow`, `animals pack` | models with an idle animation if available |
| Classroom or office | `classroom`, `office`, `desk`, `chair`, `furniture kit`, `laptop` | Kenney furniture kit |
| Village or shop | `village`, `hut`, `shop`, `market`, `house` | low-poly buildings |
| Sky and weather | `sky hdri`, `clouds`, `sunset` | Poly Haven |
| Extra people (crowds) | `character`, `people`, `person low poly` | CC0 characters only; otherwise the tool draws simple extras |
| Sounds | `bus engine`, `ding`, `laugh`, `door`, `birds`, `footsteps` | Freesound (CC0 filter) |
Pick **one visual style** (for example low-poly) and keep to it, so scenes match.

## 3. Where files go (on the owner's computer, NOT in this public repo)

```
assets/
  backgrounds/   forest_day.jpg  city_road.jpg
  props/         bus.png  deer.png            (PNG with transparent background)
  models/        bus.glb  forest_trees.glb    (.glb preferred)
  sounds/        bus_engine.wav  ding.wav
  LICENSES.md
  catalog.json
```
Simple lowercase names with underscores. These are the ids used in scripts (`@background forest_day`).

## 4. Record every asset in `assets/LICENSES.md`

```
| id          | file                  | source URL                       | author | licence | date added |
|-------------|-----------------------|----------------------------------|--------|---------|------------|
| forest_day  | backgrounds/forest_day.jpg | https://polyhaven.com/a/...  | ...    | CC0     | 2026-12-01 |
```
No credit is needed for CC0, but keeping the source link proves the licence if anyone asks.

## 5. The catalogue the planner reads (`assets/catalog.json`)

```json
[
  {"id": "forest_day", "type": "background", "file": "backgrounds/forest_day.jpg", "tags": ["forest", "nature", "trees", "calm"]},
  {"id": "deer",       "type": "prop",       "file": "props/deer.png",              "tags": ["animal", "deer", "forest"]},
  {"id": "bus",        "type": "prop",       "file": "props/bus.png",               "tags": ["bus", "travel", "city", "journey"]}
]
```
The AI that writes lesson scripts is given only these ids and tags, so it can only pick assets that really exist.
(The `@background`, `@prop` and catalogue loader are planned, not built yet. See PROGRESS.md.)

## 6. Instructions for an agent that explores and downloads

1. Read this file and `PROGRESS.md`. Work only on assets for the scenes the owner names.
2. For each wanted item, search the sources in section 1, in that order. Use the CC0 filter where the site has one.
3. Open the asset's own page and **confirm it says CC0 / Public Domain**. If it says CC-BY, non-commercial, or you cannot tell, skip it.
4. Download `.glb` for 3D (or PNG/JPG for 2D). Keep files small (under about 20 MB each). Rename to the simple id.
5. Add the row to `assets/LICENSES.md` and the entry to `assets/catalog.json` with 3 to 6 useful tags.
6. Never put the assets in the public git repo. Never download from sources not listed here. Do not invent a licence.
7. At the end, report: what was added, what was not found, and anything that needs the owner's choice.

## 7. Known gaps (CC0 usually does not have these)

- An Indian city bus, auto-rickshaw, or village scene in the owner's style.
- Anime-style characters and animals. The anime look comes from the owner's own VRM characters.
- Animals with walking animations, in the same style as the rest.
For these, ask the owner whether to accept CC-BY (credit in the description), buy a small pack, or make a simple one in Python.
