"""The Great Emu War (1932) — Viral High-Retention Remake (4:07, 1920x1080@30fps).
Built from scratch following viral-longform-storytelling + pixeledits (Amethyst + Graphite):
- Verified Australia atlas (meta.json cache-safe — impossible to show USA/Bolivia!)
- 100% exact faster-whisper word alignment (timing.json, 74 beats)
- 4-mood lip-synced MapByTrey explorer host (idle/talk/shock/laugh) in studio + PiP reactions
- Full-screen Ken Burns animated 1932 public-domain archival photos
- Amethyst dashed-grid motion posters + white-bloom chapter cuts
- Graphite 4x4 stat cards + animated count-ups + split-screen VS showdowns
- Interactive word-by-word kinetic captions with active yellow highlight box."""
import os, math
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


# ------------------------------------------------------------------ Australia Camera
def C(lon, lat, z, ang=0.0):
    x, y = atlas.M(lon, lat)
    return (x, y, z, ang)


AUS_WIDE = C(133.5, -26.5, 0.50, 0.0)
AUS_TILT = C(133.5, -26.5, 0.55, -3.5)
WA_WIDE = C(121.5, -27.5, 0.78, 2.5)
CAMPION_Z = C(118.4, -31.0, 1.38, -4.0)
CAMPION_PUNCH = C(118.4, -31.0, 1.62, 4.5)
PERTH_CAMP = C(117.1, -31.4, 1.18, 0.0)
CROSS_AUS = C(134.0, -32.2, 0.62, 0.0)
CANB_Z = C(149.1, -35.0, 1.30, 3.0)


def _build_camera():
    S = STARTS
    return [
        (0, C(133.5, -26.5, 0.48, 0.0)),
        (S[2], AUS_TILT),
        (S[9], WA_WIDE),
        (S[10] + 15, CAMPION_Z),
        (S[18], PERTH_CAMP),
        (S[22], CROSS_AUS),
        (S[22] + 35, CANB_Z),
        (S[28], CAMPION_Z),
        (S[31], CAMPION_PUNCH),
        (S[49], CANB_Z),
        (S[54], CAMPION_Z),
        (S[62], WA_WIDE),
        (S[66], AUS_WIDE),
        (DUR, C(133.5, -26.5, 0.45, 0.0)),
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
    mip_i = 0 if z >= 0.95 else (1 if z >= 0.48 else 2)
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


def _draw_arc(cv, p0_ll, p1_ll, cam, prog, label="", bend=-95):
    if prog <= 0.01:
        return
    x0, y0 = _w2s(p0_ll[0], p0_ll[1], cam)
    x1, y1 = _w2s(p1_ll[0], p1_ll[1], cam)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + bend
    n = 48
    kmax = max(2, int(n * min(1.0, prog)))
    pts = [((1 - i / (n - 1)) ** 2 * x0 + 2 * (1 - i / (n - 1)) * (i / (n - 1)) * mx + (i / (n - 1)) ** 2 * x1,
            (1 - i / (n - 1)) ** 2 * y0 + 2 * (1 - i / (n - 1)) * (i / (n - 1)) * my + (i / (n - 1)) ** 2 * y1)
           for i in range(kmax)]
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=(29, 28, 32), width=6)
    if len(pts) >= 2:
        tx, ty = pts[-1]
        d.ellipse([tx - 10, ty - 10, tx + 10, ty + 10], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    if label and prog > 0.45:
        fl = font("elite", 28)
        tw = int(fl.getlength(label))
        lx, ly = int(mx - tw / 2), int(my - 48)
        d.rectangle([lx - 12, ly - 6, lx + tw + 12, ly + 34], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
        d.text((lx, ly), label, font=fl, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _draw_x(cv, lon, lat, cam, prog, size=50):
    if prog <= 0:
        return
    x, y = _w2s(lon, lat, cam)
    s = size * min(1.0, prog * 1.4)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.line([(x - s, y - s), (x + s, y + s)], fill=(29, 28, 32), width=13)
    d.line([(x + s, y - s), (x - s, y + s)], fill=(29, 28, 32), width=13)
    cv[:] = np.array(pil, np.float32)


def _title_card(cv, fig_tag, headline, f, t0):
    t = max(0, f - t0)
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    x0, y0, cw, ch = 56, 48, 570, 118
    d.rectangle([x0 + 6, y0 + 7, x0 + cw + 6, y0 + ch + 7], fill=(168, 160, 146))
    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(241, 237, 228), outline=(29, 28, 32), width=4)
    ft = font("elite", 22)
    tw = int(ft.getlength(fig_tag))
    d.rectangle([x0 + 18, y0 - 16, x0 + 18 + tw + 24, y0 + 16], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
    d.text((x0 + 30, y0 - 11), fig_tag, font=ft, fill=(29, 28, 32))
    fh = font("serif", 42)
    n = max(1, int(t * 1.5))
    d.text((x0 + 22, y0 + 38), headline[:n], font=fh, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def _pin_prop(cv, img, lon, lat, cam, ox=0, oy=0, ang=0.0, sc=1.0, f=0, key="p"):
    x, y = _w2s(lon, lat, cam)
    bx, by, br = boil((key,), f, 1.4)
    place(cv, img, x + ox + bx, y + oy + by, ang + br, sc)


def _tw(text, t0, step=4):
    return [(w, t0 + i * step) for i, w in enumerate(text.split())]


# ------------------------------------------------------------------ Setup
def setup():
    global MIPS, YA, YS, LA, LS, PAPER, SPECKS, CAM_KEYS, CAP_CHUNKS, PROPS, WHITE_BLOOMS, SHAKES
    if MIPS is not None:
        return
    MIPS, YA, YS, LA, LS = atlas.build()
    PAPER = make_paper()
    SPECKS = [make_specks(10 + i) for i in range(4)]
    CAM_KEYS = _build_camera()
    CAP_CHUNKS = hfx.build_caption_chunks(base.WORDS, vo_start=VO_START, max_words=4)

    PROPS = {
        "emu_l": ep.emu_bird(0.92, flip=False),
        "emu_r": ep.emu_bird(0.84, flip=True),
        "emu_sm": ep.emu_bird(0.55, flip=False),
        "ammo": ep.ammo_crate(0.96),
        "bounty": ep.bounty_stamp("BOUNTY PAID"),
        "photo_gun": hfx.photo_card("lewis_gun_crew.jpg", target_w=520, caption="Nov 1932 · Lewis Gun Crew", seed=1),
        "photo_emus": hfx.photo_card("emus_drinking.jpg", target_w=520, caption="Emus at Watering Hole, 1932", seed=3),
        "photo_soldiers": hfx.photo_card("soldiers_resting.jpg", target_w=520, caption="Campion Outback, 1932", seed=4),
        "photo_damage": hfx.photo_card("emu_damage.jpg", target_w=520, caption="Trampled Wheat Fields, WA", seed=5),
        "photo_owen": hfx.photo_card("ray_owen_emu.jpg", target_w=520, caption="Outback Truck & Emu, 1932", seed=6),
    }

    S = STARTS
    # Amethyst white-bloom chapter cuts
    WHITE_BLOOMS = [S[3], S[9], S[19], S[28], S[41], S[49], S[54], S[65], S[70]]

    # Impact camera shakes on punchlines & shocks
    SHAKES = [
        (S[0], 8, 12),
        (S[36], 10, 15),
        (S[39], 12, 16),
        (S[46], 10, 14),
        (S[53], 10, 13),
        (S[58], 10, 15),
        (S[67], 12, 16),
    ]

    SFX.clear()
    MUSIC_STOPS.clear()
    sfx("stamp", S[0], 0.95)
    sfx("slap", S[1], 0.85)
    sfx("slap", S[2], 0.85)
    for wb in WHITE_BLOOMS:
        sfx("whoosh", max(0, wb - 3), 0.78)
    for hi in (5, 7, 13, 18, 21, 26, 32, 42, 47, 51, 59, 64, 70):
        sfx("tick", S[hi], 0.55)
    for st_i in (14, 24, 36, 39, 46, 52, 56, 58, 60, 67, 73):
        sfx("stamp", S[st_i], 1.00)
    for ty_i in (9, 28, 49, 54, 66):
        sfx("type", S[ty_i], 0.65)

    # Dead-air punchline music dropouts!
    mstop(S[37] - 4, S[39] + 18)     # Silence... Twelve.
    mstop(S[59] - 4, S[60] + 14)     # Do the math... Ten bullets per emu.
    mstop(S[67] - 6, S[67] + 18)     # 57,034 emu bounties!


# ------------------------------------------------------------------ Per-Frame Renderer (Every Beat Dynamic!)
def frame(f):
    S = STARTS
    cv = np.empty((H, W, 3), np.float32)

    # ================= COLD OPEN (0..8): 70%@30s HOOK =================
    if f < S[1]:
        # L00: "Ten thousand bullets." -> Graphite live count-up 0 -> 10,000!
        hfx.draw_graphite_card(cv, f, S[0], _tw("TEN THOUSAND BULLETS", S[0], 3),
                               count_to=10000, subtitle="issued to fight birds", seed=1)
    elif f < S[2]:
        # L01: "Two military machine guns." -> Real archival Lewis gun Ken Burns!
        hfx.draw_ken_burns_photo(cv, f, S[1], S[2] - S[1], "lewis_gun.jpg",
                                 badge="2 LEWIS MACHINE GUNS", headline="ACTUAL ARMY ARTILLERY",
                                 marker_note="not a joke.", zoom_dir=1, seed=2)
    elif f < S[3]:
        # L02: "And an entire modern army... outsmarted by birds..." -> Australia map + emus + PiP shocked host!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=min(1.0, (f - S[2]) / 16.0), wa_paint=0.0)
        _title_card(cv, "AUSTRALIA · 1932", "Army vs. 20,000 Birds", f, S[2])
        _pin_prop(cv, PROPS["emu_l"], 127.0, -24.5, cam, ox=0, oy=-35, sc=0.92, f=f, key="h_e1")
        _pin_prop(cv, PROPS["emu_r"], 138.0, -28.0, cam, ox=30, oy=15, sc=0.78, f=f, key="h_e2")
        hfx.draw_pip_host(cv, f, S[2] + 8, vo_start=VO_START, side="right", mood="shock", note="SERIOUSLY?!")
    elif f < S[5]:
        # L03-L04: "Yes, you're looking at a real photograph from November 1932." -> Instant Proof!
        hfx.draw_ken_burns_photo(cv, f, S[3], S[5] - S[3], "lewis_gun_crew.jpg",
                                 badge="REAL PHOTO · NOV 1932", headline="AUSTRALIAN ARTILLERY IN WA",
                                 marker_note="yes, really.", zoom_dir=1, seed=3)
    elif f < S[7]:
        # L05-L06: "Now, you've probably seen the Emu War joke online..." -> Laughing Studio Host!
        hfx.host_scene(cv, f, S[5], vo_start=VO_START, label_tag="THE MEME", bg_word="MEME?",
                       side_note="YOU'VE SEEN\nTHE JOKE...", mood="laugh", host_cx=860, seed=5)
    elif f < S[9]:
        # L07-L08: "Wait until you see the buried receipt from two years later..." -> Macro Loop Studio Host!
        hfx.host_scene(cv, f, S[7], vo_start=VO_START, label_tag="OPEN LOOP · 1934", bg_word="RECEIPT",
                       side_note="WAIT FOR\n1934...", mood="auto", host_cx=960, seed=7)

    # ================= CH 1: SETUP & POLITICS (9..27) =================
    elif f < S[11]:
        # L09-L10: Western Australia map zooms into Campion!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.82, wa_paint=min(1.0, (f - S[9]) / 20.0))
        _title_card(cv, "FIG. 01 · CAMPION, WA", "Great Depression Outback", f, S[9])
        if f >= S[10]:
            hfx.draw_pip_host(cv, f, S[10], vo_start=VO_START, side="right", mood="auto", note="WWI VETERANS")
    elif f < S[13]:
        # L11-L12: "Wheat prices had crashed. Everyone was broke." -> Real 1932 farmland photo!
        hfx.draw_ken_burns_photo(cv, f, S[11], S[13] - S[11], "emu_damage.jpg",
                                 badge="GREAT DEPRESSION · 1932", headline="WHEAT CRASHED · BROKE",
                                 marker_note="zero margin", zoom_dir=-1, seed=11)
    elif f < S[16]:
        # L13-L15: "20,000 giant flightless birds..." -> Amethyst poster + real emu flock photo!
        hfx.draw_poster(cv, f, S[13], "20,000 BIRDS ARRIVE", "SWARM",
                        subline="fences flattened · crops shredded",
                        photo_file="emus_drinking.jpg", photo_cap="Wild Emus, Campion WA 1932", seed=13)
    elif f < S[17]:
        # L16: "let swarms of rabbits pour right in behind them" -> Campion map X-marks!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.85, wa_paint=1.0)
        _title_card(cv, "CHAIN REACTION", "Broken Fences = Rabbits", f, S[16])
        _draw_x(cv, 118.42, -31.02, cam, (f - S[16]) / 10.0, size=54)
        _pin_prop(cv, PROPS["emu_sm"], 119.3, -30.5, cam, ox=25, oy=-35, sc=0.90, f=f, key="rab_e")
    elif f < S[19]:
        # L17-L18: Map dashed arc Campion -> Perth (264 km)!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.80, wa_paint=1.0)
        _draw_arc(cv, (118.42, -31.02), (115.86, -31.95), cam, (f - S[17]) / 24.0, label="264 KM TO PERTH", bend=-105)
        _title_card(cv, "DESPERATE TRIP", "Farmers Beg For Help", f, S[17])
    elif f < S[22]:
        # L19-L21: "politics turned a crisis into a circus. Sir George Pearce said yes. Why?" -> Host studio!
        hfx.host_scene(cv, f, S[19], vo_start=VO_START, label_tag="DEFENCE MINISTER", bg_word="WHY?",
                       side_note="HE ACTUALLY\nSAID YES!", mood="shock" if f >= S[21] else "auto", host_cx=860, seed=19)
    elif f < S[23]:
        # L22: "nearly 3,000 km away in Canberra, politicians smelled free publicity" -> Cross-Australia map arc!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.88, wa_paint=1.0)
        _draw_arc(cv, (118.42, -31.02), (149.13, -35.28), cam, (f - S[22]) / 32.0, label="2,886 KM TO CANBERRA", bend=-125)
        _title_card(cv, "CANBERRA POLITICS", "Smelling Free Publicity", f, S[22])
    elif f < S[25]:
        # L23-L24: "broke farmers had to pay for food, beds, and every single bullet." -> Graphite Receipt Card!
        hfx.draw_graphite_card(cv, f, S[23], _tw("PEARCE'S PETTY CONDITION", S[23]),
                               hero_img=PROPS["ammo"], subtitle="broke farmers paid for food, beds & bullets", seed=23)
    elif f < S[28]:
        # L25-L27: "sent a newsreel filmmaker along... camera crew to a pest control job" -> Real 1932 soldiers photo + PiP Laugh!
        hfx.draw_ken_burns_photo(cv, f, S[25], S[28] - S[25], "soldiers_resting.jpg",
                                 badge="NEWSREEL CAMERAMAN INCLUDED", headline="A CAMERA CREW FOR BIRDS",
                                 marker_note="elite PR move", zoom_dir=1, seed=25)
        if f >= S[26]:
            hfx.draw_pip_host(cv, f, S[26], vo_start=VO_START, side="right", mood="laugh", note="CAMERA CREW?!")

    # ================= CH 2: ROUND 1 — DAM AMBUSH & TRUCK CRASH (28..48) =================
    elif f < S[30]:
        # L28-L29: Nov 2, 1932 Major Meredith arrives -> Amethyst Poster!
        hfx.draw_poster(cv, f, S[28], "NOV 2, 1932 · CAMPION", "ROUND 1",
                        subline="Major Meredith + 2 Lewis guns", photo_file="lewis_gun_crew.jpg",
                        photo_cap="Royal Australian Artillery, Nov 1932", seed=28)
    elif f < S[32]:
        # L30-L31: "emus turned into tactical geniuses... split into tiny squads" -> Animated scattering emus on Campion map!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.80, wa_paint=1.0)
        _title_card(cv, "FIG. 02 · TACTICS", "Highway-Speed Squads", f, S[30])
        dt = (f - S[30]) * 2.6
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(-dt * 1.1), oy=int(-dt * 0.55), sc=0.88, f=f, key="sq1")
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(dt * 1.2), oy=int(-dt * 0.35), sc=0.82, f=f, key="sq2")
        _pin_prop(cv, PROPS["emu_sm"], 118.42, -31.02, cam, ox=int(dt * 0.6), oy=int(dt * 0.75), sc=0.85, f=f, key="sq3")
    elif f < S[36]:
        # L32-L35: "near a local dam... 1,000 emus... held their breath... pulled the trigger" -> Real watering-hole photo Ken Burns!
        hfx.draw_ken_burns_photo(cv, f, S[32], S[36] - S[32], "emus_drinking.jpg",
                                 badge="NOV 4 · THE DAM AMBUSH", headline="1,000 BIRDS IN RANGE",
                                 marker_note="point-blank...", zoom_dir=1, seed=32)
    elif f < S[38]:
        # L36-L37: "And the Lewis gun jammed. Silence." -> Graphite Impact Card!
        hfx.draw_graphite_card(cv, f, S[36], _tw("THEY PULLED THE TRIGGER...", S[36], 3),
                               big_stat="JAMMED!", subtitle="dead silence in the Outback", seed=36)
    elif f < S[41]:
        # L38-L40: "Total birds down? Twelve. Out of a thousand." -> MASSIVE 12 + Shocked Host!
        if f < S[39]:
            hfx.host_scene(cv, f, S[38], vo_start=VO_START, label_tag="BODY COUNT?", bg_word="HOW MANY?",
                           mood="auto", host_cx=960, seed=38)
        else:
            hfx.draw_graphite_card(cv, f, S[39], _tw("TOTAL BIRDS DOWN", S[39], 3),
                                   big_stat="12", subtitle="out of 1,000 birds", seed=39)
            hfx.draw_pip_host(cv, f, S[39], vo_start=VO_START, side="right", mood="shock", note="TWELVE?!")
    elif f < S[43]:
        # L41-L42: "You'd think that was rock bottom. It gets stupider." -> Re-hook Studio Host!
        hfx.host_scene(cv, f, S[41], vo_start=VO_START, label_tag="WAIT FOR IT", bg_word="STUPIDER",
                       side_note="ROCK BOTTOM?\nNOPE.", mood="laugh", host_cx=860, seed=41)
    elif f < S[47]:
        # L43-L46: "bolted a machine gun onto a truck... emu tangled in steering gear -> fence!" -> Real Outback car photo!
        hfx.draw_ken_burns_photo(cv, f, S[43], S[47] - S[43], "ray_owen_emu.jpg",
                                 badge="THE GUN-TRUCK CHASE", headline="CRASHED INTO A FENCE",
                                 marker_note="zero shock absorbers", zoom_dir=1, seed=43)
        if f >= S[46]:
            hfx.draw_pip_host(cv, f, S[46], vo_start=VO_START, side="left", mood="laugh", note="STEERING GEAR?!")
    elif f < S[49]:
        # L47-L48: "Meredith wrote... invulnerability of tanks" -> Amethyst Quote Poster!
        hfx.draw_poster(cv, f, S[47], "MAJOR MEREDITH'S REPORT", "TANKS",
                        subline='"the invulnerability of tanks"', prop_img=PROPS["emu_l"], seed=47)

    # ================= CH 3: MOCKERY & ROUND 2 MATH (49..64) =================
    elif f < S[52]:
        # L49-L51: "Back in Canberra... Newspapers dubbed it the Emu War... Parliament laughed" -> Canberra map + photo + Laughing Host!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.84, wa_paint=0.60)
        _title_card(cv, "CANBERRA · PARLIAMENT", '"Give the Birds Medals?"', f, S[49])
        place(cv, PROPS["photo_soldiers"], 1360, 440, -2.5, 0.85)
        if f >= S[51]:
            hfx.draw_pip_host(cv, f, S[51], vo_start=VO_START, side="left", mood="laugh", note="WAR MEDALS?!")
    elif f < S[54]:
        # L52-L53: "Nov 8... yanked the troops out. Round one: birds one, humans zero." -> VS Split Card!
        hfx.draw_vs_split(cv, f, S[52], "AUSTRALIAN ARMY", "0", "pulled out after 6 days",
                          "FLIGHTLESS BIRDS", "1", "undefeated in Round 1",
                          left_img=PROPS["ammo"], right_img=PROPS["emu_l"], seed=52)
    elif f < S[56]:
        # L54-L55: "five days later, Meredith marched right back out for round two" -> Amethyst Poster!
        hfx.draw_poster(cv, f, S[54], "NOV 13, 1932 · REMATCH", "ROUND 2",
                        subline="burning the whole ammo crate", photo_file="lewis_gun.jpg",
                        photo_cap="Lewis Machine Gun (Archival)", seed=54)
    elif f < S[58]:
        # L56-L57: "9,860 bullets. And his official confirmed kill count?" -> Count-up 9,860!
        hfx.draw_graphite_card(cv, f, S[56], _tw("TOTAL ROUNDS FIRED", S[56], 3),
                               count_to=9860, subtitle="out of 10,000 issued", seed=56)
    elif f < S[61]:
        # L58-L60: "986 birds. Do the math with me. Ten machine-gun bullets for every single emu."
        if f < S[59]:
            hfx.draw_graphite_card(cv, f, S[58], _tw("CONFIRMED KILL COUNT", S[58], 3),
                                   big_stat="986", subtitle="birds confirmed down", seed=58)
        else:
            hfx.host_scene(cv, f, S[59], vo_start=VO_START, label_tag="THE REAL MATH", bg_word="10 : 1",
                           side_note="10 BULLETS\nPER BIRD!", mood="shock", host_cx=860, seed=59)
    elif f < S[62]:
        # L61: "another 2,500 died later from wounds... historians squint hard"
        hfx.draw_graphite_card(cv, f, S[61], _tw("UNCONFIRMED ESTIMATE", S[61], 3),
                               big_stat="+2,500?", subtitle="historians still squint hard at that", seed=61)
    elif f < S[65]:
        # L62-L64: "Dec 10, 1932... Dominic Serventy... guerrilla tactics" -> WA Map + Archival Photo!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.82, wa_paint=1.0)
        _title_card(cv, "DEC 10, 1932 · RETREAT", '"Guerrilla Tactics" Win', f, S[62])
        _pin_prop(cv, PROPS["emu_l"], 122.0, -27.0, cam, ox=0, oy=-35, sc=0.92, f=f, key="dec_e")
        place(cv, PROPS["photo_owen"], 1440, 440, 2.5, 0.85)

    # ================= CH 4: 1934 BURIED RECEIPT & HIGH-NOTE OUTRO (65..73) =================
    elif f < S[67]:
        # L65-L66: "Now remember that receipt I promised you? 1934 local bounty system!" -> Studio Host + Bounty Stamp!
        if f < S[66]:
            hfx.host_scene(cv, f, S[65], vo_start=VO_START, label_tag="THE BURIED RECEIPT", bg_word="1934",
                           side_note="CLOSING\nTHE LOOP", mood="auto", host_cx=920, seed=65)
        else:
            cam = _cam_at(f)
            _draw_map(cv, f, cam, aus_paint=0.88, wa_paint=1.0)
            _title_card(cv, "1934 · PLOT TWIST", "Local Bounty System", f, S[66])
            place(cv, PROPS["bounty"], 1140, 430, -6.0, 1.25)
    elif f < S[70]:
        # L67-L69: "57,034 emu bounties! 60x the army's score!" -> Count-up 57,034 -> Split VS Army vs Locals!
        if f < S[68]:
            hfx.draw_graphite_card(cv, f, S[67], _tw("6 MONTHS · 1934 BOUNTIES", S[67], 3),
                                   count_to=57034, subtitle="claimed by ordinary local farmers", seed=67)
            hfx.draw_pip_host(cv, f, S[67] + 6, vo_start=VO_START, side="right", mood="shock", note="57,034?!")
        else:
            hfx.draw_vs_split(cv, f, S[68], "ARMY (1932)", "986", "machine guns + film crew",
                              "LOCALS (1934)", "57,034", "zero machine guns needed",
                              left_img=PROPS["ammo"], right_img=PROPS["bounty"], seed=68)
    elif f < S[73]:
        # L70-L72: "So here's the real question for you..." -> Expressive Host Debate Close!
        hfx.host_scene(cv, f, S[70], vo_start=VO_START, label_tag="YOUR VERDICT", bg_word="WHO LOST?",
                       side_note="COMMENT\nYOUR TAKE!", mood="laugh" if f >= S[72] else "auto", host_cx=860, seed=70)
    else:
        # L73 + Hold: "Either way, the emus still hold an undefeated record against the Australian Army." -> Final Australia Map Payoff!
        cam = _cam_at(f)
        _draw_map(cv, f, cam, aus_paint=0.92, wa_paint=1.0)
        _title_card(cv, "UNDEFEATED · 1932", "Emus: 1  ·  Army: 0", f, S[73])
        _pin_prop(cv, PROPS["emu_l"], 131.0, -25.5, cam, ox=0, oy=-35, sc=1.05, f=f, key="end_e")
        hfx.draw_pip_host(cv, f, S[73], vo_start=VO_START, side="right", mood="laugh", note="UNDEFEATED!")

    # Amethyst white-bloom chapter cuts
    for wb in WHITE_BLOOMS:
        hfx.apply_white_bloom(cv, f, wb, half_dur=4)

    # Interactive exact-Whisper word-by-word captions
    hfx.draw_interactive_caption(cv, f, CAP_CHUNKS, y_base=966)

    # Subtle paper dust specks
    cv *= SPECKS[(f // 6) % len(SPECKS)][..., None]
    return np.clip(cv, 0, 255).astype(np.uint8)
