#!/usr/bin/env python3
"""पहले देखे हुए पन्नों के चित्रों से छपी टीका निकालना (v105).
python3 tools/purani_padhai.py padho <चित्रों का फ़ोल्डर> <काम का फ़ोल्डर>   → हर पन्ने का OCR (एक बार; दोबारा चलाओ तो जहाँ रुका वहीं से)
python3 tools/purani_padhai.py milao <काम का फ़ोल्डर>                       → हर पन्ना किस रचना का है, और <काम>/tika/<कवि>__<रचना>.txt
python3 tools/purani_padhai.py note <काम का फ़ोल्डर> <कवि/रचना>          → सिर्फ़ छपी टीका, छंद के क्रम से
काम का फ़ोल्डर इस खुले repo के बाहर रहे: संपादकों की टीका यहाँ नहीं रखते. OCR में भूल होती है, लिखने से पहले शक वाली जगह चित्र में देखो."""
import sys, re, json, glob, os, subprocess, unicodedata as U, collections
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
N = lambda s: re.sub(r"[^क-ह]", "", U.normalize("NFD", s).replace("ळ", "ल"))  # सिर्फ़ व्यंजन: मात्रा की OCR भूल से मिलान न बिगड़े
def ek(a):
    f, o = a
    if o.exists(): return
    from PIL import Image
    try: im = Image.open(f).convert("L")
    except Exception: return
    if im.width < 480 or im.height < 430: return
    k = max(1, round(1900 / im.width, 2)); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); t = f"/tmp/pp{os.getpid()}.png"; im.save(t)
    r = subprocess.run(["tesseract", t, "-", "-l", "hin", "--psm", "4"], capture_output=True, text=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"}); o.write_text(f + "\n" + r.stdout, encoding="utf-8")
def padho(src, kaam):
    O = Path(kaam) / "ocr"; O.mkdir(parents=True, exist_ok=True); F = sorted(glob.glob(src + "/*"), key=os.path.getmtime)
    with Pool(2) as p: list(p.imap_unordered(ek, [(f, O / f"{i:05d}.txt") for i, f in enumerate(F)], 4))
def milao(kaam):
    G = collections.defaultdict(set); K = 7  # व्यंजनों की सात-सात की कड़ियाँ → रचना
    for f in glob.glob(str(ROOT / "data/sangrah/rachna/*/*.json")):
        d = json.load(open(f, encoding="utf-8")); r = "__".join(f[:-5].split("/")[-2:]); c = 0
        for z, x in enumerate(d["खंड"]):
            for y in x["p"]:
                if "l" in y:
                    c += 1
                    for l in y["l"]:
                        n = N(l)
                        for i in range(len(n) - K + 1): G[n[i:i + K]].add((r, c))
    P = collections.defaultdict(list); anjan = []
    for f in sorted(glob.glob(kaam + "/ocr/*.txt")):
        s = open(f, encoding="utf-8").read().split("\n", 1); C = collections.Counter(); ch = collections.defaultdict(collections.Counter)
        for l in s[1].split("\n"):
            n = N(l)
            for i in range(len(n) - K + 1):
                g = G.get(n[i:i + K], ())
                if len({a for a, _ in g}) == 1:
                    for a, b in g: C[a] += 1; ch[a][b] += 1
        if C and C.most_common(1)[0][1] >= 12:
            r = C.most_common(1)[0][0]; ok = sorted(b for b, m in ch[r].items() if m >= 4) or [0]; P[r].append((ok[0], ok[-1], s[0], s[1]))
        elif len(N(s[1])) > 150: anjan.append((s[0], s[1]))
    T = Path(kaam) / "tika"; T.mkdir(exist_ok=True); [q.unlink() for q in T.glob("*")]
    for r, L in P.items():
        L.sort(); (T / f"{r}.txt").write_text("".join(f"\n@@ छंद {a}-{b} · {os.path.basename(f)}\n" + re.sub(r"\n\s*\n+", "\n", t) for a, b, f, t in L), encoding="utf-8"); print(f"{r}: {len(L)} पन्ने, छंद {L[0][0]}-{max(x[1] for x in L)}")
    (T / "_anjan.txt").write_text("".join(f"\n@@ {os.path.basename(f)}\n{t}" for f, t in anjan), encoding="utf-8"); print("जो किसी रचना से नहीं मिले:", len(anjan))
def note(kaam, r):
    """सिर्फ़ टीका: मूल छंद की पंक्तियाँ हटाकर; एक ही पन्ने के कई चित्र हों तो सबसे पूरा वाला"""
    import difflib
    d = json.load(open(ROOT / f"data/sangrah/rachna/{r}.json", encoding="utf-8")); V = [N(l) for x in d["खंड"] for y in x["p"] if "l" in y for l in y["l"]]; G = collections.defaultdict(set)
    for v, n in enumerate(V):
        for i in range(len(n) - 3): G[n[i:i + 4]].add(v)
    def mool(l):
        n = N(l)
        if len(n) < 4: return False
        c = collections.Counter(v for i in range(len(n) - 3) for v in G.get(n[i:i + 4], ())); return bool(c) and c.most_common(1)[0][1] >= .5 * (len(n) - 3)
    Q = []
    for b in open(f"{kaam}/tika/{r.replace('/', '__')}.txt", encoding="utf-8").read().split("\n@@ ")[1:]:
        h, t = b.split("\n", 1); L = [l.strip() for l in t.split("\n") if len(N(l)) > 2 and not mool(l)]; k = " ".join(L)
        for q in Q[-6:]:
            if difflib.SequenceMatcher(None, N(q[1])[:400], N(k)[:400], autojunk=False).ratio() > .6:
                if len(k) > len(q[1]): q[0], q[1] = h, k
                break
        else: Q.append([h, k])
    for h, k in Q:
        if len(N(k)) > 12: print("@", h.split("·")[0].replace("छंद", "").strip(), h[-12:-4], "|", k)
if __name__ == "__main__": {"padho": padho, "milao": milao, "note": note}[sys.argv[1]](*sys.argv[2:])
