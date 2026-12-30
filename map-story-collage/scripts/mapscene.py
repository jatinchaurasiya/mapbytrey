"""The Great Emu War (1932) — Hybrid MapByTrey x Amethyst x Graphite 1080p Edit (3:36).
Combines:
- Engraved Australia atlas (map + Dutch tilts + shakes + yellow paint sweeps + dashed arcs)
- Lip-synced MapByTrey explorer host cutaways (host/idle.png <-> host/talk.png driven by mouth.json)
- Amethyst-style dashed-grid motion posters with blur-wiping serif headlines + white-bloom cuts
- Graphite-style 4x4 graph-paper stat cards with word-by-word titles
- Real 1932 public-domain archival photos framed as vintage halftone collage cutouts
- Interactive word-by-word pop-in captions synced straight to timing.json"""
import os, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import atlas
import scene as base
import emu_props as ep
import hybrid_fx as hfx

HERE = os.path.dirname(os.path.abspath(__file__))
VO_START = base.VO_START
STARTS, ENDS, DUR = base.STARTS, base.ENDS, base.DUR
cue = base.cue

SFX = []
MUSIC_STOPS = []   # (start_f, end_f) dead-air dropouts for punchlines


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), float(vol)))


def mstop(a, b):
    MUSIC_STOPS.append((int(a), int(b)))


# Loaded once in setup()
MIPS = YA = YS = LA = LS = None
PAPER = SPECKS = None
CAP_CHUNKS = []
PROPS = {}
WHITE_BLOOMS = []
SHAKES = []


# ------------------------------------------------------------------ camera
def C(lon, lat, z, ang=0.0):
    x, y = atlas.M(lon, lat)
    return (x, y, z, ang)


AUS_WIDE = C(133.5, -26.5, 0.50, 0.0)
AUS_TILT = C(133.5, -26.5, 0.53, -3.5)
WA_VIEW = C(121.0, -28.0, 0.78, 2.5)
CAMPION_Z = C(118.4, -31.0, 1.38, -4.0)
PERTH_CAMP = C(117.1, -31.4, 1.15, 0.0)
CANB_Z = C(149.1, -35.0, 1.25, 3.0)
CROSS_AUS = C(134.0, -32.2, 0.62, 0.0)
CAMP_PUNCH = C(118.4, -31.0, 1.60, 4.5)

CAM_KEYS = []


def _build_camera():
    S = STARTS
    return [
        (0, C(133.5, -26.5, 0.48, 0.0)),
        (S[1] + 20, AUS_TILT),
        (S[8], WA_VIEW),
        (S[9] + 10, CAMPION_Z),
        (S[14], PERTH_CAMP),
        (S[20], CROSS_AUS),
        (S[20] + 24, CANB_Z),
        (S[21], CAMPION_Z),
        (S[25] + 15, CAMP_PUNCH),
        (S[38], CANB_Z),
        (S[44], CAMPION_Z),
        (S[54], WA_VIEW),
        (S[60], AUS_WIDE),
        (DUR, C(133.5, -26.5, 0.46, 0.0)),
    ]


def _cam_at(f):
    ks = CAM_KEYS
    if f <= ks[0][0]:
        cx, cy, z, ang = ks[0][1]
    elif f >= ks[-1][0]:
        cx, cy, z, ang = ks[-1][1]
    else:
        for i in range(len(ks) - 1):
            t0, p0 = ks[i]
            t1, p1 = ks[i + 1]
            if t0 <= f <= t1:
                u = (f - t0) / max(1, t1 - t0)
                u = u * u * (3 - 2 * u)
                cx = p0[0] + (p1[0] - p0[0]) * u
                cy = p0[1] + (p1[1] - p0[1]) * u
                z = p0[2] + (p1[2] - p0[2]) * u
                ang = p0[3] + (p1[3] - p0[3]) * u
                break
    # Impact shake offset
    sx, sy = 0.0, 0.0
    for st, dur, amp in SHAKES:
        if st <= f < st + dur:
            k = 1.0 - (f - st) / dur
            sx += math.sin(f * 3.7) * amp * k
            sy += math.cos(f * 5.1) * amp * 0.7 * k
    return cx + sx / max(0.2, z), cy + sy / max(0.2, z), z, ang


def _w2s(lon, lat, cam):
    mx, my = atlas.M(lon, lat)
    cx, cy, z, ang = cam
    dx, dy = (mx - cx) * z, (my - cy) * z
    a = math.radians(-ang)
    rx = dx * math.cos(a) - dy * math.sin(a)
    ry = dx * math.sin(a) + dy * math.cos(a)
    return W / 2 + rx, H / 2 + ry


def _draw_map(cv, f, cam, aus_paint=1.0, wa_paint=0.0):
    cx, cy, z, ang = cam
    # Pick closest mip for crispness + speed
    mip_i = 0 if z >= 0.95 else (1 if z >= 0.48 else 2)
    sc = 1.0 / (2 ** mip_i)
    src = MIPS[mip_i]
    M = cv2.getRotationMatrix2D((cx * sc, cy * sc), ang, z / sc)
    M[0, 2] += W / 2 - cx * sc
    M[1, 2] += H / 2 - cy * sc
    gray = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255.0
    # Tint parchment paper + charcoal ink (PAPER is ~0.8..1.04 multiplier!)
    cv[:] = (INK[None, None, :] * (1.0 - gray[..., None]) + BOARD[None, None, :] * gray[..., None]) * PAPER[..., None]

    # Paint layers (half-res cached)
    def apply_paint(alpha_arr, shade_arr, strength):
        if strength <= 0.01:
            return
        pm = cv2.getRotationMatrix2D((cx * 0.5, cy * 0.5), ang, z / 0.5)
        pm[0, 2] += W / 2 - cx * 0.5
        pm[1, 2] += H / 2 - cy * 0.5
        pa = cv2.warpAffine(alpha_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0.0)
        ps = cv2.warpAffine(shade_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=1.0)
        a = np.clip(pa * strength * 0.88, 0.0, 0.92)[..., None]
        yel_col = np.clip(YEL[None, None, :] * ps[..., None], 0, 255)
        # Multiply blend so map hatching stays super crisp under yellow paint!
        mult = cv * (yel_col / 255.0)
        cv[:] = cv * (1.0 - a) + mult * a

    apply_paint(YA, YS, aus_paint)
    apply_paint(LA, LS, wa_paint)


def _draw_arc(cv, p0_ll, p1_ll, cam, prog, color=(29, 28, 32), label="", bend=-90):
    if prog <= 0.01:
        return
    x0, y0 = _w2s(p0_ll[0], p0_ll[1], cam)
    x1, y1 = _w2s(p1_ll[0], p1_ll[1], cam)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + bend
    n = 48
    kmax = max(2, int(n * min(1.0, prog)))
    pts = []
    for i in range(kmax):
        t = i / (n - 1)
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
        pts.append((px, py))
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=color, width=6)
    # Arrowhead at tip
    if len(pts) >= 2:
        tx, ty = pts[-1]
        d.ellipse([tx - 9, ty - 9, tx + 9, ty + 9], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    if label and prog > 0.55:
        fl = font("elite", 26)
        tw = int(fl.getlength(label))
        lx, ly = int(mx - tw / 2), int(my - 46)
        d.rectangle([lx - 10, ly - 5, lx + tw + 10, ly + 32], fill=(237, 189, 46), outline=(29, 28, 32), width=2)
        d.text((lx, ly), label, font=fl, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _draw_x(cv, lon, lat, cam, prog, size=48):
    if prog <= 0:
        return
    x, y = _w2s(lon, lat, cam)
    s = size * min(1.0, prog * 1.4)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.line([(x - s, y - s), (x + s, y + s)], fill=(29, 28, 32), width=12)
    d.line([(x + s, y - s), (x - s, y + s)], fill=(29, 28, 32), width=12)
    cv[:] = np.array(pil, np.float32)


def _title_card(cv, fig_tag, headline, f, t0):
    t = max(0, f - t0)
    sc = min(1.0, ease_out(t / 8.0))
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0 = 56, 48
    cw, ch = 560, 118
    d.rectangle([x0 + 5, y0 + 6, x0 + cw + 5, y0 + ch + 6], fill=(170, 162, 148))
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(241, 237, 228), outline=(29, 28, 32), width=3)
    # Yellow FIG tag
    ft = font("elite", 22)
    tw = int(ft.getlength(fig_tag))
    d.rectangle([x0 + 18, y0 - 16, x0 + 18 + tw + 22, y0 + 16], fill=(237, 189, 46), outline=(29, 28, 32), width=2)
    d.text((x0 + 29, y0 - 11), fig_tag, font=ft, fill=(29, 28, 32))
    # Typed headline
    fh = font("serif", 42)
    n = max(1, int(t * 1.4))
    d.text((x0 + 22, y0 + 38), headline[:n], font=fh, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _pin_prop(cv, img, lon, lat, cam, ox=0, oy=0, ang=0.0, sc=1.0, f=0, key="p"):
    x, y = _w2s(lon, lat, cam)
    bx, by, br = boil((key,), f, 1.4)
    place(cv, img, x + ox + bx, y + oy + by, ang + br, sc)


# ------------------------------------------------------------------ storyboard
# Each beat/segment maps directly to script.txt line indices STARTS[i]..ENDS[i]
def _make_title_words(text, t0, step=4):
    return [(w, t0 + i * step) for i, w in enumerate(text.split())]


def setup():
    global MIPS, YA, YS, LA, LS, PAPER, SPECKS, CAM_KEYS, CAP_CHUNKS, PROPS, WHITE_BLOOMS, SHAKES
    if MIPS is not None:
        return
    MIPS, YA, YS, LA, LS = atlas.build()
    PAPER = make_paper()
    SPECKS = [make_specks(10 + i) for i in range(4)]
    CAM_KEYS = _build_camera()
    CAP_CHUNKS = hfx.build_caption_chunks(base.WORDS, vo_start=VO_START, max_words=5)

    PROPS = {
        "emu_l": ep.emu_bird(0.88, flip=False),
        "emu_r": ep.emu_bird(0.82, flip=True),
        "emu_sm": ep.emu_bird(0.50, flip=False),
        "ammo": ep.ammo_crate(0.95),
        "bounty": ep.bounty_stamp("BOUNTY PAID"),
        "denied": ep.bounty_stamp("STUPID?"),
        "photo_gun": hfx.photo_card("lewis_gun_crew.jpg", target_w=540, caption="1932 · Lewis Gun Crew, WA", seed=1),
        "photo_ww1": hfx.photo_card("lewis_gun.jpg", target_w=540, caption="Lewis Machine Gun (Public Domain)", seed=2),
        "photo_emus": hfx.photo_card("emus_drinking.jpg", target_w=520, caption="Emus at Watering Hole, 1932", seed=3),
        "photo_soldiers": hfx.photo_card("soldiers_resting.jpg", target_w=540, caption="Soldiers Resting, Campion 1932", seed=4),
        "photo_damage": hfx.photo_card("emu_damage.jpg", target_w=520, caption="Crop Damage, Western Australia", seed=5),
        "photo_owen": hfx.photo_card("ray_owen_emu.jpg", target_w=520, caption="Ray Owen & Emu, Nov 1932", seed=6),
    }

    S = STARTS
    # Amethyst white-bloom chapter cuts!
    WHITE_BLOOMS = [S[7], S[15], S[21], S[33], S[38], S[44], S[54], S[58]]

    # Impact camera shakes on punches & reveals!
    SHAKES = [
        (S[3], 8, 10),
        (S[28], 10, 14),
        (S[30], 12, 16),
        (S[37], 10, 12),
        (S[49], 10, 14),
        (S[61], 12, 15),
    ]

    # Sound design + music stops!
    SFX.clear()
    MUSIC_STOPS.clear()
    sfx("riser", max(0, S[0]), 0.65)
    sfx("slap", S[1], 0.85)
    for wb in WHITE_BLOOMS:
        sfx("whoosh", wb - 3, 0.75)
    for hi in (0, 5, 16, 19, 31, 42, 50, 58, 64):
        sfx("tick", S[hi], 0.55)
    sfx("stamp", S[28], 0.95)
    sfx("stamp", S[30], 1.10)
    sfx("stamp", S[41], 0.90)
    sfx("stamp", S[49], 1.00)
    sfx("stamp", S[54], 0.85)
    sfx("stamp", S[61], 1.10)
    sfx("type", S[7], 0.65)
    sfx("type", S[21], 0.65)
    sfx("type", S[44], 0.65)
    sfx("type", S[60], 0.65)

    # Dead-air punchline drops!
    mstop(S[30] - 12, S[30] + 14)
    mstop(S[51] - 10, S[51] + 12)
    mstop(S[61] - 12, S[61] + 14)


def frame(f):
    S = STARTS
    cv = np.empty((H, W, 3), np.float32)

    # ---- COLD OPEN (0..6): Host + Map + Amethyst Poster + Graphite Card ----
    if f < S[1]:
        # Host hook straight to camera!
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="FIG. 01 · 1932", side_note="20,000 BIRDS?!", host_cx=960, host_scale=1.08)
    elif f < S[3]:
        # Australia map paints yellow + running emus!
        cam = _cam_at(f)
        p_aus = min(1.0, (f - S[1]) / 18.0)
        _draw_map(cv, f, cam, aus_paint=p_aus, wa_paint=0.0)
        _title_card(cv, "FIG. 01 · NOV 1932", "Australia vs. Emus", f, S[1])
        _pin_prop(cv, PROPS["emu_l"], 124.0, -24.0, cam, ox=0, oy=-40, sc=0.82, f=f, key="e1")
        _pin_prop(cv, PROPS["emu_r"], 136.0, -28.0, cam, ox=40, oy=20, sc=0.72, f=f, key="e2")
    elif f < S[4]:
        # Graphite 4x4 card: 2 Lewis guns + 10,000 bullets
        hfx.draw_graphite_card(cv, f, S[3], _make_title_words("THE ARSENAL", S[3]),
                               PROPS["ammo"], subtitle="2 Lewis guns · 10,000 rounds", seed=3)
    elif f < S[5]:
        # Amethyst motion poster: real 1932 Lewis Gun Crew photo!
        hfx.draw_poster(cv, f, S[4], "1932 · REAL PHOTO", "LOSING",
                        subline="the birds were winning", photo_file="lewis_gun_crew.jpg",
                        photo_cap="Sgt. McMurray & O'Halloran, 1932", seed=11)
    elif f < S[7]:
        # Host deadpan laugh
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="PARLIAMENT", side_note="HA. HA.", host_cx=860, host_scale=1.06, seed=9)

    # ---- CH 1: SETUP & MARCH (7..20) ----
    elif f < S[8]:
        hfx.draw_poster(cv, f, S[7], "CHAPTER 01", "1932",
                        subline="The Great Depression Outback", photo_file="emu_damage.jpg",
                        photo_cap="Campion farmland, WA", seed=13)
    elif f < S[14]:
        cam = _cam_at(f)
        wa_p = min(1.0, (f - S[8]) / 20.0)
        _draw_map(cv, f, cam, aus_paint=0.85, wa_paint=wa_p)
        _title_card(cv, "FIG. 02 · CAMPION, WA", "20,000 Emus Arrive", f, S[8])
        _pin_prop(cv, PROPS["emu_sm"], 119.5, -30.5, cam, ox=20, oy=-40, sc=0.95, f=f, key="ce1")
        if f >= S[10]:
            _draw_x(cv, 118.42, -31.02, cam, (f - S[10]) / 10.0, size=44)
        if f >= S[11]:
            place(cv, PROPS["photo_emus"], 1490, 460, 2.5, 0.86)
    elif f < S[15]:
        # Map dashed arc: Campion -> Perth (264 km)
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.75, wa_paint=1.0)
        _draw_arc(cv, (118.42, -31.02), (115.86, -31.95), cam, (f - S[14]) / 20.0, label="264 KM TO PERTH", bend=-100)
        _title_card(cv, "DESPERATE MARCH", "Farmers Ask for Help", f, S[14])
    elif f < S[18]:
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="DEFENCE MINISTER", side_note="YES... BUT!", host_cx=920, host_scale=1.06, seed=12)
    elif f < S[20]:
        # Host comment + real archival soldiers photo card!
        hfx.draw_graphite_card(cv, f, S[18], _make_title_words("FREE PUBLICITY", S[18]),
                               PROPS["photo_soldiers"], subtitle="they literally brought a filmmaker", seed=19)
    elif f < S[21]:
        # Wide cross-Australia arc: Campion -> Canberra (2,886 km)
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.88, wa_paint=1.0)
        _draw_arc(cv, (118.42, -31.02), (149.13, -35.28), cam, (f - S[20]) / 26.0, label="2,886 KM TO CANBERRA", bend=-120)
        _title_card(cv, "CANBERRA, 1932", "What Could Go Wrong?", f, S[20])

    # ---- CH 2: ROUND 1 — THE AMBUSH & JAM (21..37) ----
    elif f < S[23]:
        hfx.draw_poster(cv, f, S[21], "NOV 2, 1932", "ROUND 1",
                        subline="Major Meredith arrives", photo_file="lewis_gun.jpg",
                        photo_cap="Lewis gunners (archival)", seed=21)
    elif f < S[25]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.80, wa_paint=1.0)
        _title_card(cv, "FIG. 03 · GUERRILLA BIRDS", "Emu Squad Tactics", f, S[23])
        # Emus scattering fast!
        dt = (f - S[23]) * 2.2
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(-dt), oy=int(-dt * 0.6), sc=0.85, f=f, key="sc1")
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(dt * 1.1), oy=int(-dt * 0.3), sc=0.78, f=f, key="sc2")
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(dt * 0.5), oy=int(dt * 0.7), sc=0.80, f=f, key="sc3")
    elif f < S[28]:
        hfx.draw_poster(cv, f, S[25], "AT THE DAM", "AMBUSH",
                        subline="1,000 birds in range", photo_file="emus_drinking.jpg",
                        photo_cap="Emus at watering hole, 1932", seed=25)
    elif f < S[30]:
        # Graphite slam: GUN JAMMED
        hfx.draw_graphite_card(cv, f, S[28], _make_title_words("THEY OPENED FIRE...", S[28]),
                               None, big_stat="JAMMED!", subtitle="classic Lewis gun timing", seed=28)
    elif f < S[31]:
        # DEAD-AIR REVEAL: 12!
        hfx.draw_graphite_card(cv, f, S[30], _make_title_words("TOTAL BIRDS DOWN", S[30]),
                               None, big_stat="12", subtitle="out of roughly 1,000", seed=30)
    elif f < S[33]:
        # Host quoting Meredith ("tanks")
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="MAJ. MEREDITH", side_note='"TANKS."', host_cx=860, host_scale=1.08, seed=31)
    elif f < S[38]:
        # Amethyst poster: truck chase!
        hfx.draw_poster(cv, f, S[33], "WAIT · IT GOT DUMBER", "TRUCK",
                        subline="gun bolted to a bumpy flatbed", photo_file="ray_owen_emu.jpg",
                        photo_cap="Outback vehicle, Nov 1932", seed=33)

    # ---- CH 3: HUMILIATION & ROUND 2 (38..57) ----
    elif f < S[41]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.82, wa_paint=0.70)
        _title_card(cv, "FIG. 04 · BACKLASH", '"The Emu War"', f, S[38])
        place(cv, PROPS["photo_soldiers"], 1360, 480, -2.5, 0.88)
        _draw_x(cv, 149.13, -35.28, cam, (f - S[39]) / 12.0, size=46)
    elif f < S[43]:
        hfx.draw_graphite_card(cv, f, S[41], _make_title_words("NOV 8 · ROUND 1 SCORE", S[41]),
                               None, big_stat="1 - 0", subtitle="Emus 1 · Australian Army 0", seed=41)
    elif f < S[44]:
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="REMATCH", side_note="AGAIN?!", host_cx=960, host_scale=1.08, seed=43)
    elif f < S[48]:
        hfx.draw_poster(cv, f, S[44], "NOV 13, 1932", "ROUND 2",
                        subline="nearly 10,000 bullets fired", photo_file="lewis_gun_crew.jpg",
                        photo_cap="Round 2, Western Australia", seed=44)
    elif f < S[50]:
        hfx.draw_graphite_card(cv, f, S[48], _make_title_words("OFFICIAL REPORT", S[48]),
                               None, big_stat="9,860 : 986", subtitle="bullets fired vs. emus confirmed", seed=48)
    elif f < S[52]:
        # Host deadpan math punch!
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="DO THE MATH", side_note="10 BULLETS!", host_cx=860, host_scale=1.08, seed=50)
    elif f < S[54]:
        hfx.draw_graphite_card(cv, f, S[52], _make_title_words("UNCONFIRMED CLAIM", S[52]),
                               None, big_stat="+2,500?", subtitle="historians raised a giant eyebrow", seed=52)
    elif f < S[58]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.80, wa_paint=1.0)
        _title_card(cv, "DEC 10, 1932", "Guerrilla Tactics Win", f, S[54])
        _pin_prop(cv, PROPS["emu_l"], 124.0, -28.0, cam, ox=0, oy=-40, sc=0.95, f=f, key="fin_e")
        place(cv, PROPS["photo_owen"], 1440, 460, 2.0, 0.85)

    # ---- CH 4: PLOT TWIST & DEBATE PAYOFF (58..END) ----
    elif f < S[60]:
        hfx.host_scene(cv, f, vo_start=VO_START, label_tag="PLOT TWIST", side_note="WAIT...", host_cx=960, host_scale=1.08, seed=58)
    elif f < S[61]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.85, wa_paint=1.0)
        _title_card(cv, "FIG. 05 · 1934", "Local Bounty System", f, S[60])
        place(cv, PROPS["bounty"], 1140, 450, -6.0, 1.15)
    elif f < S[64]:
        hfx.draw_graphite_card(cv, f, S[61], _make_title_words("6 MONTHS · 1934 BOUNTIES", S[61]),
                               None, big_stat="57,034", subtitle="zero army machine guns needed", seed=61)
    else:
        # Final debate host close -> wide map payoff hold!
        if f < S[67]:
            hfx.host_scene(cv, f, vo_start=VO_START, label_tag="PICK A SIDE", side_note="WHO LOST?", host_cx=900, host_scale=1.06, seed=64)
        else:
            cam = _cam_at(f)
            _draw_map(cv, f, cam, aus_paint=0.90, wa_paint=1.0)
            _title_card(cv, "UNDEFEATED", "Emus: 1  ·  Army: 0", f, S[67])
            _pin_prop(cv, PROPS["emu_l"], 130.0, -26.0, cam, ox=0, oy=-40, sc=1.02, f=f, key="end_e")

    # Amethyst white-bloom chapter cuts!
    for wb in WHITE_BLOOMS:
        hfx.apply_white_bloom(cv, f, wb, half_dur=4)

    # Interactive word-by-word captions (Graphite DNA) over the whole show!
    hfx.draw_interactive_caption(cv, f, CAP_CHUNKS, y_base=966)

    # Subtle paper dust specks
    sp = SPECKS[(f // 6) % len(SPECKS)]
    cv *= sp[..., None]

    return np.clip(cv, 0, 255).astype(np.uint8)
