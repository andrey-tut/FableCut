"""Mix → render → mux → SRT → cover → QA, for one pilot.

  promo/.venv/bin/python promo/finish.py promo/pilots/01-jobs [--skip-render] [--draft] [--silent] [--local-asr]

--silent: a cut without voice (music + SFX + captions). The take in assets/vo.wav only sets the caption clock (e.g. a free
local Holos take); it is muted, the music is not ducked, and QA skips every ASR step (no paid calls).
--local-asr: QA hears the final mix with the free local whisper instead of gpt-4o-transcribe (29.12: the combined
$9 stop was reached; the takes are paid, the checks need not be).

Audio (lessons 2026-11-04 / 11-05): the voice is one continuous take; the music is ducked with the voice fed TWICE as
separate inputs (no asplit); the final WAV is rendered first and its length is asserted == the video length.
QA runs on the FINAL mp4: ASR vs script, silence inside the VO, loudness, size, and a 5-word sync check
(frame at the middle of a word → which caption word is highlighted; audio window → which word is heard).
"""
import difflib, json, os, pathlib, random, re, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from tts import norm, transcribe  # noqa: E402  (loads FableCut/.env)

ROOT = pathlib.Path(__file__).resolve().parent
MUSIC = ROOT / "media" / "music" / "modern-classical-hopeful-warm-music-601663.mp3"
SFX = ROOT / "media" / "sfx"
HF = ["node", str(pathlib.Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs")]


def run(*a, **kw):
    return subprocess.run([str(x) for x in a], check=True, **kw)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def mix(d, tl, out, music_db=-20.0, silent=False):
    vo, total, lead = d / "assets" / "vo.wav", tl["total"], tl["lead"]
    L = int(lead * 1000)
    vd = dur(vo)
    ins = ["-i", vo, "-i", vo, "-i", MUSIC]
    fc = [f"[0:a]aresample=48000,afade=t=in:d=0.02,afade=t=out:st={max(0, vd - 0.03):.3f}:d=0.03,adelay={L}|{L},apad,atrim=0:{total:.3f}[vo]",
          f"[1:a]aresample=48000,adelay={L}|{L},apad,atrim=0:{total:.3f}[key]",
          f"[2:a]aresample=48000,atrim=0:{total:.3f},volume={music_db}dB,afade=t=in:d=0.8,afade=t=out:st={max(0, total - 1.6):.3f}:d=1.6[mu]",
          "[mu][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=450[duck]"]
    if silent:   # voice muted, music not ducked
        fc[0] = fc[0].replace("[vo]", ",volume=0[vo]")
        fc[3] = "[mu]anull[duck];[key]anullsink"
    labels = ["[vo]", "[duck]"]
    for i, e in enumerate(tl["sfx"]):
        ins += ["-i", SFX / f"{e['name']}.wav"]
        ms = int(max(0, e["t"]) * 1000)
        fc.append(f"[{3 + i}:a]aresample=48000,volume={e.get('gain', -12)}dB,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[x{i}]")
        labels.append(f"[x{i}]")
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0:dropout_transition=0[a]")
    tmp = out.with_suffix(".mix.wav")
    run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ac", "1", "-ar", "48000",
        "-c:a", "pcm_s16le", tmp)
    st = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(st[st.rfind("{"): st.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", ln + ",alimiter=limit=0.84:level=false", "-ar", "48000",
        "-c:a", "pcm_s16le", out)
    tmp.unlink()
    assert abs(dur(out) - total) < 0.1, f"audio {dur(out):.2f} != total {total}"
    return out


def srt(d, lead, out):
    def ts(t):
        ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    w = json.loads((d / "words.json").read_text())
    ws, lines = w["words"], []
    for i, g in enumerate(w["groups"], 1):
        lines.append(f"{i}\n{ts(lead + ws[g[0]]['s'])} --> {ts(lead + ws[g[-1]]['e'])}\n{' '.join(ws[k]['w'] for k in g)}\n")
    out.write_text("\n".join(lines))


LAT = [("shch", "щ"), ("kh", "х"), ("zh", "ж"), ("ch", "ч"), ("sh", "ш"), ("ts", "ц"), ("yu", "ю"), ("ya", "я"), ("ye", "є"),
       ("yi", "ї"), ("a", "а"), ("b", "б"), ("v", "в"), ("w", "в"), ("h", "г"), ("g", "г"), ("d", "д"), ("e", "е"), ("z", "з"),
       ("y", "и"), ("i", "і"), ("j", "й"), ("k", "к"), ("l", "л"), ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("r", "р"),
       ("s", "с"), ("t", "т"), ("u", "у"), ("f", "ф"), ("c", "к")]


def cyr(word):
    """ASR sometimes writes a Ukrainian word in Latin («Danii»): compare it transliterated."""
    if not re.search(r"[a-z]", word):
        return word
    for a, b in LAT:
        word = word.replace(a, b)
    return word


def qa_silent(d, mp4, tl):
    rep = {"file": mp4.name, "size_mb": round(mp4.stat().st_size / 1e6, 2), "duration": round(dur(mp4), 2), "silent": True}
    ln = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = json.loads(ln[ln.rfind("{"): ln.rfind("}") + 1])
    rep["loudness_lufs"], rep["true_peak_db"] = float(m["input_i"]), float(m["input_tp"])
    w = json.loads((d / "words.json").read_text())["words"]
    snapdir = d / "qa"; snapdir.mkdir(exist_ok=True)
    rep["caption_frames"] = []
    for i in sorted(random.Random(7).sample(range(len(w)), min(5, len(w)))):
        t = tl["lead"] + (w[i]["s"] + w[i]["e"]) / 2
        png = snapdir / f"sync-w{i}-{t:.2f}.png"
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=540:-1", png)
        rep["caption_frames"].append({"word": w[i]["w"], "t": round(t, 2), "frame": png.name})
    (d / "qa" / "qa.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


ASR = "gpt-4o-transcribe"


def qa(d, mp4, tl):
    rep = {"file": mp4.name, "size_mb": round(mp4.stat().st_size / 1e6, 2), "duration": round(dur(mp4), 2)}
    sc = json.loads((d / "script.json").read_text())
    from vo import parse
    _, spoken = parse(sc["vo"])
    wav = mp4.with_suffix(".qa.wav")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000", wav)
    h4 = transcribe(wav, ASR)["text"]
    rep["asr_model"] = ASR
    rep["asr_final_4o"] = h4
    rep["asr_ratio"] = round(difflib.SequenceMatcher(a=norm(spoken), b=norm(h4), autojunk=False).ratio(), 3)
    # silences inside the voice window
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(d / "assets" / "vo.wav"), "-af", "silencedetect=noise=-38dB:d=0.6",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    rep["vo_silences_over_0.6s"] = len(re.findall(r"silence_end", out))
    ln = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = json.loads(ln[ln.rfind("{"): ln.rfind("}") + 1])
    rep["loudness_lufs"], rep["true_peak_db"] = float(m["input_i"]), float(m["input_tp"])
    # 5-word sync check
    w = json.loads((d / "words.json").read_text())["words"]
    rnd = random.Random(7)
    cand = [i for i, x in enumerate(w) if x["e"] - x["s"] >= 0.25 and re.search(r"\w{3,}", x["w"]) and not x["w"].startswith("@")]
    picks = sorted(rnd.sample(cand, 5))
    sync = []
    snapdir = d / "qa"; snapdir.mkdir(exist_ok=True)
    for i in picks:
        t = tl["lead"] + (w[i]["s"] + w[i]["e"]) / 2
        png = snapdir / f"sync-w{i}-{t:.2f}.png"
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=540:-1", png)
        a0 = max(0, t - 0.9)
        clip = snapdir / f"sync-w{i}.wav"
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a0:.3f}", "-t", "1.6", "-i", wav, clip)
        heard = transcribe(clip, ASR)["text"]
        tgt = norm(w[i]["w"])
        heard_n = [cyr(h) for h in norm(heard)]
        hit = any(difflib.SequenceMatcher(a=tgt[0] if tgt else "", b=h).ratio() > 0.7 for h in heard_n)
        sync.append({"word": w[i]["w"], "t": round(t, 2), "frame": png.name, "audio_window": f"{a0:.2f}-{a0 + 1.6:.2f}",
                     "heard": heard, "word_heard_in_window": hit})
        clip.unlink()
    rep["sync_check"] = sync
    wav.unlink()
    (d / "qa" / "qa.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


def main(d, skip_render=False, draft=False, silent=False):
    d = pathlib.Path(d).resolve()
    run(sys.executable, ROOT / "compose.py", d)
    run(sys.executable, ROOT / "layout_check.py", d)   # stops here if any text sticks out of its box
    tl = json.loads((d / "timeline.json").read_text())
    outdir = d / "out"; outdir.mkdir(exist_ok=True)
    audio = mix(d, tl, outdir / "audio.wav", silent=silent)
    vid = outdir / "video.mp4"   # not «silent»: that name is the mode flag
    if not skip_render:
        run(*HF, "render", "-o", vid, "-q", "draft" if draft else "delivery", "--video-frame-format", "png", "--quiet",
            cwd=d / "hf")
    if (d / "capture.json").exists() and json.loads((d / "capture.json").read_text()).get("host") == "prod":
        run(sys.executable, ROOT / "name_check.py", d, vid)   # stops on any readable third-party firm name (OCR)
    name = d.name
    final = outdir / f"au-{name}.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
        "-maxrate", "6M", "-bufsize", "12M", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", final)
    srt(d, tl["lead"], outdir / f"au-{name}.srt")
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", str(json.loads((d / "scenes.json").read_text()).get("cover", 0.6)), "-i", vid, "-frames:v", "1", outdir / f"au-{name}-cover.png")
    rep = qa_silent(d, final, tl) if silent else qa(d, final, tl)
    print(json.dumps({k: v for k, v in rep.items() if k != "asr_final_4o"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if "--local-asr" in sys.argv:
        ASR = "local"
    main(sys.argv[1], "--skip-render" in sys.argv, "--draft" in sys.argv, "--silent" in sys.argv)
