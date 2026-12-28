# Story types library — same visuals, different storylines

The visual look never changes (SKILL.md §6). What changes per video: the story type,
the hook device, and the beat lines. Every type is poured into the same 8-beat arc:

**Hook → Pull out → Causes → Event → Reaction → Next place → Consequences → Payoff**
(Hook: featured region paints yellow, year/number in ransom letters. Payoff: final wide,
rim-shot line in ransom letters, loser's sad cut-out, hold 1.3 s.)

## Universal line rules (apply to every type)

- One short sentence per beat; real dates and numbers only; every date/number/place on screen true.
- No AI-sounding phrasing: no "not X but Y", no forced lists of three, no one-line morals.
- Research upgrades (new): first spoken line = complete thought or question, no preamble;
  one reason/step per line; number teased in line 1, paid off at the reveal beat.
- Title hides the ending (SKILL.md §1). Score every title+first line with
  `03-decision/decide.py` before scripting; fix anything under 8/10.

## T1 — The Deal (purchase/treaty)

*Proof: our Alaska example; competitor "America Doubled Its Size… for 3¢ an Acre".*
- Hook device: number deal (Pattern C). Title formulas: "Why did [seller] sell [place] for pocket change?" / "[Buyer] doubled its size for [number]¢ an acre"
- Beats: Hook home region paints → pull out to seller across the world (dashed distance arc) →
  Causes: seller broke/afraid (one prop each) → Event: city signing at odd hour →
  **Reveal: true price in ransom letters + per-acre number** → Reaction: press mockery clipping →
  Next place: flag/transfer ceremony → Consequences: gold/statehood/oil X-marks →
  Payoff: "folly became the deal of the century" shape, seller sad cut-out.
- Reveal number: total price (undisputed headline figure).

## T2 — The Weird War (absurd conflict)

*Proof: OverSimplified Emu War (Mini-Wars); History Map Shorts "Weird Wars" branding.*
- Hook device: absurd contradiction (Pattern A) + question (B). Title: "Why did [country] declare war on [absurd enemy]?"
- Beats: Hook on the absurd enemy's land paints → pull out to the declaring power →
  Causes: the silly grievance, straight-faced → Event: tiny campaign, dated tags →
  Reveal: casualties/cost-of-the-foolish-war number → Reaction: newspapers + marker joke (core beat here) →
  Next place: the ridiculous battlefield → Consequences: medals, lessons, animal wins →
  Payoff: loser cut-out (the "army" that lost to birds/weather/rabbits).
- Watch-out: keep every number checkable; the joke is in the reaction beat, never in invented facts.

## T3 — Border Origin (how X got its shape)

*Proof: "How Brazil Got Its Borders" straight-line device; How Countries Got Their Borders series.*
- Hook device: unnatural/straight border (Pattern F) or every-map-is-wrong (E).
  Title: "Why does [border] run in a perfectly straight line?"
- Beats: Hook on the weird straight edge paints → pull out to rival empires →
  Causes: the map those empires drew → Event: treaty city, document rides the verb →
  Reveal: length of the line / "2,000 km drawn with a ruler" number → Reaction: the people who had to live on it →
  Next place: one town the line cut in half → Consequences: today’s disputes/enclaves →
  Payoff: final wide, whole border in one view.
- Watch-out: do NOT tour the whole region (viewgum rule). One border, one town, one reason per line.

## T4 — No Owner (who owns it?)

*Proof: Map Men "Bir Tawil — the land nobody wants", "Who Owns Antarctica?" (3.4M).*
- Hook device: pure ownership question (B) + nobody-wants contradiction (A).
  Title: "Who owns [place]? Nobody. And that's the problem."
- Beats: Hook tiny territory paints yellow → pull out: rival claimants left/right →
  Causes: the treaty line that created the gap → Event: surveyors/committee → Reveal: size in km² or years unclaimed →
  Reaction: people who tried to claim it (kings, micronations) → Next place: the nearest rival border post →
  Consequences: why it stays unclaimed today → Payoff: "the only land on Earth with no owner" shape.
- Watch-out: movement across the map is small — compensate with pull-out/pull-in camera range.

## T5 — Has X But No Y (aftermath story)

*Proof: History Map Shorts "Bolivia Has a Navy... But No Sea".*
- Hook device: contradiction (A). Title: "[Place] has a [thing]... but no [basic requirement]."
- Beats: Hook on the remnant (navy HQ lake/river) paints → pull out to the sea it lost →
  Causes: the war/treaty that took it → Event: the loss itself, dated → Reveal: km of coastline / years since →
  Reaction: why the [thing] still exists (pride, law, spite) → Next place: where the [thing] operates now →
  Consequences: claims, holidays, schoolbooks → Payoff: sad cut-out saluting an empty shore.
- Reveal number: coastline lost or personnel/ships that remain — must be verified per story.

## T6 — The Missing Piece (every-map-wrong)

*Proof: Geographics "Every Map You've Seen Is Missing Entire Countries".*
- Hook device: every-map-is-wrong (E). Title: "Your map is missing [place]. Here's why."
- Beats: Hook on the blank/missing spot → pull out: the famous map that omits it →
  Causes: why it vanished (border redraw, renaming, secrecy) → Event: the day it disappeared/appeared →
  Reveal: years missing / countries affected → Reaction: historians' fix → Next place: its capital today →
  Consequences: what changed because it was missing → Payoff: corrected map paints it yellow.
- Watch-out: single-place version only; listicles don't fit the beat arc.

## Scoring target per type

Run `decide.py` on (title, first line, number, places). Aim: question/absurd hook (Gap 3) +
true number teased (Num 2) + contradiction (Abs 1–2) + cross-map journey (Mov 2) + payoff (1) = **8–9/10**.
