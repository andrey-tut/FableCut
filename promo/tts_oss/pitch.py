import sys, glob, numpy as np, librosa
for f in sorted(glob.glob(sys.argv[1] + "/*.wav")):
    y, sr = librosa.load(f, sr=16000)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=400, sr=sr)
    f0 = f0[vf]
    print(f"{np.nanmedian(f0):6.0f} Hz  {len(y)/sr:5.2f}s  {f.split('/')[-1]}")
