"""Engraved map of Australia & surrounding oceans (The Great Emu War, 1932).
Coastlines and borders come from Natural Earth 1:50m (public domain), simplified at this scale.
Two cached yellow-paint layers: full Australia (yel_a/yel_s) and Western Australia (lit_a/lit_s)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import font

STORY_ID = "emu-war-australia-v2"
LON0, LON1, LAT0, LAT1 = 92.0, 174.0, -52.0, 2.0
COS = math.cos(math.radians(27))
K = 60.0                                              # MW=4384, MH=3240 ~ 14.2 MP (fast + tilt margin!)
MW = int(round((LON1 - LON0) * COS * K))
MH = int(round((LAT1 - LAT0) * K))
CACHE_META = {"story": STORY_ID, "lon": [LON0, LON1], "lat": [LAT0, LAT1], "mw": MW, "mh": MH}


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {
    "campion": (118.42, -31.02),
    "perth": (115.86, -31.95),
    "canberra": (149.13, -35.28),
    "sydney": (151.21, -33.87),
    "melbourne": (144.96, -37.81),
    "adelaide": (138.60, -34.93),
    "brisbane": (153.03, -27.47),
    "darwin": (130.84, -12.46),
}


def _rings(holes=False):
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


def _country_polys(admin_name):
    c = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_countries.geojson")))
    feats = [f for f in c["features"] if f["properties"]["ADMIN"] == admin_name]
    out = []
    for f in feats:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            out.append(np.array(poly[0], np.float64))
    return out


def _australia():
    return [np.stack([(r[:, 0] - LON0) * COS * K, (LAT1 - r[:, 1]) * K], 1) for r in _country_polys("Australia")]


def australia_mainland_ll():
    """Return the main Australian continent outer ring in (lon, lat) for live border tracing."""
    polys = _country_polys("Australia")
    main = max(polys, key=lambda a: len(a))
    # Subsample smoothly to ~180 points for buttery real-time outline tracing
    step = max(1, len(main) // 180)
    pts = main[::step]
    return [(float(p[0]), float(p[1])) for p in pts]


def wa_outline_ll():
    """Return clean Western Australia perimeter (coastline west of 129°E + straight 129°E border)."""
    main = max(_country_polys("Australia"), key=lambda a: len(a))
    # Keep western coastal stretch lon <= 129.0
    wa_pts = [p for p in main if p[0] <= 129.05]
    if len(wa_pts) < 10:
        return [(114.0, -22.0), (129.0, -15.0), (129.0, -31.7), (115.0, -34.0)]
    step = max(1, len(wa_pts) // 110)
    pts = [(float(p[0]), float(p[1])) for p in wa_pts[::step]]
    return pts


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
    meta_p = f"{cache}/meta.json"
    if os.path.exists(f0) and os.path.exists(f"{cache}/lit_a.npy") and os.path.exists(meta_p):
        try:
            if json.load(open(meta_p)) == CACHE_META:
                return load(cache)
        except Exception:
            pass
    # Cache missing or belongs to another story/map (e.g. USA/Bolivia) — rebuild fresh!
    print(f"[atlas] Rebuilding fresh engraved map for {STORY_ID} ({MW}x{MH})...", flush=True)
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
    land = np.asarray(land) > 127

    aus_im = Image.new("L", (w, h), 0)
    da = ImageDraw.Draw(aus_im)
    for r in _australia():
        if len(r) >= 3:
            da.polygon([tuple(p) for p in r], fill=255)
    aus = (np.asarray(aus_im) > 127) & land

    # Western Australia mask: lon <= 129.0 inside Australia!
    wa_x = int(round(M(129.0, -25.0)[0]))
    wa = aus.copy()
    wa[:, wa_x:] = False

    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.42)
    del wav, dist
    # Cross-hatch Australia
    h1 = np.abs(((xx + yy) % 14) - 7.0) < 1.2
    inkm = np.maximum(inkm, aus * h1 * 0.56)
    h2 = np.abs(((xx - yy) % 14) - 7.0) < 1.1
    inkm = np.maximum(inkm, wa * h2 * 0.48)
    del h1, h2
    inkm = np.maximum(inkm, (land & ~aus) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.34)
    del xx, yy

    im = Image.fromarray((inkm * 255).astype(np.uint8))
    del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=18, period=34):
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
    for lon in range(100, 171, 10):
        dash([M(lon, LAT0), M(lon, LAT1)], 2, on_len=8, period=26)
    for lat in range(-50, 1, 10):
        dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2, on_len=8, period=26)

    # Coastlines
    for r in rings + _rings(True):
        if len(r) < 4:
            continue
        q = np.vstack([r, r[:1]])
        wd = 6 if np.ptp(r[:, 0]) > 50 else 4
        d.line([tuple(p) for p in q], fill=255, width=wd, joint="curve")

    # Iconic straight Australian state borders (129°E WA, 138°E NT/QLD, 141°E SA/VIC/NSW, 26°S, 29°S)
    dash([M(129.0, -14.8), M(129.0, -31.7)], 5, on_len=16, period=28)
    dash([M(129.0, -26.0), M(141.0, -26.0)], 4, on_len=14, period=26)
    dash([M(138.0, -16.8), M(138.0, -26.0)], 4, on_len=14, period=26)
    dash([M(141.0, -26.0), M(141.0, -38.1)], 4, on_len=14, period=26)
    dash([M(141.0, -29.0), M(153.5, -28.2)], 4, on_len=14, period=26)

    # City dots
    for c in CITIES.values():
        x, y = M(*c)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=255)

    # Compass rose in the Indian Ocean
    cx, cy = M(105, -26)
    R = 148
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

    label("INDIAN  OCEAN", 104, -36, "italic", 76, 14)
    label("TASMAN  SEA", 160, -37, "italic", 60, 10)
    label("AUSTRALIA", 134, -23.5, "serif", 82, 22)
    label("WESTERN", 121.5, -21.5, "serif", 38, 9)
    label("AUSTRALIA", 121.5, -23.3, "serif", 38, 9)
    label("PERTH", 113.8, -32.2, "serif", 26, 4)
    label("CAMPION", 119.5, -30.1, "serif", 26, 4)
    label("CANBERRA", 149.1, -36.5, "serif", 26, 4)
    label("SYDNEY", 153.2, -33.6, "serif", 24, 3)

    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)

    ya, ys = _paint_layer(aus, w, h, seed=11)
    la, ls = _paint_layer(wa, w, h, seed=23)
    np.save(f"{cache}/yel_a.npy", ya)
    np.save(f"{cache}/yel_s.npy", ys)
    np.save(f"{cache}/lit_a.npy", la)
    np.save(f"{cache}/lit_s.npy", ls)
    json.dump(CACHE_META, open(meta_p, "w"))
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
