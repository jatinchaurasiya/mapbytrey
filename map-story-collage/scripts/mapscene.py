"""Louisiana Purchase 1803 - map animation. One engraved map, keyframed camera, collage pieces pinned to places.
Adapted from the Alaska example structure (SKILL.md): same engine helpers, new story lines, camera and elements.
Script lines (script.txt, TTS voice): why France sold half a continent for pocket change -> 1803 purchase ->
Napoleon needed cash, could not defend it -> Paris signing -> $15,000,000 / about 3 cents an acre ->
constitutional critics -> New Orleans flag transfer -> St. Louis 1804 -> Louisiana state 1812 -> pocket-change payoff."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base     # timing, cue(), pieces, cards, sfx helpers

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
SFX = []


def sfx(name, at, vol=1.0): SFX.append((name, int(at), vol))


A = atlas
MIPS = YA = YS = None
PAPER = SPECKS = None
P = base.P

# places
PAR = (2.35, 48.85); LON = (-0.13, 51.5); WAS = (-77.04, 38.9); NO = (-90.07, 29.95); STL = (-90.20, 38.63)
LAC = (-98, 39)

# ------------------------------------------------------------------ camera
def C(lon, lat, z):
    x, y = A.M(lon, lat); return (x, y, z)


WIDE = C(180, 42, 0.17); WIDE2 = C(180, 42, 0.185)
PARIS = C(2.35, 48.85, 1.35); FRANCE = C(8, 48, 0.6); ATL = C(-40, 42, 0.35); ATL2 = C(-20, 44, 0.32)
EY = C(0, 42, 0.5); MIDW = C(-50, 41, 0.42); WASH = C(-77, 39, 1.3); MIDNO = C(-84, 35, 0.62)
NOZ = C(-90, 31, 1.15); STZ = C(-90.2, 38.6, 0.95); NOZ2 = C(-90, 31, 0.95)
LA0 = C(-98, 38, 0.62); LA1 = C(-98, 39, 0.72)

KEYS = [(0, LA0), (STARTS[1] + 4, LA1), (STARTS[1] + 40, WIDE), (STARTS[2], WIDE), (STARTS[2] + 20, FRANCE),
        (STARTS[3], FRANCE), (STARTS[3] + 20, ATL), (STARTS[4], ATL), (cue(4, "defend", 8), ATL2),
        (STARTS[5], PARIS), (STARTS[6], EY), (STARTS[7], ATL), (STARTS[7] + 16, MIDW),
        (STARTS[8], WASH), (cue(8, "constitution", 10), MIDNO), (STARTS[9], NOZ),
        (STARTS[10], STZ), (STARTS[11], NOZ2), (STARTS[11] + 20, WIDE), (STARTS[12], WIDE), (DUR, WIDE2)]


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
    return KEYS[-1][1]


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat)
    return ((x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L; Az = z / sL
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    # Louisiana paints yellow, south -> north, on the word "Louisiana"
    t0 = cue(1, "louisiana", -4)
    if f >= t0:
        My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
        a = cv2.warpAffine(YA, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        if a.max() > 0:
            sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
            p = min(1, (f - t0) / 16)
            if p < 1:
                y_lo = A.M(-98, 29.0)[1]; y_hi = A.M(-98, 49.5)[1]; thr = y_lo + (y_hi - y_lo) * p
                ys = (np.arange(H, dtype=np.float32) - H / 2) / z + cy
                a = a * np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
            a = (a * 0.9)[..., None]
            col = YEL[None, None] / 255 * sh[..., None]
            cv[:] = cv * (1 - a) + cv * col * a


# ------------------------------------------------------------------ elements
def E(kind, at, **k):
    k.update(kind=kind, at=int(at)); return k


def anchor(el, c):
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]; return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9): return
    t = f - at; key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip"):
        x, y = anchor(el, c)
        if x < -500 or x > W + 500 or y < -500 or y > H + 500: return
        if k == "piece": img = P[el["name"]]["img"]
        elif k == "sheet": img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else: img = base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc)
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / (el["end"] - at)); pos, ang = bez_point(pts, min(1, p))
        img = P[el["name"]]["img"]
        place(cv, img, pos[0] + bx, pos[1] + by, el.get("ang", 0) + math.sin(t / 3) * 4, slap(t))
    elif k == "title":
        x, y = anchor(el, c); n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c); lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12); frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c); r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "splash" in el:
            x, y = anchor(el, c); st = []
            for a_ in (-150, -110, -70, -30):
                a = math.radians(a_); st.append(np.array([(x + math.cos(a) * 28, y + math.sin(a) * 22), (x + math.cos(a) * 52, y + math.sin(a) * 40)]))
        else:
            st = [spline(el["pts"], 20)]
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))


def card(b, lines, until, h=None, note=None, fig=None):
    """Title card, top-left: a beige sheet with typed serif lines."""
    s = STARTS[b]
    h = h or (90 + len(lines) * 78 + (100 if note else 0))
    els = [E("sheet", s, x=330, y=40 + h / 2, w=560, h=h, seed=80 + b, ang=-1.2, until=until),
           E("fig", s + 2, x=110, y=72, text=fig or f"FIG. {b + 1:02d}", until=until)]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=78, y=100 + i * 78, text=text, size=68, until=until))
    if note:
        els.append(E("note", note[1], x=90, y=100 + len(lines) * 78 + 4, text=note[0], size=74, ang=-3, until=until))
    return els


def build():
    global MIPS, YA, YS
    base.build_pieces()
    for name, pic, sc, kw in [("tsar_m", fg.king("smug"), 0.34, {}), ("tsar_sad_m", fg.king("sad"), 0.4, {}),
                              ("crown_m", fg.crown(), 0.5, {}), ("bag_m", fg.money_bag(), 0.55, {}),
                              ("treaty_m", fg.declaration(), 0.3, dict(ht=False, tint=CREAM)), ("treaty_xs", fg.declaration(), 0.17, dict(ht=False, tint=CREAM)),
                              ("quill_m", fg.quill(), 0.42, {}), ("clock_m", fg.clock(), 0.6, {}), ("coin_m", fg.coin(), 0.62, {}),
                              ("flag_up", fg.flag(), 0.42, {}), ("flag_down", fg.flag(True), 0.42, {})]:
        P[name] = base.piece_from(pic, sc, **kw)
    MIPS, YA, YS = atlas.build()
    els = []
    # ---- beat 0: why would France sell half a continent for pocket change
    e1 = STARTS[1]
    els += card(0, [("Why sell", 4), ("a continent?", cue(0, "continent", -4))], e1)
    els += [
        E("ink", cue(0, "continent", 6), pts=[(72, 250), (300, 245), (330, 252)], w=30, color=YEL, style="highlight", dur=8, until=e1),
        E("note", cue(0, "pocket", 2), ll=(-112, 44), text="pocket change?!", size=64, ang=-6, until=e1),
    ]
    # ---- beat 1: in 1803, America bought Louisiana (the territory paints yellow)
    e2 = STARTS[2]; s2 = STARTS[1]
    els += card(1, [("America buys", s2 + 6), ("Louisiana.", cue(1, "louisiana", -4))], e2)
    els += [
        E("ransom", cue(1, "1803", -4), ll=(-98, 34.5), text="1803", size=130, seed=5, every=4, until=e2 + 8),
        E("ink", cue(1, "louisiana", 6), circle=LAC, r=(150, 100), seed=3, w=5, dur=10, until=e2),
        E("fig", cue(1, "louisiana", 10), ll=LAC, dy=110, text="LOUISIANA TERRITORY", size=24, until=STARTS[3]),
        E("note", cue(1, "bought", 4), ll=(-112, 45), text="bought!", size=76, ang=-6, until=e2),
        E("ink", cue(1, "louisiana", 16), pts=[(72, 250), (300, 245), (330, 252)], w=30, color=YEL, style="highlight", dur=8, until=e2),
    ]
    # ---- beat 2: France owned a territory bigger than America, half a world away
    e3 = STARTS[3]; s3 = STARTS[2]
    arc = [PAR, (-25, 54), (-65, 52), (-95, 42), NO]
    els += card(2, [("Half a world", s3 + 6), ("away.", cue(2, "away", -4))], e3)
    els += [
        E("ink", cue(2, "france", 6), circle=PAR, r=(44, 34), seed=3, w=5, dur=10, until=STARTS[6]),
        E("fig", cue(2, "france", 10), ll=PAR, dx=40, dy=48, text="PARIS", size=22, until=STARTS[4]),
        E("piece", cue(2, "france", 2), name="tsar_m", ll=PAR, dx=170, dy=170, ang=-3, until=STARTS[6]),
        E("ink", cue(2, "half", -4), path=arc, dashed=True, w=5, dur=cue(2, "away", 4) - cue(2, "half", -4), arrow=True, until=STARTS[3]),
        E("fig", cue(2, "world", 0), ll=(-60, 53.5), dy=-40, text="7,700 KM AWAY", size=26, until=e3 + 10),
        E("note", cue(2, "away", 6), ll=(-95, 44), dx=-40, dy=30, text="far, far away.", size=56, ang=3, until=e3),
    ]
    # ---- beat 3: Napoleon needed cash for his wars in Europe
    e4 = STARTS[4]; s4 = STARTS[3]
    els += card(3, [("Napoleon", s4 + 6), ("needed cash.", cue(3, "cash", -4))], e4)
    els += [
        E("piece", cue(3, "cash", -2), name="bag_m", ll=PAR, dx=380, dy=40, ang=6, until=STARTS[6]),
        E("note", cue(3, "wars", 0), ll=PAR, dx=430, dy=-60, text="fund the wars!", size=64, ang=-6, until=e4),
    ]
    # ---- beat 4: Louisiana was too far away to defend (Britain next door across the Atlantic)
    e5 = STARTS[5]; s5 = STARTS[4]
    grab = [(LON[0] + 0.5, LON[1] - 1), (-22, 47), (-55, 44), (-86, 37)]
    els += card(4, [("Too far", s5 + 6), ("to defend.", cue(4, "defend", -4))], e5)
    els += [
        E("piece", cue(4, "defend", -2), name="crown_m", ll=LON, dx=150, dy=-20, ang=-8, until=e5),
        E("fig", cue(4, "defend", 0), ll=LON, dx=150, dy=80, text="BRITAIN", size=24, until=e5),
        E("ink", cue(4, "away", -4), path=grab, arrow=True, w=6, dur=14, until=e5),
        E("note", cue(4, "defend", 4), ll=(-72, 45), text="can't defend it!", size=64, ang=-4, until=e5),
    ]
    # ---- beat 5: in Paris, they signed away all of it
    e6 = STARTS[6]; s6 = STARTS[5]
    els += card(5, [("Paris,", s6 + 6), ("1803.", cue(5, "paris", -4))], e6)
    els += [
        E("ink", cue(5, "paris", 4), circle=PAR, r=(52, 40), seed=11, w=5, dur=10, until=e6),
        E("fig", cue(5, "paris", 8), ll=PAR, dy=70, text="PARIS 1803", size=24, until=STARTS[8]),
        E("piece", cue(5, "signed", -6), name="treaty_m", ll=PAR, dx=-330, dy=110, ang=-5, until=STARTS[8] + 2),
        E("piece", cue(5, "signed", -2), name="quill_m", ll=PAR, dx=-240, dy=200, ang=18, until=STARTS[8]),
        E("note", cue(5, "signed", 6), ll=PAR, dx=-560, dy=290, text="signed away.", size=70, ang=-4, until=cue(6, "fifteen", -6)),
    ]
    # ---- beat 6: the price, fifteen million dollars
    e7 = STARTS[7]; s7 = STARTS[6]
    els += card(6, [("The price:", s7 + 6)], e7)
    els += [
        E("sheet", cue(6, "fifteen", -6), x=1290, y=860, w=1000, h=250, seed=55, ang=1.2, until=STARTS[8]),
        E("ransom", cue(6, "fifteen", -2), x=1290, y=860, text="$15,000,000", size=120, seed=4, every=3, until=STARTS[8]),
        E("ink", cue(6, "dollars", 4), pts=[(830, 950), (1290, 944), (1750, 952)], w=26, color=YEL, style="highlight", dur=10, until=STARTS[8]),
        E("piece", cue(6, "million", -2), name="coin_m", ll=PAR, dx=300, dy=-160, until=STARTS[8]),
    ]
    # ---- beat 7: about three cents an acre
    e8 = STARTS[8]; s8 = STARTS[7]
    els += card(7, [("About 3¢", cue(7, "three", -6)), ("an acre.", cue(7, "acre", -6))], e8)
    for i, (x, y, a) in enumerate([(1580, 300, -8), (1700, 380, 12), (1570, 470, 4)]):
        els.append(E("piece", cue(7, "cents", -2 + i * 4), name="coin_m", x=x, y=y, ang=a, until=e8))
    els += [E("note", cue(7, "acre", 4), x=1250, y=560, text="a steal.", size=76, ang=-5, until=e8)]
    # ---- beat 8: back home, critics howled the Constitution forbade it
    e9 = STARTS[9]; s9 = STARTS[8]
    els += card(8, [("The critics:", s9 + 6)], e9, note=("is that legal?!", cue(8, "constitution", 2)))
    els += [
        E("ink", cue(8, "critics", 4), circle=WAS, r=(52, 40), seed=11, w=5, dur=10, until=e9),
        E("fig", cue(8, "critics", 8), ll=WAS, dy=70, text="WASHINGTON", size=24, until=STARTS[10]),
        E("clip", cue(8, "critics", -2), x=1530, y=330, w=420, seed=71, ang=3, scale=1.45,
          head="Is That Even Legal?", dek="Critics question the great purchase",
          body="President Jefferson sent envoys to buy New Orleans from France. They came home with the whole Louisiana "
               "Territory for fifteen million dollars. Critics asked whether the Constitution allowed the government to buy land at all.", until=e9),
        E("piece", cue(8, "critics", -2), name="treaty_m", ll=WAS, dx=-330, dy=110, ang=-5, until=STARTS[10]),
    ]
    # ---- beat 9: in New Orleans, the flag came down for France (the treaty flies across first)
    e10 = STARTS[10]; s10 = STARTS[9]
    tpath = [WAS, (-84, 36), NO]
    els += card(9, [("New Orleans,", cue(9, "orleans", -4)), ("1803.", cue(9, "france", -6))], e10)
    els += [
        E("mover", s10 + 4, end=s10 + 36, name="treaty_xs", path=tpath, until=s10 + 36),
        E("ink", s10 + 6, path=tpath, dashed=True, w=4, dur=30, until=cue(9, "france", 6)),
        E("ink", cue(9, "flag", 0), circle=NO, r=(46, 36), seed=13, w=5, dur=10, until=e10),
        E("fig", cue(9, "flag", 4), ll=NO, dy=70, text="NEW ORLEANS", size=24, until=e10),
        E("piece", cue(9, "down", 2), name="flag_down", ll=NO, dx=230, dy=-170, slap=False, until=e10),
        E("ink", cue(9, "came", 0), path=[(NO[0] + 6, NO[1] + 3), (NO[0] + 6.2, NO[1] + 1.2)], arrow=True, head=20, w=5, dur=8, until=e10),
        E("note", cue(9, "down", 4), ll=NO, dx=-420, dy=-160, text="au revoir!", size=84, ang=-5, until=e10),
    ]
    # ---- beat 10: St. Louis became the jumping off point west
    e11 = STARTS[11]; s11 = STARTS[10]
    els += card(10, [("Westward,", s11 + 6), ("from St. Louis.", cue(10, "louis", -4))], e11)
    els += [
        E("ink", cue(10, "louis", -2), cross=STL, r=20, w=7, dur=6, until=STARTS[12]),
        E("fig", cue(10, "louis", 2), ll=STL, dx=190, dy=0, text="ST. LOUIS 1804", size=26, until=STARTS[12]),
        E("note", cue(10, "west", 2), ll=STL, dx=60, dy=70, text="westward ho!", size=64, ang=-4, until=e11),
    ]
    # ---- beat 11: Louisiana became a state in 1812
    e12 = STARTS[12]; s12 = STARTS[11]
    els += card(11, [("Statehood:", s12 + 6), ("1812.", cue(11, "1812", -4))], e12)
    els += [
        E("ink", cue(11, "1812", -2), cross=NO, r=20, w=7, dur=6, until=STARTS[12]),
        E("fig", cue(11, "1812", 2), ll=NO, dx=190, dy=0, text="LOUISIANA 1812", size=26, until=STARTS[12]),
        E("note", cue(11, "state", 4), ll=NO, dx=60, dy=70, text="a state!", size=64, ang=-4, until=e11),
    ]
    # ---- beat 12: France got cash. America got a continent.
    s13 = STARTS[12]
    els += card(12, [("Pocket change", s13 + 6), ("for a continent.", cue(12, "continent", -4))], DUR + 1)
    els += [
        E("ink", cue(12, "continent", 0), circle=LAC, r=(170, 110), seed=21, w=6, dur=12),
        E("ransom", cue(12, "continent", -2), x=1300, y=600, text="A CONTINENT.", size=84, seed=8, every=3),
    ]
    # ---- beat 13: for about three cents an acre (payoff)
    els += [
        E("piece", cue(13, "three", -4), name="tsar_sad_m", ll=PAR, dx=170, dy=190),
        E("note", cue(13, "three", 6), ll=PAR, dx=330, dy=40, text="oops.", size=72, ang=-6),
        E("sheet", cue(13, "three", -10), x=1020, y=920, w=900, h=250, seed=90, ang=0.8),
        E("title", cue(13, "three", -6), x=660, y=820, text="IT SOLD FOR", size=60, font="serifb", cps=1.4),
        E("ransom", cue(13, "three", -2), x=1020, y=945, text="POCKET CHANGE.", size=78, seed=6, every=2),
        E("ink", cue(13, "acre", 14), pts=[(640, 1010), (1020, 1004), (1400, 1012)], w=24, color=YEL, style="highlight", dur=10),
    ]
    els = [e for e in els if e.get("until", 1) > 0 and not (e["kind"] == "ink" and "path" not in e and "circle" not in e and "cross" not in e and "splash" not in e and not e.get("pts"))]
    for i, e in enumerate(els): e["id"] = ("m", i)
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"): continue
        if k in ("piece", "clip") and e.get("slap", True): sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"): sfx("slap", at, 0.35)
        elif k == "title": sfx("type", at, 0.45)
        elif k == "note": sfx("marker", at, 0.55)
        elif k == "ink": sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.35 if e.get("style") == "highlight" else 0.45)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,": sfx("slap", at + i * e.get("every", 3), 0.38)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40: sfx("slide", f0, 0.35)
    sfx("scribble", cue(1, "louisiana", -4), 0.4)
    return els


ELS = []


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS: draw_el(el, cv, sf, c)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
