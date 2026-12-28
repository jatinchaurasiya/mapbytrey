# Production workflow — one video, start to finish

Visuals are locked by `../map-story-collage/SKILL.md` §6. This checklist adds the
research-backed story gates (§§1–3) around the engine build loop (SKILL.md §8).

## 1. Pick + judge the story (before any scripting)

- [ ] Choose a story type from `02-story-library/story-types.md` (T1 Deal … T6 Missing Piece).
- [ ] Draft: title (hides ending), first spoken line (complete question/thought), reveal number (true), places list.
- [ ] Run the judge:
  `python3 03-decision/decide.py --title "..." --first-line "..." --type deal --number "..." --places "A,B,C"`
- [ ] Score **8+/10** required. Below 8: rework hook device (Patterns A–H in research file), re-run.

## 2. Script + fact-check (SKILL.md §2)

- [ ] One short sentence per beat; 8-beat arc; real dates/numbers; no "not X but Y", no triads, no morals.
- [ ] Check every fact with web search; primary/institutional sources preferred; hedge disputed items in the line itself.
- [ ] Compute distances yourself (great-circle) — never guess.
- [ ] Show user: script one line per beat + word count + estimated duration + disputed notes + sources. **Wait for voiceover.**

## 3. Voiceover — TTS first (SKILL.md §1)

- [ ] Add the OpenRouter key to `production-root/.env` (`OPENROUTER_API_KEY=...`).
- [ ] Generate: `python3 04-production/tts.py --text-file <clean-script.txt> --out engine/vo.mp3`
  (model chain in `03-decision/decision-config.json` → `tts`; try `--dry-run` first).
  Engine folder = `../map-story-collage/scripts`. Alternative: user-recorded MP3 (e.g. ElevenLabs) → `engine/vo.mp3`.
- [ ] Optional: user's SFX pack → note the folder; else CC0 sounds with licences read (SKILL.md §8.6).

## 4. Timing (SKILL.md §5)

- [ ] Try faster-whisper word timestamps first.
- [ ] Fallback: `ffmpeg -i vo.mp3 -af silencedetect=n=-35dB:d=0.15 -f null -` → map spans to script words by hand in `engine/timing.py` (`SPANS`, `BEATS`) → `python3 engine/timing.py`.
- [ ] Every cue is `cue(beat, "word", ±frames)`; repeated words use `nth=`.

## 5. Scene build (SKILL.md §§4, 6, 9)

- [ ] Edit `engine/atlas.py` (lon/lat window, featured region, period borders/names, `CITIES`, labels) and `engine/mapscene.py` (camera keys + beat elements). Add props to `engine/figures.py` only if the story needs them.
- [ ] **Delete `engine/atlas_cache/` whenever the map changes.**
- [ ] Gotchas: skip seam segments on Pacific-centred maps; draw map 25° beyond any shot; keep map < ~50MP (tune `K`); space city-zoom pieces in pixels, not degrees; title card owns top-left — frame action centre/right; every element gets an `until`; check pinned pieces at both camera positions; long pans via zoomed-out midpoint keyframe; 9:16 → zoom further, stack vertically, tags 120px from edges.

## 6. QC stills, then render (SKILL.md §8)

- [ ] `python3 engine/sheet.py <frames> sheet.png` — render 10–12 stills and LOOK: overlaps, off-frame text, cards covering action, empty stretches, blank map edges. Fix, re-check fixed frames.
- [ ] `python3 engine/render.py` → `engine/out/map-story.mp4` (~2 min for 45 s on 2 cores).
- [ ] Final contact sheet from the MP4; check it.
- [ ] Deliver MP4 + sheet with one-line caption (resolution/fps/length/audio) + title that hides the ending; say coastlines are simplified.

## Per-video folder

Create `04-production/projects/<YYYYMMDD>-<slug>/` holding: `script.md` (approved beat lines + sources),
`decision.json` (decide.py output), `notes.md` (disputed facts). The engine itself stays shared
at `../map-story-collage/scripts`; `vo.mp3` and generated files (`timing.json`, `atlas_cache/`, `out/`)
live there during production of the current video.
