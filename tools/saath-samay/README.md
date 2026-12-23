# साथ-साथ पाठ का समय निकालना (v56)
1. मॉडल: sherpa-onnx release `sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12` → `/tmp/asr/model`; ऑडियो 16 kHz mono → `/tmp/asr/a.wav`; ये फ़ाइलें `/tmp/asr/` में।
2. `gcc -O3 -march=native -ffast-math -shared -fPIC -o al.so align.c`; `emit4.py` (10-सेकंड खिड़कियाँ) → `go.py` (पहला मिलान) → `emit5.py` (हर पंक्ति की अपनी खिड़की) → `fin.py` (पक्का मिलान, हर पंक्ति की स्वतंत्र जाँच)।
3. लंबे ठहराव अलग से सुनें (दोहराव/छंद का नाम)। नतीजा `data/audio-orig/<ग्रंथ>-samay.json`; ग्रंथ की JSON में `"साथ_पाठ"`।
4. mp3 repo में नहीं डालनी।
