"""Channel art for YouTube + LinkedIn from the existing brand (app icon, reel colours, Manrope) → docs/au-promo-video/brand/.

  promo/.venv/bin/python promo/publish/xpost_brand.py

YouTube: avatar 800×800, banner 2560×1440 with everything inside the 1546×423 safe area (visible on every device).
LinkedIn page: logo 400×400, cover 1128×191.
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROMO = pathlib.Path(__file__).resolve().parents[1]
OUT = PROMO.parent / "docs" / "au-promo-video" / "brand"
ICON = pathlib.Path.home() / "Developer/ukr_bot_tg_app-stage1/public/assets/img/icon-512.png"
XB, SB = str(PROMO / "media/fonts/Manrope-ExtraBold.ttf"), str(PROMO / "media/fonts/Manrope-SemiBold.ttf")
NAVY, NAVY2, YELLOW, BLUE, MUTED = (11, 27, 58), (23, 51, 107), (255, 213, 0), (0, 87, 183), (201, 214, 242)


def icon(size, square=False):
    ic = Image.open(ICON).convert("RGBA").crop((96, 92, 416, 412)).resize((size, size), Image.LANCZOS)
    if not square:
        m = Image.new("L", (size, size), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.22), fill=255); ic.putalpha(m)
    return ic


def navy(w, h):
    im = Image.new("RGB", (w, h), NAVY)
    g = Image.new("L", (w, h), 0); ImageDraw.Draw(g).ellipse((-w // 4, -h, w + w // 4, h), fill=255)
    return Image.composite(Image.new("RGB", (w, h), NAVY2), im, g.filter(ImageFilter.GaussianBlur(min(w, h) // 3)))


def avatar(size):
    """Round crops (YouTube) cut the corners: the icon tile at 68 % fits inside the circle."""
    im = navy(size, size); ic = icon(int(size * 0.68)); o = (size - ic.width) // 2
    im.paste(ic, (o, o), ic)
    return im


def lockup(im, cx, cy, icon_px, title_px, sub, sub_px):
    d = ImageDraw.Draw(im); ft, fs = ImageFont.truetype(XB, title_px), ImageFont.truetype(SB, sub_px)
    title = "Активні Українці"
    tw = max(d.textlength(title, font=ft), d.textlength(sub, font=fs))
    x0 = int(cx - (icon_px + icon_px * 0.35 + tw) / 2)
    ic = icon(icon_px); im.paste(ic, (x0, cy - icon_px // 2), ic)
    tx = int(x0 + icon_px * 1.35)
    d.text((tx, cy - int(title_px * 0.12)), title, font=ft, fill=(255, 255, 255), anchor="ls")
    d.text((tx, cy + int(sub_px * 1.25)), sub, font=fs, fill=YELLOW, anchor="ls")


def flag_strip(im, h):
    d = ImageDraw.Draw(im); w = im.width
    d.rectangle((0, im.height - h, w // 2, im.height), fill=BLUE); d.rectangle((w // 2, im.height - h, w, im.height), fill=YELLOW)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    avatar(800).save(OUT / "yt-avatar-800.png")
    b = navy(2560, 1440); flag_strip(b, 18)
    lockup(b, 1280, 700, 210, 100, "Застосунок українською для українців у Данії", 44)
    b.save(OUT / "yt-banner-2560x1440.png")
    avatar(400).save(OUT / "li-logo-400.png")
    c = navy(1128, 191); flag_strip(c, 8)
    lockup(c, 640, 92, 96, 46, "Робота, дозволи, IGU, українські фірми в Данії", 22)
    c.save(OUT / "li-cover-1128x191.png")
    # safe-area proof for the banner (not uploaded): the 1546×423 box YouTube shows on phones
    p = b.copy(); ImageDraw.Draw(p).rectangle(((2560 - 1546) // 2, (1440 - 423) // 2, (2560 + 1546) // 2, (1440 + 423) // 2),
                                              outline=(255, 0, 0), width=6)
    p.resize((1280, 720)).save(OUT / "_banner-safe-area-check.png")
    print("written:", sorted(x.name for x in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
