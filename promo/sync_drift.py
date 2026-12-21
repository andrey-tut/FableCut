"""Caption-vs-audio drift on the FINAL file: whisper-1 word timestamps on the final MP4's audio, aligned to words.json.

  promo/.venv/bin/python promo/sync_drift.py promo/pilots/<p>    → writes qa/drift.json, prints median/max |lag|
"""
import difflib, json, pathlib, subprocess, sys, statistics

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from tts import transcribe, norm  # noqa: E402


def main(d):
    d = pathlib.Path(d); name = d.name
    tl = json.loads((d / "hf" / "timeline.json").read_text()) if (d / "hf" / "timeline.json").exists() else None
    lead = tl["lead"] if tl else json.loads((d / "scenes.json").read_text()).get("lead", 0.3)
    mp4 = d / "out" / f"au-{name}.mp4"
    wav = d / "qa" / "final-audio.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vn", "-ac", "1", "-b:a", "96k", wav], check=True)
    heard = transcribe(wav, "whisper-1", words=True)["words"]
    cap = json.loads((d / "words.json").read_text())["words"]
    a = [" ".join(norm(x["w"])) for x in cap]; b = [" ".join(norm(x["word"])) for x in heard]
    lags = []
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            c, h = cap[blk.a + k], heard[blk.b + k]
            lags.append({"word": c["w"], "caption_t": round(lead + c["s"], 2), "audio_t": round(h["start"], 2),
                         "lag": round(h["start"] - (lead + c["s"]), 2)})
    wav.unlink()
    ab = [abs(x["lag"]) for x in lags]
    out = {"matched": len(lags), "of": len(cap), "median_abs_lag": round(statistics.median(ab), 3), "max_abs_lag": round(max(ab), 3),
           "words": lags}
    (d / "qa" / "drift.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(name, {k: v for k, v in out.items() if k != "words"}, "worst:", sorted(lags, key=lambda x: -abs(x["lag"]))[:3])


if __name__ == "__main__":
    main(sys.argv[1])
