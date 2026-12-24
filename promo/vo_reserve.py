# -*- coding: utf-8 -*-
"""Reserve voice lines recorded with gpt-4o-mini-tts (voice coral) before OpenAI shuts it down on 6.01.2027.

  promo/.venv/bin/python promo/vo_reserve.py              # record every batch that is missing
  promo/.venv/bin/python promo/vo_reserve.py --redo B      # re-record one batch

Short phrases read one at a time come out with a Polish/Czech accent (no language context: 24.12 test, 3 of 22 passed),
so each batch is read as one connected Ukrainian text (best of 3 takes by gpt-4o-transcribe), then cut per line at the
silence between whisper word timings.

Output: promo/media/vo-reserve/<id>.wav (48 kHz mono, -16 LUFS, trimmed) + words.json
({id: {text, spoken, duration, ratio_4o, heard_4o, words:[{w,s,e}]}}).
Lines are number-free and date-free so they stay true. Approved by the coordinator 24.12.2026
(«регулярно», not «щодня»: daily checks are not confirmed for every section).
"""
import difflib, json, os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tts as T

LINES = [
    ("end_open", "Відкрийте застосунок у {@ActiveUkrainians_bot|Active Ukrainians bot}."),
    ("end_all_in_one", "Усе це — в одному застосунку."),
    ("ticket_carrier", "Квиток купуєте напряму в перевізника."),
    ("ticket_airline", "Квиток купуєте напряму в авіакомпанії."),
    ("intro_whats_new", "Що нового цього тижня?"),
    ("intro_prices_checked", "Ціни перевіряємо регулярно."),
    ("intro_cheaper", "Дешевше, ніж здається."),
    ("intro_where_cheaper", "Шукаєте, де дешевше?"),
    ("intro_weekend", "Куди піти на вихідних?"),
    ("sec_jobs", "Робота без данської."),
    ("sec_deals", "Знижки в супермаркетах."),
    ("sec_prices", "Де дешевше — звичайні ціни на полиці."),
    ("sec_flights", "Дешеві рейси з Данії."),
    ("sec_bus", "Автобусом додому."),
    ("sec_free", "Віддають безкоштовно."),
    ("sec_events", "Події по всій Данії."),
    ("sec_housing", "Житло в оренду."),
    ("sec_games", "Ігри — просто в застосунку."),
    ("sec_laws", "Закони й зміни — українською."),
    ("conn_also", "А ще…"),
    ("conn_best", "І найцікавіше…"),
    ("conn_see", "Подивіться самі."),
]

OUT = pathlib.Path(__file__).parent / "media" / "vo-reserve"
SRC = pathlib.Path(__file__).parent / "build" / "vo-reserve"   # chosen batch takes, kept for --recut (not in git)
_L = dict(LINES)
# batch A reads the end line last: first in the batch it ran into the next line («…bot у СЦ…», 24.12)
BATCHES = {"A": [(k, _L[k]) for k in ("intro_whats_new", "end_all_in_one", "ticket_carrier", "intro_prices_checked",
                                      "ticket_airline", "intro_cheaper", "end_open")],
           "B": LINES[7:14],
           # the «…» connectors sit between section names: back to back they ran together («А ще, і найцікавіше»)
           "C": [(k, _L[k]) for k in ("sec_free", "conn_also", "sec_events", "sec_housing", "conn_best", "sec_games",
                                      "conn_see", "sec_laws")]}
STYLE = ("Every line is a separate short phrase for a video. Read them one after another in natural Ukrainian, "
         "with a clear pause of about half a second after each line; same calm, warm tone for every line.")


def spoken(t):
    return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\2", t)


def shown(t):
    return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", t)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode())


def line_scores(lines, heard):
    """Per line: share of its tokens found, in order, in the heard transcript."""
    tgt = [(i, t) for i, (_, txt) in enumerate(lines) for t in T.norm(spoken(txt))]
    hv = T.norm(heard)
    sm = difflib.SequenceMatcher(a=[t for _, t in tgt], b=hv, autojunk=False)
    hit = [0] * len(lines); tot = [0] * len(lines)
    for i, _ in tgt:
        tot[i] += 1
    for a, b, n in sm.get_matching_blocks():
        for k in range(a, a + n):
            hit[tgt[k][0]] += 1
    return [round(h / t, 3) if t else 0 for h, t in zip(hit, tot)]


def cut_points(lines, words, total, src):
    """Map whisper words onto the lines, cut in the middle of the gap between line i's last word and line i+1's first."""
    tgt = [i for i, (_, txt) in enumerate(lines) for _ in T.norm(spoken(txt))]
    toks = [T.norm(spoken(txt)) for _, txt in lines]
    flat = [t for tk in toks for t in tk]
    hv, owner = [], []
    for j, w in enumerate(words):
        for t in T.norm(w["word"]):
            hv.append(t); owner.append(j)
    sm = difflib.SequenceMatcher(a=flat, b=hv, autojunk=False)
    first, last = {}, {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            li, wj = tgt[a + k], owner[b + k]
            first.setdefault(li, wj); last[li] = wj
    cuts = [0.0]
    for i in range(len(lines) - 1):
        if i not in last or i + 1 not in first:
            raise SystemExit(f"cannot place the cut after line {i} ({lines[i][0]})")
        e, s = words[last[i]]["end"], words[first[i + 1]]["start"]
        # whisper may merge or drop words, so the window can hold unmatched speech: cut in its longest silence
        for noise, d in ((-38, 0.08), (-32, 0.04), (-26, 0.02)):   # softer thresholds when the lines run together
            cand = [(b2 - a2, (a2 + b2) / 2) for a2, b2 in silences(src, noise, d) if e - 0.3 <= (a2 + b2) / 2 <= s + 0.3]
            if cand:
                break
        if not cand:
            raise SystemExit(f"no silence between {lines[i][0]} and {lines[i + 1][0]} ({e:.2f}–{s:.2f})")
        cuts.append(round(max(cand)[1], 3))
    cuts.append(total)
    return cuts


def silences(src, noise=-38, d=0.08):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"silencedetect=noise={noise}dB:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def record_batch(name, lines):
    text = "\n".join(spoken(t) for _, t in lines)
    best = None
    for i in range(3):
        T.guard(0.03)
        p = OUT / f"_batch_{name}.t{i}.wav"
        T.tts(text, p, engine="speech", voice="coral", style=STYLE)
        c = T.asr_check(p, text); c["path"] = p
        c["lines"] = line_scores(lines, c["heard_4o"])
        print(f"  batch {name} take {i}: 4o={c['ratio_4o']} lines={c['lines']}", flush=True)
        if not best or min(c["lines"]) > min(best["lines"]) or (min(c["lines"]) == min(best["lines"]) and c["ratio_4o"] > best["ratio_4o"]):
            best = c
        if min(c["lines"]) == 1.0:
            break
    return best


def main():
    redo = set(sys.argv[sys.argv.index("--redo") + 1:]) if "--redo" in sys.argv else set()
    recut = set(sys.argv[sys.argv.index("--recut") + 1:]) if "--recut" in sys.argv else set()
    redo |= recut
    SRC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    wj = OUT / "words.json"
    meta = json.loads(wj.read_text()) if wj.exists() else {}
    for name, lines in BATCHES.items():
        if name not in redo and all((OUT / f"{lid}.wav").exists() and meta.get(lid, {}).get("batch") == name for lid, _ in lines):
            continue
        src = SRC / f"_batch_{name}.wav"
        if name in recut and src.exists():
            best = meta.get(f"_batch_{name}", {})
            if best.get("order") != [lid for lid, _ in lines]:   # stale or missing: hear the kept take again
                c = T.asr_check(src, "\n".join(spoken(t) for _, t in lines))
                best = {"heard_4o": c["heard_4o"], "ratio_4o": c["ratio_4o"], "lines": line_scores(lines, c["heard_4o"])}
        else:
            best = record_batch(name, lines)
            os.replace(best["path"], src)
            best = {"heard_4o": best["heard_4o"], "ratio_4o": best["ratio_4o"], "lines": best["lines"]}
        best["order"] = [lid for lid, _ in lines]
        meta[f"_batch_{name}"] = best
        wj.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        total = dur(src)
        r = T.transcribe(src, "whisper-1", True, None)
        words = r.get("words", [])
        cuts = cut_points(lines, words, total, src)
        for k, (lid, txt) in enumerate(lines):
            a, b = cuts[k], cuts[k + 1]
            out = OUT / f"{lid}.wav"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af",
                            f"atrim={a}:{b},asetpts=N/SR/TB,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-50dB,areverse,afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse",
                            "-ar", "48000", "-ac", "1", str(out)], check=True)
            ws = [{"w": w["word"], "s": round(w["start"] - a, 2), "e": round(w["end"] - a, 2)}
                  for w in words if a <= (w["start"] + w["end"]) / 2 < b]
            if ws:   # make times relative to the trimmed clip start
                off = ws[0]["s"]; ws = [{"w": x["w"], "s": round(max(0, x["s"] - off), 2), "e": round(x["e"] - off, 2)} for x in ws]
            meta[lid] = {"text": shown(txt), "spoken": spoken(txt), "batch": name, "duration": round(dur(out), 2),
                         "line_score_4o": best["lines"][k], "batch_ratio_4o": best["ratio_4o"], "words": ws}
            print(f"{lid:22s} {meta[lid]['duration']:5.2f}s line={best['lines'][k]:.3f}", flush=True)
        meta[f"_batch_{name}"] = best
        for f in OUT.glob(f"_batch_{name}.t*.wav"):
            f.unlink()
        wj.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    check_all(meta)
    print(f"spend ledger ${T.total_spend():.3f}")


def check_all(meta):
    """A 1–2 s clip alone is not recognised as Ukrainian by ASR, so join every clip with 0.6 s gaps and transcribe once."""
    order = [lid for lid, _ in LINES]
    lst = SRC / "_all.txt"; gap = SRC / "_gap.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.6", str(gap)], check=True)
    lst.write_text("".join(f"file '{(OUT / f'{lid}.wav').resolve()}'\nfile '{gap.resolve()}'\n" for lid in order))
    joined = SRC / "_all.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)], check=True)
    heard = T.transcribe(joined, "gpt-4o-transcribe")["text"]
    sc = line_scores([(lid, _L[lid]) for lid in order], heard)
    meta["_check_all"] = {"heard_4o": heard, "lines": dict(zip(order, sc))}
    (OUT / "words.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print("joined check:", heard)
    print("weak lines:", {k: v for k, v in zip(order, sc) if v < 1.0} or "none")


if __name__ == "__main__":
    main()
