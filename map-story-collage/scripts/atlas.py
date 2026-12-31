"""Engraved map of Egypt, Sudan, the Red Sea, and Western Europe (Bir Tawil & Hala'ib).
Coastlines and borders come from Natural Earth 1:50m (public domain), simplified at this scale.
Two cached yellow-paint layers: Bir Tawil trapezoid (yel_a/yel_s) and Hala'ib Triangle (lit_a/lit_s).
Story-fingerprinted meta.json prevents stale atlas cache reuse across stories."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import font

STORY_ID = "bir-tawil-egypt-sudan-v1"
LON0, LON1, LAT0, LAT1 = -12.0, 48.0, 9.0, 56.0
COS = math.cos(math.radians(28))
K = 92.0                                              # MW=4874, MH=4324 ~ 21.1 MP (crisp border zooms + tilt margin!)
MW = int(round((LON1 - LON0) * COS * K))
MH = int(round((LAT1 - LAT0) * K))
CACHE_META = {"story": STORY_ID, "lon": [LON0, LON1], "lat": [LAT0, LAT1], "mw": MW, "mh": MH}


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {
    "cairo": (31.24, 30.04),
    "aswan": (32.90, 24.09),
    "khartoum": (32.56, 15.50),
    "birtawil": (33.74, 21.87),
    "halaib": (36.12, 22.47),
    "shalateen": (35.58, 23.13),
    "london": (-0.13, 51.51),
}


def bir_tawil_ll():
    """Exact Bir Tawil trapezoid vertices (clockwise from NW)."""
    return [
        (33.167, 22.000),
        (34.080, 22.000),
        (34.000, 21.767),
        (33.553, 21.725),
    ]


def halaib_ll():
    """Approximate Hala'ib Triangle vertices (22nd parallel south, 1902 NW line, Red Sea coast)."""
    return [
        (34.080, 22.000),
        (35.560, 23.150),
        (35.720, 23.020),
        (36.020, 22.620),
        (36.350, 22.340),
        (36.880, 22.000),
    ]


def line_1899_ll():
    """Straight political boundary along the 22nd parallel north (Jan 19, 1899)."""
    return [(25.0, 22.0), (33.167, 22.0), (34.080, 22.0), (36.880, 22.0)]


def line_1902_ll():
    """Administrative tribal boundary (Nov 4, 1902) dipping south around Bir Tawil & north around Hala'ib."""
    return [
        (25.0, 22.0),
        (33.167, 22.0),
        (33.553, 21.725),
        (34.000, 21.767),
        (34.080, 22.0),
        (35.560, 23.150),
        (36.880, 22.0),
    ]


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
                out.append(np.stack([(arr[:, 0] - LON0) * COS * K, (LAT1 - arr[:, 1]) * K], 1))
    return out


def _borders():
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


def _paint_layer(mask, w, h, seed):
    cm = cv2.resize(mask.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(seed)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3))
    st /= st.std() + 1e-6
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.20 - 0.06, 0, 1)
    am *= 1 - 0.26 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.74)
    shade = np.clip(1 + 0.05 * st, 0.86, 1.1)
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

    # Highlight masks: Bir Tawil (yel) & Hala'ib Triangle (lit)
    bt_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(bt_im).polygon([M(*p) for p in bir_tawil_ll()], fill=255)
    bt = (np.asarray(bt_im) > 127) & land

    hal_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(hal_im).polygon([M(*p) for p in halaib_ll()], fill=255)
    hal = (np.asarray(hal_im) > 127) & land
    # Also subtle Egypt & Sudan cross-hatch context
    eg_im = Image.new("L", (w, h), 0)
    for r in _country_polys("Egypt"):
        if len(r) >= 3:
            ImageDraw.Draw(eg_im).polygon([M(*p) for p in r], fill=255)
    eg = (np.asarray(eg_im) > 127) & land
    col = bt | hal

    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx / 46)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 64) * 0.40)
    del wav, dist
    # Tighter hatch inside disputed Bir Tawil + Hala'ib
    h1 = np.abs(((xx + yy) % 13) - 6.5) < 1.3
    inkm = np.maximum(inkm, col * h1 * 0.65)
    h2 = np.abs(((xx - yy) % 13) - 6.5) < 1.2
    inkm = np.maximum(inkm, hal * h2 * 0.45)
    del h1, h2
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 24) - 12) < 1.0) * 0.30)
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
    for lon in range(-10, 46, 10):
        dash([M(lon, LAT0), M(lon, LAT1)], 2, on_len=8, period=26)
    for lat in range(10, 56, 10):
        dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2, on_len=8, period=26)
    # Emphasize the famous 22nd parallel north!
    dash([M(22.0, 22.0), M(40.0, 22.0)], 3, on_len=16, period=26)

    # Coastlines
    for r in rings + _rings(True):
        if len(r) < 4:
            continue
        q = np.vstack([r, r[:1]])
        wd = 6 if np.ptp(r[:, 0]) > 50 else 4
        d.line([tuple(p) for p in q], fill=255, width=wd, joint="curve")

    # Dashed land borders
    for br in _borders():
        dash(br, 4, on_len=18, period=32)

    # City dots
    for c in CITIES.values():
        x, y = M(*c)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=255)

    # Compass rose in the eastern Mediterranean / Arabian Sea
    cx, cy = M(41.5, 16.5)
    R = 135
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

    label("RED  SEA", 38.3, 21.8, "italic", 46, 12)
    label("MEDITERRANEAN  SEA", 22.0, 34.5, "italic", 56, 12)
    label("EGYPT", 29.5, 26.8, "serif", 92, 22)
    label("SUDAN", 29.8, 17.5, "serif", 92, 22)
    label("LIBYA", 18.0, 26.5, "serif", 66, 16)
    label("SAUDI  ARABIA", 43.0, 24.5, "serif", 58, 12)
    label("BRITAIN", -1.5, 53.5, "serif", 42, 8)
    label("FRANCE", 2.5, 46.8, "serif", 46, 10)
    label("ITALY", 12.5, 42.5, "serif", 40, 8)
    label("CAIRO", 31.2, 30.8, "serif", 28, 4)
    label("ASWAN", 31.5, 24.2, "serif", 24, 3)
    label("KHARTOUM", 32.5, 14.3, "serif", 28, 4)

    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)

    ya, ys = _paint_layer(bt, w, h, seed=11)
    la, ls = _paint_layer(hal, w, h, seed=29)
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
