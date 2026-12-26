"""Stop a reel whose frames show a readable third-party firm name (coordinator 26.12).

  promo/.venv/bin/python promo/name_check.py promo/pilots/34-ukrbiz [video.mp4]

One frame per second goes through macOS Vision text recognition (promo/ocr.swift, built on first use).
A frame fails when a recognized line contains
  - a firm name that capture.py saw in the filmed page (assets/screens/<shot>.json "names"), or
  - a Danish company-form word (ApS, A/S, IVS, I/S, K/S, P/S) — catches names the list missed.
Allowed to show: LynBro and Best Choice (ALLOW). Exit 1 with the hits; finish.py stops before muxing.
"""
import json, pathlib, re, subprocess, sys, tempfile, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent
OCR = ROOT / "build" / "ocr"
ALLOW = ("lynbro", "best choice")
FORM = re.compile(r"(?<![\w/])(aps|a/s|ivs|i/s|k/s|p/s)(?![\w/])", re.I)


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^\w/]+", " ", s).strip()


def firm_key(name):
    """'LK Varmeteknik ApS' → 'lk varmeteknik' (company form dropped; it is checked on its own)."""
    return FORM.sub("", norm(name)).strip()


def names(d):
    out = set()
    for j in (d / "assets" / "screens").glob("*.json"):
        out |= {n for n in json.loads(j.read_text()).get("names", []) if n.strip()}
    return sorted(out)


def ocr(frames):
    if not OCR.exists():
        OCR.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["swiftc", "-O", str(ROOT / "ocr.swift"), "-o", str(OCR)], check=True)
    res = subprocess.run([str(OCR), *map(str, frames)], check=True, capture_output=True, text=True).stdout
    return [json.loads(l) for l in res.splitlines() if l.strip()]


def check(d, video):
    d = pathlib.Path(d)
    keys = {firm_key(n): n for n in names(d)}
    keys = {k: n for k, n in keys.items() if len(k) >= 4 and not any(a in k for a in ALLOW)}
    hits = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf", "fps=1", f"{tmp}/f%03d.png"], check=True)
        frames = sorted(pathlib.Path(tmp).glob("f*.png"))
        for i, r in enumerate(ocr(frames)):
            for ln in r["lines"]:
                t = norm(ln["text"])
                if any(a in t for a in ALLOW):
                    continue
                why = [n for k, n in keys.items() if k in t]
                if FORM.search(t):
                    why.append("company form")
                if why:
                    hits.append({"t": i, "text": ln["text"], "conf": round(ln["conf"], 2), "why": why})
    return {"names_known": len(keys), "frames": len(frames), "hits": hits}


if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1])
    v = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else d / "out" / "video.mp4"
    rep = check(d, v)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    sys.exit(1 if rep["hits"] else 0)
