"""Engraved map of South America, the Atlantic, and Western Europe (Bolivia's Landlocked Navy).
Coastlines and borders come from Natural Earth 1:50m (public domain), so they are simplified at this scale.
Two cached yellow-paint layers: Bolivia (yel_a/yel_s) and the 1879 Atacama Litoral coast (lit_a/lit_s)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import font

LON0, LON1, LAT0, LAT1 = -136.0, 72.0, -60.0, 78.0
COS = math.cos(math.radians(24))
K = 42.0                                              # px per degree latitude (MW=7981, MH=5796 ~ 46.3 MP)
MW = int(round((LON1 - LON0) * COS * K))
MH = int(round((LAT1 - LAT0) * K))


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {
    "lapaz": (-68.12, -16.49),
    "oruro": (-67.11, -17.96),
    "titicaca": (-69.34, -15.93),
    "antofagasta": (-70.40, -23.65),
    "arica": (-70.31, -18.48),
    "ilo": (-71.34, -17.64),
    "santiago": (-70.67, -33.45),
    "lima": (-77.04, -12.05),
    "london": (-0.13, 51.51),
    "thehague": (4.30, 52.07),
}


def _rings(holes=False):
    """Land rings in map px. Skip rings entirely outside the window."""
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    out = []
    for ft in land["features"]:
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ring in (poly[1:] if holes else poly[:1]):
                arr = np.array(ring, np.float64)
                if arr[:, 1].max() < LAT0 - 5 or arr[:, 1].min() > LAT1 + 5:
                    continue
                if arr[:, 0].max() < LON0 - 5 or arr[:, 0].min() > LON1 + 5:
                    continue
                x = (arr[:, 0] - LON0) * COS * K
                y = (LAT1 - arr[:, 1]) * K
                out.append(np.stack([x, y], 1))
    return out


def _ix(axis, val):
    def f(a, b):
        d = b[axis] - a[axis]
        t = (val - a[axis]) / d if d != 0 else 0.0
        return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]
    return f


def _clip(ring, inside, intersect):
    if not ring:
        return ring
    out = []
    for i in range(len(ring)):
        cur, prev = ring[i], ring[i - 1]
        ci, pi = inside(cur), inside(prev)
        if ci:
            if not pi:
                out.append(intersect(prev, cur))
            out.append(cur)
        elif pi:
            out.append(intersect(prev, cur))
    return out


def _country_polys(admin_name):
    c = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_countries.geojson")))
    feats = [f for f in c["features"] if f["properties"]["ADMIN"] == admin_name]
    out = []
    for f in feats:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            arr = np.array(poly[0], np.float64)
            out.append(arr)
    return out


def _bolivia():
    return [np.stack([(r[:, 0] - LON0) * COS * K, (LAT1 - r[:, 1]) * K], 1) for r in _country_polys("Bolivia")]


def _litoral():
    """Approximated pre-1879 Bolivian Litoral coast (modern northern Chile, lat -24.0..-21.45, lon >= -71.5)."""
    out = []
    for arr in _country_polys("Chile"):
        if arr[:, 0].max() < -72 or arr[:, 0].min() < -90:
            continue
        ring = [[float(x), float(y)] for x, y in arr]
        ring = _clip(ring, lambda p: p[1] >= -24.0, _ix(1, -24.0))
        ring = _clip(ring, lambda p: p[1] <= -21.45, _ix(1, -21.45))
        ring = _clip(ring, lambda p: p[0] >= -72.0, _ix(0, -72.0))
        if len(ring) < 4:
            continue
        pts = np.array([M(lo, la) for lo, la in ring], np.float64)
        if np.ptp(pts[:, 0]) < 8 or np.ptp(pts[:, 1]) < 8:
            continue
        out.append(pts)
    return out


def _titicaca_ring():
    """Approximate Lake Titicaca outline on the Peru-Bolivia border."""
    pts = [
        (-69.98, -15.32), (-69.72, -15.20), (-69.38, -15.36), (-69.10, -15.58),
        (-68.90, -15.88), (-68.62, -16.18), (-68.68, -16.46), (-68.96, -16.52),
        (-69.12, -16.22), (-69.42, -16.14), (-69.68, -15.86), (-69.95, -15.62),
    ]
    return np.array([M(lo, la) for lo, la in pts], np.float64)


def _borders():
    """Dashed land borders inside the map window."""
    b = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_boundary_lines_land.geojson")))
    out = []
    for ft in b["features"]:
        g = ft["geometry"]
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for ln in lines:
            arr = np.array(ln, np.float64)
            if arr[:, 1].max() < LAT0 - 2 or arr[:, 1].min() > LAT1 + 2:
                continue
            if arr[:, 0].max() < LON0 - 2 or arr[:, 0].min() > LON1 + 2:
                continue
            out.append(np.stack([(arr[:, 0] - LON0) * COS * K, (LAT1 - arr[:, 1]) * K], 1))
    return out


def _paint_layer(mask, w, h, seed):
    cm = cv2.resize(mask.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(seed)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3))
    st /= st.std() + 1e-6
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.22 - 0.08, 0, 1)
    am *= 1 - 0.30 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.72)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    return am.astype(np.float16), shade.astype(np.float16)


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    f0 = f"{cache}/map0.png"
    if os.path.exists(f0) and os.path.exists(f"{cache}/lit_a.npy"):
        return load(cache)
    w, h = MW, MH
    rings = _rings()
    land = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(land)
    for r in rings:
        if len(r) >= 3:
            d.polygon([tuple(p) for p in r], fill=255)
    for r in _rings(True):
        if len(r) >= 3:
            d.polygon([tuple(p) for p in r], fill=0)
    titi = _titicaca_ring()
    d.polygon([tuple(p) for p in titi], fill=0)
    land = np.asarray(land) > 127

    bol_im = Image.new("L", (w, h), 0)
    db = ImageDraw.Draw(bol_im)
    for r in _bolivia():
        if len(r) >= 3:
            db.polygon([tuple(p) for p in r], fill=255)
    bol = (np.asarray(bol_im) > 127) & land

    lit_im = Image.new("L", (w, h), 0)
    dl = ImageDraw.Draw(lit_im)
    for r in _litoral():
        if len(r) >= 3:
            dl.polygon([tuple(p) for p in r], fill=255)
    lit = (np.asarray(lit_im) > 127) & land
    col = bol | lit

    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42)
    del wav, dist
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.2
    inkm = np.maximum(inkm, col * h1 * 0.68)
    del h1
    h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.1
    inkm = np.maximum(inkm, col * h2 * 0.42)
    del h2
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.36)
    del xx, yy

    im = Image.fromarray((inkm * 255).astype(np.uint8))
    del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=20, period=38):
        res = np.asarray(q, np.float64)
        if len(res) < 2:
            return
        seg = np.hypot(*np.diff(res, axis=0).T)
        L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < 2:
            return
        s = np.arange(0, L[-1], 2.0)
        px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1])
        on = (s % period) < on_len
        for i in range(1, len(s)):
            if on[i] and abs(px[i] - px[i - 1]) < 400:
                d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)

    # 10-degree graticule
    for lon in range(-130, 71, 10):
        dash([M(lon, LAT0), M(lon, LAT1)], 2, on_len=8, period=26)
    for lat in range(-50, 71, 10):
        dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2, on_len=8, period=26)

    # Coastlines (skip huge wraparound jumps)
    for r in rings + _rings(True):
        if len(r) < 4:
            continue
        q = np.vstack([r, r[:1]])
        wd = 6 if np.ptp(r[:, 0]) > 50 else 4
        run = [tuple(q[0])]
        for i in range(len(q) - 1):
            if abs(q[i + 1, 0] - q[i, 0]) > 2000:
                if len(run) > 1:
                    d.line(run, fill=255, width=wd, joint="curve")
                run = [tuple(q[i + 1])]
            else:
                run.append(tuple(q[i + 1]))
        if len(run) > 1:
            d.line(run, fill=255, width=wd, joint="curve")

    # Lake Titicaca shoreline
    d.line([tuple(p) for p in np.vstack([titi, titi[:1]])], fill=255, width=5, joint="curve")

    # Dashed land borders
    for br in _borders():
        dash(br, 4, on_len=18, period=34)

    # City dots
    for c in CITIES.values():
        x, y = M(*c)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255)

    # Compass rose in the South Atlantic
    cx, cy = M(-30, -32)
    R = 165
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=4)
    d.ellipse([cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8], outline=255, width=2)
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2
        rr = R * (1.32 if k % 2 == 0 else 0.8)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.35) * R * 0.2, cy + math.sin(a + 0.35) * R * 0.2)
        r_ = (cx + math.cos(a - 0.35) * R * 0.2, cy + math.sin(a - 0.35) * R * 0.2)
        d.polygon([tip, l, (cx, cy)], fill=255)
        d.line([tip, r_, (cx, cy)], fill=255, width=3)

    def label(text, lon, lat, fname, size, sp):
        f = font(fname, size)
        x, y = M(lon, lat)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
        x -= tw / 2
        for c in text:
            d.text((x, y), c, font=f, fill=235)
            x += f.getlength(c) + sp

    label("PACIFIC  OCEAN", -92, -16, "italic", 112, 20)
    label("ATLANTIC  OCEAN", -39, 17, "italic", 104, 18)
    label("BOLIVIA", -63.8, -16.8, "serif", 56, 11)
    label("PERU", -75.2, -9.2, "serif", 50, 13)
    label("CHILE", -74.0, -33.2, "serif", 38, 8)
    label("BRAZIL", -52.5, -10.5, "serif", 92, 22)
    label("ARGENTINA", -64.4, -34.2, "serif", 52, 12)
    label("PARAGUAY", -58.0, -23.4, "serif", 30, 5)
    label("BRITAIN", -5.2, 55.6, "serif", 40, 8)
    label("NETHERLANDS", 10.6, 53.0, "serif", 26, 4)
    label("FRANCE", 2.2, 46.8, "serif", 44, 10)
    label("SPAIN", -4.0, 40.4, "serif", 44, 10)
    label("AFRICA", 8.0, 12.0, "serif", 98, 26)

    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)

    ya, ys = _paint_layer(bol, w, h, seed=5)
    la, ls = _paint_layer(lit, w, h, seed=17)
    np.save(f"{cache}/yel_a.npy", ya)
    np.save(f"{cache}/yel_s.npy", ys)
    np.save(f"{cache}/lit_a.npy", la)
    np.save(f"{cache}/lit_s.npy", ls)
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3):
        mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    ya = np.load(f"{cache}/yel_a.npy").astype(np.float32)
    ys = np.load(f"{cache}/yel_s.npy").astype(np.float32)
    la = np.load(f"{cache}/lit_a.npy").astype(np.float32)
    ls = np.load(f"{cache}/lit_s.npy").astype(np.float32)
    return mips, ya, ys, la, ls


if __name__ == "__main__":
    import time
    t = time.time()
    mips, *_ = build()
    print(f"atlas built: {MW}x{MH} in {time.time() - t:.1f}s")
    cv2.imwrite(os.path.join(HERE, "out_atlas_preview.png"), mips[3])
