"""16:9 voiced film about the app (YouTube long-form; the Shorts point to it as «related video»; its description
carries the clickable link). v2, 1.01.2027: the owner rejected the silent v1 — «з озвучкою, цікавим, мотивуючим …
з тихою фоновою ритмічною музикою сучасною».

  promo/.venv/bin/python promo/vo.py promo/pilots/60-longform-app --force   # coral take (paid, air) → assets/vo.wav
  (then on hub, free local word timings)  promo/.venv/bin/python promo/vo.py promo/pilots/60-longform-app
  promo/.venv/bin/python promo/pilots/60-longform-app/build.py              # → out/au-60-longform-app.mp4 + -cover.jpg

The voice is the clock: each scene starts on its sentence's first word; the right half shows the spoken sentence in
large type with the current word highlighted (burned-in, word-synced subtitles). Left: fresh live screen recordings
(capture.json, prod, QA 062, 1.01 22:13–22:18) in a phone frame, zoomed in on what the sentence says, with the
recorded taps drawn as rings. No app icon anywhere (owner: «клоун»): the Telegram channel emblem or the name only.
Short silences are inserted INSIDE existing pauses of the take (nothing is cut) so sentences breathe.
Music: «LoFi Cozy Commercial Music», pixabay.com/music/lofi-lofi-cozy-commercial-music-465985 (Pixabay Content
License, YouTube use allowed), ducked under the voice with a sidechain compressor.
"""
import json, pathlib, subprocess, sys, wave

import numpy as np
import segno
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = pathlib.Path(__file__).resolve().parent
PROMO = D.parents[1]
REPO = PROMO.parent
OUT, BUILD, SCR = D / "out", D / "build", D / "assets" / "screens"
W, H, FPS = 1920, 1080, 30
NAVY, NAVY2, YELLOW, BLUE, MUTED = (11, 27, 58), (23, 51, 107), (255, 213, 0), (0, 87, 183), (201, 214, 242)
XB, SB = str(PROMO / "media/fonts/Manrope-ExtraBold.ttf"), str(PROMO / "media/fonts/Manrope-SemiBold.ttf")
EMBLEM = REPO / "docs/au-promo-video/brand/src/tg-activeukrainians-320.jpg"
MUSIC = PROMO / "media/music/lofi-cozy-commercial-music-465985.mp3"
LINK = "https://t.me/ActiveUkrainians_bot?startapp=home__sytapp"
SHOW = "t.me/ActiveUkrainians_bot"
END_HOLD = 2.8                      # seconds of end card after the last word

# pauses added inside the take's own gaps: {index of the word BEFORE the pause: seconds}
PAUSES = {13: 0.45, 28: 0.25, 37: 0.25, 51: 0.25, 65: 0.25, 74: 0.3, 87: 0.3}

# phone screen box on the canvas and recording geometry (capture.py: 390×844 css at 2×)
BX, BY, BW, BH = 200, 64, 440, 952
RW, RH, DPR = 780, 1688, 2

# scenes: (first word, kicker, spec). spec = [(clip, clip offset s, first word of this clip, zoom from→to, focus y css from→to)]
SCENES = [
    (0, "Поруч із вами", [("cafe", 0.35, 0, (1.0, 1.45), (300, 330))]),
    (13, "Українські фірми", [("beauty", 2.4, 13, (1.25, 1.45), (330, 420)), ("auto", 3.2, 23, (1.3, 1.6), (420, 470))]),
    (29, "Робота", [("jobs", 0.3, 29, (1.1, 1.35), (330, 460))]),
    (38, "Афіша", [("events", 0.9, 38, (1.15, 1.35), (230, 400))]),
    (52, "Зміни в законах", [("calendar", 0.2, 52, (1.1, 1.35), (330, 460))]),
    (66, "Довідники", [("guides", 0.2, 66, (1.2, 1.35), (380, 430)), ("igu", 0.5, 70, (1.2, 1.35), (300, 420))]),
    (75, "Безкоштовно, у Telegram", "emblem"),
    (88, "", "end"),
]
CHIPS = [(79, "Безкоштовно"), (83, "У Telegram"), (84, "Нічого не встановлювати")]   # word index → chip on the emblem scene


def font(p, s):
    return ImageFont.truetype(p, s)


F_KICK, F_SENT, F_BRAND = font(XB, 40), font(XB, 74), font(XB, 34)


def ease(a):
    a = max(0.0, min(1.0, a))
    return a * a * (3 - 2 * a)


def bg():
    im = Image.new("RGB", (W, H), NAVY)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, -500, W + 300, H + 200), fill=255)
    im = Image.composite(Image.new("RGB", (W, H), NAVY2), im, g.filter(ImageFilter.GaussianBlur(260)))
    d = ImageDraw.Draw(im); d.rectangle((0, H - 12, W // 2, H), fill=BLUE); d.rectangle((W // 2, H - 12, W, H), fill=YELLOW)
    return im


def emblem(size):
    ic = Image.open(EMBLEM).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    ic.putalpha(m.resize((size, size), Image.LANCZOS))
    return ic


# ---------- voice: insert pauses, shift words ----------

def voice():
    with wave.open(str(D / "assets/vo.wav")) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, ch)[:, 0].astype(np.float32)
    words = json.loads((D / "words.json").read_text())["words"]
    for x in words:                       # Manrope has no U+02BC: show the typographic apostrophe
        x["w"] = x["w"].replace("ʼ", "’")
    cuts = []
    for i, sec in sorted(PAUSES.items()):
        s, e = words[i]["e"], words[i + 1]["s"]
        lo, hi = int(s * sr), int(max(e, s + 0.02) * sr)
        win = int(0.01 * sr)
        if hi - lo > win:   # quietest 10 ms inside the gap
            rms = [np.sqrt(np.mean(a[k:k + win] ** 2)) for k in range(lo, hi - win, win // 2)]
            at = lo + int(np.argmin(rms)) * (win // 2) + win // 2
        else:
            at = (lo + hi) // 2
        cuts.append((at, sec))
    parts, prev, shift = [], 0, []
    for at, sec in cuts:
        parts += [a[prev:at], np.zeros(int(sec * sr), np.float32)]; prev = at; shift.append((at / sr, sec))
    parts.append(a[prev:])
    out = np.concatenate(parts)
    BUILD.mkdir(exist_ok=True)
    with wave.open(str(BUILD / "vo_paused.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.clip(-32768, 32767).astype(np.int16).tobytes())

    def moved(t):
        return t + sum(sec for at, sec in shift if at <= t)
    for x in words:
        x["s"], x["e"] = round(moved(x["s"]), 3), round(moved(x["e"]), 3)
    return words, len(out) / sr


# ---------- text layout ----------

def sentences(words):
    out, cur = [], []
    for i, x in enumerate(words):
        cur.append(i)
        if x["w"][-1] in ".?!":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def layout(words, idx, f, width):
    """→ list of (word index, x, y) with wrapping, and the block height."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    sp = d.textlength(" ", font=f); lh = int(f.size * 1.16)
    x = y = 0; pos = []
    for i in idx:
        wl = d.textlength(words[i]["w"], font=f)
        if x > 0 and x + wl > width:
            x = 0; y += lh
        pos.append((i, x, y)); x += wl + sp
    return pos, y + lh


def draw_sentence(im, words, idx, t, x0, yc, width=1060):
    pos, h = layout(words, idx, F_SENT, width)
    y0 = int(yc - h / 2)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for i, x, y in pos:
        s, e = words[i]["s"], words[i]["e"]
        if s <= t < max(e, s + 0.12) + 0.05:
            col = YELLOW + (255,)
        elif t >= s:
            col = (255, 255, 255, 255)
        else:
            col = (255, 255, 255, 96)
        d.text((x0 + x, y0 + y), words[i]["w"], font=F_SENT, fill=col)
    im.paste(layer, (0, 0), layer)
    return y0, y0 + h


def brand(im):
    tw = int(ImageDraw.Draw(im).textlength("Активні Українці", font=F_BRAND))
    e = emblem(64); im.paste(e, (W - 96 - tw - 14 - 64, 40), e)
    ImageDraw.Draw(im).text((W - 96, 72), "Активні Українці", font=F_BRAND, fill=(255, 255, 255), anchor="rm")


# ---------- phone clips ----------

class Clip:
    def __init__(self, name, offset):
        self.name, self.t0 = name, offset
        self.meta = json.loads((SCR / f"{name}.json").read_text())
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{offset:.3f}", "-i", str(SCR / f"{name}.mp4"),
                                   "-vf", f"fps={FPS},scale={RW}:{RH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE)
        self.last = None

    def frame(self):
        b = self.p.stdout.read(RW * RH * 3)
        if len(b) == RW * RH * 3:
            self.last = Image.frombuffer("RGB", (RW, RH), b)
        return self.last

    def close(self):
        self.p.kill()


def phone(im, fr, z, fy, taps, tc):
    """Recording frame fr into the screen box at zoom z around focus y (css px); taps [(t, x, y)] at clip time tc."""
    cw, ch = RW / z, RH / z
    cy = min(max(fy * DPR - ch / 2, 0), RH - ch); cx = (RW - cw) / 2
    view = fr.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((BW, BH), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((BX - 16, BY - 16, BX + BW + 16, BY + BH + 16), 58, fill=(5, 12, 30))
    m = Image.new("L", (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, BW - 1, BH - 1), 44, fill=255)
    im.paste(view, (BX, BY), m)
    for tt, x, y in taps:
        a = (tc - tt) / 0.6
        if 0 <= a <= 1:
            sx = BX + (x * DPR - cx) / cw * BW; sy = BY + (y * DPR - cy) / ch * BH
            r = 18 + 46 * ease(a)
            ring = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((sx - r, sy - r, sx + r, sy + r), outline=YELLOW + (int(255 * (1 - a)),), width=8)
            im.paste(ring, (0, 0), ring)


# ---------- special scenes ----------

def emblem_scene(im, words, t, t0):
    a = ease((t - t0) / 0.45)
    size = int(360 + 60 * a)
    e = emblem(size)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((420 - 330, 470 - 330, 420 + 330, 470 + 330), fill=int(120 * a))
    im.paste(Image.new("RGB", (W, H), (40, 80, 160)), (0, 0), glow.filter(ImageFilter.GaussianBlur(80)))
    im.paste(e, (420 - size // 2, 430 - size // 2), e)
    y = 430 + 210 + 40
    fch = font(XB, 40); d = ImageDraw.Draw(im)
    for wi, label in CHIPS:
        s = words[wi]["s"]
        if t >= s:
            b = ease((t - s) / 0.3)
            tw = d.textlength(label, font=fch)
            x = 420 - tw / 2 - 28; yy = y + (1 - b) * 24
            chip = Image.new("RGBA", im.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
            cd.rounded_rectangle((x, yy, x + tw + 56, yy + 66), 33, fill=(255, 213, 0, int(255 * b)))
            cd.text((x + 28, yy + 33), label, font=fch, fill=NAVY + (int(255 * b),), anchor="lm")
            im.paste(chip, (0, 0), chip)
        y += 84


def end_static():
    im = bg()
    qp = BUILD / "qr.png"; segno.make(LINK, error="m").save(str(qp), scale=14, border=2, dark="#0b1b3a")
    q = Image.open(qp).convert("RGB").resize((470, 470), Image.NEAREST)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((185, 235, 185 + 550, 235 + 550), 44, fill=(255, 255, 255)); im.paste(q, (225, 275))
    d.text((460, 840), "Наведіть камеру", font=font(SB, 40), fill=MUTED, anchor="mm")
    brand(im)
    return im


def end_scene(base, words, idx, t):
    im = base.copy(); d = ImageDraw.Draw(im)
    _, bot = draw_sentence(im, words, idx, t, 820, 400, 1000)
    d.text((820, bot + 50), SHOW, font=font(XB, 70), fill=YELLOW)
    if t >= words[idx[0]]["s"] and words[idx[0]]["w"].startswith("Відкрийте"):   # after the spoken «Посилання — під відео»
        d.text((820, bot + 150), "Посилання — під відео", font=font(XB, 52), fill=(255, 255, 255))
    d.text((820, bot + 225), "або знайдіть у Telegram @ActiveUkrainians_bot", font=font(SB, 38), fill=MUTED)
    return im


# ---------- render ----------

def main():
    OUT.mkdir(exist_ok=True); BUILD.mkdir(exist_ok=True)
    words, _ = voice()
    total = words[-1]["e"] + END_HOLD
    sents = sentences(words)
    sent_of = {i: k for k, s in enumerate(sents) for i in s}
    starts = [words[sc[0]]["s"] if k else 0.0 for k, sc in enumerate(SCENES)]
    base, endb = bg(), end_static()
    brand(base)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            str(BUILD / "video.mp4")], stdin=subprocess.PIPE)
    clips, prev_img, cut_at = {}, None, -1
    n = int(round(total * FPS))
    for f in range(n):
        t = f / FPS
        sc = max(k for k in range(len(SCENES)) if starts[k] <= t)
        w0, kicker, spec = SCENES[sc]
        t_sc = starts[sc]
        started = [i for i, x in enumerate(words) if x["s"] <= t] or [0]
        cur = sents[sent_of[max(started[-1], w0)]]
        if spec == "end":
            im = end_scene(endb, words, cur, t)
        else:
            im = base.copy()
            if spec == "emblem":
                emblem_scene(im, words, t, t_sc)
            else:
                ci = max(k for k in range(len(spec)) if k == 0 or words[spec[k][2]]["s"] <= t)
                name, off, wstart, (z0, z1), (f0, f1) = spec[ci]
                key = (sc, ci)
                if key not in clips:
                    for c in clips.values():
                        c.close()
                    clips = {key: Clip(name, off)}
                    cut_at = f
                c = clips[key]
                fr = c.frame()
                c_start = t_sc if ci == 0 else words[wstart]["s"]
                c_end = starts[sc + 1] if ci == len(spec) - 1 else words[spec[ci + 1][2]]["s"]
                a = ease((t - c_start) / max(0.5, c_end - c_start))
                taps = [(x["t"], x["x"], x["y"]) for x in c.meta.get("taps", [])]
                phone(im, fr, z0 + (z1 - z0) * a, f0 + (f1 - f0) * a, taps, off + (t - c_start))
            d = ImageDraw.Draw(im)
            if kicker:
                d.text((760, 250), kicker.upper(), font=F_KICK, fill=YELLOW)
            draw_sentence(im, words, cur, t, 760, 560)
        # short blend on cuts — only the picture side; the words switch cleanly (no ghosted double text)
        k = None
        if prev_img is not None and 0 < cut_at and f - cut_at < 6 and spec not in ("emblem", "end"):
            k = (f - cut_at + 1) / 6
        elif spec in ("emblem", "end") and t - t_sc < 0.2 and prev_img is not None:
            k = min(1.0, (t - t_sc) / 0.2 + 0.2)
        if k is not None and k < 1:
            box = (0, 0, 740, H)
            im.paste(Image.blend(prev_img.crop(box), im.crop(box), k), box[:2])
        enc.stdin.write(im.tobytes())
        prev_img = im
        if f % 300 == 0:
            print(f"frame {f}/{n}", flush=True)
    for c in clips.values():
        c.close()
    enc.stdin.close(); enc.wait()
    vo, mix = BUILD / "vo_paused.wav", BUILD / "mix.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo), "-i", str(MUSIC), "-filter_complex",
                    f"[0:a]aresample=48000,apad=whole_dur={total:.2f},asplit=2[v][sc];"
                    f"[1:a]aresample=48000,atrim=0:{total:.2f},volume=0.30,afade=t=in:d=0.4,"
                    f"afade=t=out:st={total - 1.8:.2f}:d=1.8[m];"
                    f"[m][sc]sidechaincompress=threshold=0.015:ratio=10:attack=15:release=350:makeup=1[md];"
                    f"[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]",
                    "-map", "[a]", "-ac", "2", str(mix)], check=True)
    video = OUT / "au-60-longform-app.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(BUILD / "video.mp4"), "-i", str(mix), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(video)], check=True)
    (D / "words_final.json").write_text(json.dumps({"duration": round(total, 3), "words": words}, ensure_ascii=False, indent=1))
    cover()
    print(video, f"{total:.2f} s")


def cover():
    im = bg(); d = ImageDraw.Draw(im)
    fr = Clip("beauty", 5.5); img = fr.frame(); fr.close()
    phone(im, img, 1.3, 400, [], 0)
    d.text((760, 250), "У ДАНІЇ, УКРАЇНСЬКОЮ", font=F_KICK, fill=YELLOW)
    y = 330
    for line, col in (("Що є поруч", (255, 255, 255)), ("із вами?", YELLOW)):
        d.text((760, y), line, font=font(XB, 150), fill=col); y += 170
    d.text((760, y + 40), "Фірми · робота · заходи · довідники", font=font(SB, 50), fill=MUTED)
    d.text((760, y + 115), "Безкоштовно, просто в Telegram", font=font(SB, 50), fill=MUTED)
    brand(im)
    im.resize((1280, 720), Image.LANCZOS).save(OUT / "au-60-longform-app-cover.jpg", quality=90)


if __name__ == "__main__":
    if "--cover" in sys.argv:
        cover()
    else:
        main()
