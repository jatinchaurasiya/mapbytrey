#!/usr/bin/env python3
"""Judge a map-story idea (title / first line / reveal number / story type).

Local rubric only — the OpenRouter decision model was removed 2026-12-26
(per channel instruction; it returned HTTP 400 live and added nothing).
No API calls, no key needed. Every run (unless --no-log) appends one line
to decision-log.md.

Examples:
  python3 decide.py --title "Why Did France Sell Half a Continent for Pocket Change?" \
      --first-line "Why would France sell half a continent for pocket change?" \
      --type deal --number "15 million dollars (about 3 cents an acre)" \
      --places "Paris,New Orleans,Mississippi River"
"""
import argparse, json, os, re
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "decision-log.md")


def load_config():
    p = os.path.join(HERE, "decision-config.json")
    try:
        return json.load(open(p))
    except Exception:
        return {"rubric": {"viral_threshold": 8}}


def verdict(total, threshold):
    if total >= threshold:
        return "VIRAL-READY — script it"
    if total >= 6:
        return "STRONG — sharpen the hook, then script"
    return "FIX HOOK FIRST — rework title/first line"


def local_score(a):
    title = (a.title or "").lower()
    first = (a.first_line or "").lower()
    text = title + " " + first
    parts, notes = {}, []

    gap = 0
    if "?" in title or "?" in first:
        gap += 2
        notes.append("question hook (+2 curiosity gap)")
    if "..." in title or "…" in title:
        gap += 1
        notes.append("ellipsis withholding (+1 curiosity gap)")
    elif re.search(r"\b(nobody|no one|never|impossible)\b", text):
        gap += 1
        notes.append("nobody/impossible claim (+1 curiosity gap)")
    parts["curiosity_gap"] = min(3, gap)

    if a.number and re.search(r"\d", a.number):
        parts["true_number_stake"] = 2
        notes.append("true reveal number supplied (+2)")
    else:
        parts["true_number_stake"] = 0
        notes.append("no reveal number yet — deal/aftermath types need one (0)")

    hits = [w for w in ["but no", "nobody wants", "no one can", "pocket change",
                        "doubled", "straight line", "no sea", "nobody"]
            if w in text]
    parts["absurdity_contradiction"] = min(2, len(hits))
    if hits:
        notes.append(f"contradiction language {hits} (+{parts['absurdity_contradiction']})")

    places = [p for p in re.split(r"[,;]", a.places or "") if p.strip()]
    mov = 1 if len(places) >= 2 else 0
    if re.search(r"\b(bought|buy|sell|sold|signed|paid|gave|sailed|crossed|lost|grew|took|came home|doubled|invaded|marched)\b", text):
        mov += 1
    parts["movement_promise"] = min(2, mov)
    if mov:
        notes.append(f"movement promised ({len(places)} places, journey verb) (+{parts['movement_promise']})")

    payoff = 0
    if a.script_file and os.path.exists(a.script_file):
        lines = [ln for ln in open(a.script_file)
                 if ln.strip() and not ln.lstrip().startswith("#")]
        if len(lines) >= 8:
            payoff = 1
            notes.append("full-arc script present, 8+ lines (+1 payoff)")
    parts["payoff_shareability"] = payoff

    return {"parts": parts, "total": sum(parts.values()), "notes": notes}


def append_log(result, a):
    line = (f"- {datetime.now(timezone.utc).isoformat(timespec='seconds')} · "
            f"\"{a.title}\" · type={a.type} · number={a.number or '—'} · "
            f"mode=local-rubric · score={result['total']}/10 · {result['verdict']}\n")
    with open(LOG, "a") as f:
        f.write(line)


def main():
    ap = argparse.ArgumentParser(description="Judge a map-story idea against the viral rubric (local only).")
    ap.add_argument("--title", required=True)
    ap.add_argument("--first-line", default="")
    ap.add_argument("--type", default="story")
    ap.add_argument("--number", default="", help="the true reveal number, e.g. '15 million dollars, about 3 cents an acre'")
    ap.add_argument("--places", default="", help="comma-separated places the story moves through")
    ap.add_argument("--script-file", default="", help="optional beat-lines file (8+ lines earns the payoff point)")
    ap.add_argument("--dry-run", action="store_true", help="accepted for compatibility; judging is always local now")
    ap.add_argument("--no-log", action="store_true")
    a = ap.parse_args()

    cfg = load_config()
    threshold = cfg.get("rubric", {}).get("viral_threshold", 8)
    local = local_score(a)
    result = {
        "input": {"title": a.title, "first_line": a.first_line, "type": a.type,
                  "number": a.number, "places": a.places},
        "local_rubric": local,
        "mode": "local-rubric",
        "total": local["total"],
        "verdict": verdict(local["total"], threshold),
    }
    if not a.no_log:
        append_log(result, a)

    print(f"TITLE: {a.title}")
    print("MODE: local-rubric (decision model removed — no API judging)")
    print(f"LOCAL RUBRIC: {local['total']}/10 {local['parts']}")
    for n in local["notes"]:
        print(f"  · {n}")
    print(f"VERDICT: {result['verdict']}")
    print("--- JSON ---")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
