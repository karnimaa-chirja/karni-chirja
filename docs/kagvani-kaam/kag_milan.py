"""कागवाणी: मशीन की अलग पढ़ाई से मिलान, और काम की याद. kag_auzar.py के साथ उसी फ़ोल्डर में रखो (guj.traineddata भी).
चाहिए: tesseract, Pillow.
python3 kag_milan.py haal                       कौन-सा भाग कहाँ तक, आगे कौन-सा पन्ना (हर बार सबसे पहले यही)
python3 kag_milan.py taiyar <भाग> <से> <तक>     टुकड़े + मशीन की पढ़ाई पहले से तैयार
python3 kag_milan.py milan <फ़ाइल> <भाग> <से> <तक>  हमारे पाठ और मशीन की पढ़ाई का हर फ़र्क़, चित्र के साथ; छूटी पंक्ति भी
python3 kag_milan.py shak <फ़ाइल> <भाग>          {?} वाली जगहों की सूची
python3 kag_milan.py shabd                      अकेले आए शब्द जो किसी आम शब्द से एक अक्षर अलग हैं; एक शब्द के अलग-अलग अर्थ
python3 kag_milan.py kist <फ़ाइल> <भाग> <से> <तक>   jaanch → milan → haal की याद → banao → zip"""
import collections, difflib, glob, json, re, subprocess, sys
from pathlib import Path
import kag_auzar as A
K = Path("kaam"); YAAD = K / "yaad.json"
def yaad(): return json.loads(YAAD.read_text(encoding="utf-8")) if YAAD.exists() else {}
def sada(w): return re.sub("[^\u0A85-\u0AB9\u0ABE-\u0ACC\u0ACD\u0A82\u0AE6-\u0AEF]", "", w)
def madhyam(img):
    """टूटी छपाई जोड़ना: दुगना, हल्का धुंधला, फिर काला-सफ़ेद. सिर्फ़ पढ़ने के लिए, फ़ोटो के लिए नहीं"""
    from PIL import ImageFilter
    b = img.convert("L"); b = b.resize((b.width * 2, b.height * 2), 3) if b.height < 3000 else b
    return b.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: 0 if v < 168 else 255)
def machine(b, i):
    """एक पन्ने की पढ़ाई → [[शब्द, x0, y0, x1, y1, पंक्ति, भरोसा]] (0-1 में)"""
    from PIL import Image
    f = K / f"machine/{b}-p{i:03d}.json"
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    f.parent.mkdir(parents=True, exist_ok=True); im = Image.open(K / f"bhag-{b}/p{i:03d}.png").convert("L"); best = []
    for t in (im, madhyam(im)):  # सीधी और जोड़ी हुई, दोनों पढ़ो; जिस पर भरोसा ज़्यादा, वही
        t.save(K / "machine/_.png")
        r = subprocess.run(["tesseract", str(K / "machine/_.png"), "-", "--tessdata-dir", str(Path(__file__).parent), "-l", "guj", "--psm", "6", "-c", "tessedit_create_tsv=1"], capture_output=True, text=True)
        if r.returncode: sys.exit("tesseract नहीं चला: " + r.stderr[-300:])
        o = []
        for l in r.stdout.splitlines()[1:]:
            c = l.split("\t")
            if len(c) > 11 and sada(c[11]): x, y, w, h = map(int, c[6:10]); o.append([c[11], x / t.width, y / t.height, (x + w) / t.width, (y + h) / t.height, "-".join(c[2:5]), float(c[10])])
        best = max(best, o, key=lambda q: sum(z[6] for z in q))
    f.write_text(json.dumps(best, ensure_ascii=False), encoding="utf-8"); return best
def taiyar(b, a, z):
    n = int((K / f"bhag-{b}/kitne.txt").read_text()); z = min(int(z), n); A.patti(b, a, z)
    for i in range(int(a), z + 1): print("मशीन ने पढ़ा: पन्ना", i, "शब्द", len(machine(b, i)))
def milan(f, b, a, z):
    from PIL import Image, ImageDraw
    a, z = int(a), int(z); M = [(sada(t), i, [t] + w[1:]) for i in range(a, z + 1) for w in machine(b, i) for t in re.split(r"[\-–—…]+|\.{2,}", re.sub("(?<=[\u0A85-\u0ACD])['’‘](?=[\u0A85-\u0AB9])", "ં", w[0])) if sada(t) and not (w[2] < .12 and re.search("ગવ|ભાગ|^[૦-૯]+$", sada(w[0])))]
    H = []
    for r in A.padh(f)[0]:
        if not set(A.ank(r["pdf_पन्ना"])) & set(range(a, z + 1)): continue
        shuru = sada("".join(l for c in r["खंड"][:3] for l in c["मूल"])); T = [("शीर्षक", r["शीर्षक"])] if not re.search("हमने", r["नोट"]) and sada(r["शीर्षक"]) not in shuru else []
        if r["राग"] and sada(r["राग"]) not in shuru: T.append(("राग", r["राग"]))
        for c in r["खंड"]: T += [(c["अंक"], " ".join(c["मूल"]))] + ([(c["अंक"] + " टीका", c["टीका"])] if c.get("टीका") else [])
        H += [(sada(w), r["शीर्षक"][:28] + " [" + k + "]", w) for k, t in T for w in re.split(r"[\s…\-–—,;]+|\.{2,}", t) if sada(w) or "{" in w]
    S = difflib.SequenceMatcher(None, [h[0] for h in H], [m[0] for m in M], autojunk=False); farq, chhuta, gadha, bindi = [], [], [], []; mel = 0
    for op, i, j, k, l in S.get_opcodes():
        if op == "equal": mel += j - i; continue
        x, y = "".join(h[0] for h in H[i:j]), "".join(m[0] for m in M[k:l])
        if x == y: mel += j - i; continue
        if x.replace("ં", "") == y.replace("ં", ""): bindi.append(f"पन्ना {M[k][1]}: {' '.join(h[2] for h in H[i:j])} / {' '.join(m[2][0] for m in M[k:l])}"); continue
        s = difflib.SequenceMatcher(None, x, y).ratio()
        if l - k >= 4 and (j == i or s < .3): chhuta.append((M[k:l]))
        if j - i >= 4 and (l == k or s < .3): gadha.append(H[i:j])
        if i < j and k < l and s >= .3 or 0 < l - k < 4 and i == j: farq.append((H[i:j], M[k:l]))
    if len(H) > 30 and len(M) < len(H) * .3: sys.exit("✗ मशीन की पढ़ाई बहुत कम आई। पन्ना नंबर, भाग और tesseract देखो; इस पर भरोसा मत करो")
    print(f"पन्ने {a}-{z}: हमारे शब्द {len(H)}, मशीन से मिले {mel}, देखने लायक फ़र्क़ {len(farq)}")
    for q in chhuta: print(f"✗ शायद छूटा: पन्ना {q[0][1]}:", " ".join(m[2][0] for m in q)[:160])
    for q in gadha: print(f"✗ चित्र में नहीं मिला (पन्ने से पक्का करो कि छपा है): {q[0][1]}:", " ".join(h[2] for h in q)[:160])
    d = K / "milan"; d.mkdir(parents=True, exist_ok=True); [p.unlink() for p in d.glob(f"{b}-{a}-{z}-*.png")]; PG = {}
    for s in range(0, len(farq), 20):
        sh = Image.new("L", (1500, 20 * 110), 255); D = ImageDraw.Draw(sh)
        for n, (h, m) in enumerate(farq[s:s + 20]):
            i = m[0][1]; im = PG.get(i) or PG.setdefault(i, Image.open(K / f"bhag-{b}/p{i:03d}.png").convert("L")); W, G = im.size
            w = [q[2] for q in m if q[1] == i]; hh = max(q[4] - q[2] for q in w); y0, y1 = min(q[2] for q in w) - hh * .45, max(q[4] for q in w) + hh * .35
            x0, x1 = max(0, min(q[1] for q in w) - .13), min(1, max(q[3] for q in w) + .13); c = im.crop((int(x0 * W), max(0, int(y0 * G)), int(x1 * W), min(G, int(y1 * G))))
            r = min(1380 / c.width, 100 / c.height); sh.paste(c.resize((max(1, int(c.width * r)), max(1, int(c.height * r))), 3), (100, n * 110 + 4)); D.text((8, n * 110 + 40), str(s + n + 1), fill=0, font_size=34)
            print(f"{s + n + 1:3}. पन्ना {i} | {h[0][1] if h else '(हमारे पाठ में नहीं)'} | हमने: {' '.join(q[2] for q in h) or '—'} | मशीन: {' '.join(q[2][0] for q in m)}")
        p = d / f"{b}-{a}-{z}-{s // 20 + 1}.png"; sh.crop((0, 0, 1500, min(20, len(farq) - s) * 110)).save(p); print("   ↑ चित्र:", p)
    if bindi: print("सिर्फ़ बिंदी (અનુસ્વાર) का फ़र्क़, हमारा / मशीन का:", "; ".join(bindi))
    print("मशीन भी चूकती है: हर फ़र्क़ चित्र में देखो। जो छपा है वही रहे, मशीन का लिखा सीधे मत उठाओ।"); return len(farq), len(chhuta), len(gadha)
def shak(f, b):
    n = 0
    for r in A.padh(f)[0]:
        for c in r["खंड"]:
            for l in c["मूल"] + [c.get("टीका", "")]:
                if "{?}" in l or "{...}" in l: n += 1; print(f"{n}. पन्ना {r['pdf_पन्ना']} | {r['शीर्षक'][:30]} [{c['अंक']}] | {l[:140]}")
    print("कुल शक:", n)
def shabd():
    C = collections.Counter(); J = {}; arth = collections.defaultdict(set)
    for f in sorted(glob.glob("path/*.txt")):
        for r in A.padh(f)[0]:
            for c in r["खंड"]:
                for w in re.split(r"[\s,;.\-–—…]+", " ".join(c["मूल"]) + " " + c.get("टीका", "")):
                    if len(sada(w)) > 2: C[sada(w)] += 1; J.setdefault(sada(w), f"{Path(f).stem} पन्ना {r['pdf_पन्ना']} [{c['अंक']}]")
                for q in c.get("शब्द", "").split(";"):
                    if "=" in q: x, y = q.split("=", 1); arth[sada(x)].add(y.strip())
    aam = [w for w, n in C.items() if n >= 4]; T = collections.defaultdict(list)
    for w in aam: T[len(w)].append(w)
    n = 0
    for w, k in C.items():
        if k > 1: continue
        for y in T[len(w) - 1] + T[len(w)] + T[len(w) + 1]:
            S = difflib.SequenceMatcher(None, w, y); m = sum(q.size for q in S.get_matching_blocks())
            if max(len(w), len(y)) - m == 1: n += 1; print(f"⚠ {w} (एक बार, {J[w]}) ~ {y} ({C[y]} बार)"); break
    print("देखने लायक शब्द:", n, "(बोली का असली शब्द भी हो सकता है; चित्र देखकर ही बदलो)")
    for w, a in arth.items():
        if len(a) > 1: print("अर्थ अलग-अलग:", w, "=", " / ".join(sorted(a)))
def haal():
    Y = yaad()
    for d in sorted(K.glob("bhag-*")):
        b = d.name[5:]; n = int((d / "kitne.txt").read_text()); f = Path(f"path/kagvani-{b}.txt"); P = set()
        if f.exists(): R, ch, _ = A.padh(f); P = set(ch) | {i for r in R for i in A.ank(r["pdf_पन्ना"])}
        nx = next((i for i in range(1, n + 1) if i not in P), None); jn = {i for a, z in Y.get(b, []) for i in range(a, z + 1)}; bj = sorted(P - jn)
        print(f"भाग {b}: {len(P)}/{n} पन्ने लिखे;", f"आगे पन्ना {nx}" if nx else "पूरा लिखा", f"; मशीन से मिलान बाकी: {bj[0]}-{bj[-1]} में {len(bj)} पन्ने" if bj else "; मिलान पूरा")
def kist(f, b, a, z):
    if not A.jaanch(f, b): sys.exit("✗ jaanch पास नहीं; सुधारकर दोबारा kist चलाओ")
    n, c, g = milan(f, b, a, z)
    if (c or g) and "--dekha" not in sys.argv: sys.exit("✗ ऊपर के ✗ पन्ने में देखो। सुधारकर दोबारा चलाओ; सब देख लिया और पाठ सही हो तो अंत में --dekha लगाओ")
    if n and "--dekha" not in sys.argv: sys.exit(f"{n} फ़र्क़ चित्र में देखो, जो ग़लत निकले उन्हें सुधारो, फिर यही कमांड --dekha के साथ")
    Y = yaad(); Y.setdefault(b, []).append([int(a), int(z)]); YAAD.write_text(json.dumps(Y), encoding="utf-8"); A.banao(); A.zipo(); haal()
if __name__ == "__main__":
    F = dict(haal=haal, taiyar=taiyar, milan=milan, shak=shak, shabd=shabd, kist=kist); a = [x for x in sys.argv[1:] if x != "--dekha"]
    if not a or a[0] not in F: sys.exit(__doc__)
    F[a[0]](*a[1:])
