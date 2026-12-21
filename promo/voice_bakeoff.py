"""Same ~20 s Ukrainian script with every candidate voice → samples + ASR round trip + an AI listener's stress check.

  promo/.venv/bin/python promo/voice_bakeoff.py            # writes docs/au-promo-video/voices/*.mp3 + bakeoff.json
"""
import base64, json, os, pathlib, subprocess, sys, traceback
import requests

sys.path.insert(0, os.path.dirname(__file__))
from tts import tts, asr_check, spend, ROOT  # noqa: E402

TEXT = ("Переїхав до Данії й шукаєш роботу без данської? Відкрий застосунок у боті «Активні Українці» — "
        "авторизуватися можна за хвилину. Афіша подій у Копенгагені, речі, які віддають безкоштовно, "
        "і дешеві квитки додому — усе в одному місці. А ще — компанія на падел чи пробіжку поруч із тобою.")
TRICKY = ["Данії", "данської", "застосунок", "авторизуватися", "Копенгагені", "безкоштовно", "квитки", "пробіжку"]

C = [("speech", "coral"), ("speech", "nova"), ("speech", "shimmer"), ("speech", "sage"), ("speech", "marin"),
     ("speech", "ash"), ("speech", "cedar"), ("speech", "onyx"),
     ("realtime", "marin"), ("realtime", "cedar"),
     ("gemini", "Kore"), ("gemini", "Charon"),
     ("piper", "uk_UA-ukrainian_tts-medium")]

LISTEN = ("You are a strict native-speaker phonetics reviewer of Ukrainian. Listen to the recording. The text is:\n«{t}»\n"
          "1) For each of these words say the stressed syllable you HEAR and whether it is correct Ukrainian: {w}.\n"
          "2) Any Russian accent or Russian-sounding vowels/consonants? Quote the words.\n"
          "3) Any robotic prosody, odd pauses, swallowed or extra words?\n"
          "4) Naturalness score 1–10 (10 = indistinguishable from a native Kyiv voice actor).\n"
          "Answer as compact JSON: {{\"stress\":[{{\"word\":..,\"heard\":..,\"ok\":true|false}}],\"russian_accent\":[..],"
          "\"issues\":[..],\"naturalness\":n}}")


def listen(path):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    r = requests.post("https://api.openai.com/v1/chat/completions",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": "gpt-audio-1.5", "modalities": ["text"],
                            "messages": [{"role": "user", "content": [
                                {"type": "text", "text": LISTEN.format(t=TEXT, w=", ".join(TRICKY))},
                                {"type": "input_audio", "input_audio": {"data": b64, "format": "wav"}}]}]}, timeout=300)
    r.raise_for_status()
    spend("openai", "gpt-audio-1.5", 0.01, os.path.basename(path) + " listen")
    t = r.json()["choices"][0]["message"]["content"]
    try:
        return json.loads(t[t.find("{"): t.rfind("}") + 1])
    except Exception:
        return {"raw": t}


def main():
    out = ROOT / "docs" / "au-promo-video" / "voices"; out.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "promo" / "build" / "bakeoff"; tmp.mkdir(parents=True, exist_ok=True)
    res = []
    for eng, voice in C:
        name = f"{eng}-{voice}"
        wav = tmp / f"{name}.wav"
        try:
            tts(TEXT, wav, engine=eng, voice=voice)
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
                                       capture_output=True, text=True).stdout)
            a = asr_check(wav, TEXT)
            l = listen(str(wav))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "96k", str(out / f"{name}.mp3")], check=True)
            r = {"name": name, "dur": round(dur, 1), **{k: a[k] for k in ("ratio_4o", "ratio_whisper", "ends_ok", "heard_4o")}, "listener": l}
        except Exception as e:
            r = {"name": name, "error": str(e)[:300]}
        res.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
    (out / "bakeoff.json").write_text(json.dumps({"text": TEXT, "results": res}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
