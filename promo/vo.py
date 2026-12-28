"""VO + word timings + captions for one pilot.

<pilot>/script.json: {"voice": "coral", "engine": "speech", "vo": "text with {caption|spoken} markup"}
  {@ActiveUkrainians_bot|Active Ukrainians bot}  → caption shows the handle, the voice says the words.
Writes <pilot>/assets/vo.wav (one continuous take — never cut), <pilot>/words.json (caption tokens with s/e from the
real VO via whisper-1 word timestamps, aligned to the script by position), <pilot>/captions.srt.

  promo/.venv/bin/python promo/vo.py promo/pilots/01-jobs [--force]
"""
import difflib, json, os, pathlib, re, sys

sys.path.insert(0, os.path.dirname(__file__))
from tts import take, transcribe, norm, DEFAULT_VOICE  # noqa: E402

TOK = re.compile(r"\{([^|}]+)\|([^}]+)\}|(\S+)")


def parse(vo):
    """→ caption tokens [{"cap": str, "spoken": [words]}] and the spoken text."""
    toks = []
    for m in TOK.finditer(vo):
        if m.group(3):
            if not re.search(r"\w", m.group(3)) and toks:      # a bare dash/punctuation sticks to the previous word
                toks[-1]["cap"] += ("" if m.group(3)[0] in ".,?!:;…" else " ") + m.group(3); continue
            toks.append({"cap": m.group(3), "spoken": [m.group(3)]})
        else:
            toks.append({"cap": m.group(1), "spoken": m.group(2).split()})
    spoken = " ".join(w for t in toks for w in t["spoken"])
    return toks, spoken


def tts_text(vo):
    """Spoken text WITH the script's dashes and final punctuation (parse() drops bare dashes into the caption).
    Used for the holos engine, whose front-end turns « — » into a pause; the coral path is unchanged."""
    return re.sub(r"\s+", " ", TOK.sub(lambda m: m.group(2) if m.group(1) else m.group(0), vo)).strip()


def key(w):
    n = norm(w)
    return n[0] if n else ""


def align(spoken_words, asr_words):
    """spoken_words: script words; asr_words: [{word,start,end}] → [(s,e)] per script word."""
    a = [key(w) for w in spoken_words]
    b = [key(w["word"]) for w in asr_words]
    out = [None] * len(a)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out[i1 + k] = (asr_words[j1 + k]["start"], asr_words[j1 + k]["end"])
        elif tag == "replace" and j2 > j1:
            s, e = asr_words[j1]["start"], asr_words[j2 - 1]["end"]; n = i2 - i1
            for k in range(n):
                out[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    for i, x in enumerate(out):
        if x is None:
            prev = next((out[j][1] for j in range(i - 1, -1, -1) if out[j]), 0.0)
            nxt = next((out[j][0] for j in range(i + 1, len(out)) if out[j]), prev + 0.3)
            out[i] = (prev, max(prev + 0.05, nxt))
    matched = sum(1 for tag, i1, i2, *_ in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes()
                  if tag == "equal" for _ in range(i2 - i1))
    return out, matched / max(1, len(a))


def typo(s):
    return s.replace("'", "ʼ").replace("’", "ʼ")


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def groups(words, max_words=4, max_chars=26):
    """Caption groups: break at sentence end, a pause ≥ 0.18 s, or the size limit."""
    gs, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        txt = " ".join(x["w"] for x in cur)
        opens = w["w"].startswith("«") and not w["w"].rstrip(".,?!—: ").endswith("»")
        end = not opens and (re.search(r"[.?!…»:]$|—$", w["w"]) is not None or nxt is None or len(cur) >= max_words
               or (nxt and nxt["s"] - w["e"] >= 0.18) or (nxt and len(txt) + 1 + len(nxt["w"]) > max_chars))
        if end:
            gs.append(cur); cur = []
    return gs


def main(d, force=False):
    d = pathlib.Path(d)
    sc = json.loads((d / "script.json").read_text())
    toks, spoken = parse(sc["vo"])
    vo = d / "assets" / "vo.wav"
    if force or not vo.exists():
        said = tts_text(sc["vo"]) if sc.get("engine") == "holos" else spoken
        if re.search(r"\d", said):   # Holos silently skips digits, realtime says «кр»: numbers go in words via {caption|spoken}
            bad = re.findall(r"\S*\d\S*", said)
            raise SystemExit(f"digits in the spoken text of {d.name}: {bad} — write them as words ({{519 kr|п'ятсот дев'ятнадцять крон}})")
        r = take(tts_text(sc["vo"]) if sc.get("engine") == "holos" else spoken, vo, tries=sc.get("tries", 3), engine=sc.get("engine", "speech"), voice=sc.get("voice", DEFAULT_VOICE))
        print("take", {k: r[k] for k in ("ratio_4o", "ratio_whisper", "ends_ok", "ok")}, "\n heard:", r["heard_4o"])
        (d / "vo_check.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    j = transcribe(vo, "whisper-1" if sc.get("paid_words") else "local", words=True)   # 28.12: free local word timings by default (coordinator: no paid checks)
    sw = [w for t in toks for w in t["spoken"]]
    times, cov = align(sw, j["words"])
    words, k = [], 0
    for t in toks:
        n = len(t["spoken"])
        s, e = times[k][0], times[k + n - 1][1]; k += n
        words.append({"w": typo(t["cap"]), "s": round(s, 3), "e": round(e, 3)})
    for i in range(len(words) - 1):          # no overlaps, no gaps under 40 ms
        words[i]["e"] = round(min(words[i]["e"], words[i + 1]["s"]), 3)
    gs = groups(words)
    (d / "words.json").write_text(json.dumps({"duration": j.get("duration"), "coverage": round(cov, 3), "words": words,
                                              "groups": [[words.index(w) for w in g] for g in gs]}, ensure_ascii=False, indent=1))
    srt = []
    for i, g in enumerate(gs, 1):
        srt.append(f"{i}\n{srt_time(g[0]['s'])} --> {srt_time(g[-1]['e'])}\n{' '.join(w['w'] for w in g)}\n")
    (d / "captions.srt").write_text("\n".join(srt))
    print(d.name, "duration", j.get("duration"), "aligned", round(cov, 3), "words", len(words), "groups", len(gs))


if __name__ == "__main__":
    main(sys.argv[1], "--force" in sys.argv)
