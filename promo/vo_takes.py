"""Full-text coral takes WITHOUT the pause cap of tts.tts(): that cap (0.12 s / -38 dB) eats quiet consonants
(measured 27.12 on 4 texts: heard 0.96-1.0 uncapped, 0.75-0.93 capped, same recording).

  promo/.venv/bin/python promo/vo_takes.py <pilot_dir> [--tries 4] [--paid-asr]   # keeps the best take as assets/vo.wav, then vo.py <pilot_dir>

Takes are checked with the free local faster-whisper by default (28.12: budget nearly spent); --paid-asr adds
gpt-4o-transcribe + whisper-1. A take that is not "ok" is re-voiced or the text is changed, never explained away.
"""
import concurrent.futures as cf, json, pathlib, re, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tts as T
from vo import parse

EDGE = "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"


def main(d, tries=4, paid_asr=False):
    d = pathlib.Path(d); s = json.loads((d / "script.json").read_text())
    said = re.sub(r"\{[^|}]*\|([^}]*)\}", r"\1", s["vo"]); _, spoken = parse(s["vo"])
    T.guard(tries * T.speech_cost(said) + (0 if not paid_asr else tries * 0.004))   # the whole batch must fit under the combined budget before the first paid call
    b = d / "build" / "takes"; b.mkdir(parents=True, exist_ok=True)

    def take(i):
        raw, w = b / f"t{i}.raw.wav", b / f"t{i}.wav"
        T._speech(said, "coral", raw, style=s["style"])
        T.ff("-i", raw, "-af", EDGE + f"atempo={s.get('tempo', 1.0)},loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", w)
        return {**T.asr_check(w, spoken, local=not paid_asr), "path": str(w)}
    with cf.ThreadPoolExecutor(tries) as ex:
        res = sorted(ex.map(take, range(tries)), key=lambda c: -(max(c["ratio_4o"], c["ratio_num"]) + 0.4 * c["ratio_whisper"] + 0.05 * c["ends_ok"]))
    (d / "assets").mkdir(exist_ok=True); shutil.copy(res[0]["path"], d / "assets" / "vo.wav")
    print(d.name, [(c["ratio_4o"], c["ratio_num"]) for c in res], "numbers heard:", res[0]["heard_numbers"], "ok" if res[0]["ok"] else "??", "\n  4o:", res[0]["heard_4o"], "\n  wh:", res[0]["heard_whisper"])


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[a.index("--tries") + 1]) if "--tries" in a else 4, "--paid-asr" in a)
