"""The Pig War (1859) — 9:16 YouTube Short / Reel (50.4s, 1080x1920@30fps).
Production hybrid MapByTrey x Amethyst x Graphite vertical engine:
- Verified Pacific Northwest / San Juan Island atlas (meta.json cache-safe — ZERO stale map risk!)
- Live traced glowing outlines (San Juan Island, Haro Strait vs Rosario Strait disputed borders)
- Pulsing radar pings (San Juan, Washington, Canada, English Camp, American Camp), tactical arrows, hand circle, spotlight
- Production 5-viseme phoneme lip-sync + natural eye-blink MapByTrey host (studio + mobile-safe PiP)
- 4 authentic public-domain / CC archival & park photos (taped card for panoramic sheep_farm.jpg, Ken Burns for crisp 800/1280px photos)
- Exact faster-whisper word alignment (14 beats, 154 words, Shorts-safe kinetic captions at y=1385)
- High-note scoreboard twist (0 human deaths / 1 pig death) + mandatory natural end Subscribe CTA."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import atlas
import scene as base
import pigwar_props as pp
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
SJ_POLY = HARO_LL = ROSARIO_LL = []

# Exact Pacific NW / San Juan Island coordinates
SJ_CENTER = (-123.09, 48.54)
ENG_CAMP = (-123.15, 48.59)
USA_CAMP = (-123.02, 48.47)
VICTORIA = (-123.36, 48.43)
BELLINGHAM = (-122.48, 48.75)
CANADA_PT = (-123.45, 48.75)
WASH_PT = (-122.72, 48.33)


# ------------------------------------------------------------------ Camera (9:16 tight & punchy!)
def C(lon, lat, z, ang=0.0):
    x, y = atlas.M(lon, lat)
    return (x, y, z, ang)


PNW_WIDE = C(-123.08, 48.55, 0.72, 0.0)
CHANNEL_VIEW = C(-123.06, 48.56, 1.38, -1.5)
ISLAND_CLOSE = C(-123.08, 48.51, 2.40, 2.0)
ISLAND_TILT = C(-123.08, 48.51, 2.60, -2.0)
FINAL_VIEW = C(-123.07, 48.54, 1.55, 0.0)


def _build_camera():
    S = STARTS
    return [
        (0, PNW_WIDE),
        (S[2], PNW_WIDE),
        (S[2] + 45, CHANNEL_VIEW),
        (S[4], CHANNEL_VIEW),
        (S[4] + 35, C(-123.04, 48.56, 1.25, 1.5)),
        (S[9], ISLAND_CLOSE),
        (S[9] + 50, ISLAND_TILT),
        (1195, FINAL_VIEW),
        (DUR, C(-123.08, 48.54, 1.42, 0.0)),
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


def _draw_map(cv, f, cam, sj_paint=1.0, nb_paint=0.45):
    cx, cy, z, ang = cam
    mip_i = 0 if z >= 0.85 else (1 if z >= 0.42 else 2)
    sc = 1.0 / (2 ** mip_i)
    src = MIPS[mip_i]
    M = cv2.getRotationMatrix2D((cx * sc, cy * sc), ang, z / sc)
    M[0, 2] += W / 2 - cx * sc
    M[1, 2] += H / 2 - cy * sc
    gray = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255.0
    cv[:] = (INK[None, None, :] * (1.0 - gray[..., None]) + BOARD[None, None, :] * gray[..., None]) * PAPER[..., None]

    def apply_paint(alpha_arr, shade_arr, strength, tint_col):
        if strength <= 0.01:
            return
        pm = cv2.getRotationMatrix2D((cx * 0.5, cy * 0.5), ang, z / 0.5)
        pm[0, 2] += W / 2 - cx * 0.5
        pm[1, 2] += H / 2 - cy * 0.5
        pa = cv2.warpAffine(alpha_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=0.0)
        ps = cv2.warpAffine(shade_arr, pm, (W, H), flags=cv2.INTER_LINEAR, borderValue=1.0)
        a = np.clip(pa * strength * 0.90, 0.0, 0.94)[..., None]
        c_col = np.clip(tint_col[None, None, :] * ps[..., None], 0, 255)
        cv[:] = cv * (1.0 - a) + (cv * (c_col / 255.0)) * a

    apply_paint(LA, LS, nb_paint, np.array([218, 210, 194], np.float32))
    apply_paint(YA, YS, sj_paint, YEL)


def _title_card_v(cv, fig_tag, headline, f, t0):
    """Shorts-safe top card inside y: 260..410, clear of top bar and right rail."""
    t = max(0, f - t0)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0, cw, ch = 58, 268, W - 208, 114
    d.rectangle([x0 + 6, y0 + 7, x0 + cw + 6, y0 + ch + 7], fill=(168, 160, 146))
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(241, 237, 228), outline=(29, 28, 32), width=4)
    ft = font("elite", 22)
    tw = int(ft.getlength(fig_tag))
    d.rectangle([x0 + 18, y0 - 16, x0 + 18 + tw + 24, y0 + 16], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    d.text((x0 + 30, y0 - 11), fig_tag, font=ft, fill=(29, 28, 32))
    fh = font("serif", 42)
    n = max(1, int(t * 2.1))
    d.text((x0 + 22, y0 + 40), headline[:n], font=fh, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _subscribe_pill(cv, f, t0):
    """Clean animated SUBSCRIBE button card floating inside mobile safe zone."""
    t = max(0, f - t0)
    k = ease_out(min(1.0, t / 8.0))
    pulse = 1.0 + 0.045 * math.sin(f * 0.45)
    bw, bh = int(520 * pulse), int(96 * pulse)
    cx, cy = (W - 56) // 2, 1218 + int((1.0 - k) * 90)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0 = cx - bw // 2, cy - bh // 2
    d.rectangle([x0 + 8, y0 + 9, x0 + bw + 8, y0 + bh + 9], fill=(29, 28, 32))
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(237, 189, 46), outline=(29, 28, 32), width=6)
    fs = font("anton", 50)
    txt = "SUBSCRIBE  ·  MAPBYTREY"
    tw = int(fs.getlength(txt))
    if tw > bw - 36:
        fs = font("anton", 42)
        tw = int(fs.getlength(txt))
    d.text((cx - tw // 2, cy - 28), txt, font=fs, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _tw(text, t0, step=3):
    return [(w, t0 + i * step) for i, w in enumerate(text.split())]


def setup():
    global MIPS, YA, YS, LA, LS, PAPER, SPECKS, CAM_KEYS, CAP_CHUNKS, PROPS, WHITE_BLOOMS, SHAKES
    global SJ_POLY, HARO_LL, ROSARIO_LL
    if MIPS is not None:
        return
    MIPS, YA, YS, LA, LS = atlas.build()
    SJ_POLY = atlas.san_juan_ll()
    HARO_LL = atlas.haro_strait_ll()
    ROSARIO_LL = atlas.rosario_strait_ll()
    PAPER = make_paper()
    SPECKS = [make_specks(10 + i) for i in range(4)]
    CAM_KEYS = _build_camera()
    CAP_CHUNKS = hfx.build_caption_chunks(base.WORDS, vo_start=VO_START, max_words=3)

    PROPS = {
        "pig": pp.pig_icon(1.0),
        "pig_sm": pp.pig_icon(0.76),
        "potato": pp.potato_icon(1.0),
        "cannon": pp.cannon_icon(0.86),
        "warship": pp.warship_icon(0.88),
        "refused": pp.stamp_badge("REFUSED"),
        "settled": pp.stamp_badge("U.S.A. WINS"),
    }

    S = STARTS
    WHITE_BLOOMS = [S[2], S[4], S[6], S[8], S[10], S[11], S[13]]
    SHAKES = [
        (0, 9, 14),
        (299, 8, 12),      # "shot a pig"
        (S[7], 8, 14),     # "All over a potato patch."
        (S[11] + 40, 8, 13),  # "Zero."
        (S[12] + 22, 10, 15), # "One."
        (S[13], 6, 9),
    ]

    SFX.clear()
    MUSIC_STOPS.clear()
    sfx("stamp", 2, 1.0)
    sfx("slap", S[1], 0.85)
    for wb in WHITE_BLOOMS:
        sfx("whoosh", max(0, wb - 3), 0.78)
    for st_f in (299, S[3], S[5], S[6], S[7], 933, 1195, S[11] + 40, S[12] + 22, S[13]):
        sfx("stamp", st_f, 0.95)
    for ty_f in (S[2], S[4], S[9], S[10]):
        sfx("type", ty_f, 0.65)
    for ti_f in (S[1], S[5] + 42, 707, 1103):
        sfx("tick", ti_f, 0.55)

    # Dead-air punchline drops!
    mstop(S[7] - 2, S[7] + 24)        # All over a potato patch.
    mstop(S[11] + 24, S[12] + 34)     # Zero. ... Pig deaths? One.


def frame(f):
    S = STARTS
    cv = np.empty((H, W, 3), np.float32)

    # 1. 0:00..0:03.5 — STUN HOOK POSTER ("PIG WAR")
    if f < S[1]:
        hfx.draw_poster(cv, f, 0, "1859 · REAL HISTORY", "PIG WAR",
                        subline="America vs. the British Empire", prop_img=PROPS["pig"], seed=1)

    # 2. 0:03.5..0:05.4 — DATE CARD ("JUNE 15, 1859")
    elif f < S[2]:
        hfx.draw_graphite_card(cv, f, S[1], _tw("JUNE FIFTEENTH", S[1], 3),
                               big_stat="1859", subtitle="San Juan Island · Pacific NW", seed=2)

    # 3. 0:05.4..0:09.2 — INTERACTIVE MAP: SAN JUAN BETWEEN WA & CANADA
    elif f < 276:
        cam = _cam_at(f)
        prog = min(1.0, (f - S[2]) / 26.0)
        _draw_map(cv, f, cam, sj_paint=prog, nb_paint=0.45)
        imap.spotlight_focus(cv, SJ_CENTER[0], SJ_CENTER[1], cam, atlas.M, rx=340, ry=380, strength=0.30)
        imap.trace_outline(cv, SJ_POLY, cam, atlas.M, prog, close=True, width=8, glow_w=20, f=f)
        imap.radar_ping(cv, SJ_CENTER[0], SJ_CENTER[1], cam, atlas.M, f, label="SAN JUAN", sub="TINY ISLAND", offset=(0, -134))
        imap.radar_ping(cv, VICTORIA[0], VICTORIA[1], cam, atlas.M, f, label="CANADA", offset=(-105, -108))
        imap.radar_ping(cv, -122.42, 48.58, cam, atlas.M, f, label="WASHINGTON", offset=(-10, -76))
        _title_card_v(cv, "PACIFIC NORTHWEST", "Stuck Between Two Empires", f, S[2])

    # 4. 0:09.2..0:11.7 — ARCHIVAL 1859 BELLE VUE SHEEP FARM PHOTO CARD
    elif f < S[3]:
        hfx.draw_poster(cv, f, 276, "BELLE VUE FARM · 1859", "SHOT!",
                        subline="a pig eating an American's potatoes",
                        photo_file="photos_pigwar/sheep_farm.jpg", photo_cap="Belle Vue Sheep Farm (PD)", seed=4)

    # 5. 0:11.7..0:12.8 — STUDIO HOST REACTION ("JUST ONE PROBLEM.")
    elif f < S[4]:
        hfx.host_scene(cv, f, S[3], vo_start=VO_START, label_tag="UH OH...", bg_word="PROBLEM",
                       mood="shock", seed=5)

    # 6. 0:12.8..0:16.5 — INTERACTIVE MAP: BOTH EMPIRES CLAIM IT (HARO VS ROSARIO STRAIT)
    elif f < S[5]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, sj_paint=1.0, nb_paint=0.55)
        imap.trace_outline(cv, SJ_POLY, cam, atlas.M, 1.0, close=True, width=7, glow_w=16, f=f)
        imap.trace_outline(cv, HARO_LL, cam, atlas.M, (f - S[4]) / 26.0, close=False, width=6, glow_w=14, f=f)
        imap.trace_outline(cv, ROSARIO_LL, cam, atlas.M, (f - S[4] - 12) / 26.0, close=False, width=6, glow_w=14, f=f)
        imap.tactical_arrow(cv, CANADA_PT, SJ_CENTER, cam, atlas.M, (f - S[4]) / 28.0, label="BRITISH", bend=-80)
        imap.tactical_arrow(cv, WASH_PT, SJ_CENTER, cam, atlas.M, (f - S[4] - 10) / 28.0, label="U.S.A.", bend=80)
        imap.hand_circle(cv, SJ_CENTER[0], SJ_CENTER[1], cam, atlas.M, 108, 132, (f - S[4] - 16) / 18.0, f)
        _title_card_v(cv, "DISPUTED BORDER", "Two Straits · One Island", f, S[4])
        if f >= S[4] + 40:
            hfx.draw_pip_host(cv, f, S[4] + 40, vo_start=VO_START, side="left", mood="shock", note="BOTH CLAIM!")

    # 7. 0:16.5..0:19.2 — GRAPHITE COUNT-UP: 461 US TROOPS
    elif f < 576:
        hfx.draw_graphite_card(cv, f, S[5], _tw("AMERICAN SOLDIERS", S[5], 3),
                               count_to=461, subtitle="Capt. George Pickett lands", seed=6)
        place(cv, PROPS["cannon"], (W - 30) // 2, 1015, math.sin(f / 20.0) * 1.8, 0.85)

    # 8. 0:19.2..0:21.8 — SHARP ARCHIVAL PHOTO: AMERICAN CAMP
    elif f < S[6]:
        hfx.draw_ken_burns_photo(cv, f, 576, S[6] - 576, "photos_pigwar/american_camp.jpg",
                                 badge="AMERICAN CAMP · SOUTH END", headline="14 CANNONS AIMED",
                                 marker_note="straight at the water", zoom_dir=1, seed=7)

    # 9. 0:21.8..0:25.8 — STACKED 9:16 VS SPLIT: US VS ROYAL NAVY
    elif f < S[7]:
        hfx.draw_vs_split(cv, f, S[6], "AMERICA", "461", "14 cannons · south end",
                          "BRITAIN", "2,000+", "5 warships · 70 cannons",
                          left_img=PROPS["cannon"], right_img=PROPS["warship"], seed=8)

    # 10. 0:25.8..0:27.0 — PUNCHLINE POSTER: "ALL OVER A POTATO PATCH."
    elif f < S[8]:
        hfx.draw_poster(cv, f, S[7], "SERIOUSLY?", "POTATO",
                        subline="all over a vegetable patch", prop_img=PROPS["potato"], seed=9)

    # 11. 0:27.0..0:31.1 — STUDIO HOST ("ADMIRAL REFUSED TO FIRE")
    elif f < 933:
        hfx.host_scene(cv, f, S[8], vo_start=VO_START, label_tag="ADMIRAL BAYNES", bg_word="NOPE!",
                       mood="laugh", host_scale=0.88, seed=10)

    # 12. 0:31.1..0:33.8 — AMETHYST QUOTE POSTER ("SQUABBLE ABOUT A PIG")
    elif f < S[9]:
        hfx.draw_poster(cv, f, 933, "ROYAL NAVY ORDER", "NO WAR",
                        subline="\"a squabble about a pig\"", prop_img=PROPS["refused"], seed=11)

    # 13. 0:33.8..0:36.8 — INTERACTIVE MAP: OPPOSITE ENDS FOR 12 YEARS
    elif f < 1103:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, sj_paint=1.0, nb_paint=0.35)
        imap.spotlight_focus(cv, SJ_CENTER[0], SJ_CENTER[1], cam, atlas.M, rx=390, ry=470, strength=0.30)
        imap.trace_outline(cv, SJ_POLY, cam, atlas.M, 1.0, close=True, width=8, glow_w=18, f=f)
        imap.radar_ping(cv, ENG_CAMP[0], ENG_CAMP[1], cam, atlas.M, f, label="ENGLISH CAMP", sub="NORTH END", offset=(-8, -134))
        imap.radar_ping(cv, USA_CAMP[0], USA_CAMP[1], cam, atlas.M, f, label="AMERICAN CAMP", sub="SOUTH END", offset=(135, -36))
        imap.tactical_arrow(cv, ENG_CAMP, USA_CAMP, cam, atlas.M, (f - S[9]) / 26.0, label="12 YEARS", bend=-170)
        _title_card_v(cv, "JOINT OCCUPATION", "Camping on Opposite Ends", f, S[9])

    # 14. 0:36.8..0:37.7 — SHARP ARCHIVAL PHOTO: ENGLISH CAMP
    elif f < S[10]:
        hfx.draw_ken_burns_photo(cv, f, 1103, S[10] - 1103, "photos_pigwar/english_camp.jpg",
                                 badge="ENGLISH CAMP · 1859-1872", headline="12 YEAR STANDOFF",
                                 marker_note="zero shots fired!", zoom_dir=1, seed=12)

    # 15. 0:37.7..0:39.8 — SUPER-SHARP 1872 EVACUATION PHOTO: KAISER WILHELM I
    elif f < 1195:
        hfx.draw_ken_burns_photo(cv, f, S[10], 1195 - S[10], "photos_pigwar/evacuate_1872.jpg",
                                 badge="OCT 21, 1872 · GERMANY DECIDES", headline="KAISER WILHELM I",
                                 marker_note="picks America!", zoom_dir=-1, seed=13)

    # 16. 0:39.8..0:43.9 — INTERACTIVE MAP: FINAL HARO STRAIT BORDER -> U.S.A.!
    elif f < S[11]:
        cam = _cam_at(f)
        _draw_map(cv, f, cam, sj_paint=1.0, nb_paint=0.35)
        imap.trace_outline(cv, SJ_POLY, cam, atlas.M, 1.0, close=True, width=8, glow_w=18, f=f)
        imap.trace_outline(cv, HARO_LL, cam, atlas.M, min(1.0, (f - 1195) / 22.0), close=False, width=8, glow_w=20, f=f)
        imap.radar_ping(cv, SJ_CENTER[0], SJ_CENTER[1], cam, atlas.M, f, label="U.S.A. WINS", sub="1872 FINAL BORDER", offset=(0, -130))
        _title_card_v(cv, "BORDER SETTLED", "Haro Strait · San Juan = US", f, 1195)

    # 17. 0:43.9..0:47.2 — THE SCOREBOARD (0 HUMAN DEATHS VS 1 PIG)
    elif f < S[13]:
        hfx.draw_vs_split(cv, f, S[11], "HUMAN DEATHS", "0", "not one soldier hurt",
                          "PIG DEATHS", "1", "one hungry Berkshire pig",
                          right_img=PROPS["pig_sm"], seed=14)

    # 18. 0:47.2..DUR — MANDATORY END SUBSCRIBE CTA!
    else:
        hfx.host_scene(cv, f, S[13], vo_start=VO_START, label_tag="MAPBYTREY", bg_word="MORE?",
                       mood="laugh", host_scale=0.92, seed=15)
        _subscribe_pill(cv, f, S[13])

    for wb in WHITE_BLOOMS:
        hfx.apply_white_bloom(cv, f, wb, half_dur=4)

    hfx.draw_interactive_caption(cv, f, CAP_CHUNKS, y_base=1385)
    cv *= SPECKS[(f // 6) % len(SPECKS)][..., None]
    return np.clip(cv, 0, 255).astype(np.uint8)
