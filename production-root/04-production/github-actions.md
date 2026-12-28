# GitHub Actions rendering — off-laptop pipeline

All heavy work (TTS, timing, frame rendering, ffmpeg combination) runs on GitHub
runners. Your laptop only writes the script, checks the QC sheet, and downloads
the finished MP4.

Workflow file: `.github/workflows/render.yml` (repo-root `.github/`).
**No video is rendered automatically on push** — it runs only when you dispatch it
manually (Actions tab → "Render map story" → Run workflow). Safe by design.

## One-time repo setup

1. The git repo root is the workspace folder containing both
   `map-story-collage/` (engine) and `production-root/`. Commit and push
   (including `map-story-collage/scripts/fonts/` + `geo/` — ~6 MB, all free/public-domain).
   `.env` is git-ignored and must never be committed.
2. GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**:
   name `OPENROUTER_API_KEY`, value = the same OpenRouter key as in your local
   `production-root/.env`. The workflow reads it from the secret; locally scripts read `.env`.
3. Actions tab → "Render map story" should appear. Run `mode=qc` first (see below).

## Per video

1. Write the clean script (one sentence per line, no markdown) →
   `production-root/04-production/projects/<slug>/script.txt`
   (approved beat lines + facts per `workflow.md` steps 1–2; judge ≥8/10 with `decide.py` locally first).
2. Commit + push `script.txt`.
3. Dispatch workflow: `script_file` = that path, `mode=qc`, `timing_source=auto`.
   The runner: generates `vo.mp3` via `tts.py` → builds `timing.json` via
   `auto_timing.py` → renders a 10-frame QC contact sheet → uploads it as artifact
   `qc-contact-sheet`. **Download and eyeball it** (sync, overlaps, off-frame text).
4. If sync is off in auto mode: either fix wording in `script.txt` and re-run, or produce
   an exact `timing.json` locally (SKILL.md §5 method on the downloaded/generated audio)
   and commit `map-story-collage/scripts/timing.json` **plus** the matching
   `map-story-collage/scripts/vo.mp3`, then dispatch with `timing_source=committed`.
5. Dispatch with `mode=render` (same timing_source). The runner renders all frames
   (`render.py`, 2 workers) and combines them with ffmpeg on the runner — the
   "combination" step happens on GitHub, not your laptop. Download artifact
   `map-story-video` (`map-story.mp4` ~1920×1080@30 + sheet).

## Notes and costs

- **First run is slowest**: the engraved atlas builds once (~11k×5k px map), then
  `actions/cache` reuses it until `atlas.py`/geo data changes (key includes their hashes).
- **Timing honesty**: auto timing is *exact* when TTS pauses match script sentences
  (span count == sentence count), otherwise proportional-by-syllable (approximate).
  That is exactly what the qc sheet is for — never render blind.
- **TTS voice**: the free Turbo provider accepts 10 catalog default voices
  (`nadine, tabitha, bram, gareth, noelle, meredith, sabrina, lucian, weston, vincent`);
  config default is `bram` with an `[excited]` hook tag on the first chunk (set in
  `03-decision/decision-config.json` → `tts`; A/B by editing `tts.voice`). Format is
  pcm→WAV→mp3 in `tts.py` (sample rate auto-detected from provider header, 44100 Hz).
- **Minutes**: ubuntu-latest runners (4 cores). A 45 s video renders in a few minutes;
  long-form (2–4 min) proportionally more. Public repos get free Actions minutes;
  private repos draw from account allowance. the story judge is local-only (decision model removed — no API cost);
  TTS uses the free HeyGen voice model (voice "bram" + [excited] hook tag per config).
- **Artifacts expire**: GitHub artifact retention (default 90 days on public repos) —
  download the MP4 promptly.
- **Local fallback kept**: the full local loop in `workflow.md` still works unchanged;
  Actions is the offload path, not a replacement that breaks local runs.
