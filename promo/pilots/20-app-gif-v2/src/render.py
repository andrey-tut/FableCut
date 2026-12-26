"""Render 20-app-gif-v2 (silent ad animation) from src/a.html — same design as v1 (20-app-gif/src), new data.

  promo/.venv/bin/python promo/pilots/20-app-gif-v2/src/render.py story   # 1080×1920 → out/au-app-ad-v2-story.mp4
  promo/.venv/bin/python promo/pilots/20-app-gif-v2/src/render.py post    # 1080×1350 → out/au-app-ad-v2-post.mp4

Phone images in src/img are viewport screenshots of the live mini app (QA 9000000061, 24.12.2026; 01-jobs: QA 062).
Unlike v1's r2.py this does NOT rewrite the REMA line to «ціна цього тижня»."""
import pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
SRC = pathlib.Path(__file__).resolve().parent; OUT = SRC.parent / "out"; FPS = 25
kind = sys.argv[1]
H = 1920 if kind == "story" else 1350
CSS = ("html,body{height:%dpx!important}#bar{top:250px!important}.h{top:300px!important}"
       ".ph{top:830px!important;height:1100px!important}#end .h{top:330px!important}#btn{bottom:auto!important;top:1290px!important}" % H) if kind == "story" else ""
BTN = "Тисніть на посилання" if kind == "story" else "Посилання в описі"
JS = """([css,btn])=>{const s=document.createElement('style');s.textContent=css;document.head.append(s);
const b=document.getElementById('btn');b.innerHTML=btn+' '+ic('chevron-down');b.style.left='110px';b.style.right='110px';}"""
fr = OUT / f"frames-{kind}"; shutil.rmtree(fr, ignore_errors=True); fr.mkdir(parents=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": H})
    pg.goto((SRC / "a.html").as_uri()); pg.evaluate(JS, [CSS, BTN]); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    N = round(pg.evaluate("T") * FPS)
    for i in range(N):
        pg.evaluate(f"seek({i / FPS})"); pg.screenshot(path=str(fr / f"{i:04d}.jpg"), type="jpeg", quality=94)
    b.close()
ff = shutil.which("ffmpeg") or str(SRC.parents[2] / ".venv/bin/ffmpeg")
mp4 = OUT / f"au-app-ad-v2-{kind}.mp4"
subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fr / "%04d.jpg"),
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow", "-c:a", "aac", "-b:a", "64k",
                "-movflags", "+faststart", str(mp4)], check=True)
shutil.copy(fr / f"{round(1.0 * FPS):04d}.jpg", OUT / f"au-app-ad-v2-{kind}-cover.jpg")   # cover: first scene at 1.0 s
print(kind, N, "frames →", mp4)
