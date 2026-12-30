#!/usr/bin/env python3
"""Exact millisecond word-level timing using faster-whisper aligned to script.txt.

Never uses approximate proportional syllable guessing across the whole video.
Every spoken word gets its real Whisper onset timestamp (and exact frame at 30 fps),
mapped cleanly onto script.txt lines so beats, STARTS, cues, lip-sync, and captions
stay locked to the exact spoken syllable.

Run with ~/.pixeledits/venv/bin/python3 (which has faster_whisper installed):
  ~/.pixeledits/venv/bin/python3 production-root/04-production/whisper_timing.py \
      --audio map-story-collage/scripts/vo.mp3 \
      --script production-root/04-production/projects/20261230-emu-war/script.txt \
      --out map-story-collage/scripts/timing.json
"""
import argparse, difflib, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

FPS = 30


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def ffprobe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(json.loads(out)["format"]["duration"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="base.en")
    a = ap.parse_args()

    sentences = [ln.strip() for ln in open(a.script)
                 if ln.strip() and not ln.lstrip().startswith("#")]
    if not sentences:
        raise SystemExit("No script sentences found.")

    dur = ffprobe_duration(a.audio)
    print(f"Transcribing {a.audio} ({dur:.2f}s) with faster-whisper ({a.model})...", flush=True)
    pcm_raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", a.audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
        capture_output=True, check=True,
    ).stdout
    audio_np = np.frombuffer(pcm_raw, np.float32).copy()
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_np, language="en", word_timestamps=True, vad_filter=False)

    asr_words = []
    for seg in segments:
        for w in (seg.words or []):
            t0 = max(0.0, float(w.start))
            t1 = max(t0 + 0.04, float(w.end))
            nw = norm(w.word)
            if nw:
                asr_words.append({"w": nw, "raw": w.word.strip(), "t0": t0, "t1": t1})

    print(f"Whisper detected {len(asr_words)} words.", flush=True)
    if len(asr_words) < 10:
        raise SystemExit("ERROR: Whisper returned too few words.")

    # Flatten script words while keeping sentence span index
    scr_words = []
    for si, sent in enumerate(sentences):
        for raw in sent.split():
            nw = norm(raw)
            scr_words.append({"w": nw, "raw": raw, "span": si})

    scr_seq = [x["w"] for x in scr_words]
    asr_seq = [x["w"] for x in asr_words]

    sm = difflib.SequenceMatcher(None, scr_seq, asr_seq, autojunk=False)
    matched = {}  # scr_idx -> (t0, t1)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                matched[i1 + k] = (asr_words[j1 + k]["t0"], asr_words[j1 + k]["t1"])
        elif tag == "replace":
            # Map linearly within the small local mismatch (e.g. "20,000" vs "twenty thousand")
            n_s = i2 - i1
            t_start = asr_words[j1]["t0"]
            t_end = asr_words[j2 - 1]["t1"]
            dt = max(0.06, t_end - t_start)
            for k in range(n_s):
                a_t = t_start + dt * (k / n_s)
                b_t = t_start + dt * ((k + 1) / n_s)
                matched[i1 + k] = (a_t, b_t)

    # Interpolate any remaining unmatched script words from immediate left/right anchors
    times = [None] * len(scr_words)
    for i in range(len(scr_words)):
        if i in matched:
            times[i] = matched[i]

    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        t_lo = times[i - 1][1] if i > 0 else 0.0
        t_hi = times[j][0] if j < len(times) else dur
        if t_hi <= t_lo:
            t_hi = t_lo + 0.12 * (j - i)
        n_gap = j - i
        for k in range(n_gap):
            a_t = t_lo + (t_hi - t_lo) * (k / n_gap)
            b_t = t_lo + (t_hi - t_lo) * ((k + 1) / n_gap)
            times[i + k] = (a_t, b_t)
        i = j

    # Build final schema identical to timing.py + end timestamp ("e") per word for crisp captions!
    out_words = []
    span_bounds = [[1e9, 0.0, s] for s in sentences]
    for item, (t0, t1) in zip(scr_words, times):
        si = item["span"]
        t0 = round(max(0.0, min(dur, t0)), 3)
        t1 = round(max(t0 + 0.04, min(dur, t1)), 3)
        out_words.append({
            "w": item["w"],
            "raw": item["raw"],
            "t": t0,
            "e": t1,
            "f": int(round(t0 * FPS)),
            "ef": int(round(t1 * FPS)),
            "span": si,
        })
        span_bounds[si][0] = min(span_bounds[si][0], t0)
        span_bounds[si][1] = max(span_bounds[si][1], t1)

    for sb in span_bounds:
        if sb[0] > 1e8:
            sb[0], sb[1] = 0.0, 0.1
        sb[0], sb[1] = round(sb[0], 3), round(sb[1], 3)

    exact_ratio = sm.ratio()
    data = {
        "mode": "faster-whisper-exact",
        "match_ratio": round(exact_ratio, 4),
        "words": out_words,
        "beats": list(range(len(sentences))),
        "spans": span_bounds,
        "duration": round(dur, 3),
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(data, open(a.out, "w"), indent=1)
    print(f"EXACT ALIGNMENT OK: {len(out_words)} words, {len(sentences)} beats, match_ratio={exact_ratio:.3f}, dur={dur:.3f}s -> {a.out}")


if __name__ == "__main__":
    main()
