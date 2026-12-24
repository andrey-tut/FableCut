"""Local check (faster-whisper large-v3-turbo on CPU, no API spend).
usage: asr_eval.py all|kids|sweep file.wav [...]
Per file: word similarity to the reference, speech pace (pauses >0.25 s removed),
noise floor in pauses, peak, which test words ASR heard, and the transcript."""
import sys, re, difflib, numpy as np, librosa
from pathlib import Path
from faster_whisper import WhisperModel
sys.path.insert(0, str(Path(__file__).parent)); import texts
REF = {"sweep": "Комуна зазвичай має дати місце протягом трьох місяців після заяви.",
       "all": texts.ALL, "kids": texts.KIDS}[sys.argv[1]]
KEYS = ["данськ", "комун", "орхус", "крон", "224", "697", "112", "507", "27"]
DIG = {"двохсот двадцяти чотирьох": "224", "шестисот дев'яноста семи": "697", "двадцять сьомого": "27 го",
       "ста дванадцяти": "112", "п'ятсот сім": "507", "застосунок": "за стосунок"}  # whisper writes digits / splits this word
def norm(s): return re.sub(r"[^\w' ]+", " ", s.lower().replace("’", "'").replace("ʼ", "'")).split()
m = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cpu", compute_type="int8")
R = REF.lower()
for k, v in DIG.items(): R = R.replace(k, v)
ref = norm(R)
for f in sys.argv[2:]:
    y, sr = librosa.load(f, sr=16000)
    segs, _ = m.transcribe(y, language="uk", beam_size=5)
    hyp = " ".join(s.text.strip() for s in segs)
    r = difflib.SequenceMatcher(None, ref, norm(hyp)).ratio()
    iv = librosa.effects.split(y, top_db=35, frame_length=400, hop_length=100)
    speech = sum(e - s for s, e in iv) / sr
    mask = np.ones(len(y), bool)
    for s, e in iv: mask[s:e] = False
    gaps = y[mask]
    floor = 20 * np.log10(np.sqrt(np.mean(gaps ** 2)) + 1e-9) if len(gaps) > sr * 0.2 else float("nan")
    peak = 20 * np.log10(np.max(np.abs(y)) + 1e-9)
    nh = " ".join(norm(hyp))
    miss = [k for k in KEYS if k in " ".join(ref) and k not in nh]
    print(f"{r:.3f} asr | {len(ref)/speech*60:4.0f} wpm speech | floor {floor:6.1f} dB | peak {peak:5.1f} | {Path(f).name}"
          f"\n    missed: {miss or '-'}\n    {hyp}")
