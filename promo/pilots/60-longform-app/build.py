"""16:9 long-form about the app (YouTube «related video» for the Shorts; its description carries the clickable link).

  promo/.venv/bin/python promo/pilots/60-longform-app/build.py      # → out/au-60-longform-app.mp4 (+ -cover.jpg)

Only material we already have: real app screen recordings from the reels, the app icon, the reels' brand colours and
font, the Pixabay music bed the reels use. No voice (the voice budget is closed), no live numbers in our own text —
the headlines name features, not counts. 1920×1080, 30 fps, about 45 s.
"""
import pathlib, subprocess

import segno
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).resolve().parent
PROMO = D.parents[1]
OUT, BUILD = D / "out", D / "build"
W, H, FPS = 1920, 1080, 30
NAVY, NAVY2, YELLOW, BLUE, MUTED = (11, 27, 58), (23, 51, 107), (255, 213, 0), (0, 87, 183), (201, 214, 242)
XB = str(PROMO / "media" / "fonts" / "Manrope-ExtraBold.ttf")
SB = str(PROMO / "media" / "fonts" / "Manrope-SemiBold.ttf")
ICON = pathlib.Path.home() / "Developer/ukr_bot_tg_app-stage1/public/assets/img/icon-512.png"
MUSIC = PROMO / "media" / "music" / "modern-classical-hopeful-warm-music-601663.mp3"
LINK = "https://t.me/ActiveUkrainians_bot?startapp=home__sytapp"
SHOW = "t.me/ActiveUkrainians_bot"
INTRO, SEG, END, XF = 4.0, 7.0, 9.0, 0.5
PHONE_H, PHONE_X, PHONE_Y = 900, 250, 90
PHONE_W = round(780 * PHONE_H / 1688)

FEATURES = [   # (screen recording, headline, accent word in it, sub line)
    ("54-ad-work-home/assets/screens/jobs.mp4", "Вакансії без данської", "без данської",
     "Назва кожної — українською, поруч оригінал. Найближчі — зверху."),
    ("12-workpermit/assets/screens/guide.mp4", "Гіди українською", "українською",
     "Дозволи, робоча віза, IGU, садок — коротко й з офіційним джерелом."),
    ("51-ad-events/assets/screens/events.mp4", "Куди піти на вихідних", "на вихідних",
     "Заходи поруч з вами: для дітей, спорт, музика, безкоштовні."),
    ("50-ad-dates/assets/screens/calendar.mp4", "Календар змін", "змін",
     "Що змінюється в Данії і з якої дати — і кнопка «У календар»."),
    ("53-ad-ukrbiz/assets/screens/food.mp4", "Українські фірми поруч", "фірми",
     "Кафе, б’юті, автосервіс. Маєте фірму? Додайте її безкоштовно."),
]


def font(p, s):
    return ImageFont.truetype(p, s)


def bg():
    im = Image.new("RGB", (W, H), NAVY)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((-300, -500, W + 300, H + 200), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    im = Image.composite(Image.new("RGB", (W, H), NAVY2), im, glow)
    d = ImageDraw.Draw(im); d.rectangle((0, H - 14, W // 2, H), fill=BLUE); d.rectangle((W // 2, H - 14, W, H), fill=YELLOW)
    return im


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def headline(d, xy, text, accent, f, width):
    """Headline in white with the accent words in yellow, wrapped to width."""
    x0, y = xy; lines = wrap(d, text, f, width); a0 = text.find(accent); pos = 0
    for line in lines:
        x = x0
        for w in line.split(" "):
            i = text.find(w, pos); pos = i + len(w)
            col = YELLOW if a0 <= i < a0 + len(accent) else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col); x += d.textlength(w + " ", font=f)
        y += int(f.size * 1.12)
    return y


def icon(size):
    """The app icon without the grey square around it: crop to the rounded tile and mask its corners."""
    ic = Image.open(ICON).convert("RGBA").crop((96, 92, 416, 412)).resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.22), fill=255)
    ic.putalpha(m)
    return ic


def brand(im, x, y, size=64):
    ic = icon(size)
    im.paste(ic, (x, y), ic)
    ImageDraw.Draw(im).text((x + size + 20, y + size // 2), "Активні Українці", font=font(XB, int(size * 0.5)),
                           fill=(255, 255, 255), anchor="lm")


def intro_png(p):
    im = bg(); d = ImageDraw.Draw(im)
    ic = icon(260)
    im.paste(ic, ((W - 260) // 2, 170), ic)
    d.text((W // 2, 530), "Активні Українці", font=font(XB, 110), fill=(255, 255, 255), anchor="mm")
    y = 640
    for line in wrap(d, "Безкоштовний застосунок українською для українців у Данії — просто в Telegram", font(SB, 48), 1300):
        d.text((W // 2, y), line, font=font(SB, 48), fill=MUTED, anchor="mm"); y += 62
    im.save(p)
    return im


def feature_png(p, title, accent, sub, n):
    im = bg(); d = ImageDraw.Draw(im)
    r = 44   # phone body behind the recording
    d.rounded_rectangle((PHONE_X - 14, PHONE_Y - 14, PHONE_X + PHONE_W + 14, PHONE_Y + PHONE_H + 14), r + 14, fill=(6, 14, 34))
    brand(im, 860, 180)
    d.text((860, 300), f"{n} / {len(FEATURES)}", font=font(SB, 36), fill=MUTED)
    y = headline(d, (860, 360), title, accent, font(XB, 96), 960)
    y += 30
    for line in wrap(d, sub, font(SB, 46), 940):
        d.text((860, y), line, font=font(SB, 46), fill=MUTED); y += 62
    im.save(p)


def mask_png(p):
    m = Image.new("L", (PHONE_W, PHONE_H), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, PHONE_W - 1, PHONE_H - 1), 44, fill=255)
    m.save(p)


def end_png(p):
    im = bg(); d = ImageDraw.Draw(im)
    qr = segno.make(LINK, error="m"); qp = BUILD / "qr.png"; qr.save(str(qp), scale=14, border=2, dark="#0b1b3a")
    q = Image.open(qp).convert("RGB").resize((460, 460), Image.NEAREST)
    d.rounded_rectangle((250, 250, 250 + 540, 250 + 540), 40, fill=(255, 255, 255)); im.paste(q, (290, 290))
    brand(im, 880, 250)
    d.text((880, 380), "Відкрийте в Telegram", font=font(XB, 80), fill=(255, 255, 255))
    d.text((880, 500), SHOW, font=font(XB, 66), fill=YELLOW)
    d.text((880, 600), "або знайдіть у Telegram @ActiveUkrainians_bot", font=font(SB, 38), fill=MUTED)
    d.text((880, 670), "Посилання — в описі під відео.", font=font(SB, 38), fill=MUTED)
    d.text((880, 740), "Українською і безкоштовно.", font=font(SB, 38), fill=MUTED)
    im.save(p)


def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


def main():
    OUT.mkdir(exist_ok=True); BUILD.mkdir(exist_ok=True)
    intro = intro_png(BUILD / "intro.png"); end_png(BUILD / "end.png"); mask_png(BUILD / "mask.png")
    segs = []
    ff("-loop", "1", "-t", INTRO, "-i", BUILD / "intro.png", "-r", FPS, "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16",
       BUILD / "s0.mp4"); segs.append((BUILD / "s0.mp4", INTRO))
    for n, (clip, title, accent, sub) in enumerate(FEATURES, 1):
        png = BUILD / f"f{n}.png"; feature_png(png, title, accent, sub, n); out = BUILD / f"s{n}.mp4"
        ff("-loop", "1", "-t", SEG, "-i", png, "-i", PROMO / "pilots" / clip, "-loop", "1", "-t", SEG, "-i", BUILD / "mask.png",
           "-filter_complex",
           f"[1:v]fps={FPS},scale={PHONE_W}:{PHONE_H},tpad=stop_mode=clone:stop_duration={SEG},trim=0:{SEG},setpts=PTS-STARTPTS,format=rgba[v];"
           f"[2:v]format=gray,scale={PHONE_W}:{PHONE_H}[m];[v][m]alphamerge[r];[0:v][r]overlay={PHONE_X}:{PHONE_Y}:shortest=1,format=yuv420p",
           "-r", FPS, "-c:v", "libx264", "-crf", "16", "-an", out)
        segs.append((out, SEG))
    ff("-loop", "1", "-t", END, "-i", BUILD / "end.png", "-r", FPS, "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "16",
       BUILD / "s9.mp4"); segs.append((BUILD / "s9.mp4", END))
    ins, chain, t, last = [], [], 0.0, "0:v"
    for i, (p, dur) in enumerate(segs):
        ins += ["-i", p]
        if i:
            t += segs[i - 1][1] - XF
            lab = f"x{i}"; chain.append(f"[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={t:.2f}[{lab}]"); last = lab
    total = t + segs[-1][1]
    mi = len(segs)
    chain.append(f"[{mi}:a]atrim=0:{total:.2f},afade=t=in:d=1.0,afade=t=out:st={total - 2.5:.2f}:d=2.5,"
                 f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
    video = OUT / "au-60-longform-app.mp4"
    ff(*ins, "-i", MUSIC, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", "[a]", "-c:v", "libx264",
       "-crf", "18", "-pix_fmt", "yuv420p", "-r", FPS, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", video)
    intro.convert("RGB").resize((1280, 720), Image.LANCZOS).save(OUT / "au-60-longform-app-cover.jpg", quality=90)
    print(video, f"{total:.2f} s")


if __name__ == "__main__":
    main()
