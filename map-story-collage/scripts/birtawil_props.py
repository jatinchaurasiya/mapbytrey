"""Code-drawn halftone cutout props for Bir Tawil (Egypt vs. Sudan)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import cutout, font


def _base(w, h):
    return Image.new("L", (w, h), 255), Image.new("L", (w, h), 0)


def ruler_icon(scale=1.0):
    """Colonial brass/ink straight-edge ruler."""
    w, h = 380, 120
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    box = [22, 34, 358, 86]
    dm.rectangle(box, fill=255)
    dg.rectangle(box, fill=190, outline=28, width=5)
    for x in range(40, 350, 18):
        ln = 24 if ((x - 40) % 54 == 0) else 13
        dg.line([(x, 34), (x, 34 + ln)], fill=28, width=4)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=6, ht=True, seed=11, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def flag_stake(scale=1.0):
    """Homemade planted flag silhouette."""
    w, h = 210, 260
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    pole = [(52, 24), (62, 24), (62, 232), (52, 232)]
    flag = [(62, 34), (178, 52), (168, 122), (62, 112)]
    for d, col in [(dm, 255), (dg, 45)]:
        d.polygon(pole, fill=col)
        d.polygon(flag, fill=col)
    dg.polygon([(62, 60), (174, 72), (171, 96), (62, 86)], fill=210)
    dg.ellipse((106, 67, 130, 91), fill=40)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=15, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def gold_bar(scale=1.0):
    """Artisanal gold bullion ingot cutout."""
    w, h = 260, 170
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    body = [(52, 54), (208, 54), (234, 132), (26, 132)]
    top = [(68, 34), (192, 34), (208, 54), (52, 54)]
    dm.polygon(body, fill=255)
    dm.polygon(top, fill=255)
    dg.polygon(body, fill=110, outline=28, width=5)
    dg.polygon(top, fill=205, outline=28, width=5)
    dg.text((104, 76), "Au", font=font("anton", 40), fill=28)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=19, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def crown_icon(scale=1.0):
    """Playful paper-king crown cutout."""
    w, h = 240, 170
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    pts = [(36, 136), (26, 52), (82, 92), (120, 32), (158, 92), (214, 52), (204, 136)]
    dm.polygon(pts, fill=255)
    dg.polygon(pts, fill=165, outline=28, width=6)
    dg.rectangle([38, 114, 202, 136], fill=70, outline=28, width=4)
    for cx, cy in [(26, 48), (120, 28), (214, 48)]:
        dm.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=255)
        dg.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=220, outline=28, width=4)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=23, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def stamp_badge(text="UNCLAIMED", w=340, h=110):
    pil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    d.rectangle([8, 8, w - 8, h - 8], outline=(29, 28, 32, 240), width=8)
    d.rectangle([20, 20, w - 20, h - 20], outline=(29, 28, 32, 205), width=3)
    fn = font("anton", 46 if len(text) <= 11 else 36)
    tw = int(fn.getlength(text))
    d.text(((w - tw) // 2, (h - 52) // 2), text, font=fn, fill=(29, 28, 32, 240))
    arr = np.array(pil, np.float32)
    arr[..., 3] /= 255.0
    return arr
