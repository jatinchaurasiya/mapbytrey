#!/usr/bin/env python3
"""Build production 5-viseme + eye-blink sprites from host/idle.png in exact
MapByTrey hand-engraved charcoal-ink (#1D1C20) style (3x supersampled anti-aliased
curved lips, seamless teeth/tongue, subtle halftone eyelid blink), AND compute exact
per-frame phoneme viseme + blink tracks from faster-whisper timing.json + vo.mp3."""
import os, json, re, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
HOST_DIR = os.path.abspath(os.path.join(HERE, "../../map-story-collage/scripts/host"))

INK = (29, 28, 32, 255)
CREAM = (246, 244, 238, 255)
SKIN_MID = (232, 229, 221, 255)
TONGUE_GRAY = (112, 108, 106, 255)
DARK_CAVITY = (32, 31, 35, 255)


def _bezier(p0, p1, p2, n=24):
    ts = np.linspace(0, 1, n)
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]) for t in ts]


def _erase_mouth_base(rgba):
    out = rgba.copy()
    pil = Image.fromarray(out, "RGBA")
    d = ImageDraw.Draw(pil)
    d.ellipse([378, 338, 474, 376], fill=CREAM)
    return np.array(pil)


def _draw_viseme(base_rgba, shape):
    """Render 3x supersampled hand-engraved comic ink mouth shape onto clean base face."""
    if shape == "closed":
        return base_rgba.copy()
    arr = _erase_mouth_base(base_rgba)
    S = 3
    # Work on local patch (360..490, 325..405) at 3x supersampling for buttery ink curves!
    x0, y0, pw, ph = 360, 325, 130, 80
    patch = Image.fromarray(arr[y0:y0 + ph, x0:x0 + pw], "RGBA").resize((pw * S, ph * S), Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(patch)

    def P(x, y):
        return ((x - x0) * S, (y - y0) * S)

    def curve(a, b, c, n=28):
        return _bezier(P(*a), P(*b), P(*c), n=n)

    if shape == "slight":
        # Natural slight parted-lip smile (E / I / S / T / D / N)
        top = curve((384, 346), (425, 352), (465, 347))
        bot = curve((465, 347), (425, 362), (384, 346))
        d.polygon(top + bot, fill=DARK_CAVITY)
        # Upper teeth tucked cleanly right beneath upper lip
        teeth_bot = curve((458, 350), (425, 356), (391, 350))
        d.polygon(top[2:-2] + teeth_bot, fill=CREAM)
        # Hand-inked tapered upper & lower lip strokes
        d.line(curve((380, 345), (425, 352), (469, 346)), fill=INK, width=int(4.2 * S), joint="curve")
        d.line(curve((388, 349), (425, 363), (461, 349)), fill=INK, width=int(3.2 * S), joint="curve")
        # Lower lip shadow hatch
        d.line(curve((412, 368), (426, 370), (441, 368)), fill=INK, width=int(2.4 * S), joint="curve")

    elif shape == "open_a":
        # Mid-open natural talking mouth (A / E / R / L)
        top = curve((385, 345), (425, 351), (465, 347))
        bot = curve((465, 347), (425, 381), (385, 345))
        d.polygon(top + bot, fill=DARK_CAVITY)
        # Crisp white upper teeth row hugging upper lip
        teeth_bot = curve((457, 351), (425, 358), (393, 351))
        d.polygon(top[2:-2] + teeth_bot, fill=CREAM)
        # Soft curved tongue at bottom of cavity
        t_top = curve((403, 365), (425, 359), (447, 365))
        t_bot = curve((447, 365), (425, 376), (403, 365))
        d.polygon(t_top + t_bot, fill=TONGUE_GRAY)
        # Tapered upper & lower ink outlines (exact comic lineweight!)
        d.line(curve((380, 344), (425, 351), (469, 346)), fill=INK, width=int(4.5 * S), joint="curve")
        d.line(curve((386, 347), (425, 382), (464, 348)), fill=INK, width=int(3.6 * S), joint="curve")
        d.line(curve((412, 382), (426, 384), (440, 382)), fill=INK, width=int(2.4 * S), joint="curve")

    elif shape == "wide":
        # Wide enthusiastic open jaw (AA / AH / AI / loud peak)
        top = curve((383, 344), (425, 350), (467, 346))
        bot = curve((467, 346), (425, 394), (383, 344))
        d.polygon(top + bot, fill=DARK_CAVITY)
        teeth_bot = curve((459, 352), (425, 359), (391, 352))
        d.polygon(top[2:-2] + teeth_bot, fill=CREAM)
        # Lower teeth hint + curved tongue
        t_top = curve((401, 371), (425, 364), (449, 371))
        t_bot = curve((449, 371), (425, 387), (401, 371))
        d.polygon(t_top + t_bot, fill=TONGUE_GRAY)
        d.line(curve((379, 343), (425, 350), (470, 345)), fill=INK, width=int(4.6 * S), joint="curve")
        d.line(curve((384, 346), (425, 395), (466, 347)), fill=INK, width=int(3.8 * S), joint="curve")
        d.line(curve((412, 393), (426, 395), (440, 393)), fill=INK, width=int(2.3 * S), joint="curve")

    elif shape == "round_o":
        # Classic pursed rounded O / U / W cartoon vowel mouth
        d.ellipse([P(407, 342), P(443, 375)], fill=DARK_CAVITY, outline=INK, width=int(4.2 * S))
        # Tiny curved tongue bottom
        t_top = curve((414, 365), (425, 361), (436, 365))
        t_bot = curve((436, 365), (425, 374), (414, 365))
        d.polygon(t_top + t_bot, fill=TONGUE_GRAY)
        # Subtle engraved cheek dimples
        d.line(curve((400, 347), (397, 357), (401, 367)), fill=INK, width=int(2.4 * S), joint="curve")
        d.line(curve((450, 347), (453, 357), (449, 367)), fill=INK, width=int(2.4 * S), joint="curve")
        d.line(curve((416, 381), (425, 383), (434, 381)), fill=INK, width=int(2.3 * S), joint="curve")

    down = patch.resize((pw, ph), Image.Resampling.LANCZOS)
    arr[y0:y0 + ph, x0:x0 + pw] = np.array(down)
    return arr


def _apply_blink(rgba):
    """3x supersampled engraved closed-eyelid blink matching halftone skin tone seamlessly."""
    arr = rgba.copy()
    S = 3
    x0, y0, pw, ph = 345, 236, 160, 44
    patch = Image.fromarray(arr[y0:y0 + ph, x0:x0 + pw], "RGBA").resize((pw * S, ph * S), Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(patch)

    def P(x, y):
        return ((x - x0) * S, (y - y0) * S)

    def curve(a, b, c, n=26):
        return _bezier(P(*a), P(*b), P(*c), n=n)

    # Soft shaded eyelid fill (matches natural brow shadow — zero stark white cutout!)
    d.ellipse([P(358, 246), P(413, 270)], fill=SKIN_MID)
    d.ellipse([P(451, 247), P(493, 271)], fill=SKIN_MID)
    # Crisp downward closed-lash curves + delicate upper lid crease
    d.line(curve((356, 257), (385, 268), (414, 258)), fill=INK, width=int(4.5 * S), joint="curve")
    d.line(curve((364, 250), (386, 246), (408, 251)), fill=INK, width=int(2.0 * S), joint="curve")
    d.line(curve((450, 259), (473, 269), (494, 258)), fill=INK, width=int(4.5 * S), joint="curve")
    d.line(curve((456, 251), (473, 247), (490, 252)), fill=INK, width=int(2.0 * S), joint="curve")

    down = patch.resize((pw, ph), Image.Resampling.LANCZOS)
    arr[y0:y0 + ph, x0:x0 + pw] = np.array(down)
    return arr


def build_sprites():
    idle = np.array(Image.open(os.path.join(HOST_DIR, "idle.png")).convert("RGBA"))
    shapes = ["closed", "slight", "open_a", "wide", "round_o"]
    out = {}
    for sh in shapes:
        spr = _draw_viseme(idle, sh)
        out[sh] = spr
        Image.fromarray(spr, "RGBA").save(os.path.join(HOST_DIR, f"v_{sh}.png"), "PNG")
        spr_b = _apply_blink(spr)
        Image.fromarray(spr_b, "RGBA").save(os.path.join(HOST_DIR, f"v_{sh}_blink.png"), "PNG")
    # Save visual 6-panel head crop check in scratch
    os.makedirs("/home/jatin/.gemini/antigravity/brain/b46afef1-f01e-4a36-8ad5-7167144a10b8/scratch", exist_ok=True)
    panels = []
    labels = ["closed", "slight", "open_a", "wide", "round_o", "blink"]
    imgs = [out[s] for s in shapes] + [_apply_blink(out["open_a"])]
    for lbl, arr in zip(labels, imgs):
        bg = Image.new("RGBA", (arr.shape[1], arr.shape[0]), (239, 235, 227, 255))
        bg.alpha_composite(Image.fromarray(arr, "RGBA"))
        crop = bg.convert("RGB").crop((230, 140, 560, 430))
        ImageDraw.Draw(crop).rectangle([6, 6, 120, 32], fill=(237, 189, 46))
        ImageDraw.Draw(crop).text((12, 12), lbl.upper(), fill=(29, 28, 32))
        panels.append(np.array(crop))
    grid = np.vstack([np.hstack(panels[:3]), np.hstack(panels[3:])])
    Image.fromarray(grid).save(
        "/home/jatin/.gemini/antigravity/brain/b46afef1-f01e-4a36-8ad5-7167144a10b8/scratch/viseme_rig_check.jpg",
        quality=93,
    )
    print("Built all 10 smooth 3x-supersampled viseme + blink sprites in", HOST_DIR)


def _char_viseme(ch):
    if ch in "mbp":
        return 0
    if ch in "ouwq":
        return 4
    if ch in "a":
        return 3
    if ch in "eiy":
        return 2
    return 1


def build_mouth_track(vo_mp3, timing_json, out_json, fps=30):
    """Compute exact per-frame 5-viseme phoneme + RMS + natural blink schedule."""
    SR = 16000
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", vo_mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True,
    ).stdout
    pcm = np.frombuffer(raw, np.float32)
    spf = SR // fps
    nf = len(pcm) // spf
    rms = [float(np.sqrt(np.mean(pcm[i * spf:(i + 1) * spf] ** 2) + 1e-12)) for i in range(nf)]
    p90 = float(np.percentile(rms, 90)) + 1e-9
    env = [round(min(1.0, v / p90), 3) for v in rms]

    T = json.load(open(timing_json))
    vis = [0] * nf
    for w in T.get("words", []):
        txt = re.sub(r"[^a-z]", "", w.get("w", "").lower())
        if not txt:
            continue
        f0 = max(0, int(w["f"]))
        f1 = min(nf - 1, max(f0 + 2, int(w.get("ef", f0 + 6))))
        span_len = max(1, f1 - f0)
        for fi in range(f0, f1):
            ci = min(len(txt) - 1, int((fi - f0) * len(txt) / span_len))
            vis[fi] = _char_viseme(txt[ci])

    final_vis = []
    prev = 0
    for i in range(nf):
        v_rms = env[i]
        ph = vis[i]
        if v_rms < 0.09:
            cur = 0
        elif v_rms < 0.21:
            cur = 0 if ph == 0 else (4 if ph == 4 else 1)
        elif v_rms > 0.70 and ph in (2, 3):
            cur = 3
        else:
            cur = ph if ph != 0 else (0 if v_rms < 0.34 else 1)
        if i % 2 == 1 and cur != 0:
            cur = prev
        final_vis.append(int(cur))
        prev = cur

    blinks = [0] * nf
    rng = np.random.default_rng(77)
    t_b = 42
    while t_b < nf - 5:
        for k in range(3):
            blinks[t_b + k] = 1
        t_b += int(rng.integers(90, 140))

    open_flags = [1 if v > 0 else 0 for v in final_vis]
    json.dump({"fps": fps, "rms": env, "open": open_flags, "viseme": final_vis, "blink": blinks}, open(out_json, "w"))
    counts = {k: final_vis.count(k) for k in range(5)}
    print(f"mouth.json built: {nf} frames | visemes: {counts} | blinks: {sum(blinks)//3}")


if __name__ == "__main__":
    import sys
    if "--track-only" not in sys.argv:
        build_sprites()
    if "--vo" in sys.argv:
        vi = sys.argv.index("--vo") + 1
        ti = sys.argv.index("--timing") + 1
        oi = sys.argv.index("--out") + 1
        build_mouth_track(sys.argv[vi], sys.argv[ti], sys.argv[oi])
