"""Code-drawn halftone cutout props for The Pig War (1859, San Juan Island)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import cutout, font


def _base(w, h):
    return Image.new("L", (w, h), 255), Image.new("L", (w, h), 0)


def pig_icon(scale=1.0):
    """Bold vintage woodcut-style Berkshire pig silhouette cutout."""
    w, h = 320, 220
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    # Body + snout + curly tail + ears + 4 legs
    body = (58, 56, 250, 162)
    snout = (244, 102, 284, 136)
    ear1 = [(210, 68), (228, 30), (242, 68)]
    ear2 = [(186, 68), (200, 38), (214, 70)]
    legs = [(88, 148, 114, 198), (118, 148, 140, 194), (190, 148, 214, 198), (216, 148, 238, 194)]
    for d, col in [(dm, 255), (dg, 42)]:
        d.ellipse(body, fill=col)
        d.rounded_rectangle(snout, radius=8, fill=col)
        d.polygon(ear1, fill=col)
        d.polygon(ear2, fill=col)
        for lg in legs:
            d.rounded_rectangle(lg, radius=5, fill=col)
        # Curly tail
        d.arc((30, 78, 70, 118), start=30, end=310, fill=col, width=9)
    # Light belly band + eye + nostril + crisp ink accents
    dg.ellipse((78, 72, 232, 146), fill=98)
    dg.ellipse((220, 92, 232, 104), fill=238)
    dg.ellipse((224, 96, 229, 101), fill=22)
    dg.ellipse((264, 112, 270, 122), fill=22)
    dg.ellipse((273, 112, 279, 122), fill=22)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=11, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def potato_icon(scale=1.0):
    """Chunky vintage halftone potato cutout."""
    w, h = 260, 190
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    pts = [(44, 112), (56, 62), (112, 36), (178, 42), (222, 82), (218, 128), (168, 158), (94, 154)]
    dm.polygon(pts, fill=255)
    dg.polygon(pts, fill=142, outline=28, width=6)
    dg.ellipse((76, 62, 134, 94), fill=182)
    for ex, ey in [(96, 78), (156, 68), (178, 116), (124, 128), (76, 118)]:
        dg.ellipse((ex - 5, ey - 4, ex + 5, ey + 4), fill=38)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=19, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def cannon_icon(scale=1.0):
    """19th-century coastal field cannon cutout."""
    w, h = 320, 180
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    barrel = [(76, 56), (264, 42), (268, 66), (80, 92)]
    carriage = [(64, 118), (186, 86), (192, 108), (72, 140)]
    wheel = (118, 78, 204, 164)
    for d, col in [(dm, 255), (dg, 36)]:
        d.polygon(barrel, fill=col)
        d.polygon(carriage, fill=col)
        d.ellipse(wheel, fill=col)
    dg.ellipse((134, 94, 188, 148), fill=228, outline=30, width=5)
    dg.ellipse((152, 112, 170, 130), fill=30)
    dg.ellipse((254, 40, 276, 66), fill=72, outline=24, width=4)
    # Cross spokes
    for a, b in [((161, 94), (161, 148)), ((134, 121), (188, 121))]:
        dg.line([a, b], fill=30, width=5)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=6, ht=True, seed=23, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def warship_icon(scale=1.0):
    """Royal Navy 1859 wooden steam frigate silhouette cutout."""
    w, h = 330, 200
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    hull = [(36, 122), (272, 122), (298, 108), (274, 162), (56, 162)]
    masts = [(104, 34, 114, 126), (168, 22, 178, 126), (226, 44, 236, 126)]
    sail1 = [(92, 48), (128, 48), (124, 92), (96, 92)]
    sail2 = [(154, 36), (194, 36), (188, 86), (158, 86)]
    funnel = (134, 72, 152, 124)
    for d, col in [(dm, 255), (dg, 38)]:
        d.polygon(hull, fill=col)
        for ms in masts:
            d.rectangle(ms, fill=col)
        d.polygon(sail1, fill=col)
        d.polygon(sail2, fill=col)
        d.rectangle(funnel, fill=col)
    # Crisp light sails + gun ports
    dg.polygon([(95, 52), (125, 52), (122, 88), (98, 88)], fill=222)
    dg.polygon([(157, 40), (191, 40), (186, 82), (161, 82)], fill=222)
    for gx in range(74, 256, 26):
        dg.rectangle([gx, 134, gx + 10, 144], fill=232)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=6, ht=True, seed=29, shadow=True)
    return cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale != 1.0 else c


def stamp_badge(text="REFUSED", w=340, h=110):
    pil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    d.rectangle([8, 8, w - 8, h - 8], outline=(29, 28, 32, 240), width=8)
    d.rectangle([20, 20, w - 20, h - 20], outline=(29, 28, 32, 205), width=3)
    fn = font("anton", 48 if len(text) <= 10 else 36)
    tw = int(fn.getlength(text))
    d.text(((w - tw) // 2, (h - 54) // 2), text, font=fn, fill=(29, 28, 32, 240))
    arr = np.array(pil, np.float32)
    arr[..., 3] /= 255.0
    return arr
