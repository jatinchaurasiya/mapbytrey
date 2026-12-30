---
name: viral-longform-storytelling
description: "Human-grade viral long-form YouTube scriptwriting, retention psychology, and PixelEdits-powered editing playbook (3–15 min videos). Distilled from Kallaway, Adam Ivy, DecodingYT, and PixelEdits. Use whenever writing, rewriting, structuring, or editing a long-form YouTube video (history, maps, explainers, commentary, documentary) to achieve 70%+ retention at 0:30, real human voice, exact word-synced captions, and non-stop visual engagement."
---

# Viral Long-Form YouTube Storytelling & Editing Playbook

Built from real human creator psychology (Kallaway's 18 Psychology Tricks & 5-Step Script Framework, Adam Ivy's 70%@30s Intro Audit, DecodingYT's 5-Step Impossible-to-Skip Hook) paired with the **PixelEdits** deterministic editing workflow (`pixeledits`, `pixeledits-amethyst`, `pixeledits-graphite`).

## Core Law: Expectations vs. Reality (EvR)
Every viewer clicks with a subconscious **Expectation** set by your title + thumbnail.
- If **Reality > Expectations**, they stay, like, comment, and subscribe.
- If **Expectations > Reality** (slow intro, generic Wikipedia summary, mismatched map/visuals, robotic phrasing), they bounce within 15–30 seconds and ignore your channel next time.

---

## Phase 1: Packaging & Novelty Outline (BEFORE writing a single word of script)
Follow the strict 5-step write order: **1. Packaging → 2. Outline → 3. Intro → 4. Body → 5. Outro**.

1. **Lock Packaging First:**
   - **One-line Idea:** What curiosity/interest loop or pain/desire loop pulls the viewer in?
   - **Title (locked before intro):** Triggers an **Interest Loop** (unanswered question/absurd contradiction) or **Desire Loop** (pain → solve). Hides the final twist.
   - **Loose Thumbnail Concept:** Know what the viewer just saw so Line 1 delivers instant **Click Confirmation**.
2. **Novelty Outline Gut-Check:**
   - Draft 4–6 bulleted story points. Ask: *Would a viewer who already read the Wikipedia summary still feel their jaw drop?*
   - Include at least **2 genuinely under-told twists, verified primary quotes, or counter-intuitive math receipts** that beat baseline expectations.
   - **The Second-Best-First Rule (Ascending Value Ladder):** Place your **2nd-best/wildest reveal FIRST** in the body, and your **ABSOLUTE BEST twist SECOND**. When Point 2 beats Point 1, the viewer's brain detects an ascending pattern and locks in for the entire video.

---

## Phase 2: The 70%@30s Intro Formula (First 15–30 seconds)
Target **70%+ retention at the 30-second mark**.

### Banned Intro Killers (delete on sight)
- Never introduce yourself, your channel name, or ask to subscribe in the first 30 seconds.
- Never *describe* the video ("In today's video we're going to talk about...") or give a spoiler roadmap ("First we'll cover X, then Y, then Z"). That kills curiosity.
- Never write neutral textbook soup ("friendly + credible + informative").

### Mandatory 5-Part Human Intro Flow
1. **Instant Click Confirmation (0–4s):** Immediately validate the exact thing they clicked for — and *raise* the stakes one notch higher than the title promised.
2. **Single Clear Emotion (0–10s):** Pick ONE emotion the story deserves (disbelief, dry mockery, outrage, fascination) and commit to it in word choice and tone. People *feel* first, then stay.
3. **Immediate Proof / Receipt (4–12s):** Drop a real archival photo, verified number, or concrete scene within the first 10 seconds to pass the viewer's BS detector fast.
4. **Common Belief → Contrarian Flip (10–20s):** State what everyone *thinks* happened, then shatter it (*"Everyone on the internet laughs at this as a meme... until you look at the real numbers they buried two years later."*).
5. **Open Macro Loop (15–30s):** Plant an unresolved cognitive-dissonance puzzle ("Create a Hunt") that only closes near the climax, then jump straight into Scene 1.

---

## Phase 3: Writing Like a Real Human (Body & Pacing)
1. **Audience of One:** Talk directly to **"you"** — like a sharp, funny friend across a coffee table explaining a wild story. Zero academic lecturing.
2. **Jagged Trance Rhythm (CRITICAL):** Look down the right edge of your script. If every sentence is the same length, it creates a hypnotic monotone that puts viewers to sleep. Deliberately mix:
   - Punchy 1–4 word jabs (`"Twelve."`, `"It jammed."`, `"Not a typo."`)
   - Conversational 8–14 word story beats
   - Flowing compound sentences for momentum before slamming into a 2-word stop
3. **Value Loop per Story Beat:** Every chapter/point follows **Context** (simple, vivid setup) → **Scene / Receipt** (real quote, archival photo, map move, exact math) → **Framing** (zoom out: why this flips the whole story).
4. **Simplification by Force:** Whenever you drop a historical number or treaty name, translate it immediately into plain human terms so the viewer feels smart.
5. **Re-Hook Every 20–30 Seconds ("And/But Flip"):** Attention decays the second a point lands. Bridge every chapter with contrast (`"You'd think that was the rock-bottom moment... except the very next morning, someone bolted a machine gun to a pickup truck."`).
6. **Anti-AI Banned Clichés:** Zero *"not X, but Y"*, zero forced lists of three, zero *"Furthermore / Interestingly / It's important to note"*, zero preachy moral endings.
7. **Outro High Note + Natural Subscribe CTA ("Free Chocolate with the Check"):** Close the macro loop cleanly, deliver a quick unexpected mic-drop recap, drop ONE crisp, genuinely debatable human question to spark comments, and ALWAYS end with a short, natural **subscribe CTA** (e.g., *"Subscribe to MapByTrey for more weird maps and real history — and drop your take below."*). Never ask to subscribe in the first 30 seconds; always earn it and ask cleanly at the end.

---

## Phase 4: PixelEdits High-Retention Visual & Audio Execution
1. **100% Exact Word-Level Alignment (NON-NEGOTIABLE):**
   - NEVER guess word timestamps with proportional syllable math. Always transcribe the final paced voiceover with `faster-whisper` (`word_timestamps=True`) to get exact millisecond word onsets.
   - Drive interactive captions, talking-host mouth lip-sync, camera cuts, photo slams, and SFX from those exact word timestamps.
2. **Visual Reset Every 1.5–3.0 Seconds:**
   - Never let the screen sit still for >2.5 seconds. Rotate intentionally between:
     - **Interactive Engraved Map Sequences (Production Standard):**
       - ALWAYS verify the rendered map matches the script (`meta.json` story fingerprint — never rely on stale caches!).
       - **Animated Region Outlines:** Trace bold charcoal-ink + bright yellow highlight borders live around the target country/state/corridor as it is named.
       - **Interactive Map Lines & Telemetry:** Animated dashed curved route/attack lines with a traveling arrowhead tip, pulsing concentric **radar ping rings** on key cities, hand-drawn ink circle loops (`ellipse_pts`) spotlighting battle/border zones, live distance callout tags, X-marks on defeats, and subtle outer-map spotlight dimming so the active region pops.
       - Dynamic camera choreography: pans, punch-zooms (+20–30%), Dutch tilts (±4–8°), and impact shakes.
     - **Production-Grade Lip-Synced Animated Host Cutaways:**
       - Multi-viseme mouth animation (**5 phoneme mouth shapes**: `closed` M/B/P, `slight` E/I/S/T, `open_a` A/E, `wide` AA/AH, `round_o` O/U/W) driven by exact `faster-whisper` spoken-word phonemes + real-time 30fps RMS energy — NEVER crude 2-frame flapping!
       - Natural periodic **eye blinks** every 3–5s, expressive mood switching (`idle`, `talk`, `shock`, `laugh`), spring-damped head nod/tilt, and both full-studio & corner PiP reaction appearances.
     - **Real Archival Event Photos:** Public-domain photographs framed as vintage halftone collage prints with smooth Ken Burns zoom/pan motion and taped captions.
     - **Amethyst-Inspired Motion Posters:** Dashed-grid cards with blur-wiping giant serif display words, rising focal cutouts, and soft white-bloom chapter cuts.
     - **Graphite-Inspired Data/Stat Cards:** 4×4 graph-paper cards with word-by-word titles, live count-up numbers, split-screen VS clashes, and handwritten sarcastic notes.
3. **Interactive Captions (Face-Safe & Scannable):**
   - 2–4 words max per burst (NEVER a subtitle wall).
   - Pop in word-by-word on exact Whisper onset, highlighting the actively spoken word + ONE bold accent keyword per phrase.
   - Keep clear of faces and bottom safe edges.
4. **Audio Energy & Sound Design:**
   - Tighten dead pauses (>0.22s → 0.10–0.14s), keep intentional 0.35–0.45s dead-air beat drops right before major punchlines/numbers.
   - SFX on visual hits ONLY (slap, whoosh, stamp, typewriter, riser — never a click on every word).
   - Ducked music bed (-16 to -18 dB under VO) with hard 0.5–0.9s dropouts on deadpan jokes.
   - Final loudness master: **-14 LUFS integrated, -1.0 dBTP**.
5. **Mandatory Visual QC Before Final Render:**
   - Always inspect a multi-frame contact sheet covering every chapter (`mode=qc` on GitHub Actions or `sheet.py` / `look`) and verify: (a) right map & geography, (b) zero text/face overlap, (c) captions synced to spoken beat, (d) visual variety across all chapters. Only then dispatch the full render.
