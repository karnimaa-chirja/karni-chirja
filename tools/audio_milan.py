"""🎙 कवि/गायक की आवाज़ को पाठ से मिलाने का स्थायी तरीका (v31 से) — docs/audio-milan.md देखें.

उपयोग:  python3 tools/audio_milan.py <मूल-ऑडियो> <नाम>
  1. साफ़ करता है → assets/audio/<नाम>.m4a  (मूल data/audio-orig/ में रखें)
  2. सुर (pyin), ऊर्जा, साँस के ठहराव → पंक्ति-टुकड़े data/audio-orig/<नाम>-units.json
  3. हर टुकड़े की अवधि + सुर-मिलान (DTW) की रिपोर्ट छापता है: छोटे टुकड़े = छोटी पंक्तियाँ,
     एक जैसे सुर = टेक/दोहराव. इसी से पद-सीमा और पंक्ति तय करके ग्रंथ-JSON के
     "ऑडियो"."समय" = [[सेकंड, पद, पंक्ति], …, [अंत, 0, 0]] और "मिलान": "खिड़की" लिखें.
अंदाज़े से नहीं: पद-सीमा = लंबी साँस + छोटी-पंक्ति निशान; टेक = सुर-समूह; हर पद में पहली पंक्ति का दोहराव जाँचें.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, librosa

CLEAN = "highpass=f=75,afftdn=nr=8:nf=-46:tn=1,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2,deesser=i=0.3,loudnorm=I=-16:TP=-2:LRA=9,alimiter=limit=0.79:level=disabled,aresample=44100"

def main(src, name):
    root = Path(__file__).resolve().parents[1]
    out = root / "assets/audio" / f"{name}.m4a"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ac", "1", "-af", CLEAN, "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out)], check=True)
    print("✓ साफ़ ऑडियो:", out)
    y, sr = librosa.load(src, sr=16000, mono=True); hop = 320
    db = librosa.amplitude_to_db(librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0], ref=np.max)
    f0, _, _ = librosa.pyin(y, fmin=80, fmax=600, sr=sr, frame_length=1024, hop_length=hop)
    sm = np.convolve(db, np.ones(5) / 5, "same"); low = (sm < -14) & np.isnan(f0)
    P, i, n, s0 = [], 0, len(db), None
    while i < n:  # साँस के ठहराव (>=0.16 से.) से वाक्यांश
        if low[i]:
            j = i
            while j < n and low[j]: j += 1
            if (j - i) * 0.02 >= 0.16 and s0 is not None and i * 0.02 - s0 > 1.0: P.append((s0, i * 0.02)); s0 = None
            i = j
        else:
            if s0 is None: s0 = i * 0.02
            i += 1
    if s0 is not None: P.append((s0, n * 0.02))
    U = []  # लंबे वाक्यांश ~6.6 से. की पंक्तियों में (सबसे शांत जगह पर) बाँटो
    for a, b in P:
        k = max(1, int(round((b - a) / 6.6))); cuts = [a]
        for jj in range(1, k):
            c = a + (b - a) * jj / k; i0, i1 = int((c - 1.5) / .02), int((c + 1.5) / .02); cuts.append((i0 + int(np.argmin(sm[i0:i1]))) * .02)
        cuts.append(b); U += [(round(x, 2), round(z, 2)) for x, z in zip(cuts[:-1], cuts[1:])]
    m = librosa.hz_to_midi(f0)
    def cont(a, b):
        x = m[int(a / .02):int(b / .02)].copy(); ok = ~np.isnan(x)
        if ok.sum() < 5: return None
        ix = np.arange(len(x)); x[~ok] = np.interp(ix[~ok], ix[ok], x[ok]); return np.convolve(x, np.ones(5) / 5, "same")[::3]
    C = [cont(a, b) for a, b in U]
    (root / "data/audio-orig").mkdir(parents=True, exist_ok=True)
    json.dump(U, open(root / "data/audio-orig" / f"{name}-units.json", "w"))
    for i, (a, b) in enumerate(U):
        near = []
        for j in range(len(U)):
            if j == i or C[i] is None or C[j] is None: continue
            Dm, wp = librosa.sequence.dtw(C[i][None, :], C[j][None, :]); near.append((Dm[-1, -1] / len(wp), j))
        near.sort()
        print(f"{i:3d} {a:7.2f}-{b:7.2f} ({b - a:4.1f}s){'  छोटा' if b - a < 5.2 else ''}  सुर मिलता: {[(j, round(float(d), 2)) for d, j in near[:3]]}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
