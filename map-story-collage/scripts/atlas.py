"""Engraved map of the Pacific Northwest & San Juan Islands (The Pig War, 1859).
Coastlines and borders come from Natural Earth 1:50m (public domain), simplified at this scale.
Two cached yellow-paint layers: San Juan Island (yel_a/yel_s) and neighboring Orcas/Lopez context (lit_a/lit_s).
Story-fingerprinted meta.json prevents stale atlas cache reuse across stories."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import font

STORY_ID = "pig-war-san-juan-v1"
LON0, LON1, LAT0, LAT1 = -126.5, -120.5, 46.5, 50.8
COS = math.cos(math.radians(48.5))
K = 1200.0                                            # MW=4771, MH=5160 ~ 24.6 MP (razor-sharp San Juan zoom!)
MW = int(round((LON1 - LON0) * COS * K))
MH = int(round((LAT1 - LAT0) * K))
CACHE_META = {"story": STORY_ID, "lon": [LON0, LON1], "lat": [LAT0, LAT1], "mw": MW, "mh": MH}


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {
    "victoria": (-123.36, 48.43),
    "seattle": (-122.33, 47.61),
    "bellingham": (-122.48, 48.75),
    "english_camp": (-123.15, 48.59),
    "american_camp": (-123.02, 48.47),
    "san_juan": (-123.09, 48.54),
}


def san_juan_ll():
    """San Juan Island polygon from Natural Earth 1:50m (public domain)."""
    return [
        (-123.013, 48.501),
        (-122.987, 48.468),
        (-123.094, 48.489),
        (-123.140, 48.508),
        (-123.153, 48.526),
        (-123.170, 48.587),
        (-123.162, 48.606),
        (-123.114, 48.613),
        (-123.024, 48.538),
    ]


def haro_strait_ll():
    """Haro Strait (US claim & final 1872 boundary west of San Juan Island)."""
    return [
        (-122.98, 49.00),
        (-123.18, 48.76),
        (-123.22, 48.56),
        (-123.19, 48.40),
        (-123.38, 48.24),
    ]


def rosario_strait_ll():
    """Rosario Strait (British claim east of San Juan Islands)."""
    return [
        (-122.98, 49.00),
        (-122.74, 48.76),
        (-122.71, 48.54),
        (-122.75, 48.36),
        (-123.05, 48.24),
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
                if arr[:, 1].max() < LAT0 - 2 or arr[:, 1].min() > LAT1 + 2:
                    continue
                if arr[:, 0].max() < LON0 - 2 or arr[:, 0].min() > LON1 + 2:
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
            if arr[:, 1].max() < LAT0 - 1 or arr[:, 1].min() > LAT1 + 1:
                continue
            if arr[:, 0].max() < LON0 - 1 or arr[:, 0].min() > LON1 + 1:
                continue
            out.append(np.stack([(arr[:, 0] - LON0) * COS * K, (LAT1 - arr[:, 1]) * K], 1))
    return out


def _neighbor_islands():
    """Find Orcas & Lopez Island polygons in NE 50m for soft secondary context wash."""
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    out = []
    for ft in land["features"]:
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            arr = np.array(poly[0], np.float64)
            lo0, lo1 = arr[:, 0].min(), arr[:, 0].max()
            la0, la1 = arr[:, 1].min(), arr[:, 1].max()
            if -123.02 <= lo0 and lo1 <= -122.74 and 48.40 <= la0 and la1 <= 48.74:
                out.append(arr)
    return out


def _paint_layer(mask, w, h, seed):
    cm = cv2.resize(mask.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(seed)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (45, 3))
    st /= st.std() + 1e-6
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 3)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.16 - 0.05, 0, 1)
    am *= 1 - 0.22 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.78)
    shade = np.clip(1 + 0.05 * st, 0.88, 1.1)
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

    # Highlight masks: San Juan Island (yel) & neighboring Orcas/Lopez (lit)
    sj_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sj_im).polygon([M(*p) for p in san_juan_ll()], fill=255)
    sj = np.asarray(sj_im) > 127

    nb_im = Image.new("L", (w, h), 0)
    for arr in _neighbor_islands():
        ImageDraw.Draw(nb_im).polygon([M(p[0], p[1]) for p in arr], fill=255)
    nb = (np.asarray(nb_im) > 127) & (~sj)
    col = sj | nb

    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(9, 2.2), (21, 1.8), (35, 1.5), (52, 1.3)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 4 * np.sin(xx / 44)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 68) * 0.38)
    del wav, dist
    # Diagonal hatch inside San Juan Island & neighboring archipelago
    h1 = np.abs(((xx + yy) % 12) - 6.0) < 1.3
    inkm = np.maximum(inkm, sj * h1 * 0.55)
    inkm = np.maximum(inkm, nb * h1 * 0.25)
    del h1
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.28) % 26) - 13) < 1.0) * 0.26)
    del xx, yy

    im = Image.fromarray((inkm * 255).astype(np.uint8))
    del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=20, period=36):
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

    # 1-degree graticule
    for lon in range(-126, -120):
        dash([M(lon, LAT0), M(lon, LAT1)], 2, on_len=10, period=28)
    for lat in range(47, 51):
        dash([(0, M(0, lat)[1]), (w, M(0, lat)[1])], 2, on_len=10, period=28)
    # Emphasize the 49th parallel US-Canada treaty line!
    dash([M(-126.5, 49.0), M(-120.5, 49.0)], 5, on_len=24, period=38)

    # Coastlines (extra crisp around islands)
    for r in rings + _rings(True):
        if len(r) < 4:
            continue
        q = np.vstack([r, r[:1]])
        wd = 6 if np.ptp(r[:, 0]) > 250 else 5
        d.line([tuple(p) for p in q], fill=255, width=wd, joint="curve")

    # Dashed land borders from NE 50m
    for br in _borders():
        dash(br, 5, on_len=22, period=36)

    # City dots (Seattle, Victoria, Bellingham)
    for key in ("victoria", "seattle", "bellingham"):
        x, y = M(*CITIES[key])
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=255)

    # Compass rose out in the Pacific west of Olympic Peninsula
    cx, cy = M(-125.1, 47.4)
    R = 145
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
            d.text((x, y), c, font=f, fill=238)
            x += f.getlength(c) + sp

    label("CANADA", -122.4, 49.65, "serif", 96, 22)
    label("WASHINGTON", -122.0, 47.30, "serif", 74, 14)
    label("VANCOUVER  ISLAND", -124.25, 49.12, "serif", 48, 8)
    label("STRAIT OF JUAN DE FUCA", -123.75, 48.27, "italic", 36, 5)
    label("49°N  BORDER", -121.85, 49.06, "italic", 32, 5)
    label("VICTORIA", -123.48, 48.36, "serif", 30, 4)
    label("SEATTLE", -122.33, 47.66, "serif", 30, 4)
    label("BELLINGHAM", -122.44, 48.80, "serif", 28, 4)

    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)

    ya, ys = _paint_layer(sj, w, h, seed=17)
    la, ls = _paint_layer(nb, w, h, seed=31)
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
