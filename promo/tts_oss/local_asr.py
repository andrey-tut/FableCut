"""Free local ASR (faster-whisper large-v3-turbo, CPU int8). Runs inside the evalenv venv.
  <evalenv>/bin/python promo/tts_oss/local_asr.py file.wav [--words] [--prompt "..."]
Prints JSON shaped like OpenAI verbose_json: {"text", "duration", "words": [{"word","start","end"}]}."""
import argparse, json
import librosa
from faster_whisper import WhisperModel

a = argparse.ArgumentParser(); a.add_argument("path"); a.add_argument("--words", action="store_true"); a.add_argument("--prompt")
x = a.parse_args()
y, _ = librosa.load(x.path, sr=16000)
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
segs, info = m.transcribe(y, language="uk", beam_size=5, word_timestamps=x.words, initial_prompt=x.prompt)
segs = list(segs)
out = {"text": " ".join(s.text.strip() for s in segs), "duration": round(len(y) / 16000, 3)}
if x.words:
    out["words"] = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words]
print(json.dumps(out, ensure_ascii=False))
