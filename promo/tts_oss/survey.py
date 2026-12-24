"""Run HolosTTS over the 7 weekly scripts and the 22 reserve lines; list words that may need forced stress.
  (hub) promo/.venv/bin/python promo/tts_oss/survey.py [--voice Speaker_67]
Writes promo/build/tts-oss/survey/<id>.wav and survey.json. Free: Holos + local whisper, no API calls.
Flags per text: words the stressifier left without a mark (unknown/ambiguous), words with two marks, and the
local-ASR diff against the script. A human still reviews the stressed text: a wrong mark is not flagged by itself."""
import difflib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "promo"))
import tts as T  # noqa: E402
from vo import parse, tts_text  # noqa: E402
from vo_reserve import LINES  # noqa: E402

WEEKLY = ["27-free", "28-deals", "29-prices", "30-weekend", "31-games", "32-together", "33-housing"]
BRAND = re.compile(r"Active Ukrainians bot")
CTA = "боті «Активні Українці»"   # coordinator 24.12: voice the Ukrainian name, keep the Latin handle on screen
ACUTE = "\u0301"; VOW = set("аеєиіїоуюяАЕЄИІЇОУЮЯ")


def texts():
    for p in WEEKLY:
        yield p, BRAND.sub(CTA, tts_text(json.loads((ROOT / "promo" / "pilots" / p / "script.json").read_text())["vo"]))
    yield "reserve", " ".join(BRAND.sub(CTA, tts_text(t)).replace("…", ".") for _, t in LINES)


def flags(stressed):
    out = {"no_mark": [], "two_marks": []}
    for w in re.findall(r"[\w'’" + ACUTE + "]+", stressed):
        n_vow = sum(c in VOW for c in w); n_acc = w.count(ACUTE)
        if n_vow > 1 and n_acc == 0: out["no_mark"].append(w)
        if n_acc > 1: out["two_marks"].append(w)
    return out


def main():
    voice = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else "Speaker_67"
    od = T.OSS / "survey"; od.mkdir(parents=True, exist_ok=True); report = {}
    for k, text in texts():
        dry = subprocess.run([T.HOLOS_PY, str(ROOT / "promo/tts_oss/holos_say.py"), "--dry", "--out", "-"],
                             input=text.encode(), capture_output=True, check=True).stdout.decode()
        rows = json.loads(dry[dry.index("["):])
        stressed = " ".join(r[1] for r in rows)
        wav = od / f"{k}.wav"; T.tts(text, wav, engine="holos", voice=voice)
        heard = T.transcribe(wav, "local")["text"]
        a, b = T.norm(text), T.norm(heard)
        diff = [f"{' '.join(a[i1:i2]) or '∅'} → {' '.join(b[j1:j2]) or '∅'}"
                for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if op != "equal"]
        report[k] = {"ratio": round(difflib.SequenceMatcher(a=a, b=b, autojunk=False).ratio(), 3), "stressed": stressed,
                     **flags(stressed), "asr_diff": diff, "heard": heard}
        print(k, report[k]["ratio"], "| no mark:", report[k]["no_mark"], "| 2 marks:", report[k]["two_marks"], "| diff:", diff)
    (od / "survey.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
