"""v143: माँ के झरोखे की फ़ोटो, हाथ से चुना चौकोर हिस्सा (माँ का मुख, मुकुट और छत्र पूरा) → assets/img/darshan/<माँ>-<i>.jpg.
python3 tools/darshan.py <मूल फ़ोटो का फ़ोल्डर>  (मूल: विक्रम जी की भेजी फ़ाइलें U/, photo-khoj शाखा P/)
i वही, जो data/photo/asli.json में क्रम है. फ़ोटो जोड़नी हो: यहाँ एक पंक्ति, asli.json में जगह और श्रेय, फिर build.
नाप: 1000 चौड़ी तक; झरोखे में 640 की webp (30 से 60 KB) ही उतरती है, पहली तुरंत और बाकी बारी आने पर (app.js homeShow)."""
import sys
from pathlib import Path
from PIL import Image, ImageOps
R = Path(__file__).resolve().parent.parent; O = R / "assets/img/darshan"
# नाम: (मूल फ़ाइल, बायाँ, ऊपर, चौड़ाई) मूल के पिक्सेल में
K = {"aavad-1": ("U/temda-2.jpg", 0, 24, 537), "aavad-2": ("U/temda-1.jpg", 0, 118, 486), "aavad-3": ("P/temda/6.jpg", 240, 560, 1560), "aavad-4": ("U/tanot.jpg", 0, 6, 804), "aavad-5": ("P/tanot/7.jpg", 0, 40, 1000), "aavad-6": ("P/tanot/3.jpg", 380, 20, 1180), "aavad-7": ("P/tanot/8.jpg", 60, 260, 1800),
     "hinglaj-1": ("U/hinglaj-gufa.jpg", 190, 400, 1400), "hinglaj-2": ("U/hinglaj-yogni.jpg", 270, 20, 1440), "hinglaj-3": ("P/hinglaj/4.jpg", 60, 20, 1300), "hinglaj-5": ("P/hinglaj/6.jpg", 0, 260, 700), "hinglaj-6": ("P/hinglaj/22.jpg", 60, 200, 640), "hinglaj-7": ("P/hinglaj/21.jpg", 380, 100, 1220),
     "karni-1": ("U/karni-nij.jpg", 10, 262, 730), "karni-2": ("U/karni-mandir.jpg", 205, 0, 1024), "karni-4": ("U/karni-dwar.jpg", 440, 20, 1520), "karni-5": ("U/karni-trishul.jpg", 480, 20, 1330), "karni-9": ("U/karni-murat.jpg", 520, 0, 1540)}
if __name__ == "__main__":
    F = Path(sys.argv[1]); O.mkdir(exist_ok=True)
    for n, (f, x, y, w) in K.items():
        im = ImageOps.exif_transpose(Image.open(F / f)).convert("RGB"); w = min(w, im.width - x); h = min(round(w * .985), im.height - y)
        im = im.crop((x, y, x + w, y + h)); im.thumbnail((1000, 1000), Image.LANCZOS); im.save(O / f"{n}.jpg", quality=84, optimize=True); print(n, im.size)
