# Production Root — Map Story Collage Channel

Built 2026-12-26. One home for research, story decisions, scripts, and production
checklists for videos made with the `map-story-collage` engine. **The visual style
never changes** — engraved paper map, halftone cut-outs, one yellow accent, ransom
letters (see `../map-story-collage/SKILL.md` §6). Everything here improves the
*story, storyline, and hooks* only.

## Layout

| Path | What it is |
|---|---|
| `01-research/niche-channels.md` | Who competes in this niche, formats, view signals |
| `01-research/viral-hooks-judged.md` | Competitor hooks scored against the rubric; viral patterns A–H |
| `02-story-library/story-types.md` | 6 proven story types, each mapped to the 8-beat arc with line templates |
| `02-story-library/first-video-plan.md` | Recommended first video: hook, beat lines, verified facts, sources |
| `03-decision/decision-config.json` | Rubric + free OpenRouter model chain used to judge story ideas |
| `03-decision/decide.py` | CLI judge: scores a title/first-line/number/type (model if key set, else local rubric) |
| `03-decision/decision-log.md` | Every judged idea, appended automatically |
| `.env` | Your OpenRouter API key goes here (git-ignored; never share) |
| `04-production/tts.py` | Voiceover generator (HeyGen voice model via OpenRouter) |
| `04-production/workflow.md` | Per-video production checklist (script → TTS VO → timing → QC → render) |
| `04-production/auto_timing.py` | CI timing builder: voiceover + script lines → `timing.json` |
| `04-production/github-actions.md` | GitHub Actions rendering (off-laptop render + frame combination) |
| `04-production/projects/` | One folder per video (script, `vo.mp3`, decision output) |
| `engine` | Symlink to the render engine: `../map-story-collage/scripts` |

## How a video gets made (loop)

1. Pick a story type from `02-story-library/story-types.md`.
2. Draft title + first line + reveal number. Run `03-decision/decide.py`.
   Fix the hook until it scores **8+/10**.
3. Write beat lines (one short sentence per beat, §2 rules in story-types.md),
   fact-check every date/number/place, list sources.
4. Record your voiceover → save as `engine/vo.mp3` for that project step.
5. Follow `04-production/workflow.md` (timing → atlas/figures/mapscene → sheet QC → render).

## Voice model (OpenRouter HeyGen) — decision model removed

- **Decision model: removed** (2026-12-26, per instruction). Story judging is the
  local rubric in `03-decision/decide.py` only — no API calls, no key needed for judging.
- **TTS (voiceover):** `heygen/heygen-voice-1-turbo:free` via `04-production/tts.py`.
  The provider accepts exactly 10 default voices (verified in the audio catalog
  2026-12-26): `nadine, tabitha, bram, gareth, noelle, meredith, sabrina, lucian,
  weston, vincent`. Config default is **`bram`** (the OpenRouter docs' example voice);
  no per-voice energy descriptors are published, so A/B any enum name in
  `tts.voice` by ear and keep the winner constant (consistent voice = channel identity).
- **Energy/psychology shaping (what actually moves retention):** the first chunk opens
  with the HeyGen audio tag **`[excited]`** (config `hook_tag`) — an attention spike in
  the first 3 seconds — while the body stays clean for intelligibility and trust.
  `speed`/`instructions` are not advertised for this free variant, so they are not sent;
  pacing comes from script punctuation. Format is pcm→WAV→mp3 (sample rate auto-detected
  from the provider header — 44100 Hz live-verified).
- **Your key:** `OPENROUTER_API_KEY=...` in the project `.env` (git-ignored; never paste
  keys into chat). Free key: https://openrouter.ai/keys. `tts.py` reads `.env` automatically;
  without a key it explains what to set and exits.

## Status

- Research complete (97 unique sources, 4 search passes + fetches; see research files).
- Engine installed and verified (fonts, geo data, deps, imports). **No video rendered yet.**
- First video plan ready for your approval (`02-story-library/first-video-plan.md`).
