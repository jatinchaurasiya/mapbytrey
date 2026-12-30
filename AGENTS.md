# MapByTrey Channel Rules & Production Instructions

Always follow these rules for every video and thumbnail produced in this repository:

## 1. Mandatory Skills
- **Long-form videos (3–15 min, 16:9):** Activate and follow `viral-longform-storytelling` + `pixeledits` (`pixeledits-amethyst`, `pixeledits-graphite`).
- **Short-form videos (25–60s, 9:16):** Activate and follow `viral-shortform-storytelling` + `pixeledits` (`pixeledits-amethyst`, `pixeledits-graphite`).
- **Thumbnails & Packaging:** Activate and follow `viral-youtube-thumbnails` (Visual Stun Gun → Title Value Hunting → Visual Validation, 3 elements max, complementary non-redundant text, bottom-right timestamp safe zone, 3 A/B/C options).

## 2. Rendering Policy (CRITICAL)
- **NEVER run full video rendering (`render.py`) locally.** Always render via **GitHub Actions** (`.github/workflows/render.yml`).
- **ALWAYS run `mode=qc` on GitHub Actions FIRST**, download `qc-contact-sheet` (`sheet.png`), and visually inspect every frame before triggering `mode=render`.
- **Atlas cache safety:** Never restore stale `atlas_cache` across different stories/maps. Every `atlas.py` must validate a story-specific `meta.json` inside `atlas_cache/` (bounds + story ID + hash), and `.github/workflows/render.yml` must use exact cache keys with NO `restore-keys` fallback.

## 3. Exact Audio-Visual Alignment (NON-NEGOTIABLE)
- **NEVER use approximate proportional syllable timing** for final videos. Always align `timing.json` with `faster-whisper` (`word_timestamps=True`, e.g., via `~/.pixeledits/venv/bin/python3`) matched word-for-word against the final tightened `vo.mp3`.
- Drive interactive captions, talking-host lip-sync, camera cuts, photo slams, and SFX from exact Whisper word frames.

## 4. Human Storytelling & Retention Standards
- Write in strict order: **1. Packaging → 2. Novelty Outline (2nd-best twist first, #1 twist second) → 3. 70%@30s Intro → 4. Body → 5. High-Note Outro**.
- Zero housekeeping, zero "In today's video...", zero robotic uniform sentence length — enforce **Jagged Trance Rhythm** (mix 1–4 word punch jabs with natural conversational lines), **Audience of One ("you")**, **re-hooks every 20–30s**, and **visual resets every 1.5–3.0s**.
- **Mandatory End Subscribe CTA:** Never ask to subscribe in the first 30 seconds, and **ALWAYS include a natural, punchy "subscribe" CTA at the end of every video** (both long-form and short-form) right after the payoff/debate closer.
- Keep the locked **MapByTrey** 4-color vintage parchment/ink/beige/yellow identity (`#EFEBE3`, `#1D1C20`, `#F1EDE4`, `#EDBD2E`), real public-domain archival event photos styled as halftone collage prints, **interactive map outlines/radar pings/route arrows/spotlight dimming**, and **production 5-viseme phoneme lip-sync + natural eye-blink animated host cutaways**.
- Support both `16:9` (`1920×1080` long-form) and `9:16` (`1080×1920` Shorts/Reels) via `render.yml` (`aspect` input / `MAPBYTREY_ASPECT` env var) with strict mobile safe zones on `9:16`.
