"""पहले से लगी असली फ़ोटो में नई जोड़ना (पुरानी नहीं बदलतीं). स्रोत: photo-lao branch का फ़ोल्डर.
python3 tools/asli_jodo.py /tmp/pl/photo-lao   — दो बार चलाने पर दोहराव नहीं (पेज-लिंक से पहचान)"""
import json, shutil, sys
from pathlib import Path
from PIL import Image, ImageOps
R = Path(__file__).resolve().parent.parent; S = Path(sys.argv[1]); O = R / "assets/img/asli"; JP = R / "data/photo/asli.json"
J = json.load(open(JP, encoding="utf-8")); L = {r["n"]: r for r in json.load(open(S / "list.json", encoding="utf-8"))}
op = lambda n: ImageOps.exif_transpose(Image.open(S / f"{n}.jpg")).convert("RGB")
# माँ: [(नंबर या (नं, ऊपर, नं, ऊपर)=दो जोड़कर, जगह, ऊपर से हिस्सा, सबसे आगे?)]
N = {"karni": [(5, "करणी माता मंदिर का द्वार, देशनोक", .03, 0), (8, "मंदिर की दीवार पर संगमरमर की नक़्क़ाशी, देशनोक", .2, 0), (9, "मंदिर के चाँदी के किवाड़, देशनोक", .16, 0)],
     "aavad": [(13, "भादरिया राय का प्रवेश-द्वार, जैसलमेर", .06, 0)],
     "hinglaj": [((19, .1, 18, .35), "हिंगलाज मंदिर का त्रिशूल और गुफ़ा का रास्ता, बलूचिस्तान", None, 0)],
     "khodiyar": [(22, "खोडियार माँ की मूर्ति", .2, 1), (23, "खोडलधाम मंदिर, कागवड़", .08, 0)],
     "mataji": [(31, "सप्त मातृका का पुराना फलक, अल्बर्ट हॉल संग्रहालय, जयपुर", .22, 0)]}
TILE = {"khodiyar": (22, 0, .17, 1), "mataji": (31, .02, .24, .96)}  # बटन वाली फ़ोटो: x, y, चौड़ाई
def cut(n, y):
    if isinstance(n, tuple):
        o = Image.new("RGB", (1600, 800), (246, 206, 120))
        for k in (0, 1):
            q = op(n[2 * k]); w, h = q.size; m = min(w, h); t = round((h - m) * n[2 * k + 1])
            o.paste(q.crop(((w - m) // 2, t, (w - m) // 2 + m, t + m)).resize((797, 800), Image.LANCZOS), (803 * k, 0))
        return o
    im = op(n); W, H = im.size; h = W // 2; t = min(round(H * y), H - h)
    return im.crop((0, t, W, t + h)).resize((1600, 800), Image.LANCZOS)
for sl, l in N.items():
    A = J.setdefault(sl, [])
    for n, jagah, y, aage in l:
        ns = n[::2] if isinstance(n, tuple) else (n,)
        if any(s["page"] == L[ns[0]]["page"] for x in A for s in x["src"]): continue
        rec = dict(jagah=jagah, src=[dict(by=L[z]["by"], lic=L[z]["lic"], page=L[z]["page"]) for z in ns])
        if aage:
            for i in range(len(A), 0, -1): shutil.copy(O / f"{sl}-{i}.jpg", O / f"{sl}-{i + 1}.jpg")
            A.insert(0, rec); i = 1
        else: A.append(rec); i = len(A)
        cut(n, y).save(O / f"{sl}-{i}.jpg", quality=86, progressive=True); print(sl, i, jagah)
for sl, (n, x, y, w) in TILE.items():
    im = op(n); W, H = im.size; a = round(W * w); b = round(a * 9 / 16); X, Y = round(W * x), min(round(H * y), H - b)
    im.crop((X, Y, X + a, Y + b)).resize((960, 540), Image.LANCZOS).save(O / f"{sl}.jpg", quality=86, progressive=True)
json.dump(J, open(JP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
