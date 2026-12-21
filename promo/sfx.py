"""Procedural, licence-free UI sounds (filtered noise / short transients — no musical tones). 48 kHz mono WAV.
  promo/.venv/bin/python promo/sfx.py promo/media/sfx"""
import numpy as np, wave, sys, os
SR = 48000
def _save(x, path, peak=0.7):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
def _band(x, f, bw):
    from numpy.fft import rfft, irfft, rfftfreq
    X = rfft(x); fr = rfftfreq(len(x), 1 / SR); X *= np.exp(-((fr - f) / bw) ** 2); return irfft(X, len(x))
def whoosh(path, dur=0.45, seed=7, f=1800):
    rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    x = _band(rng.standard_normal(n), f, 1400)
    env = np.sin(np.pi * (t / dur) ** 0.7) ** 2
    _save(x * env, path, 0.6)
def click(path, seed=3):
    rng = np.random.default_rng(seed); n = int(0.035 * SR); t = np.arange(n) / SR
    x = _band(rng.standard_normal(n), 3500, 2500) * np.exp(-t * 180)
    _save(x, path, 0.55)
def pop(path, seed=5):
    rng = np.random.default_rng(seed); n = int(0.09 * SR); t = np.arange(n) / SR
    x = _band(rng.standard_normal(n), 1200, 500) * np.exp(-t * 55)
    _save(x, path, 0.6)
def tick(path, seed=9):
    rng = np.random.default_rng(seed); n = int(0.02 * SR); t = np.arange(n) / SR
    _save(_band(rng.standard_normal(n), 6000, 2000) * np.exp(-t * 300), path, 0.35)
if __name__ == "__main__":
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    whoosh(f"{d}/whoosh1.wav", seed=7); whoosh(f"{d}/whoosh2.wav", 0.5, seed=21, f=1400); whoosh(f"{d}/whoosh3.wav", 0.38, seed=33, f=2300)
    click(f"{d}/click1.wav", 3); click(f"{d}/click2.wav", 4)
    pop(f"{d}/pop1.wav", 5); pop(f"{d}/pop2.wav", 6); tick(f"{d}/tick.wav")
    print(sorted(os.listdir(d)))
