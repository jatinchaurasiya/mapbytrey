"""Render frames (parallel workers with on-twos frame caching), rich procedural foley + ducked music bed,
ffmpeg loudnorm (-14 LUFS / -1.0 dBTP) master, mux to out/map-story.mp4."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys, subprocess, json
import numpy as np
from multiprocessing import Process

sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
SR = 44100


def worker(i, a, b):
    import mapscene as scene
    from lib import W, H
    scene.setup()
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", "30", "-i", "-",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
         f"{OUT}/seg{i}.mp4"],
        stdin=subprocess.PIPE,
    )
    last_sf = -1
    last_bytes = None
    for f in range(a, b):
        sf = (f // 2) * 2
        if sf != last_sf:
            last_bytes = scene.frame(sf).tobytes()
            last_sf = sf
        p.stdin.write(last_bytes)
        if f % 200 == 0:
            print(f"w{i} {f}/{b}", flush=True)
    p.stdin.close()
    p.wait()


# ---------------------------------------------------------------- foley library
def lp(x, k):
    c = np.cumsum(np.concatenate([[0], x]))
    return (c[k:] - c[:-k]) / k


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def make_sfx():
    r = np.random.default_rng(1)
    S = {}
    # crisp paper slap
    n = int(0.12 * SR)
    noise = r.normal(0, 1, n + 40)
    thump = np.sin(2 * np.pi * 95 * np.arange(n) / SR) * env(n, 0.002, 0.028)
    S["slap"] = 0.65 * lp(noise, 12)[:n] * env(n, 0.001, 0.022) * 3.0 + 0.52 * thump
    # rubber stamp heavy thud
    n = int(0.24 * SR)
    t = np.arange(n) / SR
    f_sw = 135 * np.exp(-t / 0.045) + 46
    ph = 2 * np.pi * np.cumsum(f_sw) / SR
    nz = r.normal(0, 1, n + 40)
    S["stamp"] = np.sin(ph) * env(n, 0.001, 0.075) * 1.15 + lp(nz, 18)[:n] * env(n, 0.001, 0.03) * 1.4
    # whip-pan whoosh
    n = int(0.30 * SR)
    nz = r.normal(0, 1, n + 100)
    band = lp(nz, 5)[:n] - lp(nz, 42)[:n]
    S["whoosh"] = band * (np.hanning(n) ** 1.4) * 3.8
    # short tension riser
    n = int(0.95 * SR)
    t = np.arange(n) / SR
    fr = 90 + 380 * (t / 0.95) ** 2.2
    ph = 2 * np.pi * np.cumsum(fr) / SR
    nz = r.normal(0, 1, n + 40)
    S["riser"] = (0.35 * np.sin(ph) + 0.25 * (lp(nz, 8)[:n] - lp(nz, 35)[:n])) * ((t / 0.95) ** 2.0) * np.minimum(1, (n - np.arange(n)) / (0.04 * SR))
    # marker squeak
    n = int(0.40 * SR)
    nz = r.normal(0, 1, n + 200)
    band = lp(nz, 3)[:n] - lp(nz, 30)[:n]
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(n) / SR + r.uniform(0, 6))
    S["marker"] = band * am * np.minimum(1, np.arange(n) / (0.02 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.12 * SR)) * 0.9
    # typewriter burst
    n = int(0.48 * SR)
    tt = np.zeros(n)
    for k in range(7):
        s0 = int((k * 0.062 + r.uniform(0, 0.014)) * SR)
        m = int(0.012 * SR)
        if s0 + m < n:
            tt[s0:s0 + m] += r.normal(0, 1, m) * env(m, 0.0005, 0.003) * 1.2
    S["type"] = lp(np.concatenate([tt, np.zeros(4)]), 2)[:n]
    # highlighter scribble
    n = int(0.50 * SR)
    nz = r.normal(0, 1, n + 60)
    S["scribble"] = (lp(nz, 6)[:n] - lp(nz, 50)[:n]) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * np.arange(n) / SR))) * np.hanning(n) * 1.4
    # slide
    n = int(0.36 * SR)
    nz = r.normal(0, 1, n + 80)
    S["slide"] = lp(nz, 40)[:n] * np.hanning(n) * 4.0
    # soft tick
    n = int(0.06 * SR)
    S["tick"] = np.sin(2 * np.pi * 680 * np.arange(n) / SR) * env(n, 0.001, 0.015)
    for k in S:
        S[k] = S[k] / (np.abs(S[k]).max() + 1e-9)
    return S


def make_music_bed(N, stops):
    """Original procedural mischievous pizzicato/woodblock documentary bed (118 BPM, CC0-free)."""
    bed = np.zeros(N, np.float32)
    bpm = 118.0
    beat_s = 60.0 / bpm
    beat_n = int(beat_s * SR)
    # playful D-minor / Phrygian-ish walking pluck progression (no copyrighted melody)
    notes = [146.83, 174.61, 164.81, 130.81, 146.83, 220.00, 196.00, 164.81]
    r = np.random.default_rng(123)
    step = 0
    pos = 0
    while pos < N - beat_n:
        freq = notes[step % len(notes)]
        # pizzicato pluck
        ln = min(int(0.34 * SR), N - pos)
        t = np.arange(ln) / SR
        pluck = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) + 0.14 * np.sin(6 * np.pi * freq * t)) * env(ln, 0.003, 0.095)
        bed[pos:pos + ln] += pluck * 0.65
        # light upbeat offbeat shaker tick
        sh_pos = pos + beat_n // 2
        sh_ln = min(int(0.045 * SR), max(0, N - sh_pos))
        if sh_ln > 10:
            nz = r.normal(0, 1, sh_ln + 12)
            sh = (nz[:sh_ln] - lp(nz, 6)[:sh_ln]) * env(sh_ln, 0.001, 0.012) * 0.22
            bed[sh_pos:sh_pos + sh_ln] += sh
        # occasional subtle upper marimba pulse
        if step % 2 == 1:
            ml = min(int(0.18 * SR), N - pos)
            mt = np.arange(ml) / SR
            mf = freq * 2.0
            bed[pos:pos + ml] += np.sin(2 * np.pi * mf * mt) * env(ml, 0.002, 0.045) * 0.28
        pos += beat_n
        step += 1
    bed /= (np.abs(bed).max() + 1e-9)
    # smooth start & end fades
    fi = min(N, int(0.8 * SR))
    fo = min(N, int(1.6 * SR))
    bed[:fi] *= np.linspace(0, 1, fi)
    bed[-fo:] *= np.linspace(1, 0, fo)
    # Apply hard-stop punchline dropouts
    for a_f, b_f in stops:
        sa = max(0, int(a_f / 30 * SR))
        sb = min(N, int(b_f / 30 * SR))
        fade = min(int(0.025 * SR), max(1, (sb - sa) // 4))
        if sb > sa:
            bed[sa:sa + fade] *= np.linspace(1, 0, fade)
            bed[sa + fade:max(sa + fade, sb - fade)] = 0.0
            bed[max(sa + fade, sb - fade):sb] *= np.linspace(0, 1, sb - max(sa + fade, sb - fade))
    return bed


def mix(events, stops, dur_frames):
    vo = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "vo.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
    ).stdout
    vo = np.frombuffer(vo, np.float32)
    N = int(dur_frames / 30 * SR)
    bus = np.zeros(N + SR, np.float32)
    off = int(4 / 30 * SR)
    bus[off:off + len(vo)] += vo[:max(0, len(bus) - off)]
    vo_peak = float(np.abs(vo).max() + 1e-9)

    # Ducked procedural music bed (-17 dB under VO peak)
    bed = make_music_bed(N, stops)
    bus[:N] += bed * (vo_peak * 0.14)

    # Foley SFX at 0.34x voice peak
    S = make_sfx()
    last = {}
    for name, f, vol in sorted(events, key=lambda e: e[1]):
        if name not in S:
            continue
        if f - last.get(name, -99) < 3:
            continue
        last[name] = f
        s0 = max(0, int(f / 30 * SR))
        clip = S[name] * vol * vo_peak * 0.34
        bus[s0:s0 + len(clip)] += clip[:max(0, len(bus) - s0)]

    bus = bus[:N]
    bus /= max(1.0, float(np.abs(bus).max()) / 0.96)
    import wave
    raw_wav = f"{OUT}/mix_raw.wav"
    with wave.open(raw_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((bus * 32767).astype(np.int16).tobytes())
    # Final loudness master: -14 LUFS integrated, -1.0 dBTP true peak
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", raw_wav,
         "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", str(SR), f"{OUT}/mix.wav"],
        check=True,
    )


if __name__ == "__main__":
    import mapscene as scene
    scene.setup()
    D = scene.DUR
    if "--audio" not in sys.argv:
        nw = max(1, min(4, int(os.environ.get("RENDER_WORKERS", os.cpu_count() or 2))))
        step = (D // nw // 2) * 2
        ranges = [(i, i * step, D if i == nw - 1 else (i + 1) * step) for i in range(nw)]
        ps = [Process(target=worker, args=rg) for rg in ranges]
        [p.start() for p in ps]
        [p.join() for p in ps]
        for p in ps:
            if p.exitcode != 0:
                raise SystemExit(f"worker failed with exitcode {p.exitcode}")
        with open(f"{OUT}/list.txt", "w") as lf:
            for i in range(nw):
                lf.write(f"file 'seg{i}.mp4'\n")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt",
             "-c", "copy", f"{OUT}/video.mp4"],
            check=True,
        )
    mix(scene.SFX, scene.MUSIC_STOPS, D)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/video.mp4", "-i", f"{OUT}/mix.wav",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         f"{OUT}/map-story.mp4"],
        check=True,
    )
    json.dump(scene.SFX, open(f"{OUT}/sfx_events.json", "w"))
    print("done", D, "frames,", len(scene.SFX), "sfx events,", len(scene.MUSIC_STOPS), "music stops")
