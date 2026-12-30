---
name: viral-shortform-storytelling
description: "Human-grade viral short-form video playbook (25–60s YouTube Shorts, Reels, TikTok, 9:16). Distilled from Kallaway, Adam Ivy, DecodingYT, and PixelEdits (Amethyst + Graphite). Use whenever scripting, hooking, pacing, captioning, or editing a vertical short-form video to maximize 3-second hold rate, average view duration (100%+), and rewatches."
---

# Viral Short-Form Storytelling & Editing Playbook (25–60s, 9:16)

Built for mobile scroll-stoppers where viewers decide in **1.5 seconds** whether to stay or swipe. Combines Kallaway's psychology loops, Adam Ivy's emotional openings, DecodingYT's 5-step hook, and **PixelEdits** (`pixeledits-amethyst`, `pixeledits-graphite`).

---

## 1. The 0–3 Second Stun Hook (Make or Break)
- **Zero preamble:** No "Hey guys", no "Did you know", no "Today we're talking about...". Start mid-action or mid-contradiction on **Word 1**.
- **Single Emotion + Visual Shock:** Hit ONE clear feeling (disbelief, outrage, curiosity) paired with an instant visual change in frame 1 (big object rising, map snapping yellow, or expressive face + giant 2-word hook).
- **Hook Archetypes That Win:**
  - *Absurd Contradiction:* "Australia sent machine guns to fight 20,000 birds... and lost."
  - *Pure Question:* "Why does a country with zero ocean keep a 5,000-sailor navy?"
  - *Number Shock:* "America doubled its size for three cents an acre."
  - *Contrarian Flip:* "Everyone laughs at this war — until you see the real math."

## 2. 45-Second Short-Form Script Architecture (90–145 words @ 180–195 WPM)
1. **0:00–0:03 — Stun Hook + Click/Scroll Confirmation:** Bold contradiction + immediate visual proof.
2. **0:03–0:10 — Fast Context + Escalation:** Who/where/stakes in 2 short human sentences (talk to "you", never like a textbook).
3. **0:10–0:22 — The Absurd Turn (Open Loop):** Something goes hilariously or shockingly wrong. Add a real archival photo or primary receipt.
4. **0:22–0:32 — The Big True Number Reveal:** 0.25s dead-air music drop → full-screen ransom/display number slams in (`12 BIRDS`, `10¢ TAX`, `9,860 ROUNDS`).
5. **0:32–0:42 — Reversal / Plot Twist:** Subvert expectations with the under-told fact nobody mentions.
6. **0:42–0:54 — High-Note Close + Subscribe CTA:** End on a punchy 1-line debate trigger paired with a crisp, fast **subscribe CTA** at the very end (e.g., *"Subscribe for more weird map history — and tell me who really won."*). Never beg for likes/subscribes at the start; always place the subscribe ask right at the end after delivering the payoff.

## 3. Human Writing Rules (Jagged Trance Rhythm)
- Write like a fast, witty friend telling a story at a party.
- Alternate 1–3 word punchlines (`"It jammed."`, `"Twelve."`, `"Zero ocean."`) with quick 8–12 word story sentences.
- Cut every filler word (`actually`, `basically`, `interestingly`, `in order to`, `meanwhile`).
- Never use AI tropes ("not X, but Y", forced triads, preachy morals).

## 4. PixelEdits 9:16 Visual, Interactive Map & Lip-Sync Spec
- **Cut Pace:** Visual change every **1.2–2.2 seconds** (hard cuts, punch-zooms, Amethyst white-bloom cuts, Graphite 4×4 data cards, talking host reactions, full-bleed archival halftone photos, interactive map moves).
- **Interactive Vertical Map Grammar (9:16 `1080×1920`):**
  - Zoom tighter so the target country fills 65–80% of the vertical frame width.
  - **Animated Traced Outlines:** Draw bold glowing-yellow + charcoal-ink border outlines live along the exact country/state coastline polygons when named.
  - **Live Tactical Lines & Pings:** Pulsing concentric **radar ping rings** on cities, animated dashed route/attack arrows with a moving arrowhead, hand-drawn ink circling loops around hotspots, animated scattering units/icons, and subtle spotlight vignette dimming outside the active zone.
- **Production-Grade Lip-Synced Animated Host:**
  - **5-Viseme Phoneme Lip-Sync** (`closed` M/B/P, `slight` E/I/S/T, `open_a` A/E, `wide` AA/AH, `round_o` O/U/W) computed directly from exact `faster-whisper` word phonemes + 30fps RMS audio amplitude.
  - Natural **eye blinks** every 3–5s, multi-mood expressions (`idle`, `talk`, `shock`, `laugh`), spring-damped syllable nod, used both as full-screen Amethyst/Graphite studio host shots AND compact upper/lower reaction overlays (clear of captions & right icon rail).
- **Exact Word Alignment:** Always use `faster-whisper` word timestamps (`word_timestamps=True`) — never guess timings.
- **Mobile Safe Zones (9:16 `1080×1920`):**
  - Keep ALL text, titles, captions, and key map callouts inside **y: 260..1460** (clear of top 13% status bar and bottom 23% Shorts title/description overlay), and clear of the **right 140 px** (like/comment/share icon rail).
  - Never cover the host's face with captions.
- **Interactive Kinetic Captions:** 2–3 bold words per burst, centered around `y ≈ 1340` (above Shorts bottom UI!), popping in on exact Whisper word onset with a mustard-yellow active-word highlight box (`#EDBD2E` / `#1D1C20`).
- **Sound Design:** Tightened breaths/pauses, crisp SFX ONLY on visual hits/reveals, music ducked -16 dB with 1–2 hard dropouts on punchlines, mastered to **-14 LUFS / -1.0 dBTP**.
- **Visual Review (`mode=qc` on GitHub Actions):** Inspect a multi-frame contact sheet covering every beat before dispatching `mode=render` (zero local full video renders).

---

## 5. Cinematic Animation, Script-Matched Staging & Living Backgrounds (HARD QUALITY GATE)
Static puppets in empty rooms or repeating the same photo-card template kills retention even with a great script. Every animated short MUST satisfy these 5 visual-motion rules:
1. **Literal Script-to-Scene Staging:** Every spoken clause MUST show the exact place, object, or event being narrated — never leave characters standing behind a generic desk while the narration talks about a bus ride, a factory floor, a crashing app, or an exploding waitlist.
2. **Living Character Acting (Zero Frozen Statues):**
   - Animate **2–3 keyframed pose/expression beats per shot** with anticipation and overshoot (`actAt()`), never one frozen pose with a sine bob.
   - Drive **word-timed lip-sync (`speakFace`)** on the active speaker and **staggered listener reactions** (`0.35–0.55 s` delay: eye glance, brow shift, sweat/flush, lean-in/recoil).
   - Move characters physically across the set (real blocking & walk cycles) and equip story-matched hand props (`usb`, `camera`, `cash`, `paper`, `phone`, `mug`, `mic`).
3. **Living Backgrounds & Multi-Layer Depth:**
   - Every 3D room needs foreground framing (blurred by DOF), side walls + ceiling beams/practicals (no empty void on pans), and rich set dressing (bookshelves, plants, desk clutter, warm lamps).
   - **Every shot needs moving background/environment life:** scrolling streetlights/skyline outside transit windows, frame-animated live screens (code typing live, glitching crash bars, files syncing across folders, live rolling number counters, drawing charts), or physical 3D effects (sparks, flying papers, confetti, smoke/flames, rising 3D bars).
4. **Dynamic Camera Grammar (Never Flat Frontal Zooms Twice in a Row):**
   - Alternate across **low-angle hero tilts**, **over-the-shoulder (OTS)** shots past a character onto a live screen/rival, **orbiting arc dollies**, **fast whip-pans** with motion-blur streak transitions, **rack-focus pulls** from foreground prop to face, and **damped impact camera shakes**.
5. **Varied 2.5D Story Cutaways (No Repeating One Card Layout):**
   - Mix `parallaxPhoto`, `routeMap` (animated dashed travel route), `counterExplosion` (live spinning counter + notification toasts), `receiptCard` (tilted document + yellow highlighter + red stamp slam), `splitCompare` (before/after slide), and `kineticImpact` (punchline word slam). Never stack more than 2 cutaways back-to-back without returning to active 3D character acting.
   - Verify with both a **12-frame full-story sheet** AND a **3-frame intra-shot motion strip** (start / mid / end of one key acting shot) to prove real movement inside shots before rendering.
