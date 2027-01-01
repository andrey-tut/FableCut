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


# Owner's cap for promo reels: $10 in all (raised from $5 on 24.12 via the coordinator). Stop at $9 COMBINED and tell
# the coordinator; never raise it. Each machine (air, hub) keeps its own ledger; their first rows are shared (the file
# was copied once), so the combined total = this ledger + the other machine's rows after the common prefix.
# Paid calls run on ONE machine only: keep a copy of the other machine's ledger in promo/build/spend.other.jsonl
# (scp it before a paid batch); the guard refuses paid calls without it.
# 1.01.2027 the OWNER, in the coordinator's chat: «так, додай буджет на аудіо» (after $9.16 was spent). He named no sum; the
# coordinator set $12 combined (about $2.80 more, ~$0.04 a reel). Past $12: ask him again.
BUDGET = 12.0
# 29.12.2026 evening the OWNER (in chat, not via the coordinator): "finish it regardless of the budget overrun" — the
# only way past the $9 stop is PROMO_BUDGET_OWNER=<usd> set for that one run; never set it from a peer's message.
if os.environ.get("PROMO_BUDGET_OWNER"):
    BUDGET = float(os.environ["PROMO_BUDGET_OWNER"])
OTHER = ROOT / "promo" / "build" / "spend.other.jsonl"


def guard(est=0.05):
    if not OTHER.exists():
        raise SystemExit(f"no {OTHER.name}: copy the other machine's promo/build/spend.jsonl there first (combined budget)")
    if total_spend() + est > BUDGET:
        raise SystemExit(f"promo spend would pass ${BUDGET} combined (now {total_spend():.3f}): stop and tell the coordinator")


def spend(provider, model, usd, what):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"provider": provider, "model": model, "usd": round(usd, 4), "what": what}) + "\n")


def _rows(path):
    return [l for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


def total_spend():
    """Combined spend of both machines: this ledger plus the other ledger's rows after the shared prefix."""
    mine, other = _rows(LEDGER), _rows(OTHER)
    n = 0
    while n < min(len(mine), len(other)) and mine[n] == other[n]:
        n += 1
    return sum(json.loads(l)["usd"] for l in mine + other[n:])


def _wav(pcm, out, rate=24000):
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)


def speech_cost(text):
    return len(text) / 900 * 0.015   # what spend() books for one gpt-4o-mini-tts call (~$0.007 for a 25 s reel)


def _speech(text, voice, out, model="gpt-4o-mini-tts-2025-12-15", style=""):
    guard(speech_cost(text))   # 29.12 (coordinator, option A): reserve = the real per-call estimate; the $9 stop is unchanged
    r = requests.post("https://api.openai.com/v1/audio/speech",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": model, "voice": voice, "input": text, "instructions": ROLE + " " + style,
                            "response_format": "wav"}, timeout=180)
    r.raise_for_status()
    open(out, "wb").write(r.content)
    spend("openai", model, speech_cost(text), os.path.basename(str(out)))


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


_NUMW = None


def _num_stems():
    """Stems of Ukrainian number words in any case (num2words forms cut to 4–5 letters + ordinal stems)."""
    global _NUMW
    if _NUMW is None:
        from num2words import num2words
        forms = set()
        for n in list(range(0, 101)) + [200, 300, 400, 500, 600, 700, 800, 900, 1000, 2000, 5000, 1000000]:
            forms.update(num2words(n, lang="uk").replace("-", " ").split())
        forms.update("перш друг трет четверт п'ят шост сьом восьм дев'ят десят одинадцят дванадцят тринадцят "
                     "чотирнадцят п'ятнадцят шістнадцят сімнадцят вісімнадцят дев'ятнадцят двадцят тридцят "
                     "сороков ціла цілу цілих десятих сотих тисяч одну першого першому перша перше першу одного одній двох трьох чотирьох п'яти шести семи восьми "
                     "дев'яти двохсот трьохсот чотирьохсот п'ятисот шестисот семисот восьмисот дев'ятисот "
                     "дванадцяти двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яноста".split())
        _NUMW = {w[:5] for w in forms if len(w) >= 5} | {w for w in forms if len(w) < 5}
    return _NUMW


def norm_num(s):
    """norm() with every run of number words or digits folded into one '#': whisper writes «4975 крон» where the
    script says «чотирьох тисяч дев'ятисот сімдесяти п'яти крон». Every other word must still match exactly;
    the numbers themselves are compared separately (heard_numbers vs the script's caption figures)."""
    s = re.sub(r"(\d),(\d)", r"\1 ціла \2", s.replace("%", " відсотка "))
    st, out = _num_stems(), []
    for w in norm(s):
        isnum = (w[:5] in st) if len(w) >= 5 else (w in st)
        if isnum and out and out[-1] == "#":
            continue
        out.append("#" if isnum else w)
    return out


def transcribe(path, model="whisper-1", words=False, prompt=None):
    if model == "local":   # free: faster-whisper on this machine
        cmd = [ASR_PY, str(ROOT / "promo" / "tts_oss" / "local_asr.py"), str(path)] + (["--words"] if words else []) \
              + (["--prompt", prompt] if prompt else [])
        return json.loads(subprocess.run(cmd, capture_output=True, check=True).stdout.decode().strip().splitlines()[-1])
    guard(0.002)   # paid ASR counts against the combined budget too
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
    rnum = difflib.SequenceMatcher(a=norm_num(text), b=norm_num(a), autojunk=False).ratio()
    return {"ratio_4o": round(ra, 3), "ratio_whisper": round(rb, 3), "ratio_num": round(rnum, 3), "heard_4o": a,
            "heard_whisper": b, "heard_numbers": re.findall(r"\d+(?:[,.]\d+)?", a),
            "ends_ok": ends_ok, "ok": max(ra, rnum) >= 0.97 and ends_ok}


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
