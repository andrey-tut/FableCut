import re, sys, numpy as np, soundfile as sf
from pathlib import Path
from ipa_uk import ipa
from ukrainian_word_stress import Stressifier
from holos_mlx import HolosTTS
sys.path.insert(0, str(Path(__file__).parent)); from texts import ALL, sentences

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
voices = sys.argv[2:] or None
import json; SM = dict(json.load(open(Path(__file__).parent / 'stressed.json'))); m = HolosTTS()
print("voices:", m.list_voices())
sr = m.sample_rate; gap = np.zeros(int(0.35 * sr), np.float32)
for v in (voices or m.list_voices()[:2]):
    parts = []
    for s in sentences(ALL):
        stressed = SM[s]
        if v == (voices or m.list_voices())[0]: print("STRESS:", stressed)
        parts += [m.generate(ipa(stressed), voice=v, speed=1.0).astype(np.float32).reshape(-1), gap]
    sf.write(out / f"holos_{v}.wav", np.concatenate(parts[:-1]), sr)
    print("wrote", v)
