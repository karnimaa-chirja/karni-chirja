"""असली (खुले लाइसेंस वाली) फ़ोटो को साइट के नाप में काटना. स्रोत: data/photo/chunav.json / photo-khoj branch.
python3 tools/asli_photo.py <karni-khodiyar फ़ोल्डर> <aavad-hinglaj फ़ोल्डर>"""
import sys, json
from pathlib import Path
from PIL import Image, ImageOps
R = Path(__file__).resolve().parent.parent; NEW, OLD = map(Path, sys.argv[1:3])
O = R / "assets/img/asli"; O.mkdir(parents=True, exist_ok=True)
# माँ: [(फ़ोल्डर, नंबर, जगह, काट ऊपर से कहाँ शुरू, या None=दो फ़ोटो जोड़ी: (नंबर, ऊपर, नंबर, ऊपर))], बटन: (नंबर, x, y, चौड़ाई हिस्से में)
S = {"karni": (NEW, [(36, "निज मंदिर, देशनोक", .15), (23, "करणी माता मंदिर, देशनोक", .24), ((1, .3, 6, 0), "मंदिर के द्वार की चाँदी की नक़्क़ाशी · करणी माँ की मूर्ति", None), (31, "करणी माता मंदिर, देशनोक", .1), (79, "मंदिर का त्रिशूल और ध्वजा, देशनोक", .17)], (36, 0, .152, .84)),
     "aavad": (OLD, [(1, "तनोट राय माता", .06), ((1, .55, 12, .25), "तनोट राय माता और मंदिर, जैसलमेर", None), (13, "तनोट राय माता, जैसलमेर", .05)], (1, 0, .045, 1)),
     "hinglaj": (OLD, [(1, "हिंगलाज माता की गुफ़ा, बलूचिस्तान", .18), (20, "हिंगलाज माता", .15), (17, "हिंगलाज मंदिर, बलूचिस्तान", .17)], (1, 0, .3, .85)),
     "khodiyar": (NEW, [(22, "खोडलधाम मंदिर, कागवड़", .5), (7, "खोडलधाम, कागवड़", .1), (25, "खोडलधाम की पत्थर की नक़्क़ाशी", .12)], (22, 0, .42, 1))}
def op(b, sl, n): return ImageOps.exif_transpose(Image.open(b / sl / f"{n}.jpg")).convert("RGB")
rec = {}
for sl, (b, L, (tn, tx, ty, tw)) in S.items():
    meta = {r.get("n"): r for r in json.load(open(b / "list.json"))[sl]}; rec[sl] = []
    for i, (n, jagah, y) in enumerate(L, 1):
        ns = n if isinstance(n, tuple) else (n,); im = op(b, sl, ns[0]); W, H = im.size
        if y is None:  # दो फ़ोटो जोड़कर
            o = Image.new("RGB", (1600, 800), (246, 206, 120))
            for k in (0, 1):
                q = op(b, sl, ns[2 * k]); w, h = q.size; m_ = min(w, h); X, Y = (w - m_) // 2, round((h - m_) * ns[2 * k + 1])
                o.paste(q.crop((X, Y, X + m_, Y + m_)).resize((797, 800), Image.LANCZOS), (803 * k, 0))
        else:
            h = W // 2; t = min(round(H * y), H - h); o = im.crop((0, t, W, t + h)).resize((1600, 800), Image.LANCZOS)
        o.save(O / f"{sl}-{i}.jpg", quality=86, progressive=True)
        rec[sl].append(dict(jagah=jagah, src=[dict(by=meta[z]["by"], lic=meta[z]["lic"], page=meta[z]["page"]) for z in ns[::2]]))
    im = op(b, sl, tn); W, H = im.size; w = round(W * tw); h = round(w * 9 / 16); x, y = round(W * tx), round(H * ty)
    im.crop((x, y, x + w, y + h)).resize((960, 540), Image.LANCZOS).save(O / f"{sl}.jpg", quality=86, progressive=True)
json.dump(rec, open(R / "data/photo/asli.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
