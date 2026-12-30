---
name: map-story-collage
description: Turn a voiceover and script into a fast-paced, high-retention 1920x1080 collage-style map story video (Shorts 25-45 s or long-form 3-4 min) drawn fully in code - one engraved paper map, multi-angle dynamic camera, collage B-roll cutaways, hard cuts, whip-pans, halftone cut-outs, yellow paint, marker ink, ransom-note letters, sarcastic/controversial storytelling, and punchy mastered audio.
---

# Map story collage — high-retention edition

The core world lives on ONE engraved paper map, intercut like a pro documentary-commentary edit with full-frame paper-collage B-roll, multi-angle camera moves, hard cuts, whip-pans, halftone cut-outs, marker ink, yellow paint and ransom-note letters — all slamming in on the exact spoken word. Everything is drawn in code: no image model, no stock footage, no raw photos.

`scripts/` holds a working map-engine example (`atlas.py`, `mapscene.py`, `scene.py`, `figures.py`, `lib.py`, `render.py`, `sheet.py`). Copy/adapt its structure — never rewrite from scratch, and never copy its old story, places or jokes.

## 1. Inputs & mode selection

- Ask for the topic, or pitch 3–4. A winning topic MOVES across a map (a purchase, a war, a border blunder, a trade route, a geopolitical standoff, how a country got stuck with an absurd shape/army/rule), packs one surprising **TRUE** number for the reveal, and carries a real **controversial edge** people will argue about in the comments. Pitch each with: hook line, places, big true number, controversy angle, and a title that hides the ending.
- Confirm:
  - **Length:** `long` **3–4 min** (high-retention chaptered default when requested, ~520–680 words) or `short` 25–45 s (~90–130 words).
  - **Frame:** 16:9 (default) or 9:16.
  - **Voice:** user MP3 (e.g. ElevenLabs / human VO), or TTS via `production-root/04-production/tts.py` (see §5 audio reality check). If no audio exists yet, write the script + edit plan and stop for approval/recording.
  - **SFX/Music:** ask if the user has an SFX pack or music track; otherwise use CC0 library sounds/music (check licenses) or the synthesized foley in `render.py` (say so).
- Stack (all free): Python 3, numpy, OpenCV, Pillow, FFmpeg, Google Fonts, Natural Earth map data (public domain), CC0 SFX/music.

## 2. Research, script & high-retention tone (sarcasm + controversy)

- **Fact-check everything** with web searches. Primary sources and reputable institutions only. Compute distances yourself (great-circle), never guess. Hedge anything disputed right in the spoken line.
- **Sarcasm + controversy rules (sharp, never sloppy):**
  - Open with a **cheeky, provocative contradiction or question** in the first 3 seconds — zero throat-clearing, zero "In 1803..." preamble.
  - Aim sarcasm at **empires, politicians, terrible maps, bureaucratic ego, backroom deals, hypocrisy, and military blunders** — never fabricate quotes, never invent motives, and never punch down on innocent victims of tragedy.
  - Frame genuine controversy honestly: attribute who claims what (e.g. "Country A points to the 1899 map; Country B waves the 1902 map") so viewers debate *real history* in the comments while the facts stay bulletproof.
  - Pair dry deadpan VO lines with **second-voice Permanent Marker zingers** on screen (e.g. *"totally legal, don't check"*, *"bold strategy"*, *"sure, why ask the locals?"*) for double-layer engagement.
- **Short-attention-span writing:**
  - Punchy short sentences (6–14 words on average). One idea per line. Active verbs, crisp cadence, spoken rhythm.
  - **No AI-sounding phrasing:** no "not X but Y", no forced lists of three, no preachy one-line morals, no filler transitions ("Furthermore", "Interestingly", "It's important to note").
  - **Hook gate:** Score title + first line + reveal number + places with `production-root/03-decision/decide.py`. Aim **≥8/10** before locking the script.
- **Deliver for approval:**
  1. Title (hides the ending) + 2 alt titles + thumbnail/cover text concept.
  2. Clean spoken script (`script.txt` format: one short sentence per line, no stage directions) + word count + estimated runtime at 170–185 WPM.
  3. **Production edit table** (§10) mapping beats to B-roll, camera angle/move, cut type, marker sarcasm, and SFX.
  4. Disputed-fact notes + primary/institutional source links. Wait for OK / voiceover.

## 3. Setup

Copy `scripts/` into the working folder, put the voiceover there as `vo.mp3`, then fetch fonts and map data:

```bash
mkdir -p fonts && cd fonts && B=https://raw.githubusercontent.com/google/fonts/main
curl -sfL -o caslon.ttf "$B/ofl/librecaslontext/LibreCaslonText%5Bwght%5D.ttf"
curl -sfL -o caslon_i.ttf "$B/ofl/librecaslontext/LibreCaslonText-Italic%5Bwght%5D.ttf"
curl -sfL -o marker.ttf "$B/apache/permanentmarker/PermanentMarker-Regular.ttf"
curl -sfL -o elite.ttf "$B/apache/specialelite/SpecialElite-Regular.ttf"
curl -sfL -o anton.ttf "$B/ofl/anton/Anton-Regular.ttf"
cd .. && mkdir -p geo && cd geo && B=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_50m_land ne_50m_admin_0_countries ne_50m_admin_0_boundary_lines_land; do curl -sfL -o $f.geojson "$B/$f.geojson"; done
```

Install `numpy`, `opencv-python-headless` (or `opencv-python`) and `Pillow` if missing, and verify `ffmpeg` + `ffprobe`.

## 4. Files

| File | What it does | Change for a new story |
|---|---|---|
| `timing.py` / `auto_timing.py` | speech spans -> word frames (`timing.json`) | `SPANS` and `BEATS` (or run `auto_timing.py`) |
| `atlas.py` | draws the engraved map once from Natural Earth, caches 4 mip levels | lon/lat window, featured region(s), period borders, `CITIES`, labels |
| `figures.py` | code-drawn halftone cut-outs & props (king, crown, money bag, flag, clock, coin, quill, documents, maps...) | add story-specific props/silhouettes/stamps |
| `lib.py` | palette, paper, halftone cut-outs, marker ink, ransom letters, type | normally nothing (add `blur`/shake helpers only if needed) |
| `scene.py` | timing loader, `cue()`, collage panels (`block`, `grid`, `sheet`, `clip`, `fig_tag`), wipe/slide transitions | reuse panel builders for full-frame **B-roll cutaways** |
| `mapscene.py` | camera keyframes (x, y, zoom, **angle**, **shake**) + map beats + B-roll cutaways + cuts | the story & edit itself |
| `render.py` | 2+ workers -> ffmpeg segments, SFX + music bed + loudness master, mux to `out/map-story.mp4` | extend SFX/music/loudnorm chain when upgrading audio |
| `sheet.py` | QC contact sheet: `python3 sheet.py 60,200,400 sheet.png` | nothing |

## 5. Timing & fast-paced, energetic audio

### Word timing
1. Try `faster-whisper` word timestamps first (best sync for fast 3–4 min reads).
2. Fallback: run `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.15 -f null -` (or `production-root/04-production/auto_timing.py`), map spans to script words, and spread words by syllable inside each span. Check first and last spans at `-40dB:d=0.03`.
3. Every cue uses `cue(beat, "word", ±frames)` (repeated words use `nth=`). Lead visual cuts slightly (4–6 frames early = **J-cut**) for crisp pro edit feel.

### Audio pacing, energy & mastering (mandatory for 3–4 min retention)
- **Target delivery speed:** **165–185 WPM** (fast, punchy, articulate — zero sluggish documentary drone). A 3–4 min video = **~520–680 spoken words**.
- **TTS honesty (`tts.py`):** `heygen/heygen-voice-1-turbo:free` does **not** accept `speed` or `instructions` fields — only audio tags (e.g. `[excited]` on the hook chunk). So drive energy via: (a) short punctuated sentences, exclamation/em-dash rhythm, and voice A/B; (b) **post-process pacing in ffmpeg** — tighten dead pauses > 0.25 s down to 0.12–0.18 s (keep 0.35–0.50 s dramatic silence *only* right before huge reveals or deadpan punchlines!), and apply subtle pitch-preserving tempo lift (`atempo=1.05`–`1.10`) if the raw read drags.
- **ElevenLabs / human VO:** record bright, conversational, smirk-in-the-voice energy; do a light breath/pause tighten pass before locking `timing.json`.
- **Sound design layer (sync to every cut & move):**
  - Hard cuts / camera punch-ins: crisp **paper slap** or subtle **thud**.
  - Whip-pans & fast map flights: directional **whoosh / air-swish**.
  - Dates / titles / documents: **typewriter burst** / **rubber-stamp hit**.
  - Sarcastic marker notes & arrows: **marker squeak / highlighter scribble**.
  - Big reveal build-up: short **riser / tick tension**, then **100–250 ms dead-air beat drop** right as the ransom number slams in.
  - Mix SFX around **0.30–0.40× voice peak** (never bury consonants).
- **Music bed:** upbeat/mischievous/plucked-tension free-licence bed ducked **-14 to -18 dB** under VO (sidechain or keyframed dip). **Hard-stop the music for 0.5–1.0 s** on the funniest sarcastic punchline or controversial mic-drop, then slam it back on the next cut. Give CC BY credit if required.
- **Final master:** `ffmpeg` loudness pass targeting **-14 LUFS integrated**, true peak **-1.0 dBTP**, high-pass VO ~80 Hz so voice cuts cleanly on phone speakers.

## 6. The look (keep brand identity locked)

- **Palette:** board `#EFEBE3`, ink `#1D1C20`, beige sheets `#F1EDE4`, ONE accent yellow `#EDBD2E`. Nothing else. **Never a dark background.**
- **Map:** sea = 4 coast-parallel lines (8/19/32/48 px) + wavy lines every 22 px; land = hatch every 22 px; featured region = cross-hatch every 13 px; 6 px coasts; dashed period borders; dotted 10° graticule; compass rose; engraved Caslon labels in spaced capitals (italic for seas).
- Only draw borders that existed at the time of the story, using period names.
- Centre the projection on the story, not Greenwich.
- Featured region(s) paint yellow (multiplied at 90%) with a directional sweep on the word naming them; secondary contested claims can use yellow border strokes or hatched overlays inside the same 4-color palette.
- **Motion signature:** animate on twos (or mix 1s on fast whip-pans for crispness). Every piece boils ±1.5 px / ±0.4° every 8 frames and arrives with a slap (1.1 → 0.98 → 1.0), never a sluggish fade.
- **Typography & collage:** 560 px beige title card top-left on chapter/beat openers (`FIG. 01` tag, Caslon 68 px typed 1 letter/frame, optional marker note). Yellow paper tags in Special Elite. Permanent Marker for sarcastic side-notes. Ransom letters (every 2–4 frames) for shocking numbers, dates and punchlines. Yellow highlighter under trigger words.
- **Ink & cut-outs:** screen-space constant 5–6 px ink strokes revealed over 8–15 frames with 3 jitter variants cycled every 8 frames. Grayscale cut-outs → 5 px 45° halftone → 7 px white scissor edge → soft shadow, pinned to lon/lat + pixel offset (constant screen size) or riding an arrow's spline. Real people are generic cartoon figures named with a tag — never a likeness.
- **Banned:** extra colors, dark backgrounds, real photos or likenesses, brand logos, copyrighted characters, burned-in subtitle walls, blank board past map edges, invented facts, **static frames (> 2.5 s without a visual change)**.

## 7. Story shape (Short vs. 3–4 min High-Retention Long-Form)

### Short (25–45 s)
HOOK (question/contradiction + region paints yellow + year/number tease) → PULL OUT wide (dashed distance arc) → CAUSES (arrows + dated tags + props) → EVENT (city zoom + ransom number reveal) → REACTION (clipping + sarcastic marker joke) → NEXT PLACE (document rides verb) → CONSEQUENCES (ink X-marks) → PAYOFF (wide + ransom payoff + loser sad cut-out + 1.3 s hold).

### Long-Form 3–4 min (6–7 Chapters — high-retention architecture)
Every chapter gets its own `FIG. XX` beat opener, an open-loop hook into the next chapter, and a fresh visual rhythm:

1. **Cold Open & Hook (0:00–0:20):** Absurd contradiction or controversial question in the first 3 s. Hard smash-zoom onto the featured place + tease the TRUE shocking number + show "how did this even happen?" open loop. Zero intro logo, zero "Welcome back."
2. **Chapter 1 — Setup / Map Stakes (0:20–0:50):** Pull wide across the map with whip-pan + dashed arc. Paint the contested region. Establish **who wants what** and why it sounds ridiculous.
3. **Chapter 2 — The Backstory / Dirty Deal (0:50–1:30):** Alternate map zoom-ins with **collage B-roll cutaways** (treaties, newspaper clippings, split-screen rival rulers, timeline strip). Expose the ego, fear, money crunch, or colonial shortcut. Drop first **re-hook** at ~1:20 ("That wasn't even the dumbest part.").
4. **Chapter 3 — The Twist / Big Mistake (1:30–2:10):** Tight city zoom + **Dutch-tilt angle** + hard-cut montage of props/documents. Reveal the core screw-up or backroom switch. Escalate with animated **grid-panel chart / tally / ruler comparison B-roll**.
5. **Chapter 4 — The Big True Number & Backlash (2:10–2:45):** Music stop / riser → **dead-air beat** → **full-frame ransom-letter reveal** of the headline true number. Smash-cut into **press-mockery clippings + double-sarcasm marker notes** and attributed opposing sides (the controversial clash!).
6. **Chapter 5 — Real-World Fallout (2:45–3:20):** Fast map ping-pong across modern/subsequent consequences with ink X-marks, `"PLACE YEAR"` tags, mover icons riding splines, and "Wait — it's STILL happening" modern hook.
7. **Payoff & Comment-Bait Close (3:20–3:45):** Final wide pull-back showing the whole absurd geography at once. Sad loser cut-out, ransom-letter punchline, bottom-center summary sheet, **1 sharp debate question** (to trigger comments without begging), and a **1.0–1.3 s visual hold**.

## 8. Build loop

1. Draft script + **Edit/B-Roll/Camera Beat Table** (§10) + run `decide.py` (target ≥8/10). Wait for OK & VO.
2. Build/tighten `vo.mp3` (fast pace, trimmed dead air) and generate `timing.json`.
3. Update `atlas.py` (keep map < ~50 MP, generous margins for rotated/Dutch-tilt shots!), `figures.py`, and `mapscene.py` (with B-roll cutaways + camera angle/shake/whip-pan helpers). Delete `atlas_cache/` whenever the map changes.
4. Render **16–24 QC stills** with `sheet.py` covering every chapter, B-roll cutaway, rotated angle, and wide shot. Inspect for overlaps, tilted corner clipping/blank board, off-frame text, cards blocking action, static stretches, and factual typos. Fix & re-check.
5. Run `render.py` (2+ workers). Apply music ducking + SFX mix + `-14 LUFS` audio master. Make a final contact sheet from the MP4 and spot-check audio-visual sync at chapter transitions and the reveal drop.
6. Deliver MP4 + contact sheet + one-line caption (res, fps, length, audio/LUFS) + ending-hiding title. State clearly that coastlines are simplified (Natural Earth).

## 9. Gotchas (including camera-angle & long-form risks)

- Natural Earth splits polygons at the 180th meridian — skip seam segments (`SEAM` in `atlas.py`).
- On Pacific-centred maps, western-only polygons shift +360; polygons straddling 0° keep raw longitude. Match `wrap()`.
- **Rotation & tilt margin:** Dutch-tilt shots (±5°–12°) and whip-pans expose corners faster! Oversize the map **35°+ beyond wide shots** and check rotated extremes before rendering, or blank board leaks through corners.
- Keep `map0.png` under ~50 MP (tune `K`). For 3–4 min videos spanning multiple continents, keep `MIP` levels intact and consider lazy chapter caching to keep RAM fast.
- At city zoom, 0.2° is tiny (~16 px) — lay out pieces with pixel offsets, not degrees.
- Title card owns the top-left corner — keep map action center/right during card beats.
- Give **every** element an `until` (especially across 3–4 min chapter cuts!) or stale tags pile up.
- Check pinned pieces at **both** ends of every camera move and hard cut.
- Long pans between distant regions read cleaner through a zoomed-out midpoint or a **whip-pan cut** with motion streaks.
- In 9:16, zoom tighter, stack B-roll vertically, and keep tags ≥120 px from side edges.
- Every date, number, quote, and border on screen must be real and source-checked.

## 10. Pro Editing, Camera Angles, B-Roll & Retention Grammar (3–4 min standard)

### Pacing & Pattern Interrupt Rule
- **Something MUST change visually every 2–4 seconds** (hard cut, B-roll cutaway, punch-zoom, camera angle shift, new prop slap, marker zinger, highlight sweep, or ransom slam). Never hold an unchanged composition past 2.5 s.
- **Re-hook every 20–30 seconds** with a mini curiosity loop, reversal, or escalation ("Except there was one catch...", "Here's where it gets legally unhinged...").

### Code-Drawn Collage B-Roll Menu (zero stock, 100% on-brand)
Build full-frame or split-frame cutaways directly from `scene.py` (`block`, `grid`, `sheet`, `clip`, `fig_tag`, `ransom`) and `figures.py` — intercut aggressively with the map:
1. **Newspaper Desk Montage** — 2–3 overlapping `clip` cuttings slapped rapidly with angled highlighter swipes and a sarcastic marker circle.
2. **Grid-Panel Data / Receipt Card** — `grid` panel with hand-drawn ink bar/line graph, price comparison, ruler ratio, or escalating debt counter drawn live.
3. **Split-Screen Face-Off** — left/right torn `sheet` panels pitting two leaders, two treaties, or two contradictory maps (`1899` vs `1902`) head-to-head with an ink `VS` slash.
4. **Dossier / Document Macro** — extreme close-up of a tilted `declaration`/`treaty` with magnifying-circle ink reveal, yellow highlighter sweep, and rubber-stamp slap (`VOID`, `SOLD`, `REJECTED`, `DENIED`).
5. **Prop Desk Beat** — `block` backdrop + 2–3 halftone props (money bag, clock, cannon, coin stack, bird, ship, crown) acting out a visual gag in 1.5–2.5 s.
6. **Timeline Strip** — fast left-to-right ruler ticks slamming dated `fig_tag` stamps as years whip past.
7. **Full-Frame Ransom Drop** — blanked beige/yellow-blocked canvas where ONLY the shocking number/phrase slams in letter-by-letter after a dead-air beat drop.

### Camera Movements & Angle Changes (`mapscene.py` spec)
Extend camera state from `(x, y, z)` to `(x, y, z, ang, sx, sy)` when building multi-angle scenes (apply `cv2.getRotationMatrix2D` around `(W/2, H/2)` inside `draw_map` and screen-offset projection):
- **Static Lock + Punch-In:** hard cut from `z=0.60` → `z=0.78` (`+25–30%` snap on an emphasized word — no easing, classic YouTube commentary snap).
- **Crash-Out / Smash-Zoom:** ultra-fast 6–10 frame exponential zoom from wide → city (or reverse) with subtle speed-lines ink flash.
- **Dutch Tilt / Skew Angle:** shift `ang` by ±4° to ±10° during scandal, conspiracy, chaos, or sarcastic disbelief; snap straight back to `0°` on a cold fact/number drop.
- **Whip-Pan Transition:** 6–10 frame high-speed pan between places with directional 1D horizontal motion blur (`cv2.filter2D` kernel) + whoosh SFX + 2-frame yellow-wipe or hard cut landing on the destination.
- **Tracking / Orbital Follow:** glide along a dashed spline arrow while a `mover` piece rides it, easing slightly into a destination tilt.
- **Impact Camera Shake:** damped 4–6 frame `(sx, sy)` jitter (±6–12 px) on big rubber stamps, wars, explosions, X-marks, and ransom reveals.
- **Match Cut:** exit a circular ink loop or map polygon into a matching circular `disc` paint-block or coin/clock B-roll frame (and vice versa).

### Cut & Transition Palette (mix intentionally — never spam one)
- **Hard Cut (60–70%):** straight frame switch on a consonant/beat, often paired with a J-cut (next word/SFX starts 4–6 frames early).
- **Punch-Zoom Cut (10–15%):** same scene, instant +25% scale or ±5° tilt jump on the punchline word.
- **Whip-Pan / Speed-Line Cut (10%):** fast travel between far-apart places or map → B-roll.
- **Yellow-Scribble Wipe / Sheet Slide (5–10%):** reserved strictly for **major chapter breaks** (`FIG. XX`), keeping them special.
- **Dead-Air Smash Reveal (2–3× per video):** 100–250 ms audio silence → sudden full-frame ransom drop + camera shake.

### Mandatory Edit-Plan Table Format (show before rendering)
| Ch / Time | Spoken Line (beat) | Visual Mode (Map / B-Roll Type) | Camera Angle & Move | Cut / Transition | On-Screen Sarcasm / Ink | SFX / Music Cue |
|---|---|---|---|---|---|---|
| `0:00` | "..." | Map / Newspaper / Grid / Split / Dossier / Ransom | e.g. `z=0.6→0.85, tilt -5°` | Hard / J-cut / Whip / Wipe | Marker note / tag / ransom | Slap / Whoosh / Stop |

### Optional User-Supplied B-Roll Override
Default is **100% code-drawn collage**. If the user explicitly supplies external video/photo B-roll clips, convert them to high-contrast grayscale halftone inside a white-bordered torn `sheet` frame with boil and shadow so every frame still looks like the same show — never paste raw stock video over the paper map.

### Current Engine Note
`scripts/mapscene.py` currently ships with `(x, y, z)` camera keyframes and `scene.py` carries `block`/`grid`/`clip`/`sheet`/`WIPE`/`slide`. When executing a §10 high-retention build, add the lightweight helpers inside `mapscene.py` (`ang`/`shake` in `warpAffine`, 1D whip-pan blur, hard-cut B-roll layer switches, and `render.py` music-bed duck + `loudnorm=I=-14:TP=-1.0:LRA=11` pass) without altering the locked palette or base assets.
