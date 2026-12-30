"""Next-Level Hybrid PixelEdits (Amethyst + Graphite) x MapByTrey Engine.
Features:
- 4-mood animated lip-synced MapByTrey host (idle, talk, shock, laugh) + full-studio & PiP reaction modes
- Smooth Ken Burns full-frame archival 1932 halftone photo documentary cutaways + pinned evidence prints
- Amethyst dashed-grid motion posters (blur-wiping giant serif headline, rising focal cutout, white-bloom cuts)
- Graphite 4x4 graph-paper stat cards (word-by-word titles, animated count-up numbers, split-screen VS)
- Ultra-crisp interactive word-by-word captions synced to exact faster-whisper word onsets (active word yellow highlight box)
- Locked MapByTrey 4-color vintage parchment/ink/beige/yellow palette (#EFEBE3, #1D1C20, #F1EDE4, #EDBD2E)."""
import os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import W, H, FPS, BOARD, INK, YEL, BEIGE, CREAM, PAPERW, font, boil, place, ease_out

HERE = os.path.dirname(os.path.abspath(__file__))

CREAM_BRIGHT = np.array([247, 244, 237], np.float32)
GRID_LINE = (165, 158, 146)
SWOOSH_TAN = (214, 206, 192)


# ------------------------------------------------------------------ 1. 4-Mood Lip-Synced Host Cutout
_HOST = {}


def _load_host():
    if _HOST:
        return _HOST
    for mood in ("idle", "talk", "shock", "laugh"):
        p = os.path.join(HERE, f"host/{mood}.png")
        if os.path.exists(p):
            arr = np.array(Image.open(p).convert("RGBA"), np.float32)
            arr[..., 3] /= 255.0
            _HOST[mood] = arr
    mouth_p = os.path.join(HERE, "host/mouth.json")
    mouth = json.load(open(mouth_p)) if os.path.exists(mouth_p) else {"open": [], "rms": []}
    _HOST["open"] = mouth.get("open", [])
    _HOST["rms"] = mouth.get("rms", [])
    return _HOST


def _host_sprite(f, vo_start=4, mood="auto"):
    h = _load_host()
    idx = max(0, f - vo_start)
    op = h["open"][idx] if idx < len(h["open"]) else 0
    rms = h["rms"][idx] if idx < len(h["rms"]) else 0.0
    if mood == "shock":
        spr = h.get("shock", h["talk"]) if (op or (f % 16 < 12)) else h["idle"]
    elif mood == "laugh":
        spr = h.get("laugh", h["talk"]) if (op or (f % 18 < 13)) else h["idle"]
    else:
        spr = h["talk"] if op else h["idle"]
    return spr, op, rms


def draw_host(cv, f, vo_start=4, cx=960, bottom_y=H + 16, scale=1.0, mood="auto", flip=False, key="host", enter_t=99):
    """Draw expressive animated MapByTrey host cutout with spring pop-in + RMS syllable bounce."""
    spr, op, rms = _host_sprite(f, vo_start, mood=mood)
    if flip:
        spr = np.ascontiguousarray(spr[:, ::-1, :])
    sh, sw = spr.shape[:2]
    nw, nh = max(8, int(sw * scale)), max(8, int(sh * scale))
    if nw != sw or nh != sh:
        spr = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_AREA)

    # Smooth entrance slide-up over 8 frames
    ent = ease_out(min(1.0, max(0.0, enter_t / 8.0)))
    slide_y = (1.0 - ent) * 190.0
    bob_y = -rms * 11.0 * scale
    tilt = math.sin(f / 13.0) * 1.1 + (rms * 1.1 if op else 0.0)
    bx, by, br = boil((key,), f, 1.0)
    cy = bottom_y - nh / 2 + bob_y + by + slide_y
    place(cv, spr, cx + bx, cy, tilt + br, 1.0 + rms * 0.018)


def draw_pip_host(cv, f, t0, vo_start=4, side="right", mood="auto", note=""):
    """Picture-in-picture expressive host reaction pop-in over maps or archival photos!"""
    cx = 1660 if side == "right" else 260
    flip = (side == "left")
    # Subtle yellow torn backing circle behind corner host so he pops off maps!
    t = max(0, f - t0)
    ent = ease_out(min(1.0, t / 8.0))
    by = int(H - 195 + (1.0 - ent) * 180)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    r_rad = int(172 * ent)
    if r_rad > 10:
        d.ellipse([cx - r_rad, by - r_rad, cx + r_rad, by + r_rad], fill=(237, 189, 46), outline=(29, 28, 32), width=5)
    if note and t >= 5:
        fn = font("marker", 32)
        tw = int(fn.getlength(note))
        nx = cx - tw // 2
        ny = by - r_rad - 54
        d.rectangle([nx - 14, ny - 6, nx + tw + 14, ny + 42], fill=(247, 244, 237), outline=(29, 28, 32), width=3)
        d.text((nx, ny), note, font=fn, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)
    draw_host(cv, f, vo_start=vo_start, cx=cx, bottom_y=H + 24, scale=0.60, mood=mood, flip=flip, key=f"pip_{side}", enter_t=t)


@functools.lru_cache(8)
def make_host_stage(seed=7):
    """Amethyst/Graphite editorial dashed-grid parchment studio stage + torn yellow paint swatch."""
    bg = np.full((H, W, 3), BOARD, np.float32)
    r = np.random.default_rng(seed)
    low = cv2.resize(r.normal(0, 1, (H // 90 + 1, W // 90 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bg = np.clip(bg + low[..., None] * 4.2 + r.normal(0, 1.8, (H, W, 1)).astype(np.float32), 0, 255)
    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for gx in range(140, W, 180):
        for y in range(60, H - 60, 24):
            d.line([(gx, y), (gx, y + 11)], fill=GRID_LINE, width=2)
    for gy in range(110, H, 160):
        for x in range(70, W - 70, 24):
            d.line([(x, gy), (x + 11, gy)], fill=GRID_LINE, width=2)
    arr = np.array(pil, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    band = np.exp(-((xx * 0.55 + yy - 960.0) / 360.0) ** 2) * 16.0
    arr = np.clip(arr + band[..., None], 0, 255)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    pts = []
    x0, y0, x1, y1 = 500, 220, 1420, 880
    for x in range(x0, x1, 22):
        pts.append((x, y0 + int(r.uniform(-12, 12))))
    for y in range(y0, y1, 22):
        pts.append((x1 + int(r.uniform(-12, 12)), y))
    for x in range(x1, x0, -22):
        pts.append((x, y1 + int(r.uniform(-12, 12))))
    for y in range(y1, y0, -22):
        pts.append((x0 + int(r.uniform(-12, 12)), y))
    od.polygon(pts, fill=(237, 189, 46, 224))
    ov_arr = np.array(ov, np.float32)
    a = ov_arr[..., 3:4] / 255.0
    br_tex = cv2.blur(r.normal(0, 1, (H, W)).astype(np.float32), (61, 3)) * 14.0
    yel_t = np.clip(ov_arr[..., :3] + br_tex[..., None], 0, 255)
    return (arr * (1 - a) + yel_t * a).astype(np.float32)


def draw_bokeh_corners(cv, f):
    """Amethyst-style drifting out-of-focus editorial shapes in corners."""
    spots = [
        (90 + math.sin(f / 47.0) * 18, 95 + math.cos(f / 53.0) * 12, 115, (237, 189, 46), 0.14),
        (W - 95 + math.cos(f / 43.0) * 20, 120 + math.sin(f / 41.0) * 14, 130, (212, 204, 190), 0.18),
        (120 + math.cos(f / 59.0) * 16, H - 110 + math.sin(f / 51.0) * 14, 140, (212, 204, 190), 0.16),
        (W - 110 + math.sin(f / 49.0) * 16, H - 90 + math.cos(f / 45.0) * 14, 120, (237, 189, 46), 0.13),
    ]
    ov = np.zeros((H, W, 3), np.float32)
    am = np.zeros((H, W), np.float32)
    for cx, cy, rad, col, alpha in spots:
        cv2.circle(ov, (int(cx), int(cy)), int(rad), col, -1)
        cv2.circle(am, (int(cx), int(cy)), int(rad), alpha, -1)
    am = cv2.GaussianBlur(am, (0, 0), 42.0)
    ov = cv2.GaussianBlur(ov, (0, 0), 42.0)
    cv[:] = cv * (1.0 - am[..., None]) + ov * am[..., None]


def host_scene(cv, f, t0, vo_start=4, label_tag="MAPBYTREY", bg_word="", side_note="", mood="auto", host_cx=960, host_scale=1.10, seed=7):
    """Full talking-host studio shot with giant kinetic background word behind head (Amethyst/Lightbox DNA)."""
    t = max(0, f - t0)
    cv[:] = make_host_stage(seed)
    draw_bokeh_corners(cv, f)

    # Giant dramatic word behind the host's head (slides/pops in fast!)
    if bg_word:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(pil)
        sz = 230 if len(bg_word) <= 8 else 168
        fb = font("anton", sz)
        bw = int(fb.getlength(bg_word))
        bx = (W - bw) // 2
        by = 95 + int((1.0 - ease_out(min(1.0, t / 9.0))) * 45)
        d.text((bx + 6, by + 6), bg_word, font=fb, fill=(247, 244, 237))
        d.text((bx, by), bg_word, font=fb, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)

    if label_tag:
        fnt = font("elite", 24)
        tw = int(fnt.getlength(label_tag))
        x0, y0 = 60, 48
        cv[y0:y0 + 44, x0:x0 + tw + 30] = YEL
        pil = Image.fromarray(np.clip(cv[y0:y0 + 44, x0:x0 + tw + 30], 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(pil)
        d.rectangle([0, 0, tw + 29, 43], outline=(29, 28, 32), width=3)
        d.text((15, 10), label_tag, font=fnt, fill=(29, 28, 32))
        cv[y0:y0 + 44, x0:x0 + tw + 30] = np.array(pil, np.float32)

    # Gentle progressive camera zoom drift so host shot is NEVER static!
    drift = 1.0 + min(0.08, t * 0.00085)
    draw_host(cv, f, vo_start=vo_start, cx=host_cx, bottom_y=H + 24, scale=host_scale * drift, mood=mood, enter_t=t)

    if side_note and t >= 4:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        d = ImageDraw.Draw(pil)
        fn = font("marker", 44)
        lines = side_note.split("\n")
        ny = 310
        for ln in lines:
            tw = int(fn.getlength(ln))
            nx = 1340 if host_cx <= 960 else 140
            d.rectangle([nx - 14, ny - 6, nx + tw + 14, ny + 54], fill=(247, 244, 237), outline=(29, 28, 32), width=3)
            d.text((nx, ny), ln, font=fn, fill=(29, 28, 32))
            ny += 66
        cv[:] = np.array(pil, np.float32)


# ------------------------------------------------------------------ 2. Archival 1932 Photos (Card + Full-Screen Ken Burns)
@functools.lru_cache(24)
def _load_halftone_photo(filename, target_w=1200):
    path = os.path.join(HERE, "photos", filename)
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Missing photo: {path}")
    p2, p98 = np.percentile(img, (2, 98))
    g = np.clip((img.astype(np.float32) - p2) / max(1.0, p98 - p2), 0.0, 1.0)
    g = np.clip(0.5 + (g - 0.5) * 1.22, 0.0, 1.0)
    ih, iw = g.shape
    nh = max(120, int(round(ih * (target_w / iw))))
    g = cv2.resize(g, (target_w, nh), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:nh, 0:target_w].astype(np.float32)
    dots = 0.5 + 0.5 * np.sin((xx + yy) * 1.15) * np.sin((xx - yy) * 1.15)
    g_ht = np.clip(g * 0.88 + (g > (0.14 + 0.72 * dots)).astype(np.float32) * 0.12, 0.0, 1.0)
    rgb = INK[None, None, :] * (1.0 - g_ht[..., None]) + CREAM_BRIGHT[None, None, :] * g_ht[..., None]
    return np.ascontiguousarray(rgb.astype(np.float32))


def draw_ken_burns_photo(cv, f, t0, dur_f, filename, badge="", headline="", marker_note="", zoom_dir=1, seed=1):
    """Full-screen documentary halftone archival photo with smooth Ken Burns zoom/pan + vintage mat!"""
    t = max(0, f - t0)
    u = min(1.0, t / max(1.0, float(dur_f)))
    cv[:] = make_poster_bg(seed)
    draw_bokeh_corners(cv, f)

    src = _load_halftone_photo(filename, target_w=1380)
    sh, sw = src.shape[:2]

    # Mat window inside 1920x1080 leaving clean margin for captions below & badge top-left
    mw, mh = 1360, 690
    mx0, my0 = (W - mw) // 2, 130
    z = (1.04 + 0.12 * u) if zoom_dir >= 0 else (1.16 - 0.12 * u)
    # Cover crop with subtle horizontal pan
    sc = max(mw / sw, mh / sh) * z
    nw, nh = int(sw * sc), int(sh * sc)
    res = cv2.resize(src, (nw, nh), interpolation=cv2.INTER_LINEAR)
    pan_x = int((nw - mw) * (0.25 + 0.50 * u))
    pan_y = int((nh - mh) * 0.42)
    crop = res[pan_y:pan_y + mh, pan_x:pan_x + mw]

    # Shadow + crisp torn archival print frame
    cv[my0 + 10:my0 + mh + 10, mx0 + 10:mx0 + mw + 10] = cv[my0 + 10:my0 + mh + 10, mx0 + 10:mx0 + mw + 10] * 0.65
    cv[my0 - 16:my0 + mh + 16, mx0 - 16:mx0 + mw + 16] = CREAM_BRIGHT
    cv[my0:my0 + mh, mx0:mx0 + mw] = crop

    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.rectangle([mx0 - 16, my0 - 16, mx0 + mw + 16, my0 + mh + 16], outline=(29, 28, 32), width=5)
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], outline=(29, 28, 32), width=3)

    # Top-left yellow archival tape badge
    if badge:
        fb = font("elite", 26)
        bw = int(fb.getlength(badge.upper()))
        d.rectangle([mx0 - 24, my0 - 38, mx0 + bw + 20, my0 + 8], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
        d.text((mx0 - 4, my0 - 29), badge.upper(), font=fb, fill=(29, 28, 32))

    # Optional bold newspaper-clip headline bottom-left of photo
    if headline:
        fh = font("anton", 56)
        hw = int(fh.getlength(headline))
        hx, hy = mx0 + 28, my0 + mh - 86
        d.rectangle([hx - 16, hy - 8, hx + hw + 18, hy + 68], fill=(29, 28, 32))
        d.text((hx, hy), headline, font=fh, fill=(237, 189, 46))

    # Optional sarcastic marker note top-right
    if marker_note and t >= 5:
        fm = font("marker", 38)
        tw = int(fm.getlength(marker_note))
        nx, ny = mx0 + mw - tw - 24, my0 - 42
        d.rectangle([nx - 14, ny - 4, nx + tw + 14, ny + 48], fill=(247, 244, 237), outline=(29, 28, 32), width=3)
        d.text((nx, ny), marker_note, font=fm, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


@functools.lru_cache(24)
def photo_card(filename, target_w=540, caption="", seed=1, tape=True):
    """Pinned archival halftone collage print with torn paper edge + yellow masking tape."""
    rgb = _load_halftone_photo(filename, target_w=target_w)
    nh, target_w = rgb.shape[:2]
    if nh > 480:
        sc = 480 / nh
        target_w, nh = int(target_w * sc), 480
        rgb = cv2.resize(rgb, (target_w, nh), interpolation=cv2.INTER_AREA)

    b_top, b_side, b_bot = 18, 18, (60 if caption else 20)
    cw, ch = target_w + b_side * 2, nh + b_top + b_bot
    pad = 24
    ow, oh = cw + pad * 2, ch + pad * 2
    canv = np.zeros((oh, ow, 4), np.float32)

    r = np.random.default_rng(seed)
    mask = np.zeros((oh, ow), np.uint8)
    pts = []
    for x in range(pad, pad + cw, 16):
        pts.append([x, pad + int(r.uniform(-3, 3))])
    for y in range(pad, pad + ch, 16):
        pts.append([pad + cw + int(r.uniform(-3, 3)), y])
    for x in range(pad + cw, pad, -16):
        pts.append([x, pad + ch + int(r.uniform(-3, 3))])
    for y in range(pad + ch, pad, -16):
        pts.append([pad + int(r.uniform(-3, 3)), y])
    cv2.fillPoly(mask, [np.array(pts, np.int32)], 255)
    sh = cv2.GaussianBlur((mask.astype(np.float32) / 255.0), (0, 0), 8.0) * 0.34
    canv[6:, 5:, 0:3] = INK
    canv[6:, 5:, 3] = sh[:-6, :-5]
    paper_rgb = np.full((oh, ow, 3), CREAM_BRIGHT, np.float32) + r.normal(0, 2.0, (oh, ow, 1)).astype(np.float32)
    ma = cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (0, 0), 0.7)
    canv[..., :3] = canv[..., :3] * (1.0 - ma[..., None]) + np.clip(paper_rgb, 0, 255) * ma[..., None]
    canv[..., 3] = np.clip(canv[..., 3] + ma, 0.0, 1.0)

    cv2.rectangle(rgb, (0, 0), (target_w - 1, nh - 1), (29, 28, 32), 2)
    px0, py0 = pad + b_side, pad + b_top
    canv[py0:py0 + nh, px0:px0 + target_w, :3] = rgb

    if caption:
        pil = Image.fromarray(np.clip(canv[..., :3], 0, 255).astype(np.uint8), "RGB")
        ImageDraw.Draw(pil).text((px0 + 4, py0 + nh + 14), caption.upper(), font=font("elite", 20), fill=(29, 28, 32))
        canv[..., :3] = np.array(pil, np.float32)

    if tape:
        tw, th = 122, 30
        tx0, ty0 = ow // 2 - tw // 2, pad - 13
        tm = np.full((th, tw), 0.82, np.float32)
        for ry in range(th):
            tm[ry, :int(r.integers(0, 6))] = 0.0
            tm[ry, tw - int(r.integers(0, 6)):] = 0.0
        tr = np.full((th, tw, 3), YEL, np.float32) + r.normal(0, 4.0, (th, tw, 1)).astype(np.float32)
        roi = canv[ty0:ty0 + th, tx0:tx0 + tw, :3]
        canv[ty0:ty0 + th, tx0:tx0 + tw, :3] = roi * (1.0 - tm[..., None]) + np.clip(tr, 0, 255) * tm[..., None]
        canv[ty0:ty0 + th, tx0:tx0 + tw, 3] = np.maximum(canv[ty0:ty0 + th, tx0:tx0 + tw, 3], tm)
    return canv


# ------------------------------------------------------------------ 3. Amethyst Motion Poster
@functools.lru_cache(8)
def make_poster_bg(seed=1):
    bg = np.full((H, W, 3), CREAM_BRIGHT, np.float32)
    r = np.random.default_rng(seed)
    low = cv2.resize(r.normal(0, 1, (H // 80 + 1, W // 80 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bg = np.clip(bg + low[..., None] * 4.0, 0, 255)
    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for gx in range(200, W - 160, 190):
        for y in range(100, H - 100, 24):
            d.line([(gx, y), (gx, y + 10)], fill=(178, 170, 156), width=2)
    for gy in range(140, H - 100, 170):
        for x in range(140, W - 140, 24):
            d.line([(x, gy), (x + 10, gy)], fill=(178, 170, 156), width=2)
    return np.array(pil, np.float32)


def draw_poster(cv, f, t0, kicker, display_word, subline="", photo_file=None, photo_cap="", prop_img=None, seed=1):
    """Amethyst-style motion poster: blur-wiping giant italic serif + rising archival photo/prop."""
    t = max(0, f - t0)
    cv[:] = make_poster_bg(seed)
    draw_bokeh_corners(cv, f)

    if kicker:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fk = font("elite", 28)
        kw = int(fk.getlength(kicker.upper()))
        kx, ky = (W - kw) // 2, 92 + int((1.0 - ease_out(min(1.0, t / 7.0))) * 16)
        d = ImageDraw.Draw(pil)
        d.rectangle([kx - 18, ky - 8, kx + kw + 18, ky + 38], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
        d.text((kx, ky), kicker.upper(), font=fk, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)

    sz = 188 if len(display_word) <= 10 else (142 if len(display_word) <= 14 else 112)
    fd = font("italic", sz)
    dw_img = Image.new("RGBA", (W, 270), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dw_img)
    tw = int(fd.getlength(display_word))
    tx = (W - tw) // 2
    dd.text((tx + 6, 40), display_word, font=fd, fill=(237, 189, 46, 225))
    dd.text((tx, 32), display_word, font=fd, fill=(29, 28, 32, 255))
    arr = np.array(dw_img, np.float32)
    wipe = ease_out(min(1.0, t / 12.0))
    arr[:, int(tx + (tw + 30) * wipe):, 3] = 0.0
    blur_sig = max(0.0, (1.0 - wipe) * 8.0)
    if blur_sig > 0.6:
        arr = cv2.GaussianBlur(arr, (0, 0), blur_sig)
    y_dest = 152
    a = arr[..., 3:4] / 255.0
    cv[y_dest:y_dest + 270, :] = cv[y_dest:y_dest + 270, :] * (1.0 - a) + arr[..., :3] * a

    rise = ease_out(min(1.0, t / 14.0))
    hero = photo_card(photo_file, target_w=540, caption=photo_cap, seed=seed * 5) if photo_file else prop_img
    if hero is not None:
        fy = 615 + int((1.0 - rise) * 260) + int(math.sin(f / 16.0) * 6.0)
        place(cv, hero, W // 2, fy, math.sin(f / 27.0) * 1.3 - 1.0, 0.94 + 0.06 * rise)

    if subline and t >= 6:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fs = font("marker", 40)
        sw = int(fs.getlength(subline))
        ImageDraw.Draw(pil).text(((W - sw) // 2, 855 if hero is not None else 520), subline, font=fs, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)


# ------------------------------------------------------------------ 4. Graphite 4x4 Data & Split-VS Cards
@functools.lru_cache(8)
def make_graphite_bg(seed=3):
    bg = np.full((H, W, 3), np.array([232, 227, 217], np.float32), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = np.exp(-((xx * 0.45 + yy - 780.0) / 480.0) ** 2) * 18.0
    bg = np.clip(bg + light[..., None], 0, 255)
    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.arc([-260, -180, W + 240, H + 320], start=195, end=330, fill=SWOOSH_TAN, width=82)
    gx0, gy0, gw, gh = 540, 215, 840, 540
    for i in range(5):
        x = gx0 + i * (gw // 4)
        d.line([(x, gy0), (x, gy0 + gh)], fill=(182, 174, 160), width=2)
        y = gy0 + i * (gh // 4)
        d.line([(gx0, y), (gx0 + gw, y)], fill=(182, 174, 160), width=2)
    return np.array(pil, np.float32)


def draw_graphite_card(cv, f, t0, title_words, hero_img=None, subtitle="", big_stat="", count_to=None, seed=3):
    """Graphite 4x4 graph-paper card with optional live animated count-up number!"""
    t = max(0, f - t0)
    cv[:] = make_graphite_bg(seed)

    ft = font("anton", 66)
    total_w = sum(ft.getlength(w + " ") for w, _ in title_words)
    cx = (W - total_w) / 2
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for w, wt in title_words:
        if f >= wt:
            k = min(1.0, (f - wt) / 5.0)
            col = tuple(int(c0 + (c1 - c0) * k) for c0, c1 in zip((178, 172, 160), (29, 28, 32)))
            d.text((cx, 102 + int((1.0 - ease_out(k)) * 10)), w, font=ft, fill=col)
        cx += ft.getlength(w + " ")
    cv[:] = np.array(pil, np.float32)

    if hero_img is not None:
        rise = ease_out(min(1.0, t / 10.0))
        place(cv, hero_img, W // 2, 495 + int((1.0 - rise) * 65) + math.sin(f / 16.0) * 5.0,
              math.sin(f / 25.0) * 1.4, 0.86 + 0.14 * rise)

    stat_str = big_stat
    if count_to is not None:
        prog = ease_out(min(1.0, t / 18.0))
        val = int(round(count_to * prog))
        stat_str = f"{val:,}"
    if stat_str:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fs = font("anton", 156 if len(stat_str) <= 9 else 126)
        bw = int(fs.getlength(stat_str))
        bx, by = (W - bw) // 2, 405
        d2 = ImageDraw.Draw(pil)
        d2.rectangle([bx - 30, by - 12, bx + bw + 30, by + 186], fill=(237, 189, 46), outline=(29, 28, 32), width=7)
        d2.text((bx, by), stat_str, font=fs, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)

    if subtitle and t >= 6:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fsub = font("marker", 42)
        sw = int(fsub.getlength(subtitle))
        ImageDraw.Draw(pil).text(((W - sw) // 2, 795), subtitle, font=fsub, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)


def draw_vs_split(cv, f, t0, left_tag, left_big, left_sub, right_tag, right_big, right_sub, left_img=None, right_img=None, seed=5):
    """High-energy split-screen VS showdown card (e.g. ARMY 986 vs LOCALS 57,034)."""
    t = max(0, f - t0)
    cv[:] = make_poster_bg(seed)
    ent = ease_out(min(1.0, t / 10.0))
    lx = int(-260 * (1.0 - ent))
    rx = int(260 * (1.0 - ent))

    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Left panel (beige ink)
    d.rectangle([70 + lx, 110, 910 + lx, 840], fill=(241, 237, 228), outline=(29, 28, 32), width=6)
    # Right panel (mustard yellow winner highlight!)
    d.rectangle([1010 + rx, 110, 1850 + rx, 840], fill=(237, 189, 46), outline=(29, 28, 32), width=6)

    ft = font("elite", 30)
    fb = font("anton", 122)
    fs = font("marker", 38)
    for (x0, tag, big, sub) in [(70 + lx, left_tag, left_big, left_sub), (1010 + rx, right_tag, right_big, right_sub)]:
        cx = x0 + 420
        tw = int(ft.getlength(tag))
        d.rectangle([cx - tw // 2 - 16, 145, cx + tw // 2 + 16, 195], fill=(29, 28, 32))
        d.text((cx - tw // 2, 154), tag, font=ft, fill=(247, 244, 237))
        bw = int(fb.getlength(big))
        d.text((cx - bw // 2, 245), big, font=fb, fill=(29, 28, 32))
        sw = int(fs.getlength(sub))
        d.text((cx - sw // 2, 745), sub, font=fs, fill=(29, 28, 32))

    # Center VS badge!
    d.ellipse([900, 415, 1020, 535], fill=(29, 28, 32), outline=(247, 244, 237), width=6)
    fv = font("anton", 54)
    vw = int(fv.getlength("VS"))
    d.text((960 - vw // 2, 443), "VS", font=fv, fill=(237, 189, 46))
    cv[:] = np.array(pil, np.float32)

    if left_img is not None:
        place(cv, left_img, 490 + lx, 555, -2.0, 0.78)
    if right_img is not None:
        place(cv, right_img, 1430 + rx, 555, 2.0, 0.78)


# ------------------------------------------------------------------ 5. White-Bloom Chapter Cut (Amethyst)
def apply_white_bloom(cv, f, cut_frame, half_dur=4):
    d = abs(f - cut_frame)
    if d <= half_dur:
        k = (1.0 - d / (half_dur + 1)) ** 1.6 * 0.78
        cv[:] = cv * (1.0 - k) + CREAM_BRIGHT * k


# ------------------------------------------------------------------ 6. Interactive Word-by-Word Captions (Exact Whisper Sync!)
def build_caption_chunks(words, vo_start=4, max_words=4):
    """Group Whisper-aligned words into crisp 2-4 word bursts so eyes scan effortlessly."""
    chunks = []
    cur = []
    last_span = None
    for w in words:
        if cur and (w["span"] != last_span or len(cur) >= max_words):
            chunks.append(cur)
            cur = []
        f0 = int(w["f"]) + vo_start
        f1 = int(w.get("ef", w["f"] + 10)) + vo_start
        cur.append({"raw": w["raw"], "w": w["w"], "f": f0, "ef": max(f0 + 3, f1), "span": w["span"]})
        last_span = w["span"]
    if cur:
        chunks.append(cur)

    out = []
    for ch in chunks:
        out.append({"t0": ch[0]["f"], "t1": ch[-1]["ef"] + 10, "words": ch})
    for i in range(len(out) - 1):
        out[i]["t1"] = min(out[i]["t1"], out[i + 1]["t0"])
    return out


def draw_interactive_caption(cv, f, chunks, y_base=968):
    """Kinetic word-by-word captions locked to exact Whisper word onsets.
    Active spoken word pops inside a bold mustard-yellow highlighter box (#EDBD2E / #1D1C20)!"""
    active = None
    for ch in chunks:
        if ch["t0"] <= f < ch["t1"]:
            active = ch
            break
    if active is None:
        return

    fn = font("anton", 54)
    words = active["words"]
    gap = 24
    widths = [int(fn.getlength(w["raw"].upper())) for w in words]
    total_w = sum(widths) + gap * (len(words) - 1)
    x = (W - total_w) // 2

    pad_x, pad_y = 30, 12
    bx0, by0 = max(24, x - pad_x), y_base - 44 - pad_y
    bx1, by1 = min(W - 24, x + total_w + pad_x), y_base + 34 + pad_y
    # Clean crisp charcoal-ink ribbon backing so captions read at 1/16 mobile scale over ANY frame
    cv[by0:by1, bx0:bx1] = cv[by0:by1, bx0:bx1] * 0.14 + INK * 0.86

    pil = Image.fromarray(np.clip(cv[by0 - 16:by1 + 16, bx0 - 16:bx1 + 16], 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    ox, oy = bx0 - 16, by0 - 16

    cur_x = x - ox
    base_y = y_base - 38 - oy
    for i, w in enumerate(words):
        txt = w["raw"].upper()
        if f < w["f"]:
            # Upcoming word in burst shown softly so ribbon never looks half-empty!
            d.text((cur_x, base_y), txt, font=fn, fill=(140, 136, 128))
            cur_x += widths[i] + gap
            continue
        age = f - w["f"]
        k = ease_out(min(1.0, age / 4.0))
        is_speaking = (f >= w["f"] and (i == len(words) - 1 or f < words[i + 1]["f"]))
        dy = int((1.0 - k) * 12)
        if is_speaking:
            # Punchy mustard highlighter box behind the active word!
            d.rectangle([cur_x - 10, base_y + dy - 4, cur_x + widths[i] + 10, base_y + dy + 64], fill=(237, 189, 46))
            d.text((cur_x, base_y + dy - 2), txt, font=fn, fill=(29, 28, 32))
        else:
            d.text((cur_x, base_y + dy), txt, font=fn, fill=(246, 244, 238))
        cur_x += widths[i] + gap

    cv[by0 - 16:by1 + 16, bx0 - 16:bx1 + 16] = np.array(pil, np.float32)
