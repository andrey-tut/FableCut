"""Piper: tetiana-high (espeak-ng phonemes, espeak's own stress) and ukrainian_tts-medium (text + our stress marks)."""
import json, sys, wave, numpy as np, soundfile as sf
from pathlib import Path
from piper import PiperVoice, SynthesisConfig
here = Path(__file__).parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
sents = json.load(open(here / "stressed.json"))
def synth(voice, texts, cfg, name):
    sr = voice.config.sample_rate; gap = np.zeros(int(0.35 * sr), np.float32); parts = []
    for t in texts:
        a = np.concatenate([c.audio_float_array for c in voice.synthesize(t, syn_config=cfg)])
        parts += [a, gap]
    sf.write(out / name, np.concatenate(parts[:-1]), sr); print("wrote", name)
v = PiperVoice.load(here / "piper/uk_UA-tetiana-high.onnx")
synth(v, [p for p, _ in sents], SynthesisConfig(), "piper_tetiana-high.wav")
v = PiperVoice.load(here / "piper/uk_UA-ukrainian_tts-medium.onnx")
for spk, sid in [("tetiana", 2), ("lada", 0)]:
    synth(v, [s.lower() for _, s in sents], SynthesisConfig(speaker_id=sid), f"piper_uktts-{spk}.wav")
