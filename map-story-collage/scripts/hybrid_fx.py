"""Hybrid PixelEdits (Amethyst + Graphite) motion-poster, interactive caption,
archival halftone photo card, and lip-synced MapByTrey host engine — strictly
locked to the MapByTrey 4-color vintage parchment/ink/beige/yellow palette."""
import os, json, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from lib import W, H, FPS, BOARD, INK, YEL, BEIGE, CREAM, PAPERW, font, boil, place, ease_out

HERE = os.path.dirname(os.path.abspath(__file__))

# Soft warm palette extensions (strictly shades of the 4 locked brand colors)
CREAM_BRIGHT = np.array([247, 244, 237], np.float32)
GRID_LINE = (165, 158, 146)
SWOOSH_TAN = (214, 206, 192)
MUTED_INK = (92, 88, 84)


# ------------------------------------------------------------------ 1. Lip-synced Host Cutout
_HOST = {}


def _load_host():
    if _HOST:
        return _HOST
    idle = np.array(Image.open(os.path.join(HERE, "host/idle.png")).convert("RGBA"))
    talk = np.array(Image.open(os.path.join(HERE, "host/talk.png")).convert("RGBA"))
    mouth_path = os.path.join(HERE, "host/mouth.json")
    mouth = json.load(open(mouth_path)) if os.path.exists(mouth_path) else {"open": [], "rms": []}
    # Convert RGB->float32 (0..255 rgb, 0..1 alpha to match lib.blend!)
    idle_f = idle.astype(np.float32)
    idle_f[..., 3] /= 255.0
    talk_f = talk.astype(np.float32)
    talk_f[..., 3] /= 255.0
    _HOST["idle"] = idle_f
    _HOST["talk"] = talk_f
    _HOST["open"] = mouth.get("open", [])
    _HOST["rms"] = mouth.get("rms", [])
    return _HOST


def _host_state(f, vo_start=4):
    h = _load_host()
    idx = max(0, f - vo_start)
    op = h["open"][idx] if idx < len(h["open"]) else 0
    rms = h["rms"][idx] if idx < len(h["rms"]) else 0.0
    return (h["talk"] if op else h["idle"]), op, rms


def draw_host(cv, f, vo_start=4, cx=960, bottom_y=H, scale=1.0, side_mode=False, key="host"):
    """Draw the animated MapByTrey explorer host cutout, lip-synced to vo.mp3 RMS."""
    sprite, op, rms = _host_state(f, vo_start)
    sh, sw = sprite.shape[:2]
    # Subtle natural syllable nod & gentle paper-doll boil
    bob_y = -rms * (10.0 if not side_mode else 6.0)
    tilt = math.sin(f / 14.0) * 0.9 + (rms * 0.8 if op else 0.0)
    bx, by, br = boil((key,), f, 1.1)
    # Scale cleanly
    nw, nh = max(8, int(sw * scale)), max(8, int(sh * scale))
    spr = cv2.resize(sprite, (nw, nh), interpolation=cv2.INTER_AREA) if (nw != sw or nh != sh) else sprite

    # Soft shadow slightly offset down-right
    cy = bottom_y - nh / 2 + bob_y + by
    place(cv, spr, cx + bx, cy, tilt + br, 1.0 + rms * 0.014)


@functools.lru_cache(4)
def make_host_stage(seed=7):
    """Amethyst-inspired dashed-grid parchment host studio backdrop + soft yellow swatch."""
    bg = np.full((H, W, 3), BOARD, np.float32)
    r = np.random.default_rng(seed)
    low = cv2.resize(r.normal(0, 1, (H // 90 + 1, W // 90 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bg = np.clip(bg + low[..., None] * 4.2 + r.normal(0, 1.9, (H, W, 1)).astype(np.float32), 0, 255)

    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Faint dashed 4x4 editorial grid (Amethyst DNA)
    for gx in range(160, W, 200):
        for y in range(60, H - 60, 26):
            d.line([(gx, y), (gx, y + 12)], fill=GRID_LINE, width=2)
    for gy in range(120, H, 180):
        for x in range(80, W - 80, 26):
            d.line([(x, gy), (x + 12, gy)], fill=GRID_LINE, width=2)
    # Subtle soft diagonal light band (Graphite DNA)
    arr = np.array(pil, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    band = np.exp(-((xx * 0.55 + yy - 980.0) / 360.0) ** 2) * 14.0
    arr = np.clip(arr + band[..., None], 0, 255)

    # Torn mustard highlighter accent block centered behind the host
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    pts = []
    x0, y0, x1, y1 = 560, 250, 1360, 860
    for x in range(x0, x1, 22):
        pts.append((x, y0 + int(r.uniform(-10, 10))))
    for y in range(y0, y1, 22):
        pts.append((x1 + int(r.uniform(-12, 12)), y))
    for x in range(x1, x0, -22):
        pts.append((x, y1 + int(r.uniform(-10, 10))))
    for y in range(y1, y0, -22):
        pts.append((x0 + int(r.uniform(-12, 12)), y))
    od.polygon(pts, fill=(237, 189, 46, 218))
    ov_arr = np.array(ov, np.float32)
    a = ov_arr[..., 3:4] / 255.0
    # Slight brush texture inside yellow block
    br_tex = cv2.blur(r.normal(0, 1, (H, W)).astype(np.float32), (61, 3)) * 14.0
    yel_t = np.clip(ov_arr[..., :3] + br_tex[..., None], 0, 255)
    arr = arr * (1 - a) + yel_t * a
    return arr.astype(np.float32)


def draw_bokeh_corners(cv, f):
    """Amethyst-style subtle out-of-focus drifting paper/yellow shapes in corners."""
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


def host_scene(cv, f, vo_start=4, label_tag="MAPBYTREY", side_note="", host_cx=960, host_scale=1.08, seed=7):
    """Full talking-host studio shot (Graphite home-base + Amethyst dashed grid)."""
    cv[:] = make_host_stage(seed)
    draw_bokeh_corners(cv, f)
    if label_tag:
        # Crisp top-left editorial badge
        fnt = font("elite", 24)
        tw = int(fnt.getlength(label_tag))
        x0, y0 = 64, 52
        cv[y0:y0 + 42, x0:x0 + tw + 28] = YEL
        pil = Image.fromarray(np.clip(cv[y0:y0 + 42, x0:x0 + tw + 28], 0, 255).astype(np.uint8))
        ImageDraw.Draw(pil).text((14, 9), label_tag, font=fnt, fill=(29, 28, 32))
        cv[y0:y0 + 42, x0:x0 + tw + 28] = np.array(pil, np.float32)
    if side_note:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(pil)
        d.text((1350, 220), side_note, font=font("marker", 42), fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)
    draw_host(cv, f, vo_start=vo_start, cx=host_cx, bottom_y=H + 22, scale=host_scale)


# ------------------------------------------------------------------ 2. Archival 1932 Halftone Photo Card
@functools.lru_cache(24)
def photo_card(filename, target_w=560, caption="", seed=1, tape=True):
    """Load real archival public-domain photo -> cohesive vintage halftone collage cutout."""
    path = os.path.join(HERE, "photos", filename)
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Missing photo: {path}")
    # Auto contrast stretch + subtle S-curve for archival pop
    p2, p98 = np.percentile(img, (3, 97))
    g = np.clip((img.astype(np.float32) - p2) / max(1.0, p98 - p2), 0.0, 1.0)
    g = np.clip(0.5 + (g - 0.5) * 1.18, 0.0, 1.0)
    # Fit width cleanly
    ih, iw = g.shape
    nh = max(120, int(round(ih * (target_w / iw))))
    if nh > 560:
        target_w = int(round(iw * (560 / ih)))
        nh = 560
    g = cv2.resize(g, (target_w, nh), interpolation=cv2.INTER_AREA)

    # Subtle 45° halftone print grain (preserves real photo detail!)
    yy, xx = np.mgrid[0:nh, 0:target_w].astype(np.float32)
    dots = 0.5 + 0.5 * np.sin((xx + yy) * 1.15) * np.sin((xx - yy) * 1.15)
    g_ht = np.clip(g * 0.86 + (g > (0.15 + 0.72 * dots)).astype(np.float32) * 0.14, 0.0, 1.0)

    # Map grayscale -> MapByTrey ink (#1D1C20) to warm cream (#EFEBE3)
    rgb = INK[None, None, :] * (1.0 - g_ht[..., None]) + CREAM_BRIGHT[None, None, :] * g_ht[..., None]

    # Torn polaroid/archival print paper border + optional caption line
    b_top, b_side, b_bot = 20, 20, (66 if caption else 22)
    cw, ch = target_w + b_side * 2, nh + b_top + b_bot
    pad = 26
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
    # Soft shadow (alpha in 0..1 float to match lib.blend!)
    sh = cv2.GaussianBlur((mask.astype(np.float32) / 255.0), (0, 0), 9.0) * 0.34
    canv[6:, 5:, 0:3] = INK
    canv[6:, 5:, 3] = sh[:-6, :-5]
    # Warm white print paper fill
    paper_rgb = np.full((oh, ow, 3), CREAM_BRIGHT, np.float32)
    paper_rgb += r.normal(0, 2.2, (oh, ow, 1)).astype(np.float32)
    ma = cv2.GaussianBlur(mask.astype(np.float32) / 255.0, (0, 0), 0.7)
    canv[..., :3] = canv[..., :3] * (1.0 - ma[..., None]) + np.clip(paper_rgb, 0, 255) * ma[..., None]
    canv[..., 3] = np.clip(canv[..., 3] + ma, 0.0, 1.0)

    # Crisp hairline inner border drawn directly on contiguous rgb array!
    cv2.rectangle(rgb, (0, 0), (target_w - 1, nh - 1), (29, 28, 32), 2)
    # Paste archival halftone photo
    px0, py0 = pad + b_side, pad + b_top
    canv[py0:py0 + nh, px0:px0 + target_w, :3] = rgb

    # Optional archival caption strip in Special Elite
    if caption:
        pil = Image.fromarray(np.clip(canv[..., :3], 0, 255).astype(np.uint8), "RGB")
        ImageDraw.Draw(pil).text((px0 + 4, py0 + nh + 16), caption.upper(), font=font("elite", 22), fill=(29, 28, 32))
        canv[..., :3] = np.array(pil, np.float32)

    # Optional yellow masking tape strip on top-center
    if tape:
        tw, th = 128, 32
        tx0, ty0 = ow // 2 - tw // 2, pad - 14
        tm = np.full((th, tw), 0.80, np.float32)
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
    """Dashed-grid editorial motion poster background (Amethyst layout, MapByTrey palette)."""
    bg = np.full((H, W, 3), CREAM_BRIGHT, np.float32)
    r = np.random.default_rng(seed)
    low = cv2.resize(r.normal(0, 1, (H // 80 + 1, W // 80 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    bg = np.clip(bg + low[..., None] * 4.0, 0, 255)
    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Dashed grid inside poster frame (180..W-180, 120..H-120)
    for gx in range(200, W - 160, 190):
        for y in range(110, H - 110, 24):
            d.line([(gx, y), (gx, y + 10)], fill=(178, 170, 156), width=2)
    for gy in range(150, H - 100, 170):
        for x in range(140, W - 140, 24):
            d.line([(x, gy), (x + 10, gy)], fill=(178, 170, 156), width=2)
    return np.array(pil, np.float32)


def draw_poster(cv, f, t0, kicker, display_word, subline="", photo_file=None, photo_cap="", seed=1):
    """Amethyst-style motion poster: giant condensed italic serif wiping out of blur + rising object."""
    t = max(0, f - t0)
    cv[:] = make_poster_bg(seed)
    draw_bokeh_corners(cv, f)

    # Top kicker (small sans/elite fading up)
    k_prog = min(1.0, max(0.0, t / 8.0))
    if kicker:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fk = font("elite", 30)
        kw = int(fk.getlength(kicker.upper()))
        kx, ky = (W - kw) // 2, 118 + int((1.0 - ease_out(k_prog)) * 16)
        # Yellow swatch behind kicker
        cv_pil = ImageDraw.Draw(pil)
        cv_pil.rectangle([kx - 18, ky - 8, kx + kw + 18, ky + 38], fill=(237, 189, 46))
        cv_pil.text((kx, ky), kicker.upper(), font=fk, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)

    # Display word — HUGE condensed italic serif wiping in left-to-right out of soft blur!
    sz = 188 if len(display_word) <= 10 else (142 if len(display_word) <= 14 else 112)
    fd = font("italic", sz)
    dw_img = Image.new("RGBA", (W, 290), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dw_img)
    tw = int(fd.getlength(display_word))
    tx = (W - tw) // 2
    # Crisp subtle mustard highlight shadow offset behind letters
    dd.text((tx + 6, 48), display_word, font=fd, fill=(237, 189, 46, 210))
    dd.text((tx, 40), display_word, font=fd, fill=(29, 28, 32, 255))
    arr = np.array(dw_img, np.float32)
    wipe = ease_out(min(1.0, t / 14.0))
    cut_x = int(tx + (tw + 30) * wipe)
    arr[:, cut_x:, 3] = 0.0
    blur_sig = max(0.0, (1.0 - wipe) * 9.0)
    if blur_sig > 0.6:
        arr = cv2.GaussianBlur(arr, (0, 0), blur_sig)
    y_dest = 182
    a = arr[..., 3:4] / 255.0
    roi = cv[y_dest:y_dest + 290, :]
    cv[y_dest:y_dest + 290, :] = roi * (1.0 - a) + arr[..., :3] * a

    # Rising archival photo card emerging from below with motion blur + float!
    if photo_file:
        pc = photo_card(photo_file, target_w=540, caption=photo_cap, seed=seed * 5)
        rise = ease_out(min(1.0, t / 16.0))
        fy = 665 + int((1.0 - rise) * 280) + int(math.sin(f / 18.0) * 6.0)
        if rise < 0.85:
            # Subtle vertical motion blur while rising
            ksize = max(3, int((1.0 - rise) * 21) | 1)
            ker = np.zeros((ksize, ksize), np.float32)
            ker[:, ksize // 2] = 1.0 / ksize
            pc_b = cv2.filter2D(pc, -1, ker)
        else:
            pc_b = pc
        place(cv, pc_b, W // 2, fy, math.sin(f / 29.0) * 1.3 - 1.2, 0.94 + 0.06 * rise)

    # Subtitle below
    if subline and t >= 8:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fs = font("marker", 42)
        sw = int(fs.getlength(subline))
        ImageDraw.Draw(pil).text(((W - sw) // 2, 922 if photo_file else 560), subline, font=fs, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)


# ------------------------------------------------------------------ 4. Graphite 4x4 Graph-Paper Data Card
@functools.lru_cache(8)
def make_graphite_bg(seed=3):
    """Graphite-inspired pale warm 4x4 graph-paper card with diagonal light & fat swoosh."""
    bg = np.full((H, W, 3), np.array([232, 227, 217], np.float32), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Soft diagonal light sweep
    light = np.exp(-((xx * 0.45 + yy - 780.0) / 480.0) ** 2) * 18.0
    bg = np.clip(bg + light[..., None], 0, 255)
    pil = Image.fromarray(bg.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Fat subtle diagonal swoosh arc
    d.arc([-260, -180, W + 240, H + 320], start=195, end=330, fill=SWOOSH_TAN, width=82)
    # Crisp centered 4x4 square grid
    gx0, gy0, gw, gh = 560, 240, 800, 560
    for i in range(5):
        x = gx0 + i * (gw // 4)
        d.line([(x, gy0), (x, gy0 + gh)], fill=(182, 174, 160), width=2)
        y = gy0 + i * (gh // 4)
        d.line([(gx0, y), (gx0 + gw, y)], fill=(182, 174, 160), width=2)
    return np.array(pil, np.float32)


def draw_graphite_card(cv, f, t0, title_words, hero_img, subtitle="", big_stat="", seed=3):
    """Graphite card: word-by-word title above ONE focal prop/stat + handwritten subtitle."""
    t = max(0, f - t0)
    cv[:] = make_graphite_bg(seed)

    # Word-by-word title appearing fast (light -> dark ink over ~6 frames)
    ft = font("anton", 66)
    total_w = sum(ft.getlength(w + " ") for w, _ in title_words)
    cx = (W - total_w) / 2
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for w, wt in title_words:
        if f >= wt:
            age = f - wt
            k = min(1.0, age / 6.0)
            col = tuple(int(c0 + (c1 - c0) * k) for c0, c1 in zip((178, 172, 160), (29, 28, 32)))
            d.text((cx, 118 + int((1.0 - ease_out(k)) * 10)), w, font=ft, fill=col)
        cx += ft.getlength(w + " ")
    cv[:] = np.array(pil, np.float32)

    # Hero object or big yellow ransom stat centered on the 4x4 grid
    if hero_img is not None:
        rise = ease_out(min(1.0, t / 12.0))
        place(cv, hero_img, W // 2, 520 + int((1.0 - rise) * 70) + math.sin(f / 17.0) * 5.0,
              math.sin(f / 26.0) * 1.4, 0.85 + 0.15 * rise)
    if big_stat:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fs = font("anton", 148)
        bw = int(fs.getlength(big_stat))
        bx, by = (W - bw) // 2, 435
        d2 = ImageDraw.Draw(pil)
        d2.rectangle([bx - 30, by - 12, bx + bw + 30, by + 178], fill=(237, 189, 46))
        d2.rectangle([bx - 30, by - 12, bx + bw + 30, by + 178], outline=(29, 28, 32), width=6)
        d2.text((bx, by), big_stat, font=fs, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)

    if subtitle and t >= 8:
        pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
        fsub = font("marker", 42)
        sw = int(fsub.getlength(subtitle))
        ImageDraw.Draw(pil).text(((W - sw) // 2, 838), subtitle, font=fsub, fill=(29, 28, 32))
        cv[:] = np.array(pil, np.float32)


# ------------------------------------------------------------------ 5. White-Bloom Transition (Amethyst)
def apply_white_bloom(cv, f, cut_frame, half_dur=4):
    """Soft cream-white bloom flash right across a chapter cut."""
    d = abs(f - cut_frame)
    if d <= half_dur:
        k = (1.0 - d / (half_dur + 1)) ** 1.6 * 0.78
        cv[:] = cv * (1.0 - k) + CREAM_BRIGHT * k


# ------------------------------------------------------------------ 6. Interactive Word-by-Word Captions (Graphite)
_HIGHLIGHT_STOP = {
    "a", "an", "the", "to", "of", "in", "on", "at", "by", "for", "and", "or", "but", "is", "was",
    "were", "be", "it", "he", "she", "they", "their", "this", "that", "with", "from", "had", "has",
    "have", "did", "not", "just", "so", "as", "into", "up", "out", "about", "like", "then", "when",
    "who", "how", "why", "what", "one", "its", "him", "his", "all", "are", "too", "back", "over",
}


def build_caption_chunks(words, vo_start=4, max_words=5):
    """Group timing.json words into crisp 3-5 word interactive caption phrases (never subtitle walls)."""
    chunks = []
    cur = []
    last_span = None
    for w in words:
        if cur and (w["span"] != last_span or len(cur) >= max_words):
            chunks.append(cur)
            cur = []
        cur.append({"raw": w["raw"], "w": w["w"], "f": w["f"] + vo_start, "span": w["span"]})
        last_span = w["span"]
    if cur:
        chunks.append(cur)

    # Pick ONE punchy keyword per chunk (prefer numbers, >5 letters non-stopword, else last word)
    out = []
    for ch in chunks:
        best_i = len(ch) - 1
        best_sc = -1
        for i, item in enumerate(ch):
            clean = item["w"]
            sc = 0
            if any(c.isdigit() for c in clean):
                sc += 10
            elif clean not in _HIGHLIGHT_STOP:
                sc += len(clean)
            if item["raw"].endswith(("?", "!", ".")):
                sc += 2
            if sc > best_sc:
                best_sc = sc
                best_i = i
        out.append({"t0": ch[0]["f"], "t1": ch[-1]["f"] + 28, "words": ch, "hi": best_i})
    # Clamp each chunk end to next chunk start so they swap crisply without piling up
    for i in range(len(out) - 1):
        out[i]["t1"] = min(out[i]["t1"], out[i + 1]["t0"])
    return out


def draw_interactive_caption(cv, f, chunks, y_base=968):
    """Render Graphite-style bold pop-in interactive captions with one glowing yellow accent keyword."""
    active = None
    for ch in chunks:
        if ch["t0"] <= f < ch["t1"]:
            active = ch
            break
    if active is None:
        return

    fn = font("anton", 54)
    fn_hi = font("anton", 60)
    words = active["words"]
    hi_i = active["hi"]

    # Measure total width
    gap = 18
    widths = [int((fn_hi if i == hi_i else fn).getlength(w["raw"].upper())) for i, w in enumerate(words)]
    total_w = sum(widths) + gap * (len(words) - 1)
    x = (W - total_w) // 2

    # Crisp subtle torn backing bar under active phrase (guarantees legibility on maps, photos & host!)
    pad_x, pad_y = 26, 10
    bx0, by0 = max(24, x - pad_x), y_base - 44 - pad_y
    bx1, by1 = min(W - 24, x + total_w + pad_x), y_base + 32 + pad_y
    # Subtle soft dark pill strip (80% ink) so crisp white/yellow letters POP at phone size
    ov_roi = cv[by0:by1, bx0:bx1]
    cv[by0:by1, bx0:bx1] = ov_roi * 0.22 + INK * 0.78

    pil = Image.fromarray(np.clip(cv[by0 - 16:by1 + 16, bx0 - 16:bx1 + 16], 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)

    cur_x = x - (bx0 - 16)
    base_y = y_base - 38 - (by0 - 16)
    for i, w in enumerate(words):
        if f < w["f"]:
            cur_x += widths[i] + gap
            continue
        age = f - w["f"]
        k = ease_out(min(1.0, age / 5.0))
        is_hi = (i == hi_i)
        is_speaking = (f >= w["f"] and (i == len(words) - 1 or f < words[i + 1]["f"]))
        txt = w["raw"].upper()
        fnt = fn_hi if is_hi else fn
        dy = int((1.0 - k) * 14) - (3 if is_speaking else 0)
        if is_hi:
            # Subtle warm glow halo behind the keyword!
            glow = (237, 189, 46)
            d.text((cur_x, base_y + dy - 4), txt, font=fnt, fill=glow)
        elif is_speaking:
            d.text((cur_x, base_y + dy), txt, font=fnt, fill=(237, 189, 46))
        else:
            d.text((cur_x, base_y + dy), txt, font=fnt, fill=(246, 244, 238))
        cur_x += widths[i] + gap

    cv[by0 - 16:by1 + 16, bx0 - 16:bx1 + 16] = np.array(pil, np.float32)
