"""HolosTTS (MIT) Ukrainian synthesis for promo voice-overs. Runs inside the holos venv (MLX, Apple silicon).

  <holos venv>/bin/python promo/tts_oss/holos_say.py --voice Speaker_67 --out x.wav [--speed 1.0] < text.txt

Text front-end, in order:
  1. " — " / " – " / " - " become ": " (the model author's normalization; otherwise the dash is voiced like «і»).
  2. Forced stress written in the script wins: a "+" right after the stressed vowel (Му+дрого) or a combining acute.
  3. Every other word gets stress from ukrainian-word-stress; stress_fix.json then overrides known front-end mistakes
     (word without marks → word with the right acute).
  4. IPA from ipa-uk; ipa_fix.json applies [regex, replacement] pairs to the IPA (pronunciation fixes, e.g. «-йте»).
Sentences are synthesized one by one and joined with a short pause.
"""
import argparse, json, os, re, sys, unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
os.environ.setdefault("STANZA_RESOURCES_DIR", str(HERE.parent / "build" / "tts-oss" / "stanza_res"))

from ipa_uk import ipa  # noqa: E402
from ukrainian_word_stress import Stressifier  # noqa: E402

ACUTE = "\u0301"
VOWELS = "аеєиіїоуюяАЕЄИІЇОУЮЯ"
WORD = re.compile(r"[\w'’ʼ" + ACUTE + r"+]+")


def plain(w):
    return w.replace(ACUTE, "").replace("+", "").replace("’", "'").replace("ʼ", "'").lower()


def load_json(name, default):
    p = HERE / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


STRESS_FIX = {plain(k): v for k, v in load_json("stress_fix.json", {}).items() if not k.startswith("_")}
IPA_FIX = [tuple(x) for x in load_json("ipa_fix.json", []) if isinstance(x, list)]


def forced(word):
    """'Му+дрого' → 'Му́дрого'; a word already carrying an acute is kept as written."""
    w = unicodedata.normalize("NFC", word)
    return re.sub(r"([" + VOWELS + r"])\+", r"\1" + ACUTE, w)


def match_case(src, fixed):
    return fixed[0].upper() + fixed[1:] if src[:1].isupper() else fixed


def stress_sentence(st, s):
    s = re.sub(r"\s+[—–-]\s+", ": ", s.strip())
    s = re.sub(r"[,;]\s*:", ":", s)   # «що треба, — прибирання» → one pause, not «,:»
    pinned = {plain(w): forced(w) for w in WORD.findall(s) if "+" in w or ACUTE in w}
    out = st(s.replace("+", ""))  # the stressifier never sees our marks; pinned words are put back below

    def fix(m):
        w = m.group(0); p = plain(w)
        if p in pinned:
            return pinned[p]
        if p in STRESS_FIX:
            return match_case(w, STRESS_FIX[p])
        return w
    return WORD.sub(fix, out)


def to_ipa(stressed):
    ph = ipa(stressed)
    for pat, rep in IPA_FIX:
        ph = re.sub(pat, rep, ph)
    return ph


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.replace("\n", " ").strip()) if s.strip()]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--voice", default="Speaker_67"); a.add_argument("--out", required=True)
    a.add_argument("--speed", type=float, default=1.0); a.add_argument("--gap", type=float, default=0.28)
    a.add_argument("--dry", action="store_true", help="print stressed text and IPA only")
    x = a.parse_args()
    text = sys.stdin.read()
    st = Stressifier()
    rows = [(s, stress_sentence(st, s)) for s in sentences(text)]
    rows = [(s, z, to_ipa(z)) for s, z in rows]
    if x.dry:
        print(json.dumps(rows, ensure_ascii=False, indent=1)); return
    from holos_mlx import HolosTTS
    m = HolosTTS()
    sr = m.sample_rate; gap = np.zeros(int(x.gap * sr), np.float32); parts = []
    for _, z, ph in rows:
        parts += [np.asarray(m.generate(ph, voice=x.voice, speed=x.speed), np.float32).reshape(-1), gap]
    sf.write(x.out, np.concatenate(parts[:-1]), sr)
    print(json.dumps({"out": x.out, "sentences": [z for _, z, _ in rows]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
