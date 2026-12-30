"""Code-drawn halftone cutout props for The Emu War (1932)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import cutout


def _base(w, h):
    return Image.new("L", (w, h), 255), Image.new("L", (w, h), 0)


def emu_bird(scale=1.0, flip=False):
    """Iconic tall striding emu silhouette in crisp halftone ink cutout."""
    w, h = 280, 320
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    # Body (shaggy oval)
    body = (65, 130, 198, 222)
    # Neck curved up
    neck = [(160, 146), (178, 92), (186, 56), (198, 52), (196, 98), (188, 152)]
    # Head + beak
    head = (176, 30, 214, 62)
    beak = [(210, 44), (242, 48), (210, 56)]
    # Legs (long running stride!)
    leg1 = [(118, 212), (96, 258), (82, 294), (62, 296)]
    leg2 = [(146, 214), (168, 256), (190, 292), (212, 294)]
    # Draw mask + body shading
    for d, col in [(dm, 255), (dg, 46)]:
        d.ellipse(body, fill=col)
        d.polygon(neck, fill=col)
        d.ellipse(head, fill=col)
        d.polygon(beak, fill=col)
        d.line(leg1, fill=col, width=10)
        d.line(leg2, fill=col, width=10)
        # Tail tuft
        d.polygon([(70, 168), (44, 188), (58, 206), (88, 196)], fill=col)
    # Lighter feathered highlight arcs
    dg.arc((78, 142, 186, 210), start=200, end=330, fill=145, width=4)
    dg.arc((88, 158, 178, 216), start=190, end=320, fill=115, width=3)
    # Crisp eye
    dg.ellipse((196, 40, 204, 48), fill=235)
    dg.ellipse((198, 42, 202, 46), fill=20)
    ga, ma = np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0
    if flip:
        ga, ma = np.fliplr(ga), np.fliplr(ma)
    c = cutout(ga, ma, edge=7, ht=True, seed=14, shadow=True)
    if scale != 1.0:
        c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return c


def ammo_crate(scale=1.0):
    """Wooden 1932 .303 ammo crate cutout."""
    w, h = 290, 210
    g, m = _base(w, h)
    dg, dm = ImageDraw.Draw(g), ImageDraw.Draw(m)
    box = [36, 44, 254, 172]
    dm.rectangle(box, fill=255)
    dg.rectangle(box, fill=120, outline=28, width=6)
    dg.rectangle([48, 56, 242, 82], fill=80, outline=28, width=3)
    dg.rectangle([48, 134, 242, 160], fill=80, outline=28, width=3)
    # Side handles
    dm.rectangle([22, 92, 40, 124], fill=255)
    dg.rectangle([22, 92, 40, 124], fill=60, outline=28, width=4)
    dm.rectangle([250, 92, 268, 124], fill=255)
    dg.rectangle([250, 92, 268, 124], fill=60, outline=28, width=4)
    # Stencil "10K" bullets badge
    dg.rectangle([94, 88, 196, 128], fill=215, outline=28, width=3)
    c = cutout(np.array(g, np.float32) / 255.0, np.array(m, np.float32) / 255.0, edge=7, ht=True, seed=21, shadow=True)
    if scale != 1.0:
        c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return c


def bounty_stamp(text="BOUNTY PAID", w=340, h=110):
    """Bold charcoal rubber-stamp graphic cutout."""
    g = np.zeros((h, w, 4), np.float32)
    pil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    d.rectangle([8, 8, w - 8, h - 8], outline=(29, 28, 32, 235), width=8)
    d.rectangle([20, 20, w - 20, h - 20], outline=(29, 28, 32, 200), width=3)
    from lib import font
    fn = font("anton", 46 if len(text) <= 12 else 36)
    tw = int(fn.getlength(text))
    d.text(((w - tw) // 2, (h - 52) // 2), text, font=fn, fill=(29, 28, 32, 240))
    arr = np.array(pil, np.float32)
    arr[..., 3] /= 255.0
    return arr
