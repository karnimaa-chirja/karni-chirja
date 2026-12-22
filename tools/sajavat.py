"""सजावट की खुली फ़ोटो (Action "चुनी फ़ोटो लाओ" से) → assets/img/page/<पेज>.jpg (2:1) और श्रेय data/photo/sajavat.json
python3 tools/sajavat.py <photo-lao फ़ोल्डर>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps
R = Path(__file__).resolve().parent.parent; F = Path(sys.argv[1]); O = R / "assets/img/page"; O.mkdir(exist_ok=True)
L = {x["n"]: x for x in json.load(open(F / "list.json", encoding="utf-8"))}
# पेज: (फ़ोटो नंबर, बीच का बिंदु x,y, क्या है)
S = {"mata-rajal": (7, .8, .5, "दीयों की कतार"), "mata-sonal": (16, .5, .4, "गेंदे की मालाएँ"), "mata-mogal": (5, .5, .55, "आरती की थाली"),
     "mata-bayan": (1, .5, .5, "मंदिर की घंटी"), "mata-chandu": (2, .5, .6, "मंदिर की घंटियाँ"), "mata-chalkanechi": (23, .5, .35, "थार के धोरों पर साँझ"),
     "mata-saini": (11, .5, .45, "त्रिशूल"), "aarti-darshan": (4, .5, .62, "मंदिर की आरती"), "sahitya": (35, .5, .5, "पुरानी हस्तलिखित पोथी, गुजरात, 1639-40"),
     "kosh": (20, .5, .5, "झरोखे, जैसलमेर क़िला")}
J = {}
for s, (n, x, y, k) in S.items():
    im = ImageOps.exif_transpose(Image.open(F / f"{n}.jpg")).convert("RGB")
    ImageOps.fit(im, (1200, 600), Image.LANCZOS, centering=(x, y)).save(O / f"{s}.jpg", quality=84)
    J[s] = dict(jagah=k, by=L[n]["by"], lic=L[n]["lic"], page=L[n]["page"])
json.dump(J, open(R / "data/photo/sajavat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
