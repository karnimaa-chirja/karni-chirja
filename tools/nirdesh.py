#!/usr/bin/env python3
"""विक्रम जी के रूप वाले निर्देश: फ़ोटो + उन्हीं के शब्द, नंबर के साथ।
  nirdesh.py                       सूची (बाकी पहले)
  nirdesh.py lo "<उनके शब्द>" [फ़ोटो ...] [--kahan "<पेज/हिस्सा>"]
  nirdesh.py kahan <नंबर> "<कहाँ लगेगा>"
  nirdesh.py ho <नंबर> "<क्या बना, कहाँ दिखे>"
शब्द ज्यों के त्यों लिखो, सार नहीं। काम तब शुरू, जब वे कहें कि सब दे दिया।"""
import sys, json, datetime, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "saamagri/nirdesh"
F = D / "nirdesh.json"
def main(a):
    d = json.loads(F.read_text("utf-8")) if F.exists() else []
    if not a:
        for x in sorted(d, key=lambda x: bool(x["hua"])):
            print(("✓" if x["hua"] else "○"), x["n"], x["kahan"] or "(जगह तय नहीं)", "|", x["shabd"], "|", " ".join(x["photo"]), x["hua"])
        print("कुल", len(d), "· बाकी", sum(not x["hua"] for x in d)); return
    if a[0] == "lo":
        a = a[1:]; kahan = ""
        if "--kahan" in a:
            i = a.index("--kahan"); kahan = a[i+1]; del a[i:i+2]
        from PIL import Image, ImageOps
        n = max((x["n"] for x in d), default=0) + 1; ph = []
        for i, p in enumerate(a[1:], 1):
            im = ImageOps.exif_transpose(Image.open(p)); im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
            im.thumbnail((1600, 2400)); nm = f"{n:03d}-{i}.webp"; im.save(D/nm, quality=86); ph.append(nm)
        d.append(dict(n=n, kab=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5.5))).strftime("%d-%m-%Y %H:%M"), shabd=a[0], photo=ph, kahan=kahan, hua=""))
        print("निर्देश", n, "सहेजा, फ़ोटो", len(ph))
    elif a[0] in ("kahan", "ho"):
        x = next(x for x in d if x["n"] == int(a[1])); x["kahan" if a[0] == "kahan" else "hua"] = a[2]
    else: sys.exit(__doc__)
    F.write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
main(sys.argv[1:])
