import sys, numpy as np, soundfile as sf
from pathlib import Path
from ipa_uk import ipa
from ukrainian_word_stress import Stressifier
from holos_mlx import HolosTTS
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
st = Stressifier(); m = HolosTTS()
ph = ipa(st("Комуна зазвичай має дати місце протягом трьох місяців після заяви."))
for v in m.list_voices():
    sf.write(out / f"{v.replace(' ', '_')}.wav", np.asarray(m.generate(ph, voice=v)).reshape(-1), m.sample_rate)
