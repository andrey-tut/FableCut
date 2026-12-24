"""StyleTTS2-uk multispeaker (patriotyk, MIT), same stress + IPA front-end as Holos."""
import json, re, sys, numpy as np, soundfile as sf, torch
from pathlib import Path
from ipa_uk import ipa
from styletts2_inference.models import StyleTTS2
here = Path(__file__).parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sents = json.load(open(here / "stressed.json"))
model = StyleTTS2(hf_path="patriotyk/styletts2_ukrainian_multispeaker", device="cpu")
for name in sys.argv[2:]:
    style = torch.load(here / f"st2/voices/{name}.pt")
    parts = []
    for _, s in sents:
        s = re.sub(r" [—–-] ", ": ", s)  # same normalization as the author's demo
        tokens = model.tokenizer.encode(ipa(s))
        wav = model(tokens, speed=1.0, s_prev=style)
        parts += [wav.cpu().numpy().reshape(-1), np.zeros(int(0.35 * 24000), np.float32)]
    sf.write(out / f"st2_{name.replace(' ', '_')}.wav", np.concatenate(parts[:-1]), 24000); print("wrote", name)
