#!/usr/bin/env python3
"""Auto timing.json from a voiceover + clean script (one sentence per line).

Runs ffmpeg silencedetect on the audio (-35dB, 0.15s). If the number of speech
spans equals the number of script sentences, sentence i maps to span i (exact).
Otherwise words are spread proportionally by syllable weight across the speech
range (approximate — check the CI QC sheet, or commit a manual timing.json and
use timing_source=committed). Output schema matches engine timing.py:
{"words": [{"w", "raw", "t", "f", "span"}], "beats": [...], "spans": [...], "duration": float}

Examples:
  python3 auto_timing.py --audio ../engine/vo.mp3 --script script.txt --out ../engine/timing.json
"""
import argparse, json, os, re, subprocess, sys

FPS = 30


def syl(w):
    w = re.sub(r"[^a-z0-9\-]", "", w.lower())
    if not w:
        return 1
    if w.isdigit():
        return max(1, len(w) // 2)
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))


def ffprobe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def speech_spans(path, dur):
    p = subprocess.run(
        ["ffmpeg", "-i", path, "-af", "silencedetect=n=-35dB:d=0.15",
         "-f", "null", "-"],
        capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", p.stderr)]
    spans, t = [], 0.0
    for s, e in zip(starts, ends):
        if s > t + 0.05:
            spans.append((round(t, 3), round(s, 3)))
        t = e
    if dur > t + 0.05:
        spans.append((round(t, 3), round(dur, 3)))
    return spans


def main():
    ap = argparse.ArgumentParser(description="Build timing.json from voiceover + script lines.")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--script", required=True, help="clean script, one sentence per line")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    sentences = [ln.strip() for ln in open(a.script)
                 if ln.strip() and not ln.lstrip().startswith("#")]
    if not sentences:
        print("ERROR: no script sentences found", file=sys.stderr)
        return 2

    dur = ffprobe_duration(a.audio)
    spans = speech_spans(a.audio, dur)

    if spans and len(spans) == len(sentences):
        mode = "exact (span per sentence)"
        sent_spans = list(spans)
        speech_end = spans[-1][1]
    else:
        mode = f"proportional ({len(spans)} spans detected for {len(sentences)} sentences)"
        lo = spans[0][0] if spans else 0.0
        hi = spans[-1][1] if spans else dur
        weights = [sum(syl(w) for w in s.split()) for s in sentences]
        total = sum(weights) or 1
        sent_spans, t = [], lo
        for wt in weights:
            seg = (hi - lo) * wt / total
            sent_spans.append((round(t, 3), round(t + seg, 3)))
            t += seg
        speech_end = round(hi, 3)

    words = []
    for idx, (sent, (sa, sb)) in enumerate(zip(sentences, sent_spans)):
        ws = sent.split()
        wt = [syl(w) for w in ws]
        tot = sum(wt) or 1
        t = sa
        for w, k in zip(ws, wt):
            words.append({"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w,
                          "t": round(t, 3), "f": round(t * FPS), "span": idx})
            t += (sb - sa) * k / tot

    data = {"words": words,
            "beats": list(range(len(sentences))),
            "spans": [[sa, sb, sent] for sent, (sa, sb) in zip(sentences, sent_spans)],
            "duration": speech_end}
    out_dir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(out_dir, exist_ok=True)
    json.dump(data, open(a.out, "w"), indent=1)
    print(f"mode: {mode}")
    print(f"sentences: {len(sentences)}  spans detected: {len(spans)}  words: {len(words)}")
    print(f"duration: {speech_end}s  -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
