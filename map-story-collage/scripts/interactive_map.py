"""Interactive Map Overlays for MapByTrey (works in both 16:9 and 9:16!).
Makes every map shot genuinely dynamic & engaging:
- Live animated traced country/state border outlines (bright mustard glow halo + thick ink line + moving tip)
- Pulsing concentric radar ping rings around key cities with crisp taped label callouts
- Animated dashed curved tactical/route arrows with oriented traveling arrowheads + distance pills
- Hand-drawn wobbly marker circling loops spotlighting battle/border zones
- Subtle radial editorial spotlight dimming outside active region."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import W, H, INK, YEL, font


def _w2s(lon, lat, cam, M_fn):
    mx, my = M_fn(lon, lat)
    cx, cy, z, ang = cam
    dx, dy = (mx - cx) * z, (my - cy) * z
    a = math.radians(-ang)
    return W / 2 + dx * math.cos(a) - dy * math.sin(a), H / 2 + dx * math.sin(a) + dy * math.cos(a)


def spotlight_focus(cv, lon, lat, cam, M_fn, rx=420, ry=420, strength=0.28):
    """Subtly dim the outer parchment edge so the highlighted region & outlines POP."""
    cx, cy = _w2s(lon, lat, cam, M_fn)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - cx) / max(80.0, float(rx))) ** 2 + ((yy - cy) / max(80.0, float(ry))) ** 2
    dim = np.clip((d2 - 0.65) * 0.45, 0.0, 1.0) * strength
    cv[:] = cv * (1.0 - dim[..., None]) + INK[None, None, :] * (dim[..., None] * 0.65)


def trace_outline(cv, poly_ll, cam, M_fn, prog, close=True, width=6, glow_w=16, f=0):
    """Trace an animated glowing-yellow + bold charcoal-ink perimeter along a real lon/lat polygon!"""
    if prog <= 0.01 or len(poly_ll) < 3:
        return
    pts = [_w2s(lo, la, cam, M_fn) for lo, la in poly_ll]
    if close:
        pts.append(pts[0])
    # Arc-length parameterization for buttery constant-speed live tracing
    arr = np.array(pts, np.float64)
    segs = np.hypot(np.diff(arr[:, 0]), np.diff(arr[:, 1]))
    L = np.concatenate([[0.0], np.cumsum(segs)])
    tot = L[-1]
    if tot < 10:
        return
    cur_len = tot * min(1.0, prog)
    s = np.arange(0.0, cur_len + 1.0, 5.0)
    px = np.interp(s, L, arr[:, 0])
    py = np.interp(s, L, arr[:, 1])
    draw_pts = [(float(x), float(y)) for x, y in zip(px, py)]
    if len(draw_pts) < 2:
        return

    # 1. Warm mustard highlighter halo glow underneath
    ov = np.zeros((H, W, 3), np.float32)
    am = np.zeros((H, W), np.float32)
    poly_i = np.array(draw_pts, np.int32).reshape(-1, 1, 2)
    cv2.polylines(ov, [poly_i], False, (237, 189, 46), thickness=glow_w, lineType=cv2.LINE_AA)
    cv2.polylines(am, [poly_i], False, 0.72, thickness=glow_w, lineType=cv2.LINE_AA)
    am = cv2.GaussianBlur(am, (0, 0), 3.0)
    cv[:] = cv * (1.0 - am[..., None]) + ov * am[..., None]

    # 2. Crisp dark charcoal ink outline + subtle pulsing dot tip while drawing!
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.line(draw_pts, fill=(29, 28, 32), width=width, joint="curve")
    if prog < 0.99:
        tx, ty = draw_pts[-1]
        r = 12 + int(math.sin(f * 0.6) * 3)
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(237, 189, 46), outline=(29, 28, 32), width=4)
    cv[:] = np.array(pil, np.float32)


def radar_ping(cv, lon, lat, cam, M_fn, f, label="", sub="", offset=(0, -56)):
    """Pulsing concentric radar ping rings + bold city pin + crisp taped label callout."""
    x, y = _w2s(lon, lat, cam, M_fn)
    # Two staggered expanding radar rings
    for phase_off in (0.0, 0.5):
        u = ((f / 32.0) + phase_off) % 1.0
        rad = int(12 + u * 54)
        alpha = (1.0 - u) ** 1.4 * 0.78
        ov = np.zeros((H, W), np.float32)
        cv2.circle(ov, (int(x), int(y)), rad, alpha, thickness=4, lineType=cv2.LINE_AA)
        cv[:] = cv * (1.0 - ov[..., None]) + INK[None, None, :] * ov[..., None]

    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Yellow bullseye pin
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(237, 189, 46), outline=(29, 28, 32), width=4)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(29, 28, 32))

    if label:
        fl = font("anton", 30)
        tw = int(fl.getlength(label))
        lx = int(max(36, min(W - tw - 150, x + offset[0] - tw // 2)))
        ly = int(max(180, min(H - 420, y + offset[1])))
        # Leader line connecting pin to badge
        d.line([(x, y - 13), (lx + tw // 2, ly + 40)], fill=(29, 28, 32), width=3)
        d.rectangle([lx - 12, ly - 4, lx + tw + 12, ly + 40], fill=(29, 28, 32), outline=(247, 244, 237), width=3)
        d.text((lx, ly - 1), label, font=fl, fill=(237, 189, 46))
        if sub:
            fs = font("elite", 20)
            sw = int(fs.getlength(sub))
            d.rectangle([lx - 12, ly + 40, lx + max(tw, sw) + 12, ly + 68], fill=(247, 244, 237), outline=(29, 28, 32), width=2)
            d.text((lx - 4, ly + 44), sub, font=fs, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def tactical_arrow(cv, p0_ll, p1_ll, cam, M_fn, prog, label="", bend=-110):
    """Animated curved dashed route/attack arrow with a real oriented arrowhead + yellow distance pill."""
    if prog <= 0.01:
        return
    x0, y0 = _w2s(p0_ll[0], p0_ll[1], cam, M_fn)
    x1, y1 = _w2s(p1_ll[0], p1_ll[1], cam, M_fn)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + bend
    n = 60
    kmax = max(2, int(n * min(1.0, prog)))
    pts = [((1 - i / (n - 1)) ** 2 * x0 + 2 * (1 - i / (n - 1)) * (i / (n - 1)) * mx + (i / (n - 1)) ** 2 * x1,
            (1 - i / (n - 1)) ** 2 * y0 + 2 * (1 - i / (n - 1)) * (i / (n - 1)) * my + (i / (n - 1)) ** 2 * y1)
           for i in range(kmax)]

    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    # Yellow under-glow dashed trail + crisp black ink dashes
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=(237, 189, 46), width=13)
        d.line([pts[i], pts[i + 1]], fill=(29, 28, 32), width=6)

    # Oriented triangular arrowhead right at the traveling tip!
    if len(pts) >= 2:
        tx, ty = pts[-1]
        px, py = pts[-2]
        ang = math.atan2(ty - py, tx - px)
        L_hd = 28
        spread = 0.52
        p_l = (tx - L_hd * math.cos(ang - spread), ty - L_hd * math.sin(ang - spread))
        p_r = (tx - L_hd * math.cos(ang + spread), ty - L_hd * math.sin(ang + spread))
        tip = (tx + 8 * math.cos(ang), ty + 8 * math.sin(ang))
        d.polygon([tip, p_l, p_r], fill=(237, 189, 46), outline=(29, 28, 32))
        d.line([tip, p_l, p_r, tip], fill=(29, 28, 32), width=4)

    if label and prog > 0.42:
        fl = font("elite", 26)
        tw = int(fl.getlength(label))
        lx = int(max(36, min(W - tw - 140, mx - tw / 2)))
        ly = int(max(240, min(H - 460, my - 56)))
        d.rectangle([lx - 14, ly - 6, lx + tw + 14, ly + 34], fill=(237, 189, 46), outline=(29, 28, 32), width=3)
        d.text((lx, ly), label, font=fl, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)


def hand_circle(cv, lon, lat, cam, M_fn, rx, ry, prog, f, label=""):
    """Hand-drawn wobbly marker loop circling a map zone live."""
    if prog <= 0.01:
        return
    cx, cy = _w2s(lon, lat, cam, M_fn)
    n = 72
    kmax = max(2, int(n * min(1.0, prog)))
    pts = []
    for i in range(kmax):
        a = -math.pi / 2 + (i / (n - 1)) * math.pi * 2.12
        wob = 1.0 + 0.045 * math.sin(i * 0.7 + (f // 8))
        pts.append((cx + math.cos(a) * rx * wob, cy + math.sin(a) * ry * wob))
    pil = Image.fromarray(np.clip(cv, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(pil)
    d.line(pts, fill=(237, 189, 46), width=14, joint="curve")
    d.line(pts, fill=(29, 28, 32), width=6, joint="curve")
    if label and prog > 0.6:
        fm = font("marker", 34)
        tw = int(fm.getlength(label))
        lx = int(max(36, min(W - tw - 140, cx - tw // 2)))
        ly = int(max(240, min(H - 460, cy + ry + 14)))
        d.rectangle([lx - 12, ly - 4, lx + tw + 12, ly + 44], fill=(247, 244, 237), outline=(29, 28, 32), width=3)
        d.text((lx, ly), label, font=fm, fill=(29, 28, 32))
    cv[:] = np.array(pil, np.float32)
