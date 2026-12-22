"""Illustrations for AU promo videos — one locked style, no text in images (all Ukrainian text is HTML).

  promo/.venv/bin/python promo/images.py <pilot_dir>      # reads <pilot_dir>/images.json: [{"id","prompt"}], writes assets/img/<id>.png
Skips images that already exist. Cost ≈ $0.04 each (gpt-image-2, medium), logged to promo/build/spend.jsonl.
"""
import base64, json, os, pathlib, sys
import requests

sys.path.insert(0, os.path.dirname(__file__))
from tts import spend, total_spend  # noqa: E402  (also loads FableCut/.env)

STYLE = ("Flat editorial vector illustration for a vertical 9:16 phone video. Clean shapes, soft paper grain, gentle light. "
         "Palette: deep navy #0b1b3a, warm yellow #ffd500, Ukrainian blue #0057b7, off-white #f6f1e7; "
         "Danish red #c8102e only as a tiny accent. Scandinavian setting (Copenhagen). Friendly, hopeful, not cartoonish. "
         "Leave the top 35% of the image calm and empty (sky/wall) for a headline. "
         "Absolutely no text, letters, numbers, signs with writing, logos or watermarks anywhere.")
BUDGET = 5.0


def gen(prompt, out):
    if total_spend() + 0.05 > BUDGET:
        raise SystemExit(f"spend would pass ${BUDGET}: stop and ask the coordinator")
    for size in ("1024x1792", "1024x1536"):
        r = requests.post("https://api.openai.com/v1/images/generations",
                          headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                          json={"model": "gpt-image-2", "prompt": STYLE + "\n\nScene: " + prompt, "size": size,
                                "quality": "medium", "n": 1}, timeout=300)
        if r.ok:
            break
        print("size", size, "refused:", r.text[:200])
    r.raise_for_status()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
    spend("openai", "gpt-image-2", 0.045, out.name)
    print("ok", out, size)


if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1])
    for it in json.loads((d / "images.json").read_text()):
        p = d / "assets" / "img" / f"{it['id']}.png"
        if not p.exists():
            gen(it["prompt"], p)
        j = p.with_suffix(".jpg")             # compose.py references the JPG (smaller render inputs)
        if not j.exists():
            from PIL import Image
            Image.open(p).convert("RGB").save(j, quality=90)
