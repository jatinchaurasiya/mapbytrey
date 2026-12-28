#!/usr/bin/env python3
"""Generate voiceover audio (mp3) with an OpenRouter TTS model.

Default model: heygen/heygen-voice-1-turbo:free (config: ../03-decision/decision-config.json
-> "tts"). The HeyGen provider accepts response_format "pcm" only (live-tested
2026-12-26): this script requests pcm, wraps it as WAV at the configured
sample_rate, and converts to mp3 with ffmpeg. Reads OPENROUTER_API_KEY from the
environment or production-root/.env. Output drops straight in as engine/vo.mp3.

Examples:
  python3 tts.py --text-file script.txt --out ../engine/vo.mp3
  python3 tts.py --text "In 1803, America went shopping for one port." --out vo.mp3
  python3 tts.py --dry-run --text "..." --out vo.mp3        # print request, no API call
  python3 tts.py --text "..." --out vo.mp3 --extra-json '{"voice_id": "..."}'  # provider fields
"""
import argparse, base64, io, json, os, re, subprocess, sys, tempfile, urllib.request, urllib.error, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # production-root/
CONFIG_PATH = os.path.join(ROOT, "03-decision", "decision-config.json")
DEFAULT_ENDPOINT = "https://openrouter.ai/api/v1/audio/speech"
DEFAULT_MODEL = "heygen/heygen-voice-1-turbo:free"


def load_dotenv():
    for p in [os.path.join(ROOT, ".env"), os.path.join(os.getcwd(), ".env")]:
        if not os.path.exists(p):
            continue
        for line in open(p):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def tts_config():
    try:
        t = json.load(open(CONFIG_PATH)).get("tts", {})
        return (t.get("endpoint", DEFAULT_ENDPOINT), t.get("model", DEFAULT_MODEL),
                t.get("voice", ""), t.get("response_format", "pcm"),
                t.get("fallbacks", []), int(t.get("sample_rate", 24000)),
                t.get("hook_tag", ""))
    except Exception:
        return DEFAULT_ENDPOINT, DEFAULT_MODEL, "", "pcm", [], 24000, ""


def chunk_text(text, limit=3500):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    chunks, cur = [], ""
    for ln in lines:
        if cur and len(cur) + len(ln) + 1 > limit:
            chunks.append(cur)
            cur = ln
        else:
            cur = (cur + " " + ln).strip()
    if cur:
        chunks.append(cur)
    return chunks or [text.strip()]


def synth_chunk(endpoint, model, voice, fmt, text, key, extra):
    payload = {"model": model, "input": text, "response_format": fmt}
    if voice:
        payload["voice"] = voice
    payload.update(extra)
    req = urllib.request.Request(
        endpoint, data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        ctype_full = r.headers.get("Content-Type", "")
        body = r.read()
    m = re.search(r"rate=(\d+)", ctype_full)
    rate = int(m.group(1)) if m else None
    if fmt.lower() == "pcm":
        return body, rate  # raw PCM bytes, wrapped later at the detected rate
    if ctype_full.startswith("audio/") or body[:3] == b"ID3" or body[:2] == b"\xff\xfb":
        return body, rate
    try:
        d = json.loads(body)
    except Exception:
        raise RuntimeError(f"unexpected response (content-type={ctype}, {len(body)} bytes, head={body[:120]!r})")
    if d.get("data"):
        return base64.b64decode(d["data"]), rate
    if d.get("url"):
        with urllib.request.urlopen(d["url"], timeout=180) as r:
            return r.read(), rate
    raise RuntimeError(f"no audio in response keys: {list(d)[:10]}")


def wrap_pcm(pcm, rate):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def wav_to_mp3(wav_bytes):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tf.write(wav_bytes)
        wav_path = tf.name
    mp3_path = wav_path + ".mp3"
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path,
                        "-codec:a", "libmp3lame", "-q:a", "2", mp3_path], check=True)
        return open(mp3_path, "rb").read()
    finally:
        for p in (wav_path, mp3_path):
            try:
                os.unlink(p)
            except OSError:
                pass


def main():
    ap = argparse.ArgumentParser(description="Generate voiceover mp3 via OpenRouter TTS.")
    ap.add_argument("--text", default="")
    ap.add_argument("--text-file", default="", help="plain-text script file (one sentence per line)")
    ap.add_argument("--out", required=True, help="output mp3 path, e.g. ../engine/vo.mp3")
    ap.add_argument("--model", default="")
    ap.add_argument("--voice", default="")
    ap.add_argument("--hook-tag", default="", help='audio tag prepended to first chunk, e.g. "[excited]" (config hook_tag)')
    ap.add_argument("--sample-rate", type=int, default=0, help="PCM sample rate if provider returns raw pcm (config default 24000)")
    ap.add_argument("--extra-json", default="", help='extra model-specific JSON fields, e.g. \'{"voice_id": "..."}\'')
    ap.add_argument("--dry-run", action="store_true", help="print the request payload(s), no API call")
    a = ap.parse_args()

    text = open(a.text_file).read() if a.text_file else a.text
    if not text.strip():
        print("ERROR: no text — pass --text or --text-file", file=sys.stderr)
        return 2

    load_dotenv()
    endpoint, cfg_model, cfg_voice, fmt, fallbacks, cfg_rate, cfg_hook_tag = tts_config()
    primary = a.model or cfg_model
    models = [primary] + [m for m in fallbacks if m != primary]
    voice = a.voice or cfg_voice
    rate = a.sample_rate or cfg_rate
    extra = json.loads(a.extra_json) if a.extra_json else {}
    chunks = chunk_text(text)
    hook_tag = (a.hook_tag or cfg_hook_tag).strip()
    if hook_tag and chunks and not chunks[0].startswith(hook_tag):
        chunks[0] = f"{hook_tag} {chunks[0]}"

    if a.dry_run:
        print(f"DRY RUN — endpoint: {endpoint}")
        print("model chain:", " -> ".join(models))
        print(f"voice: {voice or '(model default)'}  hook_tag: {hook_tag or '(none)'}  format: {fmt}  sample_rate: {rate}  chunks: {len(chunks)}")
        print("first chunk payload:", json.dumps(
            {"model": models[0], "input": chunks[0][:200], "response_format": fmt}, indent=2))
        return 0

    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        print("ERROR: OPENROUTER_API_KEY not set. Add it to production-root/.env "
              "(OPENROUTER_API_KEY=...) or export it in your shell. Get a free key at "
              "https://openrouter.ai/keys", file=sys.stderr)
        return 2

    errors = []
    for model in models:
        try:
            audio, detected_rate = b"", None
            for i, ch in enumerate(chunks, 1):
                chunk_bytes, chunk_rate = synth_chunk(endpoint, model, voice, fmt, ch, key, extra)
                audio += chunk_bytes
                detected_rate = detected_rate or chunk_rate
                print(f"[{model}] chunk {i}/{len(chunks)} ok ({len(ch)} chars)")
            if fmt.lower() == "pcm":
                use_rate = detected_rate or rate
                wav_bytes = wrap_pcm(audio, use_rate)
                audio = wav_to_mp3(wav_bytes) if a.out.lower().endswith(".mp3") else wav_bytes
                src = "from provider header" if detected_rate else "from config"
                print(f"pcm wrapped as WAV ({use_rate} Hz {src}) and converted to mp3 via ffmpeg")
            out_dir = os.path.dirname(os.path.abspath(a.out))
            os.makedirs(out_dir, exist_ok=True)
            with open(a.out, "wb") as f:
                f.write(audio)
            print(f"saved {a.out} ({len(audio)} bytes, {len(chunks)} chunk(s), model={model})")
            return 0
        except urllib.error.HTTPError as e:
            msg = f"{model}: HTTP {e.code} {e.read()[:250]!r}"
            errors.append(msg)
            print(f"model failed — {msg}", file=sys.stderr)
        except Exception as e:
            msg = f"{model}: {e}"
            errors.append(msg)
            print(f"model failed — {msg}", file=sys.stderr)

    print("ERROR: all TTS models failed. Check the model ids in "
          "03-decision/decision-config.json (tts section) against your OpenRouter dashboard.",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
