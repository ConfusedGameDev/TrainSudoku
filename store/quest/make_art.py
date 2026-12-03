"""Tsugi XR store art: covers, hero, icon, spatialized tile. Usage: python make_art.py <repo> <outdir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

repo, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

INK = (31, 35, 33)
PAPER = (244, 245, 242)
LINE = (154, 205, 50)
DASH = (31, 35, 33)

icon = Image.open(os.path.join(repo, "Assets/02.Graphics/Ui/Icon/ios/AppIcon-1024.png")).convert("RGB")
pip_src = Image.open(os.path.join(repo, "Assets/02.Graphics/XR/Pip/pip-cheer.png")).convert("RGBA")


def sticker(img, px):
    """Pip's line work is the same ink as the background, so give him a paper outline to read against it."""
    from PIL import ImageFilter
    pad = px + 2
    big = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(img, (pad, pad))
    a = big.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    ring = a.filter(ImageFilter.MaxFilter(px * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8))
    base = Image.new("RGBA", big.size, PAPER + (0,))
    base.putalpha(ring)
    base.alpha_composite(big)
    return base.crop((pad, pad, pad + img.width, pad + img.height))


pip = sticker(pip_src, 14)
title_font = os.path.join(repo, "Assets/02.Graphics/Fonts/BarlowCondensed-SemiBold.ttf")


def roundel(size):
    """The app mark cut to its ring: the 1024 icon is ink outside the ring, so crop to the ring's bounding box."""
    # Ring outer radius measured on the centre row of the 1024 icon.
    row = [icon.getpixel((x, 512)) for x in range(1024)]
    left = next(x for x, p in enumerate(row) if p == LINE or (abs(p[0] - LINE[0]) < 20 and abs(p[1] - LINE[1]) < 20))
    r = 512 - left
    box = (512 - r, 512 - r, 512 + r, 512 + r)
    disc = icon.crop(box).resize((size, size), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    disc.putalpha(mask.resize((size, size), Image.LANCZOS))
    return disc


def track(draw, w, y, h):
    """The line-coloured rail band with ink sleepers, as on the Play feature graphic."""
    draw.rectangle((0, y, w, y + h), fill=LINE)
    dash, gap, t = int(h * 1.4), int(h * 0.9), max(2, h // 5)
    x = -dash // 2
    while x < w:
        draw.rectangle((x, y + h // 2 - t // 2, x + dash, y + h // 2 + t // 2), fill=DASH)
        x += dash + gap


def text_w(draw, s, font):
    b = draw.textbbox((0, 0), s, font=font)
    return b[2] - b[0], b[3] - b[1], b


def compose(w, h, layout):
    img = Image.new("RGBA", (w, h), INK + (255,))
    d = ImageDraw.Draw(img)
    band = max(24, int(h * 0.045))
    track(d, w, h - int(band * 2.2), band)

    if layout == "wide":
        f = 1.0
        while True:  # shrink until roundel, title and Pip fit in 86% of the width
            rs = int(h * 0.42 * f)
            font = ImageFont.truetype(title_font, int(h * 0.36 * f))
            tw, th, tb = text_w(d, "TSUGI", font)
            ps = int(h * 0.58 * f)
            gap = int(h * 0.07 * f)
            total = rs + gap + tw + gap + ps
            if total <= 0.86 * w: break
            f *= 0.95
        x0 = (w - total) // 2
        cy = int(h * 0.45)
        img.alpha_composite(roundel(rs), (x0, cy - rs // 2))
        d.text((x0 + rs + gap - tb[0], cy - th // 2 - tb[1]), "TSUGI", font=font, fill=PAPER)
        p = pip.resize((ps, ps), Image.LANCZOS)
        img.alpha_composite(p, (x0 + rs + gap + tw + gap, h - int(band * 2.2) - ps + int(ps * 0.02)))
    else:  # tall or square: stacked
        sq = layout == "square"
        rs = int(min(w, h) * (0.27 if sq else 0.40))
        font = ImageFont.truetype(title_font, int(min(w, h) * (0.19 if sq else 0.26)))
        tw, th, tb = text_w(d, "TSUGI", font)
        ps = int(min(w, h) * (0.33 if sq else 0.46))
        ry = int(h * (0.07 if sq else 0.12))
        img.alpha_composite(roundel(rs), ((w - rs) // 2, ry))
        ty = ry + rs + int(h * 0.03)
        d.text(((w - tw) // 2 - tb[0], ty - tb[1]), "TSUGI", font=font, fill=PAPER)
        p = pip.resize((ps, ps), Image.LANCZOS)
        img.alpha_composite(p, ((w - ps) // 2, h - int(band * 2.2) - ps + int(ps * 0.02)))
    return img.convert("RGB")


def save(img, name):
    path = os.path.join(out, name)
    img.save(path, "PNG")
    print(name, img.size, img.mode)


save(compose(2560, 1440, "wide"), "cover-landscape-2560x1440.png")
save(compose(1440, 1440, "square"), "cover-square-1440x1440.png")
save(compose(1008, 1440, "tall"), "cover-portrait-1008x1440.png")
save(compose(3000, 900, "wide"), "hero-3000x900.png")
save(icon.resize((512, 512), Image.LANCZOS), "icon-512.png")

# Spatialized tile: solid ink-and-track background, transparent foreground with the roundel inside the 392 safe area.
bg = Image.new("RGB", (512, 512), INK)
track(ImageDraw.Draw(bg), 512, 512 - 70, 30)
save(bg, "tile-background-512.png")
fg = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
fg.alpha_composite(roundel(360), (76, 60))
fg.save(os.path.join(out, "tile-foreground-512.png"), "PNG")
print("tile-foreground-512.png", fg.size, fg.mode)
