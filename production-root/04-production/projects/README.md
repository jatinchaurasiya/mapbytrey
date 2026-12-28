# Projects

One folder per video: `projects/<YYYYMMDD>-<slug>/`

| File | Contents |
|---|---|
| `script.md` | Approved beat lines, one per line, with sources and disputed-fact notes |
| `decision.json` | Saved `decide.py` JSON output for the chosen title/first line (must score ≥8/10) |
| `notes.md` | Fact-check notes, distance calculations, VO take notes |

The voiceover (`vo.mp3`) and engine outputs (`timing.json`, `atlas_cache/`, `out/map-story.mp4`)
live in the shared engine folder (`../../engine` → `../map-story-collage/scripts`) during
production — see `../workflow.md`.
