"""Bolivia Has a Navy... But No Sea — High-Retention 1080p Map + Collage B-Roll Video (3:58).
Upgraded engine features (per SKILL.md §10):
- Camera state (x, y, z, ang) with Dutch tilts, punch-ins, crash-outs, tracking follows, impact shakes
- Whip-pan 1D directional motion blur on ultra-fast camera leaps
- Two animated yellow-paint layers (Bolivia + 1879 Atacama Litoral coast, which gets revoked on 'Gone.')
- 17 full-frame code-drawn collage B-roll cutaways (Prop Desk, Grid Chart, Newspaper Desk, Split Face-Off,
  Dossier Macro, Timeline Strip, Full-Frame Ransom Drop) + rubber stamps
- Strictly locked 4-color palette: #EFEBE3 board, #1D1C20 ink, #F1EDE4 beige, #EDBD2E yellow."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import figures as fg
import atlas
import scene as base

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
ENDS = base.ENDS
SFX = []
MUSIC_STOPS = []   # list of (start_frame, end_frame) where music bed cuts dead


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), float(vol)))


def mstop(a, b):
    MUSIC_STOPS.append((int(a), int(b)))


def _safe_cue(b, word, off=0, nth=0):
    try:
        return cue(b, word, off, nth)
    except SystemExit:
        return STARTS[b] + max(0, off)


A = atlas
MIPS = YA = YS = LA = LS = None
PAPER = SPECKS = None
P = base.P

# Key lon/lat anchors
LP = (-68.12, -16.49)       # La Paz
ORU = (-67.11, -17.96)      # Oruro
TIT = (-69.34, -15.93)      # Lake Titicaca
BOLC = (-64.2, -16.8)       # Bolivia center
ANT = (-70.40, -23.65)      # Antofagasta
ARI = (-70.31, -18.48)      # Arica
ILO = (-71.34, -17.64)      # Ilo / BoliviaMar
SAN = (-70.67, -33.45)      # Santiago
LIM = (-77.04, -12.05)      # Lima
LON = (-0.13, 51.51)        # London
HAG = (4.30, 52.07)         # The Hague
AMAZON = (-63.5, -12.2)     # Bolivian Amazon rivers


# ------------------------------------------------------------------ camera
def C(lon, lat, z, ang=0.0):
    x, y = A.M(lon, lat)
    return (x, y, z, ang)


# Named shots (all checked inside 7981x5796 atlas bounds)
BOL_IN = C(-66.5, -16.6, 0.72, -5.0)
BOL_TIGHT = C(-66.8, -16.5, 0.90, -5.0)
BOL_PUNCH = C(-67.2, -16.5, 1.05, 0.0)
TIT_Z = C(-69.0, -16.0, 1.15, -3.0)
SA_WIDE = C(-67.5, -20.0, 0.44, 0.0)
SA_WIDE_TILT = C(-68.0, -20.5, 0.46, 4.0)
LIT_Z = C(-68.8, -21.2, 0.78, 0.0)
LIT_CLOSE = C(-69.8, -22.6, 1.15, 2.0)
ATL_WIDE = C(-32.0, 16.0, 0.255, 0.0)
ATL_HAGUE = C(-31.0, 17.0, 0.26, 0.0)
EUR_LON = C(0.5, 51.5, 1.10, -2.0)
HAG_Z = C(4.3, 52.0, 1.35, 0.0)
ANT_Z = C(-70.2, -23.5, 1.32, -4.0)
SAN_ANT = C(-70.4, -27.5, 0.60, 3.0)
LIM_ANT = C(-73.0, -18.5, 0.52, -6.0)
ANDES_Z = C(-69.2, -19.8, 0.92, 4.0)
ARI_Z = C(-70.1, -18.3, 1.35, 0.0)
ILO_Z = C(-71.0, -17.6, 1.38, 5.0)
FIN_WIDE = C(-67.0, -20.0, 0.46, 0.0)
FIN_WIDE2 = C(-67.0, -19.5, 0.41, 0.0)

KEYS = []
SHAKES = []     # list of (start_frame, dur_frames, amp_px)
WHIPS = []      # list of (start_frame, end_frame, strength)
BROLL_WINDOWS = []  # list of (start_f, end_f, mode_id, bg_color)


def add_shake(at, dur=8, amp=11.0):
    SHAKES.append((int(at), int(dur), float(amp)))


def add_whip(a, b, s=17):
    WHIPS.append((int(a), int(b), int(s)))


def build_camera():
    global KEYS
    S = STARTS
    k = [
        (0, C(-64.5, -16.8, 0.56, 0.0)),
        (S[1], BOL_IN),
        (S[1] + 10, BOL_TIGHT),
        (S[3], BOL_PUNCH),
        (S[4], TIT_Z),
        (S[6], SA_WIDE),
        (S[7] + 10, SA_WIDE_TILT),
        (S[8], LIT_Z),
        (S[9] + 20, LIT_CLOSE),
        (S[10] + 6, ATL_WIDE),
        (S[13] - 4, EUR_LON),
        (S[13] + 25, ATL_WIDE),
        (S[14], LIT_Z),
        (S[21], SAN_ANT),
        (S[21] + 20, ANT_Z),
        (S[22] + 10, ANT_Z),
        (S[26], SA_WIDE_TILT),
        (S[27], LIM_ANT),
        (S[28] + 16, LIM_ANT),
        (S[32], ANDES_Z),
        (S[33] + 40, LIT_CLOSE),
        (S[34], SA_WIDE),
        (S[36], SA_WIDE),
        (S[37] + 4, LIT_Z),
        (S[38], LIT_Z),
        (S[45], BOL_TIGHT),
        (S[47], C(-66.5, -14.8, 0.72, -3.5)),
        (S[49], BOL_IN),
        (S[50], SA_WIDE),
        (S[52], ARI_Z),
        (S[55], LIM_ANT),
        (S[55] + 18, ARI_Z),
        (S[56], ILO_Z),
        (S[60], ILO_Z),
        (S[61], SA_WIDE),
        (S[61] + 28, ATL_HAGUE),
        (S[62], HAG_Z),
        (S[63], HAG_Z),
        (S[66], HAG_Z),
        (S[69], FIN_WIDE),
        (S[72], C(-66.5, -17.5, 0.50, 0.0)),
        (DUR, FIN_WIDE2),
    ]
    # Keep strictly increasing frame keys
    out = []
    for f, v in k:
        if out and f <= out[-1][0]:
            f = out[-1][0] + 1
        out.append((int(f), v))
    KEYS = out


def shake_offset(f):
    dx = dy = da = 0.0
    for st, dur, amp in SHAKES:
        if st <= f < st + dur:
            d = 1.0 - (f - st) / dur
            r = rng("sh", f, st)
            dx += r.uniform(-1, 1) * amp * d
            dy += r.uniform(-1, 1) * amp * d
            da += r.uniform(-0.4, 0.4) * d
    return dx, dy, da


def cam(f):
    base_c = KEYS[-1][1]
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            base_c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z, a[3] + (b[3] - a[3]) * t)
            break
    sx, sy, sa = shake_offset(f)
    return (base_c[0], base_c[1], base_c[2], base_c[3] + sa, sx, sy)


def _cam_mat(c, src_scale=1.0):
    """Affine transform mapping source-resolution map coords -> screen (W, H) with zoom, rotation, shake.
    Note: cx, cy are always in base map0 (scale=1.0) coordinates."""
    cx, cy, z, ang, sx, sy = c
    th = math.radians(ang)
    co, si = math.cos(th), math.sin(th)
    sc = z / src_scale
    tx = W / 2 + sx - z * (co * cx - si * cy)
    ty = H / 2 + sy - z * (si * cx + co * cy)
    return np.float32([[sc * co, -sc * si, tx], [sc * si, sc * co, ty]])


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat)
    cx, cy, z, ang, sx, sy = c
    th = math.radians(ang)
    co, si = math.cos(th), math.sin(th)
    rx = z * (co * (x - cx) - si * (y - cy)) + W / 2 + sx + dx
    ry = z * (si * (x - cx) + co * (y - cy)) + H / 2 + sy + dy
    return (rx, ry)


def _paint_overlay(cv, ya, ys, c, alpha_mult, sweep_p=1.0, lat_lo=-24.2, lat_hi=-9.5):
    if alpha_mult <= 0.01:
        return
    My = _cam_mat(c, src_scale=0.5)
    a = cv2.warpAffine(ya, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if a.max() <= 0.01:
        return
    sh = cv2.warpAffine(ys, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
    if sweep_p < 1.0:
        cx, cy, z, ang, sx, sy = c
        y_lo = A.M(-68, lat_lo)[1]
        y_hi = A.M(-68, lat_hi)[1]
        thr = y_lo + (y_hi - y_lo) * sweep_p
        yy = (np.arange(H, dtype=np.float32) - H / 2) / max(0.05, z) + cy
        a = a * np.clip((yy[:, None] - thr) / 36 + 0.5, 0, 1)
    a = (a * 0.90 * alpha_mult)[..., None]
    col = YEL[None, None] / 255.0 * sh[..., None]
    cv[:] = cv * (1 - a) + cv * col * a


def draw_map(cv, c, f):
    cx, cy, z, ang, sx, sy = c
    L = int(min(3, max(0, math.floor(math.log2(1 / max(0.05, z)) + 0.15))))
    sL = 0.5 ** L
    Mx = _cam_mat(c, src_scale=sL)
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])

    # Bolivia paints yellow south -> north on beat 1 ("Meet Bolivia.")
    t_bol = STARTS[1] - 2
    if f >= t_bol:
        p = min(1.0, (f - t_bol) / 14.0)
        _paint_overlay(cv, YA, YS, c, 1.0, sweep_p=p, lat_lo=-23.2, lat_hi=-9.5)

    # 1879 Litoral coast paints yellow on beat 9, fades back to hatched grey on beat 37 ("Gone.")
    t_lit_on = STARTS[9]
    t_lit_off = _safe_cue(37, "gone", -2)
    if f >= t_lit_on:
        if f < t_lit_off:
            p = min(1.0, (f - t_lit_on) / 14.0)
            _paint_overlay(cv, LA, LS, c, 1.0, sweep_p=p, lat_lo=-24.3, lat_hi=-21.3)
        elif f < t_lit_off + 20:
            am = 1.0 - (f - t_lit_off) / 20.0
            _paint_overlay(cv, LA, LS, c, am, sweep_p=1.0)


# ------------------------------------------------------------------ stamps & collage primitives
@functools.lru_cache(64)
def rubber_stamp(text, size=82, color="ink", seed=1):
    """Distressed rectangular rubber stamp texture (locked ink/yellow palette)."""
    t = text_img(text.upper(), "anton", size, (29, 28, 32), spacing=4, rough=True)
    th, tw = t.shape[:2]
    pw, ph = 34, 20
    w, h = tw + pw * 2, th + ph * 2
    out = np.zeros((h, w, 4), np.float32)
    if color == "yel":
        bg = paint_block(w - 6, h - 6, seed=seed, color=YEL, amp=4)
        bh, bw = min(h, bg.shape[0]), min(w, bg.shape[1])
        out[:bh, :bw] = bg[:bh, :bw]
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, w - 7, h - 7], outline=255, width=9)
    d.rectangle([18, 18, w - 19, h - 19], outline=255, width=3)
    ba = np.asarray(im, np.float32) / 255
    r = np.random.default_rng(seed * 17)
    ba *= 1.0 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.4) > 0.55)
    rgb = np.broadcast_to(INK, (h, w, 3))
    out[..., :3] = out[..., :3] * (1 - ba[..., None]) + rgb * ba[..., None]
    out[..., 3] = np.maximum(out[..., 3], ba)
    blend_local(out, t, pw, ph - 4)
    return out


@functools.lru_cache(32)
def broll_bg(mode, seed=1):
    """Full-frame paper-collage background matching locked palette (never dark!)."""
    cv = np.empty((H, W, 3), np.float32)
    cv[:] = BOARD
    if mode == "grid":
        g = base.grid(1840, 1000, seed)
        place(cv, g, W / 2, H / 2, ang=-0.4)
    elif mode == "desk":
        b = base.block(1120, 740, seed)
        place(cv, b, W / 2 + 120, H / 2 + 20, ang=-1.5)
    elif mode == "split":
        s1 = base.plain_sheet(860, 960, seed, "beige")
        s2 = base.plain_sheet(860, 960, seed + 1, "paper")
        place(cv, s1, 490, H / 2, ang=-1.2)
        place(cv, s2, 1430, H / 2, ang=1.2)
    elif mode == "ransom":
        b = base.block(1360, 620, seed)
        place(cv, b, W / 2, H / 2, ang=-1.0)
    elif mode == "paper":
        s = base.plain_sheet(1820, 1010, seed, "paper")
        place(cv, s, W / 2, H / 2, ang=-0.3)
    return cv


def E(kind, at, **k):
    k.update(kind=kind, at=int(at))
    return k


def anchor(el, c):
    if "ll" in el:
        return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]
    i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
    p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]
    return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9):
        return
    t = f - at
    key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip", "stamp", "block", "grid"):
        x, y = anchor(el, c)
        if x < -700 or x > W + 700 or y < -700 or y > H + 700:
            return
        if k == "piece":
            img = P[el["name"]]["img"]
        elif k == "sheet":
            img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "block":
            img = base.block(el["w"], el["h"], el.get("seed", 11), el.get("shape", "rect"))
        elif k == "grid":
            img = base.grid(el["w"], el["h"], el.get("seed", 22))
        elif k == "clip":
            img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 420), el.get("seed", 4))
        elif k == "stamp":
            img = rubber_stamp(el["text"], el.get("size", 82), el.get("color", "ink"), el.get("seed", 5))
        else:
            img = base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc, opacity=el.get("opacity", 1.0))
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / max(1, el["end"] - at))
        pos, _ = bez_point(pts, min(1.0, p))
        img = P[el["name"]]["img"]
        place(cv, img, pos[0] + bx, pos[1] + by, el.get("ang", 0) + math.sin(t / 3) * 4, slap(t) * el.get("scale", 1.0))
    elif k == "title":
        x, y = anchor(el, c)
        n = int(t * el.get("cps", 2.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"), ang=el.get("ang", 0))
    elif k == "note":
        x, y = anchor(el, c)
        lines = el["text"].split("\n")
        n = int(t * 1.5) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * 0.5, y + i * el["size"] * 1.04 + by * 0.5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0:
                break
    elif k == "ink":
        dur = max(1, el.get("dur", 12))
        frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"):
                st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0))
            rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c, el.get("dx", 0), el.get("dy", 0))
            r = el.get("r", 24)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "xc" in el:
            x, y = el["xc"]
            r = el.get("r", 70)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        else:
            st = [spline(el["pts"], 20)]
            if el.get("arrow"):
                st = arrow_strokes(st[0], el.get("head", 26))
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False), solid=el.get("solid", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3), center=el.get("center", True))


def card(b_start, lines, until, fig, h=None, note=None):
    """Top-left chapter title card (560 px beige sheet, FIG. XX tag, typed Caslon lines)."""
    h = h or (90 + len(lines) * 74 + (92 if note else 0))
    els = [
        E("sheet", b_start, x=322, y=38 + h / 2, w=548, h=h, seed=80 + b_start % 17, ang=-1.2, until=until),
        E("fig", b_start + 2, x=112, y=68, text=fig, size=24, until=until),
    ]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=72, y=100 + i * 74, text=text, size=54, cps=2.2, until=until))
    if note:
        els.append(E("note", note[1], x=86, y=98 + len(lines) * 74 + 4, text=note[0], size=62, ang=-3, until=until))
    return els


def broll(a, b, mode, seed=1):
    BROLL_WINDOWS.append((int(a), int(b), mode, int(seed)))


# ------------------------------------------------------------------ story build
def build():
    global MIPS, YA, YS, LA, LS
    BROLL_WINDOWS.clear()
    SHAKES.clear()
    WHIPS.clear()
    SFX.clear()
    MUSIC_STOPS.clear()

    base.build_pieces()
    for name, pic, sc, kw in [
        ("boat", fg.patrol_boat(), 0.92, {}),
        ("boat_sm", fg.patrol_boat(), 0.50, {}),
        ("cap", fg.admiral_cap(), 0.85, {}),
        ("cap_sm", fg.admiral_cap(), 0.48, {}),
        ("sack", fg.nitrate_sack(), 0.95, {}),
        ("sack_sm", fg.nitrate_sack(), 0.48, {}),
        ("loco", fg.locomotive(), 0.92, {}),
        ("loco_sm", fg.locomotive(), 0.50, {}),
        ("gavel", fg.gavel(), 0.96, {}),
        ("mineral", fg.mineral_duo(), 1.05, {}),
        ("arch", fg.rust_arch(), 1.15, {}),
        ("dic_l", fg.dictator_bust(seed=1, glasses=True), 1.15, {}),
        ("dic_r", fg.dictator_bust(seed=2, glasses=False), 1.15, {}),
        ("treaty_big", fg.declaration(), 0.88, dict(ht=False, tint=CREAM)),
        ("treaty_m", fg.declaration(), 0.36, dict(ht=False, tint=CREAM)),
        ("quill_m", fg.quill(), 0.48, {}),
        ("coin_m", fg.coin(), 0.68, {}),
        ("crown_m", fg.crown(), 0.54, {}),
        ("king_sad", fg.king("sad"), 0.50, {}),
        ("bag_m", fg.money_bag(False), 0.55, {}),
    ]:
        P[name] = base.piece_from(pic, sc, **kw)

    MIPS, YA, YS, LA, LS = atlas.build()
    build_camera()
    S0 = STARTS
    els = []

    # ================================================================ COLD OPEN (lines 0-7, 0:00-0:22.8)
    e2 = S0[2]; e4 = S0[4]; e6 = S0[6]; e8 = S0[8]
    els += card(S0[0], [("Zero ocean.", S0[0] + 2), ("5,000 sailors.", _safe_cue(0, "five", -6))], e2, fig="FIG. 01")
    els += [
        E("ransom", _safe_cue(0, "five", -4), x=1360, y=310, text="5,000", size=148, seed=7, every=2, until=e2),
        E("fig", _safe_cue(0, "zero", 0), x=1360, y=495, text="0 KM OF OCEAN", size=34, until=e2),
        E("note", _safe_cue(1, "bolivia", 2), ll=BOLC, dx=160, dy=110, text="bold choice.", size=72, ang=-6, until=e2),
        E("ink", _safe_cue(1, "bolivia", 0), circle=BOLC, r=(135, 118), seed=2, w=6, dur=10, until=e2),
    ]
    # B-Roll 1: Prop Desk (lines 2-3)
    broll(e2, e4, "desk", seed=11)
    els += [
        E("fig", e2 + 2, x=240, y=90, text="NAVAL INVENTORY", size=28, until=e4),
        E("piece", e2 + 2, name="cap", x=560, y=370, ang=-7, until=e4),
        E("piece", _safe_cue(2, "patrol", -4), name="boat", x=1060, y=420, ang=3, until=e4),
        E("fig", _safe_cue(2, "holiday", -2), x=1490, y=125, text="DAY OF THE SEA", size=30, until=e4),
        E("ink", _safe_cue(3, "ocean", -4), pts=[(480, 740), (740, 700), (980, 750), (1240, 700), (1460, 740)], w=10, dur=10, until=e4),
        E("ink", _safe_cue(3, "ocean", 4), xc=(970, 725), r=110, w=12, dur=8, until=e4),
        E("note", _safe_cue(3, "ocean", 8), x=1140, y=670, text="forgot this part.", size=78, ang=-4, until=e4),
    ]
    mstop(S0[3] + 10, S0[3] + 26)
    add_shake(_safe_cue(3, "ocean", 4), 7, 8)

    # B-Roll 2: Grid-Panel Elevation Chart (lines 4-5)
    broll(e4, e6, "grid", seed=21)
    els += [
        E("fig", e4 + 2, x=240, y=100, text="ALTITUDE CHECK", size=28, until=e6),
        E("title", e4 + 4, x=190, y=160, text="Where Bolivia's navy trains:", size=58, cps=1.8, until=e6),
        E("ink", e4 + 6, pts=[(260, 810), (1660, 810)], w=6, dur=10, until=e6),
        E("block", e4 + 12, x=560, y=795, w=260, h=30, seed=31, until=e6),
        E("fig", e4 + 14, x=560, y=860, text="OCEAN · 0 M", size=26, until=e6),
        E("block", _safe_cue(4, "twelve", -4), x=1220, y=545, w=280, h=520, seed=32, until=e6),
        E("piece", _safe_cue(4, "lake", 0), name="boat_sm", x=1220, y=250, ang=-3, until=e6),
        E("fig", _safe_cue(4, "twelve", 4), x=1220, y=860, text="TITICACA · 3,812 M", size=28, until=e6),
        E("ransom", _safe_cue(4, "feet", -2), x=1220, y=530, text="12,500 FT", size=70, seed=9, every=2, until=e6),
        E("stamp", _safe_cue(5, "shark", -2), x=640, y=510, text="ZERO SHARKS", size=68, color="yel", ang=-7, seed=13, until=e6),
        E("note", _safe_cue(5, "sight", 0), x=430, y=620, text="max ego.", size=68, ang=4, until=e6),
    ]
    add_shake(_safe_cue(5, "shark", -2), 7, 9)

    # Map whip back to SA wide (lines 6-7)
    add_whip(e6 - 4, e6 + 6, 15)
    els += card(e6, [("The Pacific", e6 + 2), ("is gone.", _safe_cue(6, "coming", -4))], e8, fig="FIG. 01")
    els += [
        E("ransom", _safe_cue(7, "ten", -2), x=1310, y=380, text="10¢ TAX", size=128, seed=4, every=2, until=e8),
        E("note", _safe_cue(7, "pettiest", -2), x=1040, y=540, text="pettiest border fight ever?", size=56, ang=-4, until=e8),
    ]

    # ================================================================ FIG. 02 SETUP (lines 8-13, 0:22.8-0:42)
    e11 = S0[11]; e13 = S0[13]; e14 = S0[14]
    add_whip(e8 - 5, e8 + 7, 19)
    els += card(e8, [("1870s:", e8 + 2), ("Bolivia had a coast.", _safe_cue(9, "coastline", -6))], e11, fig="FIG. 02")
    els += [
        E("fig", _safe_cue(9, "four", -2), ll=ANT, dx=210, dy=40, text="400 KM COAST", size=28, until=e11),
        E("ink", _safe_cue(9, "atacama", -4), circle=ANT, r=(95, 130), seed=5, w=6, dur=12, until=e11),
        E("note", _safe_cue(10, "nobody", 0), ll=ANT, dx=-430, dy=-120, text="nobody cared...", size=62, ang=-5, until=e11),
        E("ink", _safe_cue(10, "europe", -2), path=[ANT, (-35, 14), LON], dashed=True, arrow=True, w=5, dur=16, until=e11),
        E("fig", _safe_cue(10, "europe", 4), ll=(-38, 18), text="10,784 KM TO LONDON", size=24, until=e11),
    ]
    # B-Roll 3: Prop Desk Nitrate (lines 11-12)
    broll(e11, e13, "desk", seed=41)
    els += [
        E("fig", e11 + 2, x=240, y=90, text="SODIUM NITRATE", size=28, until=e13),
        E("piece", e11 + 2, name="sack", x=620, y=540, ang=-6, until=e13),
        E("title", e11 + 4, x=960, y=310, text="1. Fertilizer", size=78, until=e13),
        E("title", _safe_cue(11, "gunpowder", -4), x=960, y=420, text="2. Gunpowder", size=78, until=e13),
        E("ink", _safe_cue(11, "gunpowder", 4), pts=[(955, 505), (1440, 498)], w=34, color=YEL, style="highlight", dur=8, until=e13),
        E("ransom", _safe_cue(12, "cash", -4), x=1260, y=690, text="CASH$$$", size=116, seed=12, every=2, until=e13),
        E("note", _safe_cue(12, "overnight", -2), x=420, y=790, text="bird poop = gold", size=62, ang=-5, until=e13),
    ]
    # Map Britain capital pouring in (line 13)
    add_whip(e13 - 4, e13 + 6, 17)
    els += [
        E("piece", e13 + 4, name="crown_m", ll=LON, dx=-180, dy=-120, ang=-6, until=e14),
        E("piece", _safe_cue(13, "capital", -2), name="bag_m", ll=LON, dx=200, dy=90, until=e14),
        E("ink", e13 + 2, path=[ANT, (-35, 14), LON], dashed=True, arrow=True, w=5, dur=14, until=e14),
        E("fig", e13 + 4, ll=(-38, 18), text="10,784 KM TO LONDON", size=24, until=e14),
        E("mover", e13 + 4, end=e14 - 4, name="coin_m", path=[LON, (-35, 12), ANT], until=e14),
        E("note", _safe_cue(13, "chilean", 0), ll=ANT, dx=230, dy=-90, text="foreign cash\nin charge", size=58, ang=-4, until=e14),
    ]

    # ================================================================ FIG. 03 THE SPARK (lines 14-22, 0:42-1:12.4)
    e17 = S0[17]; e19 = S0[19]; e21 = S0[21]; e23 = S0[23]
    # B-Roll 4: Dossier Macro 1874 Treaty (lines 14-16)
    broll(e14, e17, "paper", seed=51)
    els += [
        E("fig", e14 + 2, x=280, y=90, text="FIG. 03 · TREATY OF 1874", size=28, until=e17),
        E("piece", e14 + 2, name="treaty_big", x=560, y=560, ang=-4, until=e17),
        E("title", e14 + 6, x=1010, y=240, text="NO NEW TAXES", size=74, font="serifb", until=e17),
        E("title", _safe_cue(14, "twenty", -4), x=1010, y=340, text="FOR 25 YEARS.", size=74, font="serifb", until=e17),
        E("ink", _safe_cue(14, "twenty", 2), pts=[(1005, 422), (1540, 416)], w=36, color=YEL, style="highlight", dur=10, until=e17),
        E("stamp", _safe_cue(15, "broke", -2), x=560, y=560, text="BROKEN · 1878", size=74, color="yel", ang=-11, seed=21, until=e17),
        E("note", _safe_cue(16, "slapped", -2), x=1020, y=540, text="Pres. Daza\nslapped a tax!", size=68, ang=-3, until=e17),
    ]
    add_shake(_safe_cue(15, "broke", -2), 9, 13)

    # B-Roll 5: Full-Frame Ransom Drop #1 — 10¢ (lines 17-18)
    broll(e17, e19, "ransom", seed=61)
    mstop(e17 - 4, e17 + 16)
    add_shake(e17 + 2, 10, 14)
    els += [
        E("ransom", e17, x=W / 2, y=450, text="10 CENTAVOS", size=146, seed=3, every=2, until=e19),
        E("ink", e17 + 12, pts=[(420, 580), (1500, 574)], w=36, color=YEL, style="highlight", dur=8, until=e19),
        E("note", _safe_cue(18, "refused", -4), x=640, y=670, text="\"nah, we're good.\"", size=74, ang=-4, until=e19),
    ]

    # B-Roll 6: Newspaper Desk Feb 14 Auction (lines 19-20)
    broll(e19, e21, "desk", seed=71)
    els += [
        E("clip", e19 + 2, x=640, y=540, w=500, seed=72, ang=-3.5, scale=1.42,
          head="AUCTION SET: FEB 14, 1879", dek="Bolivia to seize Antofagasta nitrate works",
          body="After the nitrate company refused to pay the 1878 ten-centavo export tax, La Paz canceled the concession "
               "and ordered a public auction of company assets for Valentine's Day, 1879. Chile called it a treaty breach.", until=e21),
        E("fig", _safe_cue(19, "february", -2), x=1420, y=280, text="FEB 14, 1879", size=34, until=e21),
        E("note", _safe_cue(20, "valentine", -4), x=1140, y=420, text="happy\nvalentine's day!", size=78, ang=5, until=e21),
        E("piece", _safe_cue(20, "confiscating", -4), name="sack_sm", x=1450, y=730, ang=9, until=e21),
    ]

    # Map: Chile marches into Antofagasta (lines 21-22)
    add_whip(e21 - 4, e21 + 6, 17)
    els += card(e21, [("Antofagasta,", e21 + 2), ("Feb 14, 1879.", _safe_cue(21, "morning", -4))], e23, fig="FIG. 03")
    els += [
        E("ink", e21 + 2, path=[SAN, (-71.5, -28), ANT], arrow=True, w=6, dur=12, until=e23),
        E("fig", _safe_cue(21, "troops", 0), ll=(-72.5, -28.2), text="1,090 KM NORTH", size=24, until=e23),
        E("ink", _safe_cue(21, "antofagasta", 2), circle=ANT, r=(62, 54), seed=9, w=6, dur=8, until=e23),
        E("stamp", _safe_cue(22, "fight", -4), ll=ANT, dx=260, dy=-100, text="OCCUPIED", size=68, color="yel", ang=-6, seed=18, until=e23),
        E("note", _safe_cue(22, "without", 0), ll=ANT, dx=200, dy=90, text="no fight.", size=66, ang=3, until=e23),
    ]
    add_shake(_safe_cue(22, "fight", -4), 8, 10)

    # ================================================================ FIG. 04 CONTROVERSY #1 (lines 23-29, 1:12.4-1:32.9)
    e26 = S0[26]; e27 = S0[27]; e30 = S0[30]
    # B-Roll 7: Split-Screen Face-Off (lines 23-25)
    broll(e23, e26, "split", seed=81)
    els += [
        E("fig", e23 + 2, x=490, y=130, text="CHILE'S CLAIM", size=34, until=e26),
        E("fig", e23 + 2, x=1430, y=130, text="BOLIVIA'S CLAIM", size=34, until=e26),
        E("ransom", _safe_cue(23, "villain", -4), x=W / 2, y=540, text="VS", size=128, seed=15, every=2, until=e26),
        E("title", _safe_cue(24, "chile", -2), x=140, y=260, text="\"Bolivia broke", size=60, until=e26),
        E("title", _safe_cue(24, "ripped", -2), x=140, y=340, text="the 1874 deal", size=60, until=e26),
        E("title", _safe_cue(24, "first", -2), x=140, y=420, text="FIRST.\"", size=64, font="serifb", until=e26),
        E("piece", _safe_cue(24, "treaty", -2), name="treaty_m", x=480, y=710, ang=-6, until=e26),
        E("title", _safe_cue(25, "bolivia", -2), x=1090, y=260, text="\"Excuse for a", size=60, until=e26),
        E("title", _safe_cue(25, "excuse", -2), x=1090, y=340, text="British-backed", size=60, until=e26),
        E("title", _safe_cue(25, "land", -2), x=1090, y=420, text="LAND GRAB.\"", size=64, font="serifb", until=e26),
        E("piece", _safe_cue(25, "british", -2), name="crown_m", x=1430, y=700, ang=7, until=e26),
        E("note", e25_ := _safe_cue(25, "grab", 2), x=1160, y=830, text="pick your villain.", size=58, ang=-4, until=e26),
    ]
    # Brief SA tilted bridge (line 26)
    els += [
        E("note", e26 + 2, x=1120, y=420, text="wait — it gets\nstupider.", size=86, ang=-7, until=e27),
    ]
    # B-Roll 8: Dossier 1873 Secret Pact (lines 27-29)
    broll(e27, e30, "paper", seed=91)
    els += [
        E("fig", e27 + 2, x=230, y=90, text="FIG. 04 · FEB 6, 1873", size=28, until=e30),
        E("piece", e27 + 2, name="treaty_big", x=560, y=560, ang=3, until=e30),
        E("stamp", _safe_cue(27, "secret", -4), x=560, y=435, text="TOP SECRET", size=72, color="ink", ang=-12, seed=29, until=e30),
        E("title", _safe_cue(27, "peru", -2), x=1010, y=240, text="Bolivia + Peru", size=68, until=e30),
        E("title", _safe_cue(27, "defense", -2), x=1010, y=325, text="defense pact.", size=68, until=e30),
        E("stamp", _safe_cue(28, "suspected", -2), x=590, y=645, text="LEAKED!", size=86, color="yel", ang=8, seed=31, until=e30),
        E("note", _safe_cue(29, "elite", -4), x=1030, y=540, text="elite diplomacy.", size=84, ang=-5, until=e30),
    ]
    mstop(S0[29] - 2, S0[29] + 24)
    add_shake(_safe_cue(28, "suspected", -2), 8, 11)

    # ================================================================ FIG. 05 MYTH CHECK (lines 30-34, 1:32.9-1:51.1)
    e32 = S0[32]; e35 = S0[35]
    # B-Roll 9: Newspaper Myth Slash (lines 30-31)
    broll(e30, e32, "desk", seed=101)
    els += [
        E("fig", e30 + 2, x=240, y=90, text="FIG. 05 · RUMOR CHECK", size=28, until=e32),
        E("clip", e30 + 2, x=760, y=540, w=520, seed=102, ang=-2.5, scale=1.45,
          head="\"PRESIDENT HID TELEGRAM FOR CARNIVAL!\"", dek="Famous legend blamed one leader's party",
          body="Popular lore says President Daza buried news of the Antofagasta landing so La Paz could finish Carnival. "
               "Historians note La Paz had NO direct telegraph line from the coast in February 1879.", until=e32),
        E("ink", _safe_cue(31, "spin", -6), xc=(760, 540), r=250, w=18, dur=8, until=e32),
        E("stamp", _safe_cue(31, "spin", 0), x=1380, y=480, text="MOSTLY SPIN", size=78, color="yel", ang=7, seed=41, until=e32),
    ]
    add_shake(_safe_cue(31, "spin", 0), 8, 11)

    # Map: Courier crawling over Andes (lines 32-34)
    add_whip(e32 - 4, e32 + 6, 15)
    els += card(e32, [("No telegraph.", e32 + 2), ("1879 reality:", _safe_cue(33, "crawl", -4))], e35, fig="FIG. 05")
    els += [
        E("ink", e32 + 2, path=[ANT, (-69.6, -20.2), LP], dashed=True, arrow=True, w=5, dur=18, until=e35),
        E("mover", S0[33], end=S0[34] - 4, name="treaty_m", path=[ANT, (-69.6, -20.2), LP], scale=0.65, until=e35),
        E("fig", _safe_cue(33, "february", -2), ll=LP, dx=170, dy=-80, text="ARRIVED ~FEB 25", size=26, until=e35),
        E("fig", _safe_cue(32, "coast", -2), ll=(-70.6, -21.0), dx=-170, text="831 KM OVER ANDES", size=24, until=e35),
        E("note", _safe_cue(34, "rival", -2), ll=SAN, dx=220, dy=-40, text="they had\nthe navy.", size=62, ang=-5, until=e35),
    ]

    # ================================================================ FIG. 06 THE LOSS (lines 35-44, 1:51.1-2:17.1)
    e38 = S0[38]; e42 = S0[42]; e45 = S0[45]
    els += card(e35, [("1904 Treaty:", e35 + 2), ("Coast gone.", _safe_cue(37, "gone", -4))], e38, fig="FIG. 06")
    els += [
        E("ransom", _safe_cue(36, "twenty", -6), x=1320, y=360, text="120,000 KM²", size=96, seed=11, every=2, until=e38),
        E("ink", _safe_cue(37, "gone", -2), cross=ANT, r=52, w=11, dur=8, until=e38),
        E("stamp", _safe_cue(37, "gone", 2), ll=ANT, dx=280, dy=60, text="GONE.", size=78, color="yel", ang=-8, seed=44, until=e38),
    ]
    add_shake(_safe_cue(37, "gone", -2), 10, 14)

    # B-Roll 10: Grid-Panel Receipt Ledger (lines 38-41)
    broll(e38, e42, "grid", seed=111)
    els += [
        E("fig", e38 + 2, x=240, y=95, text="1904 TREATY RECEIPT", size=28, until=e42),
        E("title", e38 + 4, x=210, y=170, text="GAVE UP:", size=52, font="serifb", until=e42),
        E("title", e38 + 8, x=210, y=250, text="• 120,000 km² desert", size=48, until=e42),
        E("title", e38 + 12, x=210, y=320, text="• 400 km Pacific coast", size=48, until=e42),
        E("ink", e38 + 14, pts=[(200, 420), (1700, 420)], w=5, dur=10, until=e42),
        E("title", _safe_cue(39, "three", -4), x=210, y=460, text="GOT BACK (ARTS. III, IV, VI):", size=46, font="serifb", until=e42),
        E("ransom", _safe_cue(39, "hundred", -2), x=540, y=620, text="£300,000", size=92, seed=19, every=2, until=e42),
        E("piece", _safe_cue(40, "railway", -4), name="loco", x=1220, y=610, ang=-2, until=e42),
        E("fig", _safe_cue(40, "arica", -2), x=1220, y=760, text="ARICA–LA PAZ RAILWAY (1913)", size=24, until=e42),
        E("fig", _safe_cue(41, "duty", -2), x=540, y=760, text="FREE PORT TRANSIT (ART. VI)", size=24, until=e42),
        E("note", _safe_cue(41, "forever", -4), x=1200, y=820, text="receipt looks rough.", size=58, ang=-4, until=e42),
    ]

    # B-Roll 11: Prop Desk Atacama Copper + Lithium (lines 42-44)
    broll(e42, e45, "desk", seed=121)
    els += [
        E("fig", e42 + 2, x=410, y=90, text="WHAT WAS IN THAT \"EMPTY\" DESERT", size=28, until=e45),
        E("piece", _safe_cue(43, "copper", -4), name="mineral", x=960, y=470, ang=-2, scale=1.25, until=e45),
        E("fig", _safe_cue(43, "copper", 0), x=640, y=700, text="MASSIVE COPPER", size=32, until=e45),
        E("fig", _safe_cue(43, "lithium", -2), x=1280, y=700, text="GIANT LITHIUM", size=32, until=e45),
        E("note", _safe_cue(44, "incredible", -4), x=660, y=790, text="incredible timing.", size=86, ang=-4, until=e45),
    ]
    mstop(S0[44] - 2, S0[44] + 22)

    # ================================================================ FIG. 07 NAVY & RITUAL (lines 45-49, 2:17.1-2:37.7)
    e47 = S0[47]; e49 = S0[49]; e50 = S0[50]
    # B-Roll 12: Timeline Strip 1963 -> 1966 (lines 45-46)
    broll(e45, e47, "grid", seed=131)
    els += [
        E("fig", e45 + 2, x=240, y=95, text="FIG. 07 · THE COMEBACK?", size=28, until=e47),
        E("ink", e45 + 4, pts=[(220, 560), (1700, 560)], w=8, dur=12, until=e47),
        E("ransom", _safe_cue(45, "1963", -4), x=480, y=430, text="1963", size=110, seed=21, every=2, until=e47),
        E("fig", _safe_cue(45, "river", -2), x=480, y=640, text="RIVER & LAKE FORCE", size=28, until=e47),
        E("ransom", _safe_cue(46, "1966", -4), x=1320, y=430, text="1966", size=110, seed=22, every=2, until=e47),
        E("fig", _safe_cue(46, "full", -2), x=1320, y=640, text="FULL-BLOWN NAVY", size=28, until=e47),
        E("piece", _safe_cue(46, "navy", -4), name="boat_sm", x=1320, y=790, ang=-2, until=e47),
    ]
    # Map: Titicaca & Amazon rivers (lines 47-48)
    add_whip(e47 - 4, e47 + 6, 15)
    els += [
        E("piece", e47 + 2, name="boat_sm", ll=TIT, dx=110, dy=-55, until=e49),
        E("fig", _safe_cue(47, "five", -2), ll=BOLC, dx=260, dy=65, text="~5,000 SAILORS", size=28, until=e49),
        E("ink", _safe_cue(47, "amazon", -4), path=[(-67.2, -14.2), (-65.4, -12.8), (-63.5, -11.2)], arrow=True, w=5, dur=12, until=e49),
        E("note", _safe_cue(48, "grudge", -2), ll=LP, dx=220, dy=-120, text="grudge on\nlife support", size=62, ang=-5, until=e49),
    ]
    # B-Roll 13: Newspaper Día del Mar (line 49)
    broll(e49, e50, "desk", seed=141)
    els += [
        E("clip", e49 + 2, x=680, y=540, w=480, seed=142, ang=2.5, scale=1.42,
          head="MARCH 23: DÍA DEL MAR", dek="Annual naval parade honors Eduardo Abaroa",
          body="Every March 23, Bolivia commemorates the 1879 defense of Topáter with nationwide marches, naval cadets, "
               "and pledges to reclaim a sovereign outlet to the Pacific Ocean.", until=e50),
        E("piece", _safe_cue(49, "march", 6), name="cap_sm", x=1400, y=380, ang=-6, until=e50),
        E("note", _safe_cue(49, "abaroa", -4), x=1160, y=640, text="manifesting\na beach!", size=72, ang=-4, until=e50),
    ]

    # ================================================================ FIG. 08 FAILED COMEBACKS (lines 50-60, 2:37.7-3:15.2)
    e52 = S0[52]; e55 = S0[55]; e56 = S0[56]; e59 = S0[59]; e61 = S0[61]
    els += card(e50, [("Wait:", e50 + 2), ("Did anyone try?", _safe_cue(51, "did", -4))], e52, fig="FIG. 08")
    # B-Roll 14: Split-Screen 1975 Dictators (lines 52-54)
    broll(e52, e55, "split", seed=151)
    els += [
        E("fig", e52 + 2, x=490, y=130, text="CHILE · 1975", size=34, until=e55),
        E("fig", e52 + 2, x=1430, y=130, text="BOLIVIA · 1975", size=34, until=e55),
        E("piece", e52 + 4, name="dic_l", x=490, y=470, ang=-3, until=e55),
        E("piece", _safe_cue(52, "banzer", -4), name="dic_r", x=1430, y=470, ang=3, until=e55),
        E("fig", _safe_cue(52, "arica", -4), x=W / 2, y=260, text="CHARAÑA ACCORD", size=30, until=e55),
        E("ink", _safe_cue(52, "corridor", -2), pts=[(740, 440), (1180, 440)], arrow=True, w=8, dur=10, until=e55),
        E("note", _safe_cue(53, "catch", -2), x=780, y=730, text="the catch? land swap!", size=68, ang=-4, until=e55),
        E("ink", _safe_cue(54, "equal", -2), pts=[(1180, 540), (740, 540)], arrow=True, w=8, dashed=True, dur=10, until=e55),
    ]
    # Map: Peru VETO on Arica corridor (line 55)
    add_whip(e55 - 4, e55 + 6, 15)
    els += [
        E("ink", e55 + 2, path=[LP, ARI], dashed=True, arrow=True, w=7, dur=10, until=e56),
        E("fig", e55 + 4, ll=ARI, dx=-210, dy=-50, text="ARICA · 321 KM", size=26, until=e56),
        E("stamp", _safe_cue(55, "veto", -4), ll=ARI, dx=60, dy=-120, text="VETOED · 1929", size=82, color="yel", ang=-9, seed=55, until=e56),
        E("note", _safe_cue(55, "killed", -2), ll=LIM, dx=160, dy=60, text="Peru said NO.", size=66, ang=4, until=e56),
    ]
    add_shake(_safe_cue(55, "veto", -4), 10, 14)

    # Map: Ilo / BoliviaMar 1992 (lines 56-58)
    add_whip(e56 - 4, e56 + 6, 13)
    els += card(e56, [("Plan B:", e56 + 2), ("BoliviaMar, 1992.", _safe_cue(58, "boliviamar", -6))], e59, fig="FIG. 08")
    els += [
        E("ink", _safe_cue(57, "ilo", -4), circle=ILO, r=(48, 42), seed=17, w=6, dur=8, until=e59),
        E("fig", _safe_cue(57, "five", -2), ll=ILO, dx=220, dy=-30, text="5 KM · 99 YEARS", size=28, until=e59),
        E("note", _safe_cue(58, "boliviamar", 2), ll=ILO, dx=200, dy=80, text="fancy name!", size=62, ang=-5, until=e59),
    ]
    # B-Roll 15: Prop Desk BoliviaMar empty sand (lines 59-60)
    broll(e59, e61, "desk", seed=161)
    els += [
        E("fig", e59 + 2, x=320, y=90, text="BOLIVIAMAR REALITY CHECK", size=28, until=e61),
        E("piece", e59 + 2, name="arch", x=560, y=540, ang=-2, until=e61),
        E("stamp", _safe_cue(59, "sovereignty", -2), x=1220, y=270, text="ZERO SOVEREIGNTY", size=58, color="ink", ang=-4, seed=61, until=e61),
        E("stamp", _safe_cue(59, "military", -2), x=1240, y=450, text="NO NAVY PORT", size=58, color="yel", ang=3, seed=62, until=e61),
        E("fig", _safe_cue(59, "eight", -2), x=1220, y=610, text="8-HR DRIVE FROM LA PAZ", size=28, until=e61),
        E("note", _safe_cue(60, "rusting", -4), x=420, y=800, text="just sand + rust.", size=68, ang=-4, until=e61),
    ]

    # ================================================================ FIG. 09 THE HAGUE (lines 61-68, 3:15.2-3:40.8)
    e63 = S0[63]; e66 = S0[66]; e69 = S0[69]
    add_whip(e61 - 4, e61 + 8, 19)
    els += card(e61, [("2013–2018:", e61 + 2), ("The Hague.", _safe_cue(62, "hague", -4))], e63, fig="FIG. 09")
    els += [
        E("ink", e61 + 8, path=[LP, (-32, 18), HAG], dashed=True, arrow=True, w=6, dur=20, until=e63),
        E("fig", _safe_cue(61, "ten", -2), ll=(-32, 22), text="10,300 KM TO COURT", size=28, until=e63),
        E("piece", _safe_cue(62, "court", -2), name="gavel", ll=HAG, dx=-210, dy=120, scale=0.45, until=e63),
    ]
    # B-Roll 16: Grid-Panel 196.5 KM Flag (lines 63-64)
    broll(e63, e66, "grid", seed=171)
    els += [
        E("fig", e63 + 2, x=390, y=95, text="MARCH 10, 2018 · EL BANDERAZO", size=28, until=e66),
        E("title", e63 + 4, x=210, y=170, text="Bolivia unfurled a world-record highway flag:", size=52, until=e66),
        E("block", _safe_cue(63, "blue", -10), x=960, y=490, w=1520, h=140, seed=173, until=e66),
        E("ransom", _safe_cue(63, "one", -2), x=960, y=490, text="196.5 KM FLAG", size=92, seed=24, every=2, until=e66),
        E("fig", _safe_cue(63, "highway", -4), x=300, y=615, text="LA PAZ", size=26, until=e66),
        E("fig", _safe_cue(63, "highway", 0), x=1620, y=615, text="ORURO", size=26, until=e66),
        E("note", _safe_cue(64, "giant", -2), x=580, y=730, text="if flags won lawsuits...", size=72, ang=-4, until=e66),
    ]
    # B-Roll 17: Full-Frame Ransom Drop #2 — 12 TO 3 (lines 66-68)
    broll(e66, e69, "ransom", seed=181)
    mstop(e66 - 10, e66 + 24)
    add_shake(e66 + 2, 12, 16)
    els += [
        E("fig", e66 - 4, x=W / 2, y=190, text="OCTOBER 1, 2018 · ICJ VERDICT", size=30, until=e69),
        E("ransom", e66, x=W / 2, y=450, text="12 - 3", size=192, seed=6, every=3, until=e69),
        E("piece", e66 + 10, name="gavel", x=1490, y=680, ang=-8, scale=0.82, until=e69),
        E("stamp", _safe_cue(67, "zero", -2), x=640, y=710, text="NO OBLIGATION", size=78, color="ink", ang=-6, seed=77, until=e69),
        E("note", _safe_cue(68, "none", -2), x=1060, y=740, text="ouch.", size=96, ang=6, until=e69),
    ]
    add_shake(_safe_cue(67, "zero", -2), 8, 12)

    # ================================================================ PAYOFF & DEBATE CLOSE (lines 69-73, 3:40.8-3:59.8)
    add_whip(e69 - 4, e69 + 6, 15)
    els += card(e69, [("Who's right?", e69 + 2)], DUR + 1, fig="FIG. 10")
    els += [
        E("fig", _safe_cue(69, "bolivia", -2), ll=BOLC, dx=195, dy=15, text="BOLIVIA: UNFAIR 1904", size=24),
        E("fig", _safe_cue(70, "chile", -2), ll=SAN, dx=220, dy=-80, text="CHILE: SIGNED DEAL", size=24),
        E("fig", _safe_cue(71, "peru", -2), ll=LIM, dx=-230, dy=-80, text="PERU: 1929 VETO", size=24),
        E("piece", _safe_cue(72, "sailing", -2), name="cap_sm", ll=TIT, dx=-10, dy=-120, ang=-8),
        E("note", _safe_cue(72, "clouds", -2), ll=TIT, dx=180, dy=-115, text="still waiting...", size=60, ang=-5),
        E("sheet", _safe_cue(73, "should", -4), x=W / 2 + 120, y=880, w=1160, h=230, seed=199, ang=0.8),
        E("ransom", _safe_cue(73, "deal", -2), x=W / 2 + 120, y=860, text="DEAL = DEAL?", size=82, seed=8, every=2),
        E("ink", _safe_cue(73, "deal", 12), pts=[(680, 955), (1480, 950)], w=26, color=YEL, style="highlight", dur=10),
    ]

    # Assign unique IDs
    for i, e in enumerate(els):
        e["id"] = ("b", i)

    # SFX events
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"):
            continue
        if k in ("piece", "clip") and e.get("slap", True):
            sfx("slap", at, 0.44)
        elif k == "stamp":
            sfx("stamp", at, 0.72)
        elif k in ("sheet", "fig", "block", "grid"):
            sfx("slap", at, 0.34)
        elif k == "title":
            sfx("type", at, 0.44)
        elif k == "note":
            sfx("marker", at, 0.50)
        elif k == "ink":
            sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.36 if e.get("style") == "highlight" else 0.44)
        elif k == "mover":
            sfx("tick", at, 0.38)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,:-":
                    sfx("slap", at + i * e.get("every", 2), 0.42)

    for a, b, _ in WHIPS:
        sfx("whoosh", a, 0.58)
    for st, _ in MUSIC_STOPS:
        sfx("riser", max(0, st - 28), 0.42)
    sfx("scribble", STARTS[1] - 2, 0.42)
    sfx("scribble", STARTS[9], 0.40)
    return els


ELS = []


def _broll_at(f):
    for a, b, mode, seed in BROLL_WINDOWS:
        if a <= f < b:
            return mode, seed
    return None, 0


def _whip_blur(cv, f):
    for a, b, ks in WHIPS:
        if a <= f < b:
            t = (f - a) / max(1, b - a)
            w = math.sin(t * math.pi)
            k = int(max(3, round(ks * w)) | 1)
            if k >= 5:
                kern = np.zeros((1, k), np.float32)
                kern[0, :] = 1.0 / k
                return cv2.filter2D(cv, -1, kern)
    return cv


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper()
        SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    mode, seed = _broll_at(sf)
    c = cam(sf)
    if mode is not None:
        cv = broll_bg(mode, seed).copy()
        sx, sy, _ = shake_offset(sf)
        # Render elements with subtle shake offset if triggered
        sc_b = (c[0], c[1], c[2], 0.0, sx, sy)
        for el in ELS:
            draw_el(el, cv, sf, sc_b)
        if abs(sx) > 1 or abs(sy) > 1:
            M = np.float32([[1, 0, sx], [0, 1, sy]])
            cv = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        cv = np.empty((H, W, 3), np.float32)
        draw_map(cv, c, sf)
        for el in ELS:
            draw_el(el, cv, sf, c)
        cv = _whip_blur(cv, sf)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
