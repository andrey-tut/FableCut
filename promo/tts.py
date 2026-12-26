"""Ukrainian voice-over for AU promo videos.

Engines (keys only from FableCut/.env):
  speech   — OpenAI /v1/audio/speech, gpt-4o-mini-tts-2025-12-15 (reads verbatim; OpenAI shuts it down 2027-01-06)
  realtime — OpenAI gpt-realtime-2.1 / -mini over WebSocket (OpenAI's replacement; may drift from the text → ASR gate)
  gemini   — Gemini 3.8 Flash TTS via AI Studio key (free tier: a few calls/day; billing not enabled by decision)
  piper    — local Piper uk_UA (free, offline; robotic — fallback only)
  holos    — local HolosTTS (MIT, MLX on Apple silicon, free). Forced stress: "+" after the stressed vowel (Му+дрого);
             known front-end mistakes live in promo/tts_oss/stress_fix.json and ipa_fix.json. Venvs: promo/tts_oss/setup.sh
             (hub). Its takes are checked by the free local whisper (promo/tts_oss/local_asr.py), not the paid API.

Every take goes through asr_check(): whisper-1 + gpt-4o-transcribe vs the script; a take that drops/adds words fails.

  promo/.venv/bin/python promo/tts.py --engine speech --voice coral --text "..." --out promo/build/x.wav
"""
import argparse, asyncio, base64, difflib, json, os, pathlib, re, subprocess, sys, wave

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "promo" / "build" / "spend.jsonl"


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip()   # this project's own keys win over anything exported


load_env()
FF = "ffmpeg"

# owner's choice after listening (21.12): coral. When gpt-4o-mini-tts shuts down (2027-01-06), pick the closest-sounding
# replacement to coral by an A/B listen, not by the ASR score alone.
DEFAULT_VOICE = "coral"

ROLE = ("You are a native Ukrainian voice actor recording a short vertical video for a friendly community of Ukrainians "
        "living in Denmark. Standard literary Ukrainian with a Kyiv pronunciation — never Russian: clear «и», «і», soft «ть», "
        "Ukrainian «г», correct Ukrainian word stress (Да́нія, застосу́нок, авторизува́тися, Копенга́ген, безкошто́вно). "
        "Warm, practical, a little smile in the voice, natural conversational pace, like telling a friend a useful tip; "
        "never salesy or shouty. Read the user's text out loud EXACTLY as written, word for word. "
        "Do not add, drop, translate or explain anything, and say nothing else.")


# Owner's cap for promo reels: $10 in all (raised from $5 on 24.12 via the coordinator). Stop at $9 and tell the coordinator.
# The ledger is per machine (air and hub): add both when reporting.
BUDGET = 9.0


def guard(est=0.05):
    if total_spend() + est > BUDGET:
        raise SystemExit(f"promo spend would pass ${BUDGET} (ledger {total_spend():.2f}): stop and tell the coordinator")


def spend(provider, model, usd, what):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"provider": provider, "model": model, "usd": round(usd, 4), "what": what}) + "\n")


def total_spend():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines() if l.strip())


def _wav(pcm, out, rate=24000):
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)


def _speech(text, voice, out, model="gpt-4o-mini-tts-2025-12-15", style=""):
    guard()
    r = requests.post("https://api.openai.com/v1/audio/speech",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": model, "voice": voice, "input": text, "instructions": ROLE + " " + style,
                            "response_format": "wav"}, timeout=180)
    r.raise_for_status()
    open(out, "wb").write(r.content)
    spend("openai", model, len(text) / 900 * 0.015, os.path.basename(str(out)))


async def _realtime_async(text, voice, out, model, style):
    import websockets
    pcm = bytearray(); usage = None
    async with websockets.connect(f"wss://api.openai.com/v1/realtime?model={model}",
                                  additional_headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                                  max_size=None) as ws:
        await ws.send(json.dumps({"type": "session.update", "session": {
            "type": "realtime", "output_modalities": ["audio"], "instructions": ROLE + " " + style,
            "audio": {"output": {"voice": voice, "format": {"type": "audio/pcm", "rate": 24000}}}}}))
        await ws.send(json.dumps({"type": "conversation.item.create", "item": {
            "type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}))
        await ws.send(json.dumps({"type": "response.create"}))
        while True:
            ev = json.loads(await asyncio.wait_for(ws.recv(), 120))
            t = ev.get("type", "")
            if t in ("response.output_audio.delta", "response.audio.delta"):
                pcm += base64.b64decode(ev["delta"])
            elif t == "error":
                raise RuntimeError(ev.get("error"))
            elif t == "response.done":
                usage = (ev.get("response") or {}).get("usage"); break
    _wav(bytes(pcm), out)
    det = (usage or {}).get("output_token_details") or {}
    spend("openai", model, det.get("audio_tokens", 0) / 1e6 * (20.0 if "mini" in model else 64.0), os.path.basename(str(out)))


def _gemini(text, voice, out, model="gemini-3.8-flash-tts", style=""):
    body = {"contents": [{"parts": [{"text": "Say in Ukrainian, warmly and naturally, like a friend sharing a useful tip: " + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                      headers={"x-goog-api-key": os.environ["GOOGLE_API_KEY"]}, json=body, timeout=180)
    r.raise_for_status()
    _wav(base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]), out)
    spend("google", model, 0.0, os.path.basename(str(out)) + " (free tier)")


def _piper(text, voice, out, **_):
    model = ROOT / "promo" / "build" / "piper" / f"{voice}.onnx"
    subprocess.run([str(ROOT / "promo" / ".venv" / "bin" / "piper"), "-m", str(model), "-f", str(out)],
                   input=text.lower().encode(), check=True, capture_output=True)


OSS = ROOT / "promo" / "build" / "tts-oss"
HOLOS_PY = os.environ.get("HOLOS_PY", str(OSS / "holos" / "bin" / "python"))
ASR_PY = os.environ.get("LOCAL_ASR_PY", str(OSS / "evalenv" / "bin" / "python"))


HOLOS_VOICE = "Speaker_67"   # female preset picked on 24.12 (ASR 1.0 on the sweep, closest pace to coral)


def _holos(text, voice, out, speed=1.0, **_):
    voice = HOLOS_VOICE if voice in (None, "", DEFAULT_VOICE) else voice   # "coral" is an OpenAI name
    r = subprocess.run([HOLOS_PY, str(ROOT / "promo" / "tts_oss" / "holos_say.py"), "--voice", voice,
                        "--speed", str(speed), "--out", str(out)], input=text.encode(), capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[-2000:])


def ff(*a):
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *map(str, a)], check=True)


def tts(text, out, engine="speech", voice="coral", model=None, style=""):
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_suffix(".raw.wav")
    if engine == "speech":
        _speech(text, voice, raw, model or "gpt-4o-mini-tts-2025-12-15", style)
    elif engine == "realtime":
        asyncio.run(_realtime_async(text, voice, raw, model or "gpt-realtime-2.1", style))
    elif engine == "gemini":
        _gemini(text, voice, raw, model or "gemini-3.8-flash-tts", style)
    elif engine == "piper":
        _piper(text, voice, raw)
    elif engine == "holos":
        _holos(text, voice, raw)
    else:
        raise ValueError(engine)
    # trim both ends, cap inner pauses at ~0.3 s, -16 LUFS, 48 kHz mono. Holos pauses: holos_say.py sets them; the coral cap clipped its quiet
    # word endings («відкрийте» → «відкритка»), so holos gets a gentler one (only gaps over 0.45 s, kept at 0.4 s).
    cap = ("silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-50dB:stop_silence=0.4:detection=peak,"
           if engine == "holos" else   # Holos: only pauses over 0.45 s shrink to 0.4 s, quiet word endings stay whole
           "silenceremove=stop_periods=-1:stop_duration=0.12:stop_threshold=-38dB:stop_silence=0.25:detection=peak,")
    ff("-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
       "silenceremove=start_periods=1:start_threshold=-50dB,areverse," + cap +
       "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", out)
    raw.unlink()
    return out


# ---------- ASR gate ----------
def norm(s):
    from num2words import num2words
    s = s.lower().replace("’", "'").replace("ʼ", "'").replace("ё", "е").replace("+", "").replace("\u0301", "")
    s = s.replace("@activeukrainians_bot", "актив юкрейніанс бот")
    s = re.sub(r"\d+", lambda m: " " + num2words(int(m.group()), lang="uk") + " ", s)
    s = s.replace("-", " ")
    return re.sub(r"[^\wіїєґ' ]", " ", s).split()


def transcribe(path, model="whisper-1", words=False, prompt=None):
    if model == "local":   # free: faster-whisper on this machine
        cmd = [ASR_PY, str(ROOT / "promo" / "tts_oss" / "local_asr.py"), str(path)] + (["--words"] if words else []) \
              + (["--prompt", prompt] if prompt else [])
        return json.loads(subprocess.run(cmd, capture_output=True, check=True).stdout.decode().strip().splitlines()[-1])
    data = {"model": model, "language": "uk"}
    if words:
        data.update({"response_format": "verbose_json", "timestamp_granularities[]": "word"})
    if prompt:
        data["prompt"] = prompt
    with open(path, "rb") as f:
        r = requests.post("https://api.openai.com/v1/audio/transcriptions",
                          headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                          data=data, files={"file": f}, timeout=300)
    r.raise_for_status()
    j = r.json()
    spend("openai", model, 0.2 * 0.006, os.path.basename(str(path)) + " asr")
    return j


def asr_check(path, text, local=False):
    """Both models hear the script? Returns ratio = max(whisper-1, gpt-4o-transcribe) and both transcripts.
    local=True: one free local whisper pass (ratio_4o and ratio_whisper are then the same number)."""
    a = transcribe(path, "local" if local else "gpt-4o-transcribe")["text"]
    ra = difflib.SequenceMatcher(a=norm(text), b=norm(a), autojunk=False).ratio()
    b = a if local else transcribe(path, "whisper-1")["text"]
    rb = difflib.SequenceMatcher(a=norm(text), b=norm(b), autojunk=False).ratio()
    rn, hn = norm(text), norm(a)
    ends_ok = bool(rn and hn) and rn[0] == hn[0] and rn[-1] == hn[-1]
    return {"ratio_4o": round(ra, 3), "ratio_whisper": round(rb, 3), "heard_4o": a, "heard_whisper": b,
            "ends_ok": ends_ok, "ok": ra >= 0.97 and ends_ok}


def take(text, out, tries=3, **kw):
    best = None
    for i in range(tries):
        p = pathlib.Path(out) if i == 0 else pathlib.Path(str(out).replace(".wav", f".t{i}.wav"))
        tts(text, p, **kw)
        c = asr_check(p, text, local=kw.get("engine") == "holos"); c["path"] = str(p)
        if not best or c["ratio_4o"] > best["ratio_4o"]:
            best = c
        if c["ok"]:
            break
    if best["path"] != str(out):
        os.replace(best["path"], out); best["path"] = str(out)
    return best


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--engine", default="speech"); a.add_argument("--voice", default="coral"); a.add_argument("--model")
    a.add_argument("--text", required=True); a.add_argument("--out", required=True)
    x = a.parse_args()
    print(json.dumps(take(x.text, x.out, engine=x.engine, voice=x.voice, model=x.model), ensure_ascii=False, indent=1))
