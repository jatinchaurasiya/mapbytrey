"""Bir Tawil — Why Two Countries Refuse to Own This Land (4:33, 1920x1080@30fps).
Production hybrid MapByTrey x Amethyst x Graphite engine:
- Verified Egypt/Sudan/Red Sea/London atlas (meta.json cache-safe — ZERO stale map risk!)
- Live traced glowing outlines (Bir Tawil trapezoid, Hala'ib Triangle, 1899 straight line vs 1902 zig-zag line)
- Pulsing radar city pings, curved dashed tactical arrows, hand-drawn circling loops, spotlight dimming
- Production 5-viseme phoneme lip-sync + natural eye-blink MapByTrey host (studio + PiP)
- 7 real public-domain / CC archival & satellite photos (Ken Burns + halftone collage prints)
- Exact faster-whisper word alignment (75 beats, kinetic yellow-highlight captions)
- High-note debate outro + mandatory natural end Subscribe CTA."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import atlas
import scene as base
import birtawil_props as bp
import hybrid_fx as hfx
import interactive_map as imap

HERE = os.path.dirname(os.path.abspath(__file__))
VO_START = base.VO_START
STARTS, ENDS, DUR = base.STARTS, base.ENDS, base.DUR

SFX = []
MUSIC_STOPS = []


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), float(vol)))


def mstop(a, b):
    MUSIC_STOPS.append((int(a), int(b)))


MIPS = YA = YS = LA = LS = None
PAPER = SPECKS = None
CAP_CHUNKS = []
PROPS = {}
WHITE_BLOOMS = []
SHAKES = []
CAM_KEYS = []
BT_POLY = HAL_POLY = L1899 = L1902 = []

# Key lon/lat anchors
CAIRO = (31.24, 30.04)
ASWAN = (32.90, 24.09)
KHARTOUM = (32.56, 15.50)
BT = (33.74, 21.87)
HAL = (36.12, 22.47)
LONDON = (-0.13, 51.51)


# ------------------------------------------------------------------ Camera (16:9 tight & crisp!)
def C(lon, lat, z, ang=0.0):
    x, y = atlas.M(lon, lat)
    return (x, y, z, ang)


BORDER_WIDE = C(34.5, 22.4, 1.30, 0.0)
BORDER_TILT = C(34.5, 22.3, 1.42, -3.0)
BT_CLOSE = C(33.7, 21.9, 2.40, -3.5)
HAL_CLOSE = C(35.8, 22.5, 1.95, 2.5)
EG_SD_WIDE = C(32.5, 22.8, 0.56, 0.0)
LON_TO_EG = C(16.0, 36.0, 0.255, 0.0)
ASWAN_BT = C(33.4, 23.0, 1.45, 0.0)
TRAP_VIEW = C(34.8, 22.3, 1.48, 0.0)


def _build_camera():
    S = STARTS
    return [
        (0, BT_CLOSE),
        (S[2], BORDER_WIDE),
        (S[4], BT_CLOSE),
        (S[9], BORDER_WIDE),
        (S[10], HAL_CLOSE),
        (S[15], EG_SD_WIDE),
        (S[19], LON_TO_EG),
        (S[21], BORDER_WIDE),
        (S[24], BORDER_TILT),
        (S[26], HAL_CLOSE),
        (S[28], ASWAN_BT),
        (S[30], TRAP_VIEW),
        (S[36], EG_SD_WIDE),
        (S[40], TRAP_VIEW),
        (S[46], HAL_CLOSE),
        (S[63], BT_CLOSE),
        (S[70], EG_SD_WIDE),
        (DUR, C(33.2, 22.6, 0.62, 0.0)),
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
    sx, sy = 0.0, 0.0
    for st, dur, amp in SHAKES:
        if st <= f < st + dur:
            k = 1.0 - (f - st) / dur
            sx += math.sin(f * 3.7) * amp * k
            sy += math.cos(f * 5.1) * amp * 0.7 * k
    return cx + sx / max(0.25, z), cy + sy / max(0.25, z), z, ang


def _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=0.0):
    cx, cy, z, ang = cam
    mip_i = 0 if z >= 0.90 else (1 if z >= 0.45 else 2)
    sc = 1.0 / (2 ** mip_i)
    src = MIPS[mip_i]
    M = cv2.getRotationMatrix2D((cx * sc, cy * sc), ang, z / sc)
    M[0, 2] += W / 2 - cx * sc
    M[1, 2] += H / 2 - cy * sc
    gray = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255.0
    cv[:] = (INK[None, None, :] * (1.0 - gray[..., None]) + BOARD[None, None, :] * gray[..., None]) * PAPER[..., None]

    def apply_paint(alpha_arr, shade_arr, strength):
        if strength <= 0.01:
            return
        pm = cv2.getRotationMatrix2D((cx * 0.5, cy * 0.5), ang, z / 0.5)
        pm[0, 2] += W / 2 - cx * 0.5
        pm[1, 2] += H / 2 - cy * 0.5
        pa = cv2.warpAffine(alpha_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0.0)
        ps = cv2.warpAffine(shade_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=1.0)
        a = np.clip(pa * strength * 0.90, 0.0, 0.94)[..., None]
        yel_col = np.clip(YEL[None, None, :] * ps[..., None], 0, 255)
        cv[:] = cv * (1.0 - a) + (cv * (yel_col / 255.0)) * a

    apply_paint(YA, YS, bt_paint)
    apply_paint(LA, LS, hal_paint)


def _title_card(cv, fig_tag, headline, f, t0):
    t = max(0, f - t0)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0, cw, ch = 56, 48, 590, 118
    d.rectangle([x0 + 6, y0 + 7, x0 + cw + 6, y0 + ch + 7], fill=(168, 160, 146))
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(241, 237, 228), outline=(29, 28, 32), width=4)
    ft = font("elite", 22)
    tw = int(ft.getlength(fig_tag))
    d.rectangle([x0 + 18, y0 - 16, x0 + 18 + tw + 24, y0 + 16], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    d.text((x0 + 30, y0 - 11), fig_tag, font=ft, fill=(29, 28, 32))
    fh = font("serif", 42)
    n = max(1, int(t * 1.6))
    d.text((x0 + 22, y0 + 38), headline[:n], font=fh, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _tw(text, t0, step=3):
    return [(w, t0 + i * step) for i, w in enumerate(text.split())]


def setup():
    global MIPS, YA, YS, LA, LS, PAPER, SPECKS, CAM_KEYS, CAP_CHUNKS, PROPS, WHITE_BLOOMS, SHAKES
    global BT_POLY, HAL_POLY, L1899, L1902
    if MIPS is not None:
        return
    MIPS, YA, YS, LA, LS = atlas.build()
    BT_POLY = atlas.bir_tawil_ll()
    HAL_POLY = atlas.halaib_ll()
    L1899 = atlas.line_1899_ll()
    L1902 = atlas.line_1902_ll()
    PAPER = make_paper()
    SPECKS = [make_specks(10 + i) for i in range(4)]
    CAM_KEYS = _build_camera()
    CAP_CHUNKS = hfx.build_caption_chunks(base.WORDS, vo_start=VO_START, max_words=4)

    PROPS = {
        "ruler": bp.ruler_icon(0.92),
        "flag": bp.flag_stake(0.95),
        "gold": bp.gold_bar(1.02),
        "crown": bp.crown_icon(0.96),
        "unclaimed": bp.stamp_badge("UNCLAIMED"),
        "denied": bp.stamp_badge("NOBODY'S"),
        "photo_sat": hfx.photo_card("photos_birtawil/bt_satellite.jpg", target_w=540, caption="Satellite View · Bir Tawil", seed=1),
        "photo_cromer": hfx.photo_card("photos_birtawil/lord_cromer.jpg", target_w=420, caption="Lord Cromer (Sargent, PD)", seed=2),
        "photo_passport": hfx.photo_card("photos_birtawil/sudan_passport.jpg", target_w=520, caption="1947 Condominium Passport", seed=3),
        "photo_halaib": hfx.photo_card("photos_birtawil/halaib_coast.jpg", target_w=520, caption="Hala'ib Mountains (CC BY-SA)", seed=4),
        "photo_shalateen": hfx.photo_card("photos_birtawil/shalateen.jpg", target_w=520, caption="Shalateen Market (CC BY-SA)", seed=5),
    }

    S = STARTS
    WHITE_BLOOMS = [S[7], S[17], S[24], S[34], S[40], S[49], S[60], S[66], S[70]]
    SHAKES = [
        (S[0], 8, 12),
        (S[12], 10, 14),
        (S[35], 10, 15),
        (S[45], 12, 16),
        (S[48], 10, 14),
        (S[55], 8, 11),
        (S[67], 12, 15),
    ]

    SFX.clear()
    MUSIC_STOPS.clear()
    sfx("stamp", S[0], 0.95)
    sfx("slap", S[1], 0.85)
    for wb in WHITE_BLOOMS:
        sfx("whoosh", max(0, wb - 3), 0.78)
    for st_i in (5, 11, 12, 20, 30, 35, 43, 45, 48, 55, 59, 62, 67, 74):
        sfx("stamp", S[st_i], 0.95)
    for ty_i in (17, 24, 34, 52, 56, 64):
        sfx("type", S[ty_i], 0.65)
    for ti in (6, 15, 33, 40, 49, 57, 60, 70):
        sfx("tick", S[ti], 0.55)

    # Dead-air punchline drops!
    mstop(S[44] + 28, S[45] + 18)   # Nothing.
    mstop(S[61] + 20, S[62] + 14)   # Completely wrong.
    mstop(S[66] - 4, S[67] + 16)    # Artisanal gold mining!


def frame(f):
    S = STARTS
    cv = np.empty((H, W, 3), np.float32)

    # ================= COLD OPEN (0..6): 70%@30s HOOK =================
    if f < S[1]:
        hfx.draw_graphite_card(cv, f, S[0], _tw("SQUARE KILOMETERS", S[0], 3),
                               count_to=2060, subtitle="right between Egypt and Sudan", seed=1)
    elif f < S[3]:
        cam = _cam_at(f)
        prog = min(1.0, (f - S[1]) / 28.0)
        _draw_map(cv, f, cam, bt_paint=prog, hal_paint=0.0)
        imap.spotlight_focus(cv, BT[0], BT[1], cam, atlas.M, rx=460, ry=340, strength=0.30)
        imap.trace_outline(cv, BT_POLY, cam, atlas.M, prog, close=True, width=7, glow_w=18, f=f)
        imap.radar_ping(cv, BT[0], BT[1], cam, atlas.M, f, label="BIR TAWIL", sub="2,060 KM² · NOBODY WANTS IT", offset=(0, -108))
        _title_card(cv, "EGYPT / SUDAN BORDER", "Zero Countries Claim This", f, S[1])
        if f >= S[2]:
            hfx.draw_pip_host(cv, f, S[2], vo_start=VO_START, side="right", mood="shock", note="FREE LAND?!")
    elif f < S[5]:
        hfx.draw_ken_burns_photo(cv, f, S[3], S[5] - S[3], "photos_birtawil/bt_satellite.jpg",
                                 badge="REAL SATELLITE PHOTO", headline="THE BORDER TYPO",
                                 marker_note="actual trapezoid!", zoom_dir=1, seed=3)
    elif f < S[7]:
        hfx.host_scene(cv, f, S[5], vo_start=VO_START, label_tag="OPEN LOOP", bg_word="FREE?",
                       side_note="WAIT FOR\nTHE TRUTH", mood="shock" if f >= S[6] else "auto", host_cx=860, seed=5)

    # ================= CH 1: THE 10X BIGGER PRIZE (7..16) =================
    elif f < S[10]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=min(1.0, max(0.0, (f - S[9]) / 20.0)))
        imap.trace_outline(cv, BT_POLY, cam, atlas.M, 1.0, close=True, width=6, glow_w=14, f=f)
        imap.tactical_arrow(cv, BT, HAL, cam, atlas.M, (f - S[7]) / 36.0, label="254 KM EAST → REAL PRIZE", bend=-120)
        imap.radar_ping(cv, HAL[0], HAL[1], cam, atlas.M, f, label="HALA'IB TRIANGLE", offset=(0, -96))
        _title_card(cv, "THE REAL PRIZE", "254 km to the Red Sea", f, S[7])
    elif f < S[12]:
        hfx.draw_ken_burns_photo(cv, f, S[10], S[12] - S[10], "photos_birtawil/halaib_coast.jpg",
                                 badge="HALA'IB TRIANGLE · RED SEA", headline="20,580 KM² OF PRIZE",
                                 marker_note="10x bigger!", zoom_dir=1, seed=10)
    elif f < S[14]:
        hfx.draw_vs_split(cv, f, S[12], "BIR TAWIL", "2,060", "dry landlocked trapezoid",
                          "HALA'IB", "20,580", "10x bigger · Red Sea coast",
                          left_img=PROPS["denied"], right_img=PROPS["gold"], seed=12)
    elif f < S[17]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=1.0)
        imap.trace_outline(cv, BT_POLY, cam, atlas.M, 1.0, close=True, width=5, glow_w=12, f=f)
        imap.trace_outline(cv, HAL_POLY, cam, atlas.M, 1.0, close=True, width=6, glow_w=16, f=f)
        imap.radar_ping(cv, CAIRO[0], CAIRO[1], cam, atlas.M, f, label="CAIRO", offset=(-100, -52))
        imap.radar_ping(cv, KHARTOUM[0], KHARTOUM[1], cam, atlas.M, f, label="KHARTOUM", offset=(-110, 44))
        _title_card(cv, "HOT POTATO", "Two Capitals, One Triangle", f, S[14])

    # ================= CH 2: TWO COLONIAL MAPS — 1899 VS 1902 (17..35) =================
    elif f < S[19]:
        hfx.draw_ken_burns_photo(cv, f, S[17], S[19] - S[17], "photos_birtawil/lord_cromer.jpg",
                                 badge="JAN 19, 1899 · BRITISH RULE", headline="ANGLO-EGYPTIAN CONDOMINIUM",
                                 marker_note="ruler time!", zoom_dir=1, seed=17)
    elif f < S[21]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=0.35, hal_paint=0.35)
        imap.tactical_arrow(cv, LONDON, BT, cam, atlas.M, (f - S[19]) / 38.0, label="4,397 KM FROM LONDON", bend=-100)
        imap.trace_outline(cv, L1899, cam, atlas.M, (f - S[19] - 10) / 30.0, close=False, width=7, glow_w=18, f=f)
        _title_card(cv, "1899 RULER LINE", "Dead Straight: 22° North", f, S[19])
    elif f < S[24]:
        # Straight 1899 border: Hala'ib -> Egypt, Bir Tawil -> Sudan
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=0.45, hal_paint=1.0)
        imap.trace_outline(cv, L1899, cam, atlas.M, 1.0, close=False, width=8, glow_w=18, f=f)
        imap.radar_ping(cv, HAL[0], HAL[1], cam, atlas.M, f, label="1899: EGYPT", offset=(0, -96))
        imap.radar_ping(cv, BT[0], BT[1], cam, atlas.M, f, label="1899: SUDAN", offset=(0, 56))
        _title_card(cv, "FIG. 01 · 1899 MAP", "Straight Political Line", f, S[21])
    elif f < S[26]:
        hfx.draw_poster(cv, f, S[24], "NOV 4, 1902", "MAP #2",
                        subline="British officials redraw the line", prop_img=PROPS["ruler"], seed=24)
    elif f < S[30]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=0.95)
        imap.trace_outline(cv, L1902, cam, atlas.M, (f - S[26]) / 34.0, close=False, width=8, glow_w=18, f=f)
        imap.radar_ping(cv, ASWAN[0], ASWAN[1], cam, atlas.M, f, label="ASWAN", sub="ABABDA TRIBE", offset=(-100, -56))
        if f >= S[28]:
            imap.tactical_arrow(cv, ASWAN, BT, cam, atlas.M, (f - S[28]) / 24.0, label="261 KM", bend=-70)
        _title_card(cv, "FIG. 02 · 1902 MAP", "Tribal Admin Line Flips It", f, S[26])
    elif f < S[33]:
        hfx.draw_vs_split(cv, f, S[30], "1899 MAP", "22° N", "straight ruler · Egypt gets Hala'ib",
                          "1902 MAP", "ZIG-ZAG", "tribal ties · Sudan gets Hala'ib",
                          left_img=PROPS["ruler"], right_img=PROPS["photo_passport"], seed=30)
    elif f < S[36]:
        hfx.draw_ken_burns_photo(cv, f, S[33], S[36] - S[33], "photos_birtawil/sudan_passport.jpg",
                                 badge="1956 · SUDAN INDEPENDENCE", headline="THE TIME BOMB GOES OFF",
                                 marker_note="54 yrs later", zoom_dir=-1, seed=33)

    # ================= CH 3: THE BORDER TRAP (36..48) =================
    elif f < S[40]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=0.85, hal_paint=1.0)
        imap.trace_outline(cv, L1899, cam, atlas.M, 1.0, close=False, width=6, glow_w=14, f=f)
        if f >= S[38]:
            imap.trace_outline(cv, L1902, cam, atlas.M, (f - S[38]) / 22.0, close=False, width=6, glow_w=14, f=f)
        imap.tactical_arrow(cv, CAIRO, HAL, cam, atlas.M, (f - S[36]) / 28.0, label="EGYPT -> 1899", bend=-90)
        if f >= S[38]:
            imap.tactical_arrow(cv, KHARTOUM, HAL, cam, atlas.M, (f - S[38]) / 28.0, label="SUDAN -> 1902", bend=90)
        _title_card(cv, "BOTH PICK HALA'IB", "Dueling Colonial Maps", f, S[36])
    elif f < S[43]:
        hfx.host_scene(cv, f, S[40], vo_start=VO_START, label_tag="THE TRAP", bg_word="TRAP!",
                       side_note="CLAIM SMALL =\nLOSE 10X!", mood="shock" if f >= S[41] else "auto", host_cx=860, seed=40)
    elif f < S[46]:
        if f < S[45]:
            hfx.draw_graphite_card(cv, f, S[43], _tw("CLAIMING BIR TAWIL COSTS", S[43], 3),
                                   big_stat="-10X", subtitle="handing Hala'ib to your rival", seed=43)
        else:
            hfx.draw_graphite_card(cv, f, S[45], _tw("BOTH CAPITALS DO:", S[45], 2),
                                   big_stat="NOTHING", subtitle="dead silence since 1956", seed=45)
    elif f < S[49]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=1.0)
        imap.trace_outline(cv, HAL_POLY, cam, atlas.M, 1.0, close=True, width=6, glow_w=16, f=f)
        imap.hand_circle(cv, BT[0], BT[1], cam, atlas.M, 92, 62, (f - S[47]) / 18.0, f, label="0 CLAIMS")
        _title_card(cv, "STATUS TODAY", "Egypt Holds Hala'ib", f, S[46])
        if f >= S[48]:
            hfx.draw_pip_host(cv, f, S[48], vo_start=VO_START, side="right", mood="shock", note="ZERO CLAIMS!")

    # ================= CH 4: 2ND-BEST TWIST — FAKE KINGS (49..59) =================
    elif f < S[52]:
        hfx.host_scene(cv, f, S[49], vo_start=VO_START, label_tag="OH, IT GETS WEIRDER", bg_word="KINGS?",
                       side_note="FAKE ROYALS\nINCOMING...", mood="laugh", host_cx=880, seed=49)
    elif f < S[56]:
        hfx.draw_poster(cv, f, S[52], "JUNE 2014 · VIRGINIA DAD", "KINGDOM",
                        subline="Jeremiah Heaton · homemade flag", prop_img=PROPS["flag"], seed=52)
        if f >= S[55]:
            hfx.draw_pip_host(cv, f, S[55], vo_start=VO_START, side="right", mood="laugh", note="0 LEGAL WEIGHT")
    elif f < S[60]:
        hfx.draw_vs_split(cv, f, S[56], "2014 · HEATON", "NORTH SUDAN", "wanted a princess daughter",
                          "2017 · DIXIT", "KINGDOM", "planted seeds in the sand",
                          left_img=PROPS["flag"], right_img=PROPS["crown"], seed=56)

    # ================= CH 5: #1 BEST TWIST — ABABDA & REAL GOLD (60..69) =================
    elif f < S[63]:
        hfx.host_scene(cv, f, S[60], vo_start=VO_START, label_tag="MYTH CHECK", bg_word="WRONG!",
                       side_note="NOT EMPTY\nAT ALL!", mood="shock" if f >= S[62] else "auto", host_cx=860, seed=60)
    elif f < S[65]:
        hfx.draw_ken_burns_photo(cv, f, S[63], S[65] - S[63], "photos_birtawil/shalateen.jpg",
                                 badge="ABABDA & BISHARI COMMUNITIES", headline="ANCESTRAL DESERT LAND",
                                 marker_note="real people live here", zoom_dir=1, seed=63)
    elif f < S[68]:
        if f < S[67]:
            hfx.draw_ken_burns_photo(cv, f, S[65], S[67] - S[65], "photos_birtawil/camel_soldier.jpg",
                                     badge="BENEATH THE SAND", headline="NOT A BLANK SQUARE",
                                     marker_note="wait for gold!", zoom_dir=-1, seed=65)
        else:
            hfx.draw_poster(cv, f, S[67], "REAL ECONOMY · TODAY", "GOLD",
                            subline="artisanal mining camps inside Bir Tawil", prop_img=PROPS["gold"], seed=67)
    elif f < S[70]:
        hfx.draw_ken_burns_photo(cv, f, S[68], S[70] - S[68], "photos_birtawil/atbara_railway.jpg",
                                 badge="THE REALITY CHECK", headline="MINING WITH ZERO STATE",
                                 marker_note="real gold!", zoom_dir=1, seed=68)

    # ================= OUTRO: DEBATE + MANDATORY SUBSCRIBE CTA (70..74) =================
    elif f < S[74]:
        hfx.host_scene(cv, f, S[70], vo_start=VO_START, label_tag="PICK A SIDE", bg_word="WHO OWNS?",
                       side_note="1899 · 1902\nOR LOCALS?", mood="auto", host_cx=860, seed=70)
    else:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, bt_paint=1.0, hal_paint=1.0)
        imap.trace_outline(cv, BT_POLY, cam, atlas.M, 1.0, close=True, width=6, glow_w=16, f=f)
        imap.trace_outline(cv, HAL_POLY, cam, atlas.M, 1.0, close=True, width=6, glow_w=16, f=f)
        _title_card(cv, "SUBSCRIBE · MAPBYTREY", "Comment Your Verdict Below", f, S[74])
        hfx.draw_pip_host(cv, f, S[74], vo_start=VO_START, side="right", mood="laugh", note="SUBSCRIBE!")

    for wb in WHITE_BLOOMS:
        hfx.apply_white_bloom(cv, f, wb, half_dur=4)

    hfx.draw_interactive_caption(cv, f, CAP_CHUNKS, y_base=966)
    cv *= SPECKS[(f // 6) % len(SPECKS)][..., None]
    return np.clip(cv, 0, 255).astype(np.uint8)
