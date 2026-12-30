"""The Great Emu War (1932) — Viral 9:16 Short (57s, 1080x1920@30fps, Shorts/Reels/TikTok).
Production features:
- Verified Australia engraved atlas + live interactive map outlines (glowing yellow + ink perimeter trace),
  pulsing concentric radar city pings, curved dashed tactical arrows with oriented traveling arrowheads,
  hand-drawn ink circling loops, and subtle outer spotlight focus dimming
- Production 5-viseme phoneme lip-sync + natural eye-blink MapByTrey animated host rig
- Exact faster-whisper word-level sync (20 crisp beats, visual reset every 1.2–2.5s)
- Full-screen Ken Burns 1932 archival photos + Amethyst posters + Graphite 4x4 count-ups + stacked VS showdown
- Strictly inside YouTube Shorts / Instagram Reels mobile safe zones (y: 260..1460, clear of right icon rail)."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import atlas
import scene as base
import emu_props as ep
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
AUS_POLY = []
WA_POLY = []


def C(lon, lat, z, ang=0.0):
    x, y = atlas.M(lon, lat)
    return (x, y, z, ang)


# Vertical 9:16 tight framing (Australia fills 70–85% of the 1080px vertical width!)
AUS_V = C(132.5, -26.5, 0.36, 0.0)
AUS_V_TILT = C(132.0, -26.5, 0.40, -3.5)
WA_V = C(120.5, -28.0, 0.72, 2.5)
CAMP_V = C(118.4, -31.0, 1.25, -3.5)
CROSS_V = C(133.5, -30.5, 0.42, 0.0)


def _build_camera():
    S = STARTS
    return [
        (0, AUS_V),
        (S[2], AUS_V_TILT),
        (S[4], WA_V),
        (S[5], CAMP_V),
        (S[5] + 45, CROSS_V),
        (S[12], WA_V),
        (S[16], AUS_V),
        (DUR, C(132.5, -26.5, 0.34, 0.0)),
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
    return cx + sx / max(0.2, z), cy + sy / max(0.2, z), z, ang


def _w2s(lon, lat, cam):
    mx, my = atlas.M(lon, lat)
    cx, cy, z, ang = cam
    dx, dy = (mx - cx) * z, (my - cy) * z
    a = math.radians(-ang)
    return W / 2 + dx * math.cos(a) - dy * math.sin(a), H / 2 + dx * math.sin(a) + dy * math.cos(a)


def _draw_map(cv, f, cam, aus_paint=1.0, wa_paint=0.0):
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
        a = np.clip(pa * strength * 0.88, 0.0, 0.92)[..., None]
        yel_col = np.clip(YEL[None, None, :] * ps[..., None], 0, 255)
        cv[:] = cv * (1.0 - a) + (cv * (yel_col / 255.0)) * a

    apply_paint(YA, YS, aus_paint)
    apply_paint(LA, LS, wa_paint)


def _short_header(cv, fig_tag, headline, f, t0):
    """Shorts-safe top editorial header card (y=265, strictly clear of status bar & right icon rail)."""
    t = max(0, f - t0)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0, cw, ch = 64, 265, 860, 118
    d.rectangle([x0 + 6, y0 + 7, x0 + cw + 6, y0 + ch + 7], fill=(168, 160, 146))
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(241, 237, 228), outline=(29, 28, 32), width=4)
    ft = font("elite", 24)
    tw = int(ft.getlength(fig_tag))
    d.rectangle([x0 + 20, y0 - 18, x0 + 20 + tw + 26, y0 + 18], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    d.text((x0 + 32, y0 - 12), fig_tag, font=ft, fill=(29, 28, 32))
    fh = font("serif", 44)
    n = max(1, int(t * 1.8))
    d.text((x0 + 24, y0 + 38), headline[:n], font=fh, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _pin_prop(cv, img, lon, lat, cam, ox=0, oy=0, ang=0.0, sc=1.0, f=0, key="p"):
    x, y = _w2s(lon, lat, cam)
    bx, by, br = boil((key,), f, 1.4)
    place(cv, img, x + ox + bx, y + oy + by, ang + br, sc)


def _tw(text, t0, step=3):
    return [(w, t0 + i * step) for i, w in enumerate(text.split())]


def setup():
    global MIPS, YA, YS, LA, LS, PAPER, SPECKS, CAM_KEYS, CAP_CHUNKS, PROPS, WHITE_BLOOMS, SHAKES, AUS_POLY, WA_POLY
    if MIPS is not None:
        return
    MIPS, YA, YS, LA, LS = atlas.build()
    AUS_POLY = atlas.australia_mainland_ll()
    WA_POLY = atlas.wa_outline_ll()
    PAPER = make_paper()
    SPECKS = [make_specks(10 + i) for i in range(4)]
    CAM_KEYS = _build_camera()
    CAP_CHUNKS = hfx.build_caption_chunks(base.WORDS, vo_start=VO_START, max_words=3)

    PROPS = {
        "emu_l": ep.emu_bird(0.86, flip=False),
        "emu_r": ep.emu_bird(0.76, flip=True),
        "emu_sm": ep.emu_bird(0.52, flip=False),
        "ammo": ep.ammo_crate(0.88),
        "bounty": ep.bounty_stamp("BOUNTY PAID"),
    }

    S = STARTS
    WHITE_BLOOMS = [S[3], S[6], S[11], S[15], S[19]]
    SHAKES = [
        (S[0], 7, 12),
        (S[8], 9, 15),
        (S[10], 11, 16),
        (S[14], 9, 14),
        (S[16] + 45, 11, 15),
    ]

    SFX.clear()
    MUSIC_STOPS.clear()
    sfx("stamp", S[0], 0.95)
    sfx("slap", S[1], 0.85)
    sfx("slap", S[2], 0.85)
    for wb in WHITE_BLOOMS:
        sfx("whoosh", max(0, wb - 3), 0.78)
    for st_i in (4, 5, 8, 10, 11, 12, 14, 16, 17, 18):
        sfx("stamp", S[st_i], 0.95)
    for ti in (3, 6, 9, 13, 15, 19):
        sfx("tick", S[ti], 0.60)

    # Dead-air punchline drops!
    mstop(S[9] + 24, S[10] + 16)    # Total birds down? ... Twelve.
    mstop(S[13] - 2, S[14] + 12)    # Do the math. Ten bullets per emu.


def frame(f):
    S = STARTS
    cv = np.empty((H, W, 3), np.float32)

    # L00 (0.0s): "Ten thousand bullets." -> Live Graphite Count-Up 10,000!
    if f < S[1]:
        hfx.draw_graphite_card(cv, f, S[0], _tw("TEN THOUSAND BULLETS", S[0], 3),
                               count_to=10000, subtitle="issued to fight birds", seed=1)
    # L01 (1.5s): "Two machine guns." -> Real Archival Lewis Gun Ken Burns!
    elif f < S[2]:
        hfx.draw_ken_burns_photo(cv, f, S[1], S[2] - S[1], "lewis_gun.jpg",
                                 badge="2 LEWIS MACHINE GUNS", headline="ARMY ARTILLERY",
                                 marker_note="yes, really.", zoom_dir=1, seed=2)
    # L02 (2.4s): "And an entire army... outsmarted by birds..." -> INTERACTIVE AUSTRALIA MAP + Live Traced Outline + Shocked Host PiP!
    elif f < S[3]:
        cam = _cam_at(f)
        prog = min(1.0, (f - S[2]) / 32.0)
        _draw_map(cv, f, cam, aus_paint=prog, wa_paint=0.0)
        imap.spotlight_focus(cv, 133.5, -26.5, cam, atlas.M, rx=430, ry=430, strength=0.30)
        imap.trace_outline(cv, AUS_POLY, cam, atlas.M, prog, close=True, width=7, glow_w=18, f=f)
        _short_header(cv, "AUSTRALIA · 1932", "Army vs. 20,000 Birds", f, S[2])
        _pin_prop(cv, PROPS["emu_l"], 127.0, -25.0, cam, ox=0, oy=-20, sc=0.86, f=f, key="s_e1")
        hfx.draw_pip_host(cv, f, S[2] + 6, vo_start=VO_START, side="left", mood="shock", note="SERIOUSLY?!")
    # L03 (6.2s): "Yes, this is a real photo from November 1932." -> Instant Proof Ken Burns!
    elif f < S[4]:
        hfx.draw_ken_burns_photo(cv, f, S[3], S[4] - S[3], "lewis_gun_crew.jpg",
                                 badge="REAL PHOTO · NOV 1932", headline="SOLDIERS IN THE OUTBACK",
                                 marker_note="not a meme.", zoom_dir=1, seed=3)
    # L04 (9.6s): "Australia actually sent artillery troops into the Outback to fight 20,000 emus." -> Animated WA Outline + Radar Ping + Host!
    elif f < S[5]:
        cam = _cam_at(f)
        prog = min(1.0, (f - S[4]) / 26.0)
        _draw_map(cv, f, cam, aus_paint=0.78, wa_paint=prog)
        imap.spotlight_focus(cv, 120.0, -28.0, cam, atlas.M, rx=380, ry=420, strength=0.32)
        imap.trace_outline(cv, WA_POLY, cam, atlas.M, prog, close=False, width=7, glow_w=18, f=f)
        imap.radar_ping(cv, 118.42, -31.02, cam, atlas.M, f, label="CAMPION, WA", sub="20,000 EMUS", offset=(40, -110))
        _short_header(cv, "OUTBACK DEPLOYMENT", "20,000 Emus Invade WA", f, S[4])
        hfx.draw_pip_host(cv, f, S[4] + 8, vo_start=VO_START, side="left", mood="auto", note="REAL ARMY!")
    # L05: "wrecking wheat farms near Campion, politicians in Canberra sent gunners + newsreel cameraman"
    elif f < S[6]:
        if f < S[5] + 108:
            # Interactive cross-Australia tactical arrow Campion <-> Canberra (2,886 km) + hand circle!
            cam = _cam_at(f)
            _draw_map(cv, f, cam, aus_paint=0.85, wa_paint=1.0)
            imap.spotlight_focus(cv, 134.0, -30.5, cam, atlas.M, rx=460, ry=380, strength=0.28)
            imap.tactical_arrow(cv, (149.13, -35.28), (118.42, -31.02), cam, atlas.M,
                                (f - S[5]) / 44.0, label="2,886 KM · CANBERRA ORDERS", bend=-135)
            imap.radar_ping(cv, 149.13, -35.28, cam, atlas.M, f, label="CANBERRA", offset=(-70, 58))
            imap.hand_circle(cv, 118.42, -31.02, cam, atlas.M, 75, 75, (f - S[5] - 14) / 24.0, f, label="CAMPION")
            _short_header(cv, "CANBERRA POLITICS", "Sending Guns & Cameras", f, S[5])
        else:
            # Real 1932 soldiers resting photo + laughing host PiP right on "newsreel cameraman"!
            hfx.draw_ken_burns_photo(cv, f, S[5] + 108, S[6] - (S[5] + 108), "soldiers_resting.jpg",
                                     badge="NEWSREEL CAMERAMAN INCLUDED", headline="FREE PR STUNT",
                                     marker_note="bold move.", zoom_dir=1, seed=5)
            hfx.draw_pip_host(cv, f, S[5] + 112, vo_start=VO_START, side="right", mood="laugh", note="FILM CREW?!")
    # L06-L07: "Near a local dam, 1,000 emus walked straight into point-blank range. Pulled the trigger."
    elif f < S[8]:
        hfx.draw_ken_burns_photo(cv, f, S[6], S[8] - S[6], "emus_drinking.jpg",
                                 badge="NOV 4 · DAM AMBUSH", headline="1,000 BIRDS IN RANGE",
                                 marker_note="point-blank...", zoom_dir=1, seed=6)
    # L08: "The Lewis gun jammed." -> Graphite JAMMED slam!
    elif f < S[9]:
        hfx.draw_graphite_card(cv, f, S[8], _tw("THEY PULLED THE TRIGGER", S[8], 2),
                               big_stat="JAMMED!", subtitle="dead silence in the Outback", seed=8)
    # L09: "Total birds down before the flock vanished?" -> 5-viseme Animated Studio Host!
    elif f < S[10]:
        hfx.host_scene(cv, f, S[9], vo_start=VO_START, label_tag="BODY COUNT?", bg_word="HOW MANY?",
                       mood="auto", seed=9)
    # L10: "Twelve." -> MASSIVE 12 + Shocked Host (right side clear of subtitle!)
    elif f < S[11]:
        hfx.draw_graphite_card(cv, f, S[10], _tw("OUT OF 1,000 BIRDS", S[10], 2),
                               big_stat="12", subtitle="literally twelve", seed=10)
        hfx.draw_pip_host(cv, f, S[10], vo_start=VO_START, side="right", mood="shock", note="TWELVE?!")
    # L11: "Next, they bolted a machine gun to a bumpy truck and crashed straight into a fence." -> Real 1932 truck photo!
    elif f < S[12]:
        hfx.draw_ken_burns_photo(cv, f, S[11], S[12] - S[11], "ray_owen_emu.jpg",
                                 badge="THE GUN-TRUCK CHASE", headline="CRASHED INTO A FENCE",
                                 marker_note="zero suspension", zoom_dir=-1, seed=11)
        hfx.draw_pip_host(cv, f, S[11] + 10, vo_start=VO_START, side="right", mood="laugh", note="INTO A FENCE?!")
    # L12: "Across two rounds, the army fired 9,860 bullets for 986 birds." -> Count-up 9,860!
    elif f < S[13]:
        hfx.draw_graphite_card(cv, f, S[12], _tw("TWO ROUNDS · ROUNDS FIRED", S[12], 3),
                               count_to=9860, subtitle="for just 986 confirmed birds", seed=12)
    # L13-L14: "Do the math. Ten bullets per emu." -> Animated 5-viseme Host Studio!
    elif f < S[15]:
        hfx.host_scene(cv, f, S[13], vo_start=VO_START, label_tag="THE REAL MATH", bg_word="10 : 1",
                       side_note="10 BULLETS\nPER BIRD!", mood="shock" if f >= S[14] else "auto", seed=13)
    # L15: "Then comes the twist nobody mentions." -> Amethyst Poster!
    elif f < S[16]:
        hfx.draw_poster(cv, f, S[15], "WAIT FOR 1934", "TWIST",
                        subline="the receipt nobody mentions", prop_img=PROPS["bounty"], seed=15)
    # L16: "Two years later, local farmers ditched the army for a simple bounty — cleared 57,034 birds in 6 months."
    elif f < S[17]:
        if f < S[16] + 92:
            cam = _cam_at(f)
            _draw_map(cv, f, cam, aus_paint=0.88, wa_paint=1.0)
            imap.spotlight_focus(cv, 121.0, -27.0, cam, atlas.M, rx=410, ry=420, strength=0.30)
            imap.trace_outline(cv, WA_POLY, cam, atlas.M, (f - S[16]) / 24.0, close=False, width=7, glow_w=18, f=f)
            imap.radar_ping(cv, 118.42, -31.02, cam, atlas.M, f, label="1934 BOUNTY", sub="LOCAL FARMERS", offset=(20, -100))
            _short_header(cv, "1934 · PLOT TWIST", "Locals Take Over", f, S[16])
            place(cv, PROPS["bounty"], 540, 1080, -6.0, 1.15)
        else:
            hfx.draw_graphite_card(cv, f, S[16] + 92, _tw("6 MONTHS · LOCAL BOUNTIES", S[16] + 92, 3),
                                   count_to=57034, subtitle="60x the army's score!", seed=16)
    # L17-L18: "Zero machine guns. Zero cameramen." -> Stacked 9:16 VS Split Showdown!
    elif f < S[19]:
        hfx.draw_vs_split(cv, f, S[17], "ARMY (1932)", "986", "machine guns + film crew",
                          "LOCALS (1934)", "57,034", "zero guns · zero cameras",
                          left_img=PROPS["ammo"], right_img=PROPS["bounty"], seed=17)
    # L19 + hold: "So tell me — did the emus win, or did politicians just lose?" -> Animated 5-viseme Host Debate Close!
    else:
        hfx.host_scene(cv, f, S[19], vo_start=VO_START, label_tag="COMMENT BELOW", bg_word="WHO WON?",
                       side_note="EMUS OR\nPOLITICIANS?", mood="auto", seed=19)

    for wb in WHITE_BLOOMS:
        hfx.apply_white_bloom(cv, f, wb, half_dur=4)

    # Interactive exact-Whisper word-by-word captions inside Shorts safe zone (y=1385)
    hfx.draw_interactive_caption(cv, f, CAP_CHUNKS, y_base=1385)

    cv *= SPECKS[(f // 6) % len(SPECKS)][..., None]
    return np.clip(cv, 0, 255).astype(np.uint8)
