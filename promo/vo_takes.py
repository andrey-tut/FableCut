"""Full-text coral takes WITHOUT the pause cap of tts.tts(): that cap (0.12 s / -38 dB) eats quiet consonants
(measured 27.12 on 4 texts: heard 0.96-1.0 uncapped, 0.75-0.93 capped, same recording).

  promo/.venv/bin/python promo/vo_takes.py <pilot_dir> [--tries 4]   # keeps the best take as assets/vo.wav, then vo.py <pilot_dir>
"""
import concurrent.futures as cf, json, pathlib, re, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tts as T
from vo import parse

EDGE = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"


def main(d, tries=4):
    d = pathlib.Path(d); s = json.loads((d / "script.json").read_text())
    said = re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", s["vo"]); _, spoken = parse(s["vo"])
    b = d / "build" / "takes"; b.mkdir(parents=True, exist_ok=True)

    def take(i):
        raw, w = b / f"t{i}.raw.wav", b / f"t{i}.wav"
        T._speech(said, "coral", raw, style=s["style"])
        T.ff("-i", raw, "-af", EDGE + f"atempo={s.get('tempo', 1.0)},loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", w)
        return {**T.asr_check(w, spoken), "path": str(w)}
    with cf.ThreadPoolExecutor(tries) as ex:
        res = sorted(ex.map(take, range(tries)), key=lambda c: -(c["ratio_4o"] + 0.4 * c["ratio_whisper"] + 0.05 * c["ends_ok"]))
    (d / "assets").mkdir(exist_ok=True); shutil.copy(res[0]["path"], d / "assets" / "vo.wav")
    print(d.name, [(c["ratio_4o"], c["ratio_whisper"]) for c in res], "ok" if res[0]["ok"] else "??", "\n  4o:", res[0]["heard_4o"], "\n  wh:", res[0]["heard_whisper"])


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[3]) if "--tries" in sys.argv else 4)
