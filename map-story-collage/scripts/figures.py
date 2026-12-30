"""Code-drawn pictures. Photos return (gray, mask, points); engravings return (gray, mask, points) on paper."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from PIL import Image, ImageDraw

S = 2   # supersample


class Pic:
    """Grayscale painter: shapes are filled with a value field (constant or gradient), drawn in order."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = np.ones((h * S, w * S), np.float32); self.m = np.zeros((h * S, w * S), np.float32)
        yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32); self.xx, self.yy = xx / S, yy / S

    def shape(self, draw_fn, value, blur=0.6, into_mask=True, opacity=1.0):
        im = Image.new("L", (self.w * S, self.h * S), 0); d = ImageDraw.Draw(im)
        draw_fn(d, S)
        m = np.asarray(im, np.float32) / 255
        if blur: m = cv2.GaussianBlur(m, (0, 0), blur * S)
        v = value(self.xx, self.yy) if callable(value) else value
        m = m * opacity
        self.g = self.g * (1 - m) + v * m
        if into_mask: self.m = np.maximum(self.m, m)
        return m

    def poly(self, pts, value, **k):
        return self.shape(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255), value, **k)

    def ell(self, cx, cy, rx, ry, value, **k):
        return self.shape(lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255), value, **k)

    def line(self, pts, width, value, **k):
        k.setdefault("into_mask", False)
        return self.shape(lambda d, s: d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(width * s), joint="curve"), value, **k)

    def shade(self, mask, field, amt):
        """Darken (amt>0) inside mask by a field 0..1."""
        self.g = np.clip(self.g - amt * field * mask, 0, 1)

    def grain_strokes(self, mask, n, length, value, width=1, seed=1, ang=None):
        r = np.random.default_rng(seed); im = Image.new("L", (self.w * S, self.h * S), 0); d = ImageDraw.Draw(im)
        ys, xs = np.nonzero(mask > 0.5)
        if not len(xs): return
        for i in r.integers(0, len(xs), n):
            x, y = xs[i] / S, ys[i] / S; a = r.uniform(0, math.pi) if ang is None else ang + r.normal(0, 0.25)
            l = r.uniform(.5, 1) * length
            d.line([(x * S, y * S), ((x + math.cos(a) * l) * S, (y + math.sin(a) * l) * S)], fill=255, width=int(width * S))
        m = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.5 * S) * mask
        self.g = self.g * (1 - m) + value * m

    def done(self):
        g = cv2.resize(self.g, (self.w, self.h), interpolation=cv2.INTER_AREA)
        m = cv2.resize(self.m, (self.w, self.h), interpolation=cv2.INTER_AREA)
        return np.clip(g, 0, 1), np.clip(m, 0, 1)


def lin(x0, y0, x1, y1, v0, v1):
    """Linear gradient value field from point 0 (v0) to point 1 (v1)."""
    def f(xx, yy):
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1)
        return v0 + (v1 - v0) * t
    return f


def rad(cx, cy, r, v0, v1):
    def f(xx, yy):
        t = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1)
        return v0 + (v1 - v0) * t
    return f


# =============================================================== the king (photo)
def king(mood="smug"):
    w, h = 760, 860; p = Pic(w, h)
    cx, hy = 380, 318
    # robe body with rounded shoulders
    p.poly([(60, 860), (95, 610), (150, 540), (250, 500), (510, 500), (610, 540), (665, 610), (700, 860)], lin(0, 500, 0, 860, 0.34, 0.2))
    p.ell(170, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28)); p.ell(590, 600, 95, 85, lin(0, 520, 0, 690, 0.36, 0.28))
    for x0 in (180, 260, 500, 590):
        p.line([(x0, 660), (x0 + 10, 760), (x0 - 6, 860)], 14, 0.12, blur=6)
    # inner tunic + buttons
    p.poly([(330, 540), (430, 540), (452, 860), (308, 860)], lin(0, 540, 0, 860, 0.55, 0.42))
    for y in range(620, 860, 60): p.ell(380, y, 9, 9, 0.85)
    # ermine cape draped over the shoulders, scalloped hem
    hem = [(130, 585)]
    for k in range(13):
        x = 130 + k * 38.5; hem += [(x + 19, 612 + (8 if k % 2 else 0)), (x + 38.5, 590)]
    cape = [(150, 540), (240, 492), (330, 470), (430, 470), (520, 492), (610, 540), (630, 588)] + hem[::-1]
    p.poly(cape, lin(0, 470, 0, 610, 0.95, 0.78))
    p.poly([(320, 476), (440, 476), (420, 545), (380, 560), (340, 545)], lin(0, 476, 0, 560, 0.45, 0.3))
    r = np.random.default_rng(3)
    for _ in range(30):
        x, y = r.uniform(165, 600), r.uniform(505, 585)
        if 315 < x < 445 and y < 560: continue
        p.poly([(x - 4, y - 6), (x + 4, y - 6), (x, y + 10)], 0.08)
    # neck
    p.poly([(335, 400), (425, 400), (420, 480), (340, 480)], 0.55)
    # hair sides (curls)
    for side in (-1, 1):
        for i, (dx, dy, rr) in enumerate([(112, -40, 34), (122, 0, 36), (118, 42, 34), (104, 82, 30), (86, 116, 26)]):
            p.ell(cx + side * dx, hy + dy, rr, rr * 1.05, rad(cx + side * dx - 8, hy + dy - 10, rr * 1.3, 0.62, 0.35))
    # face
    face = p.ell(cx, hy, 104, 128, lambda xx, yy: 0.74 - 0.16 * np.clip((xx - cx + 30) / 140, 0, 1) - 0.06 * np.clip((yy - hy) / 128, 0, 1))
    # beard
    beard = p.poly([(282, 330), (300, 420), (340, 470), (380, 486), (420, 470), (460, 420), (478, 330), (452, 360), (420, 395), (380, 402), (340, 395), (308, 360)],
                   lin(0, 340, 0, 486, 0.42, 0.28))
    p.grain_strokes(beard, 260, 14, 0.15, 1, seed=4, ang=math.pi / 2)
    # mustache
    p.poly([(338, 380), (360, 368), (380, 374), (400, 368), (424, 380), (412, 392), (380, 386), (348, 392)], 0.22)
    # mouth
    if mood == "smug":
        p.line([(352, 403), (372, 408), (396, 404), (414, 394)], 4, 0.1)
    else:
        p.line([(350, 412), (366, 403), (394, 403), (412, 413)], 4, 0.1)
    # nose
    p.poly([(372, 300), (366, 352), (380, 362), (396, 352), (388, 300)], lambda xx, yy: 0.68 - 0.12 * np.clip((xx - 372) / 24, 0, 1))
    p.line([(366, 352), (374, 358)], 3, 0.25); p.line([(386, 358), (396, 352)], 3, 0.25)
    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * 42, 290
        p.ell(ex, ey, 17, 8, 0.93)
        look = 0 if mood == "smug" else 5
        p.ell(ex + side * 2, ey + 1 + look * 0.4, 6.5, 6.5, 0.08)
        if mood == "smug":   # heavy lid
            p.poly([(ex - 19, ey - 1), (ex + 19, ey - 1), (ex + 19, ey - 12), (ex - 19, ey - 12)], 0.6, blur=1)
            p.line([(ex - 19, ey - 1), (ex + 19, ey - 1)], 3, 0.18)
        else:
            p.line([(ex - 18, ey - 7), (ex, ey - 10), (ex + 18, ey - 7)], 3, 0.2)
        # brows
        if mood == "smug":
            by = 258 if side == -1 else 252
            p.line([(ex - 24, by + 4), (ex, by - 4 - (6 if side == 1 else 0)), (ex + 24, by + 2)], 9, 0.25)
        else:
            p.line([(ex - side * 24, 246), (ex + side * 22, 258)], 9, 0.25)
        p.ell(ex, ey + 22, 18, 6, 0.6, opacity=0.4, blur=4, into_mask=False)
    # crown
    band = p.poly([(282, 168), (478, 168), (472, 214), (288, 214)], lin(282, 0, 478, 0, 0.88, 0.55))
    for i, x in enumerate([295, 338, 380, 422, 465]):
        top = 92 if i == 2 else 112
        p.poly([(x - 20, 172), (x, top), (x + 20, 172)], lin(x - 20, 0, x + 20, 0, 0.9, 0.55))
        p.ell(x, top - 4, 9, 9, 0.92)
        p.ell(x - 2, top - 6, 3, 3, 1.0, into_mask=False)
    p.poly([(372, 92), (388, 92), (388, 76), (372, 76)], 0.85); p.poly([(366, 80), (394, 80), (394, 88), (366, 88)], 0.85)
    for x in (305, 345, 380, 415, 455):
        p.ell(x, 191, 10, 12, 0.15); p.ell(x - 3, 187, 3, 3, 0.8, into_mask=False)
    p.line([(286, 206), (474, 206)], 2, 0.4)
    g, m = p.done()
    return g, m, {"face": (380, 318), "crown": (380, 150), "mouth": (382, 404), "chest": (380, 650)}


# =============================================================== fish (photo)
def fish():
    w, h = 640, 400; p = Pic(w, h)
    # tail
    p.poly([(470, 200), (620, 80), (590, 200), (625, 320)], lin(470, 0, 625, 0, 0.5, 0.3))
    for k in range(6): p.line([(490, 200), (600, 95 + k * 42)], 2, 0.25)
    # fins
    p.poly([(230, 92), (300, 30), (380, 50), (400, 100)], lin(0, 30, 0, 100, 0.35, 0.55))
    p.poly([(260, 300), (300, 360), (360, 345), (360, 300)], 0.45)
    body = p.ell(285, 200, 225, 118, lambda xx, yy: 0.35 + 0.5 * np.clip((yy - 90) / 220, 0, 1))
    # scales
    r = np.random.default_rng(2)
    for row in range(-3, 4):
        for col in range(0, 9):
            x = 170 + col * 38 + (row % 2) * 19; y = 200 + row * 30
            if ((x - 285) / 225) ** 2 + ((y - 200) / 118) ** 2 < 0.8:
                p.shape(lambda d, s, x=x, y=y: d.arc([(x - 18) * s, (y - 18) * s, (x + 18) * s, (y + 18) * s], 300, 60, fill=255, width=int(2.4 * s)), 0.2, into_mask=False)
    # gill
    p.shape(lambda d, s: d.arc([110 * s, 120 * s, 200 * s, 290 * s], 290, 70, fill=255, width=int(5 * s)), 0.2, into_mask=False)
    # eye
    p.ell(118, 165, 30, 30, 0.95); p.ell(124, 166, 15, 15, 0.05); p.ell(119, 159, 5, 5, 1.0, into_mask=False)
    # happy mouth
    p.shape(lambda d, s: d.arc([66 * s, 186 * s, 116 * s, 232 * s], 20, 160, fill=255, width=int(5 * s)), 0.08, into_mask=False)
    # pectoral fin
    p.poly([(215, 215), (275, 250), (250, 280), (205, 245)], 0.6)
    g, m = p.done()
    return g, m, {"face": (115, 185), "body": (300, 200)}


# =============================================================== small props (photos)
def tea_chest():
    w, h = 380, 330; p = Pic(w, h)
    front = p.poly([(30, 120), (250, 120), (250, 315), (30, 315)], lin(30, 0, 250, 0, 0.72, 0.58))
    top = p.poly([(30, 120), (130, 40), (350, 40), (250, 120)], lin(0, 40, 0, 120, 0.9, 0.8))
    side = p.poly([(250, 120), (350, 40), (350, 235), (250, 315)], lin(250, 0, 350, 0, 0.45, 0.32))
    for y in (168, 216, 264): p.line([(32, y), (248, y)], 2, 0.35)
    for t in (0.33, 0.66): p.line([(30 + 100 * t, 120 - 80 * t), (250 + 100 * t, 120 - 80 * t)], 2, 0.6)
    p.grain_strokes(front, 160, 30, 0.5, 1, seed=8, ang=0)
    for (a, b) in [((30, 130), (250, 130)), ((30, 305), (250, 305))]: p.line([a, b], 10, 0.25)
    for x, y in [(42, 130), (238, 130), (42, 305), (238, 305), (140, 130), (140, 305)]: p.ell(x, y, 4, 4, 0.9, into_mask=False)
    # stencilled diamond mark (no letters)
    p.poly([(140, 180), (185, 218), (140, 256), (95, 218)], 0.42, opacity=0.8, into_mask=False)
    p.poly([(140, 196), (166, 218), (140, 240), (114, 218)], 0.66, into_mask=False)
    g, m = p.done(); return g, m, {"c": (190, 180)}


def teacup():
    w, h = 320, 220; p = Pic(w, h)
    p.ell(160, 185, 150, 30, lin(0, 160, 0, 215, 0.9, 0.6))
    p.ell(160, 180, 100, 16, 0.55, into_mask=False)
    p.shape(lambda d, s: d.ellipse([228 * s, 70 * s, 300 * s, 150 * s], outline=255, width=int(14 * s)), 0.7)
    p.shape(lambda d, s: d.chord([60 * s, -10 * s, 260 * s, 190 * s], 0, 180, fill=255), lin(60, 0, 260, 0, 0.92, 0.62))
    p.poly([(60, 82), (260, 82), (260, 92), (60, 92)], 0.92)
    p.ell(160, 88, 100, 20, 0.95); p.ell(160, 90, 88, 14, 0.25)
    for x in range(85, 245, 32): p.ell(x, 130, 9, 9, 0.35, into_mask=False)
    p.line([(72, 112), (248, 112)], 3, 0.45)
    g, m = p.done(); return g, m, {}


def quill():
    w, h = 460, 170; p = Pic(w, h)
    pts = [(30, 150), (120, 105), (240, 55), (360, 20), (440, 10), (400, 40), (300, 95), (180, 140), (60, 160)]
    v = p.poly(pts, lin(30, 150, 440, 10, 0.55, 0.9))
    for k in range(30):
        t = k / 30; x, y = 60 + 370 * t, 150 - 135 * t
        p.line([(x, y), (x + 30 - 10 * t, y - 26 + 10 * t)], 1.4, 0.3)
        p.line([(x, y), (x + 14, y + 20 - 8 * t)], 1.4, 0.35)
    p.line([(20, 160), (440, 12)], 3, 0.25)
    p.poly([(4, 168), (30, 150), (40, 162)], 0.1)
    g, m = p.done(); return g, m, {}


def drum():
    w, h = 300, 300; p = Pic(w, h)
    p.poly([(40, 90), (260, 90), (260, 250), (40, 250)], lin(40, 0, 260, 0, 0.7, 0.4))
    p.ell(150, 250, 110, 28, 0.4)
    p.ell(150, 90, 110, 28, lin(0, 62, 0, 118, 0.95, 0.82))
    p.line([(42, 104), (258, 104)], 10, 0.3); p.line([(42, 238), (258, 238)], 10, 0.3)
    for k in range(7):
        x = 50 + k * 32; p.line([(x, 108), (x + 16, 234), (x + 32, 108)], 3, 0.92)
    for a, b in [((70, 20), (200, 120)), ((240, 12), (120, 116))]:
        p.line([a, b], 9, 0.55, into_mask=True); p.ell(a[0], a[1], 10, 10, 0.75)
    g, m = p.done(); return g, m, {}


# =============================================================== engraving: the 13 colonies
LON0, LON1, LAT0, LAT1 = -85.5, -63.5, 29.0, 47.5
MW, MH = 820, 840


def proj(lon, lat):
    return ((lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH)


COAST = [(-66.9, 44.8), (-68.0, 44.4), (-69.1, 44.0), (-70.2, 43.6), (-70.7, 43.1), (-70.6, 42.65), (-71.0, 42.35), (-70.6, 42.0),
         (-70.0, 42.05), (-69.95, 41.7), (-70.5, 41.55), (-71.2, 41.5), (-71.9, 41.3), (-72.9, 41.25), (-73.7, 40.95), (-74.0, 40.6),
         (-74.05, 40.1), (-74.4, 39.4), (-74.95, 38.95), (-75.5, 39.35), (-75.3, 38.75), (-75.05, 38.4), (-75.4, 37.9), (-75.95, 37.15),
         (-76.3, 37.0), (-75.95, 36.6), (-75.5, 35.5), (-75.6, 35.2), (-76.5, 34.7), (-77.9, 33.9), (-78.6, 33.8), (-79.2, 33.2),
         (-79.95, 32.7), (-80.9, 32.05), (-81.2, 31.5), (-81.45, 30.7), (-81.45, 30.0), (-81.2, 29.2)]
WEST = [(-81.2, 29.2), (-85.5, 29.2), (-85.5, 47.5), (-66.9, 47.5)]
COLONY_W = [(-81.45, 30.6), (-83.1, 34.9), (-83.6, 36.5), (-80.5, 39.7), (-80.5, 42.0), (-79.8, 42.3), (-79.0, 43.3), (-76.5, 43.5),
            (-74.7, 45.0), (-71.5, 45.0), (-70.9, 45.3), (-69.2, 47.3), (-67.8, 47.1), (-66.9, 44.8)]
BORDERS = [
    [(-70.8, 42.85), (-71.3, 42.7), (-72.5, 42.73)], [(-72.5, 42.73), (-72.5, 45.0)],          # NH
    [(-71.4, 41.9), (-71.8, 42.0), (-73.5, 42.05)], [(-71.8, 41.35), (-71.8, 42.0)],           # MA/CT, RI/CT
    [(-73.65, 41.0), (-73.5, 42.05)], [(-75.3, 42.0), (-79.8, 42.0)],                          # CT/NY, NY/PA
    [(-74.7, 41.35), (-75.1, 40.6), (-75.55, 39.75)], [(-75.8, 39.72), (-80.5, 39.72)],        # NJ/PA, Mason-Dixon
    [(-75.75, 39.72), (-75.7, 38.45), (-75.05, 38.45)], [(-76.3, 38.0), (-77.2, 38.6), (-77.5, 38.9), (-79.5, 39.5)],   # DE/MD, Potomac
    [(-75.9, 36.55), (-83.6, 36.55)], [(-78.55, 33.85), (-80.8, 35.1), (-83.1, 35.2)],         # VA/NC, NC/SC
    [(-80.9, 32.05), (-82.0, 33.2), (-82.6, 34.1), (-83.1, 35.0)], [(-73.5, 42.05), (-73.3, 45.0)],   # SC/GA, NY/NH grants
]
CITIES = {"boston": (-71.06, 42.36), "newyork": (-74.0, 40.71), "philly": (-75.16, 39.95), "charleston": (-79.93, 32.78)}


def colonies_map():
    w, h = MW, MH; S2 = 2
    land = np.zeros((h * S2, w * S2), np.uint8)
    cv2.fillPoly(land, [(np.array([proj(*p) for p in COAST + WEST]) * S2).astype(np.int32)], 1)
    col = np.zeros_like(land)
    cv2.fillPoly(col, [(np.array([proj(*p) for p in COAST[:-2] + [(-81.45, 30.6)] + COLONY_W[1:]]) * S2).astype(np.int32)], 1)
    col &= land
    ink = np.zeros((h * S2, w * S2), np.float32)
    # sea: coast-parallel engraved lines + horizontal wavy lines
    dist = cv2.distanceTransform((1 - land).astype(np.uint8), cv2.DIST_L2, 5) / S2
    for d0, wd in [(4, 1.3), (9, 1.0), (15, 0.8), (23, 0.6)]:
        ink = np.maximum(ink, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * (dist > 0) * 0.9)
    yy, xx = np.mgrid[0:h * S2, 0:w * S2].astype(np.float32) / S2
    wav = np.abs(((yy + 2.2 * np.sin(xx / 23)) % 11) - 5.5) < 0.55
    ink = np.maximum(ink, wav * (dist > 30) * 0.6)
    # colonies: dense cross-hatch; other land: light single hatch
    h1 = (np.abs(((xx + yy) % 7) - 3.5) < 0.65); h2 = (np.abs(((xx - yy) % 7) - 3.5) < 0.6)
    ink = np.maximum(ink, col * (h1 | h2) * 0.75)
    other = land * (1 - col)
    ink = np.maximum(ink, other * (np.abs(((xx + yy * 0.3) % 12) - 6) < 0.5) * 0.35)
    im = Image.fromarray((ink * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def pl(pts, wd, dashed=False):
        q = [(x * S2, y * S2) for x, y in (proj(*p) for p in pts)]
        if not dashed: d.line(q, fill=255, width=int(wd * S2), joint="curve"); return
        res = np.array(q); seg = np.hypot(*np.diff(res, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 1.0); px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1]); on = (s % 22) < 12
        for i in range(1, len(s)):
            if on[i]: d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=int(wd * S2))
    pl(COAST, 3.2)
    for b in BORDERS: pl(b, 2.0, dashed=True)
    pl(COLONY_W, 2.2, dashed=True)
    # compass rose in the ocean
    cx, cy, R = 650 * S2, 640 * S2, 70 * S2
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=2 * S2)
    d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=S2)
    for k in range(8):
        a = k * math.pi / 4; rr = R * (1.25 if k % 2 == 0 else 0.8)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2); r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
        d.polygon([tip, l, (cx, cy)], fill=255); d.line([tip, r_, (cx, cy)], fill=255, width=S2)
    for c in CITIES.values():
        x, y = proj(*c); d.ellipse([(x - 6) * S2, (y - 6) * S2, (x + 6) * S2, (y + 6) * S2], fill=255)
    # frame border
    d.rectangle([10 * S2, 10 * S2, (w - 10) * S2, (h - 10) * S2], outline=255, width=3 * S2)
    d.rectangle([18 * S2, 18 * S2, (w - 18) * S2, (h - 18) * S2], outline=255, width=1 * S2)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    gray = 1 - ink * 0.92
    pts = {k: proj(*v) for k, v in CITIES.items()}
    return gray, np.ones((h, w), np.float32), pts


# =============================================================== engraving: the breakup letter
def squiggle_line(d, x0, x1, y, size, r, S2, width=1.6, gaps=True):
    x = x0; pts = []
    while x < x1:
        wl = r.uniform(25, 70) * size / 10 if gaps else (x1 - x0)
        xe = min(x1, x + wl); n = max(3, int((xe - x) / (size * 0.45)))
        xs = np.linspace(x, xe, n)
        ys = y + np.sin(np.linspace(0, n * 2.1, n) + r.uniform(0, 6)) * size * 0.32 + r.normal(0, size * 0.08, n)
        for k in range(n):
            if r.random() < 0.18: ys[k] = y - size * 0.8   # ascenders
        d.line([(a * S2, b * S2) for a, b in zip(xs, ys)], fill=255, width=max(1, int(width * S2)), joint="curve")
        x = xe + size * 0.7


def declaration():
    w, h = 700, 860; S2 = 2
    im = Image.new("L", (w * S2, h * S2), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(12)
    # heading: two big ornate lines
    for i, (y, sz) in enumerate([(70, 26), (120, 30)]):
        squiggle_line(d, 90 + i * 20, w - 90 - i * 20, y, sz, r, S2, width=3.2)
    # body text block
    for k in range(26):
        y = 190 + k * 17.5
        squiggle_line(d, 56, w - 56 - (r.uniform(0, 200) if k % 7 == 6 else 0), y, 7.5, r, S2, width=1.2)
    # signatures in columns, with one big signature in the middle
    sig_y = 680
    big = [(240, 668), (262, 640), (280, 676), (300, 642), (318, 680), (342, 646), (360, 682), (392, 650), (420, 686), (450, 660), (470, 672), (430, 700), (260, 698)]
    d.line([(x * S2, y * S2) for x, y in big], fill=255, width=int(4 * S2), joint="curve")
    for col in range(5):
        for row in range(5):
            x = 60 + col * 128; y = sig_y + 40 + row * 24
            if 210 < x < 480 and row < 1: continue
            squiggle_line(d, x, x + r.uniform(60, 100), y, 8, r, S2, width=1.3, gaps=False)
    ink = cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    # aged paper: stains, darker edges, rolled top/bottom shading
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum.reduce([xx, w - xx, yy, h - yy])
    stain = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 40); stain /= stain.std()
    tone = 0.97 - 0.10 * np.clip(1 - edge / 60, 0, 1) - 0.035 * np.clip(stain, -1, 2)
    roll = 0.12 * (np.clip(1 - yy / 26, 0, 1) + np.clip(1 - (h - yy) / 26, 0, 1))
    gray = np.clip(tone - roll - ink * 0.85, 0, 1)
    # hatch shading on the rolls (engraving style)
    hat = (np.abs((xx % 6) - 3) < 0.7) & ((yy < 26) | (yy > h - 26))
    gray = np.where(hat, gray * 0.55, gray)
    return gray, np.ones((h, w), np.float32), {"sig": (355, 668), "head": (350, 95), "body": (350, 400)}


# =============================================================== Alaska story props (photos)
def crown():
    w, h = 360, 260; p = Pic(w, h)
    band = p.poly([(50, 170), (310, 170), (300, 236), (60, 236)], lin(50, 0, 310, 0, 0.88, 0.5))
    for i, x in enumerate([60, 120, 180, 240, 300]):
        top = 30 if i == 2 else 62
        p.poly([(x - 30, 176), (x, top), (x + 30, 176)], lin(x - 30, 0, x + 30, 0, 0.92, 0.5))
        p.ell(x, top - 6, 13, 13, 0.95); p.ell(x - 3, top - 9, 4, 4, 1.0, into_mask=False)
    p.poly([(60, 150), (300, 150), (304, 178), (56, 178)], lin(0, 150, 0, 178, 0.35, 0.22))
    for x in (85, 135, 180, 225, 275):
        p.ell(x, 203, 14, 17, 0.15); p.ell(x - 4, 197, 4, 4, 0.85, into_mask=False)
    p.line([(58, 226), (302, 226)], 3, 0.35)
    g, m = p.done(); return g, m, {}


def money_bag(empty=True):
    w, h = 300, 340; p = Pic(w, h)
    if empty:   # limp, nearly flat sack
        body = p.poly([(40, 330), (30, 250), (70, 190), (120, 160), (180, 160), (235, 195), (270, 260), (262, 330)], lin(30, 0, 270, 0, 0.78, 0.45))
    else:
        body = p.ell(150, 230, 125, 105, lin(30, 0, 270, 0, 0.8, 0.45))
    p.poly([(115, 165), (100, 90), (130, 110), (150, 80), (172, 110), (200, 88), (186, 165)], lin(0, 80, 0, 165, 0.82, 0.55))
    p.line([(108, 160), (194, 160)], 12, 0.22)
    p.grain_strokes(body, 120, 26, 0.55, 1, seed=6, ang=1.4)
    p.line([(70, 300), (120, 290), (180, 296), (240, 305)], 3, 0.35)
    g, m = p.done(); return g, m, {}


def flag(down=False):
    """A plain three-band flag on a pole (no emblem)."""
    w, h = 380, 520; p = Pic(w, h)
    p.poly([(40, 20), (52, 20), (52, 520), (40, 520)], lin(40, 0, 52, 0, 0.75, 0.35))
    p.ell(46, 16, 12, 12, 0.85)
    y0 = 300 if down else 40
    for k, v in enumerate([0.94, 0.5, 0.26]):
        y = y0 + k * 62
        wave = [(52, y), (180, y - 10), (330, y + 6), (330, y + 62 + 6), (180, y + 62 - 10), (52, y + 62)]
        p.poly(wave, v)
    p.line([(52, y0), (180, y0 - 10), (330, y0 + 6), (330, y0 + 192), (180, y0 + 176), (52, y0 + 186)], 3, 0.2)
    g, m = p.done(); return g, m, {}


def gold_pan():
    w, h = 380, 230; p = Pic(w, h)
    p.ell(190, 120, 180, 100, lin(0, 20, 0, 220, 0.55, 0.3))
    p.ell(190, 112, 150, 78, lin(0, 40, 0, 190, 0.35, 0.6))
    r = np.random.default_rng(9)
    for _ in range(9):
        x, y = r.uniform(110, 270), r.uniform(85, 150); rr = r.uniform(9, 17)
        pts = [(x + math.cos(a) * rr * r.uniform(.7, 1.2), y + math.sin(a) * rr * r.uniform(.7, 1.1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
        p.poly(pts, rad(x - 4, y - 4, rr * 1.4, 0.95, 0.55))
    g, m = p.done(); return g, m, {}


def derrick():
    w, h = 300, 520; p = Pic(w, h)
    L, R, T = (30, 510), (270, 510), (150, 30)
    for a, b in [(L, T), (R, T)]: p.line([a, b], 12, 0.25, into_mask=True)
    for k in range(1, 7):
        y = 510 - k * 70; t = (510 - y) / 480
        xl, xr = 30 + 120 * t, 270 - 120 * t
        p.line([(xl, y), (xr, y)], 6, 0.3, into_mask=True)
        y2 = y + 70; t2 = (510 - y2) / 480; xl2, xr2 = 30 + 120 * t2, 270 - 120 * t2
        p.line([(xl, y), (xr2, y2)], 4, 0.4, into_mask=True); p.line([(xr, y), (xl2, y2)], 4, 0.4, into_mask=True)
    p.poly([(120, 20), (180, 20), (180, 46), (120, 46)], 0.2)
    # oil gusher
    p.poly([(140, 30), (110, -20), (150, 0), (190, -20), (160, 30)], 0.1)
    p.poly([(10, 500), (290, 500), (290, 520), (10, 520)], 0.3)
    g, m = p.done(); return g, m, {}


def coin(seed=1):
    w, h = 170, 170; p = Pic(w, h)
    p.ell(85, 85, 78, 78, lin(0, 0, 170, 170, 0.92, 0.5))
    p.ell(85, 85, 62, 62, lin(0, 0, 170, 170, 0.75, 0.55))
    p.shape(lambda d, s: d.ellipse([30 * s, 30 * s, 140 * s, 140 * s], outline=255, width=int(3 * s)), 0.4, into_mask=False)
    p.shape(lambda d, s: d.text((62 * s, 52 * s), "2", fill=255, font=__import__("lib").font("serifb", 64 * s)), 0.3, into_mask=False)
    g, m = p.done(); return g, m, {}


def clock():
    w, h = 260, 260; p = Pic(w, h)
    p.ell(130, 130, 120, 120, lin(0, 0, 260, 260, 0.5, 0.25))
    p.ell(130, 130, 100, 100, 0.95)
    for k in range(12):
        a = k * math.pi / 6; r0 = 82 if k % 3 else 72
        p.line([(130 + math.cos(a) * r0, 130 + math.sin(a) * r0), (130 + math.cos(a) * 94, 130 + math.sin(a) * 94)], 5 if k % 3 == 0 else 3, 0.2)
    a4 = math.radians(4 * 30 - 90)
    p.line([(130, 130), (130 + math.cos(a4) * 55, 130 + math.sin(a4) * 55)], 11, 0.1)   # hour hand on 4
    p.line([(130, 130), (130, 50)], 7, 0.1)                                               # minute hand on 12
    p.ell(130, 130, 10, 10, 0.1)
    g, m = p.done(); return g, m, {}


# =============================================================== Bolivia Navy story props
def patrol_boat():
    """High-altitude lake/river naval patrol boat (halftone code-drawn cut-out)."""
    w, h = 480, 260; p = Pic(w, h)
    # hull
    p.poly([(30, 170), (455, 165), (415, 228), (62, 228)], lin(30, 165, 62, 228, 0.56, 0.24))
    p.poly([(30, 170), (455, 165), (448, 184), (36, 188)], 0.80)
    # waterline stripe
    p.line([(56, 212), (420, 212)], 6, 0.14)
    # superstructure / wheelhouse
    p.poly([(145, 108), (275, 108), (292, 168), (132, 168)], lin(132, 108, 292, 168, 0.86, 0.56))
    p.poly([(136, 98), (282, 98), (280, 112), (140, 112)], 0.28)
    for wx in (160, 198, 236):
        p.poly([(wx, 120), (wx + 28, 120), (wx + 28, 144), (wx, 144)], 0.16)
    # mast + radar
    p.line([(206, 98), (206, 28)], 7, 0.22, into_mask=True)
    p.line([(178, 52), (234, 52)], 5, 0.22, into_mask=True)
    p.poly([(206, 30), (258, 38), (206, 52)], 0.72)
    # tiny bow cannon
    p.poly([(325, 142), (370, 142), (375, 168), (320, 168)], 0.30)
    p.line([(368, 148), (432, 134)], 8, 0.18, into_mask=True)
    # rail dots
    for rx in range(60, 130, 18):
        p.line([(rx, 152), (rx, 170)], 3, 0.26)
    p.line([(55, 152), (130, 152)], 3, 0.26)
    # portholes
    for px in (110, 150, 295, 340, 380):
        p.ell(px, 198, 7, 7, 0.16)
    g, m = p.done(); return g, m, {"bow": (440, 168), "mast": (206, 28)}


def admiral_cap():
    """Naval officer visor cap (generic cut-out)."""
    w, h = 380, 250; p = Pic(w, h)
    # white crown
    p.poly([(32, 118), (96, 48), (284, 48), (348, 118), (296, 154), (84, 154)], lin(0, 48, 0, 154, 0.96, 0.72))
    p.line([(34, 118), (190, 96), (346, 118)], 3, 0.56)
    # dark band
    p.poly([(80, 142), (300, 142), (302, 188), (78, 188)], lin(0, 142, 0, 188, 0.24, 0.12))
    # gold emblem badge (grayscale bright)
    p.ell(190, 114, 24, 28, 0.88); p.ell(190, 114, 14, 18, 0.30)
    # visor brim
    p.poly([(78, 184), (302, 184), (318, 224), (190, 240), (62, 224)], lin(0, 184, 0, 240, 0.14, 0.30))
    p.line([(96, 206), (190, 222), (284, 206)], 4, 0.72)
    g, m = p.done(); return g, m, {}


def nitrate_sack():
    """Burlap saltpeter/fertilizer export sack."""
    w, h = 290, 320; p = Pic(w, h)
    body = p.poly([(58, 300), (36, 210), (54, 112), (104, 72), (186, 72), (236, 112), (254, 210), (232, 300)], lin(36, 72, 254, 300, 0.84, 0.44))
    p.poly([(100, 76), (88, 30), (132, 54), (146, 22), (170, 52), (206, 28), (190, 76)], lin(0, 22, 0, 76, 0.78, 0.46))
    p.line([(98, 76), (192, 76)], 10, 0.20)
    p.grain_strokes(body, 140, 22, 0.48, 1.2, seed=21, ang=1.5)
    p.shape(lambda d, s: d.text((88 * s, 162 * s), "NO3", fill=255, font=__import__("lib").font("anton", 58 * s)), 0.16, into_mask=False)
    p.line([(72, 272), (218, 272)], 4, 0.30)
    g, m = p.done(); return g, m, {}


def locomotive():
    """Vintage 1913 steam locomotive (Arica–La Paz railway)."""
    w, h = 440, 250; p = Pic(w, h)
    # boiler
    p.poly([(70, 96), (340, 96), (340, 178), (70, 178)], lin(0, 96, 0, 178, 0.48, 0.20))
    # cab
    p.poly([(36, 44), (156, 44), (156, 182), (36, 182)], lin(36, 44, 156, 182, 0.62, 0.28))
    p.poly([(24, 38), (168, 38), (168, 52), (24, 52)], 0.18)
    p.poly([(62, 68), (128, 68), (128, 114), (62, 114)], 0.90)
    # smokestack & dome
    p.poly([(284, 34), (322, 34), (314, 98), (292, 98)], 0.24)
    p.ell(222, 86, 26, 22, 0.56)
    # puff smoke
    for sx, sy, r in [(274, 24, 18), (236, 18, 22), (192, 20, 20)]:
        p.ell(sx, sy, r, r * 0.72, 0.88)
    # cowcatcher
    p.poly([(340, 152), (416, 212), (340, 212)], 0.34)
    # frame + wheels
    p.poly([(28, 176), (370, 176), (370, 198), (28, 198)], 0.14)
    for wx, wr in [(82, 36), (172, 36), (256, 36), (328, 24)]:
        p.ell(wx, 206, wr, wr, 0.18)
        p.ell(wx, 206, wr * 0.62, wr * 0.62, 0.62)
        p.ell(wx, 206, 8, 8, 0.14)
    p.line([(82, 206), (256, 206)], 8, 0.84)
    g, m = p.done(); return g, m, {}


def gavel():
    """Judge's gavel and sound block (ICJ ruling)."""
    w, h = 420, 310; p = Pic(w, h)
    # sound block
    p.poly([(196, 248), (392, 248), (402, 290), (186, 290)], lin(186, 248, 402, 290, 0.42, 0.18))
    p.poly([(204, 234), (384, 234), (392, 250), (196, 250)], 0.66)
    # handle angled down-left
    p.line([(24, 256), (242, 92)], 26, lin(24, 256, 242, 92, 0.56, 0.32), into_mask=True)
    # head angled perpendicular
    p.poly([(180, 44), (240, 20), (318, 128), (258, 152)], lin(180, 20, 318, 152, 0.62, 0.22))
    p.poly([(164, 50), (196, 36), (274, 144), (242, 158)], 0.20)
    p.poly([(230, 18), (252, 10), (330, 118), (308, 126)], 0.20)
    g, m = p.done(); return g, m, {"head": (250, 90)}


def mineral_duo():
    """Copper bar + lithium battery pack for Atacama resources."""
    w, h = 400, 260; p = Pic(w, h)
    # copper ingot (left)
    p.poly([(22, 152), (178, 152), (156, 98), (48, 98)], lin(22, 98, 178, 152, 0.86, 0.50))
    p.poly([(22, 152), (178, 152), (192, 218), (12, 218)], lin(12, 152, 192, 218, 0.54, 0.24))
    p.shape(lambda d, s: d.text((70 * s, 166 * s), "Cu", fill=255, font=__import__("lib").font("serifb", 48 * s)), 0.88, into_mask=False)
    # battery pack (right)
    p.poly([(232, 62), (376, 62), (376, 224), (232, 224)], lin(232, 62, 376, 224, 0.72, 0.34))
    p.poly([(264, 34), (300, 34), (300, 64), (264, 64)], 0.20)
    p.poly([(310, 34), (346, 34), (346, 64), (310, 64)], 0.20)
    p.shape(lambda d, s: d.text((274 * s, 110 * s), "Li", fill=255, font=__import__("lib").font("anton", 76 * s)), 0.94, into_mask=False)
    p.line([(248, 198), (360, 198)], 8, 0.14)
    g, m = p.done(); return g, m, {}


def rust_arch():
    """Weathered BoliviaMar memorial archway on empty sand."""
    w, h = 420, 290; p = Pic(w, h)
    # sand base
    p.poly([(14, 240), (140, 228), (280, 232), (406, 242), (406, 276), (14, 276)], lin(0, 228, 0, 276, 0.80, 0.52))
    # arch pillars & curved top
    p.poly([(86, 238), (118, 238), (126, 78), (94, 78)], lin(86, 78, 126, 238, 0.52, 0.24))
    p.poly([(302, 238), (334, 238), (326, 78), (294, 78)], lin(294, 78, 334, 238, 0.52, 0.24))
    p.poly([(74, 52), (346, 52), (338, 92), (82, 92)], lin(0, 52, 0, 92, 0.42, 0.18))
    p.grain_strokes(p.m, 65, 22, 0.22, 1.5, seed=33, ang=1.3)
    p.line([(16, 260), (404, 260)], 4, 0.36)
    g, m = p.done(); return g, m, {}


def dictator_bust(seed=1, glasses=True):
    """Generic cartoon-halftone military leader bust (never a likeness)."""
    w, h = 290, 340; p = Pic(w, h)
    # shoulders / uniform
    p.poly([(22, 338), (44, 226), (108, 198), (182, 198), (246, 226), (268, 338)], lin(22, 198, 268, 338, 0.48, 0.18))
    # epaulettes
    p.poly([(46, 214), (108, 196), (114, 222), (42, 240)], 0.80)
    p.poly([(182, 196), (244, 214), (248, 240), (176, 222)], 0.80)
    # medals
    for mx in (78, 96, 114):
        p.ell(mx, 258, 7, 10, 0.86)
    # sash
    p.line([(100, 200), (222, 332)], 22, 0.72)
    # neck + head
    p.poly([(124, 174), (166, 174), (170, 210), (120, 210)], 0.60)
    p.ell(145, 132, 48, 56, lin(98, 76, 192, 188, 0.84, 0.56))
    # peaked cap
    p.poly([(80, 96), (106, 44), (184, 44), (210, 96), (186, 108), (104, 108)], 0.32)
    p.poly([(96, 98), (194, 98), (198, 114), (92, 114)], 0.14)
    p.ell(145, 76, 10, 10, 0.82)
    # eyes / glasses
    if glasses:
        p.poly([(106, 122), (140, 122), (138, 140), (108, 140)], 0.10)
        p.poly([(150, 122), (184, 122), (182, 140), (152, 140)], 0.10)
        p.line([(104, 124), (186, 124)], 4, 0.10)
    else:
        p.ell(126, 128, 7, 6, 0.12); p.ell(164, 128, 7, 6, 0.12)
        p.line([(114, 116), (138, 119)], 5, 0.16); p.line([(152, 119), (176, 116)], 5, 0.16)
    # stern mouth / mustache
    if seed % 2 == 0:
        p.poly([(124, 152), (166, 152), (162, 164), (128, 164)], 0.22)
    else:
        p.line([(126, 160), (164, 160)], 5, 0.20)
    g, m = p.done(); return g, m, {"face": (145, 132)}
