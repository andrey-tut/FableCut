"""Channel art for YouTube + LinkedIn from the Telegram channel's emblem, reel colours and Manrope → docs/au-promo-video/brand/.

  promo/.venv/bin/python promo/publish/xpost_brand.py

YouTube: avatar 800×800, banner 2560×1440 with everything inside the 1546×423 safe area (visible on every device).
LinkedIn page: cover 1128×191 only — the page keeps the logo it already has.

The art names the COMMUNITY first, never only the app (owner, 1.01.2027: «це в першу чергу спільнота, а вже для спільноти
застосунок»).

Emblem: the t.me/activeukrainians picture (320 px, the largest Telegram serves), in brand/src/. NOT the app icon: the
owner rejected it as the channel picture (1.01.2027), so it is not used in channel or page art.
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROMO = pathlib.Path(__file__).resolve().parents[1]
OUT = PROMO.parent / "docs" / "au-promo-video" / "brand"
EMBLEM = PROMO.parent / "docs" / "au-promo-video" / "brand" / "src" / "tg-activeukrainians-320.jpg"
XB, SB = str(PROMO / "media/fonts/Manrope-ExtraBold.ttf"), str(PROMO / "media/fonts/Manrope-SemiBold.ttf")
NAVY, NAVY2, YELLOW, BLUE, MUTED = (11, 27, 58), (23, 51, 107), (255, 213, 0), (0, 87, 183), (201, 214, 242)


def icon(size):
    """The round emblem, cut to its circle so it sits cleanly on the navy background."""
    ic = Image.open(EMBLEM).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    ic.putalpha(m.resize((size, size), Image.LANCZOS))
    return ic


def navy(w, h):
    im = Image.new("RGB", (w, h), NAVY)
    g = Image.new("L", (w, h), 0); ImageDraw.Draw(g).ellipse((-w // 4, -h, w + w // 4, h), fill=255)
    return Image.composite(Image.new("RGB", (w, h), NAVY2), im, g.filter(ImageFilter.GaussianBlur(min(w, h) // 3)))


def avatar(size):
    """The emblem itself, full frame: it is already a round composition, so YouTube's circle crop keeps all of it."""
    return Image.open(EMBLEM).convert("RGB").resize((size, size), Image.LANCZOS)


def lockup(im, cx, cy, icon_px, title_px, sub, sub_px, sub2=""):
    d = ImageDraw.Draw(im); ft, fs = ImageFont.truetype(XB, title_px), ImageFont.truetype(SB, sub_px)
    title = "Активні Українці"
    tw = max(d.textlength(t, font=f) for t, f in ((title, ft), (sub, fs), (sub2, fs)))
    if sub2:
        cy -= int(sub_px * 0.65)
    x0 = int(cx - (icon_px + icon_px * 0.35 + tw) / 2)
    ic = icon(icon_px); im.paste(ic, (x0, cy + (int(sub_px * 0.65) if sub2 else 0) - icon_px // 2), ic)
    tx = int(x0 + icon_px * 1.35)
    d.text((tx, cy - int(title_px * 0.12)), title, font=ft, fill=(255, 255, 255), anchor="ls")
    d.text((tx, cy + int(sub_px * 1.25)), sub, font=fs, fill=YELLOW, anchor="ls")
    if sub2:
        d.text((tx, cy + int(sub_px * 2.6)), sub2, font=fs, fill=MUTED, anchor="ls")


def flag_strip(im, h):
    d = ImageDraw.Draw(im); w = im.width
    d.rectangle((0, im.height - h, w // 2, im.height), fill=BLUE); d.rectangle((w // 2, im.height - h, w, im.height), fill=YELLOW)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    avatar(800).save(OUT / "yt-avatar-800.png")
    b = navy(2560, 1440); flag_strip(b, 18)
    lockup(b, 1280, 720, 330, 112, "Волонтерська спільнота українців у Данії", 50, "спілкування · підтримка · зустрічі")
    b.save(OUT / "yt-banner-2560x1440.png")
    c = navy(1128, 191); flag_strip(c, 8)
    lockup(c, 660, 90, 132, 44, "Волонтерська спільнота українців у Данії", 23, "спілкування · підтримка · зустрічі")
    c.save(OUT / "li-cover-1128x191.png")
    # safe-area proof for the banner (not uploaded): the 1546×423 box YouTube shows on phones
    p = b.copy(); ImageDraw.Draw(p).rectangle(((2560 - 1546) // 2, (1440 - 423) // 2, (2560 + 1546) // 2, (1440 + 423) // 2),
                                              outline=(255, 0, 0), width=6)
    p.resize((1280, 720)).save(OUT / "_banner-safe-area-check.png")
    print("written:", sorted(x.name for x in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
