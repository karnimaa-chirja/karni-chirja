#!/usr/bin/env python3
"""अर्थ लिखने का मददगार (v105).
python3 tools/arth_madad.py dekho <कवि/रचना> [से] [तक]  → जिन छंदों पर अर्थ बाकी है: पाठ + अपने शब्दकोश से मिले अर्थ
python3 tools/arth_madad.py jaanch <कवि/रचना>…          → छूटे छंद, क्रम, कठिन शब्द छंद में हैं या नहीं
python3 tools/arth_madad.py paket <कवि/रचना>…           → एक साथ: छंद + पुराने नोट + छपी टीका (पोथीघर से) + सुझाव
python3 tools/arth_madad.py bharo <कवि/रचना>…           → कठिन शब्दों में अकेला लिखा शब्द शब्दकोश से भरना (सिर्फ़ जिसका एक ही अर्थ हो; बाकी पर रुकता है)
python3 tools/arth_madad.py sudharo <कवि/रचना>…         → कठिन शब्द की वर्तनी मूल छंद से मिलाना (v109)
python3 tools/arth_madad.py pehle                         → बाकी रचनाएँ, सबसे पक्की पहले (v109)
शब्दकोश = data/sangrah/bhav/ के अब तक के कठिन शब्द. सुझाव है, आदेश नहीं: एक शब्द के कई अर्थ होते हैं, छंद देखकर चुनो."""
import json, re, sys, unicodedata as U, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import saral
S = saral.S
N = lambda s: re.sub(r"[\s।॥|,.;:!?\-–“”\"'़…ंँ\u200d\u200c]", "", U.normalize("NFD", s)).replace("ळ", "ल").replace("ऴ", "ल").replace("ऩ", "न")
def chhand(r):
    k, i = r.split("/"); M = json.loads((S / f"rachna/{k}/{i}.json").read_text(encoding="utf-8"))["खंड"]; L = []
    for z, x in enumerate(M):
        c = 0
        for j, y in enumerate(x["p"]):
            if "l" in y: c += 1; L.append((z, j, c, y))
            else: L.append((z, j, 0, y))
    return M, L
def kosh():
    K = collections.defaultdict(collections.Counter)
    for f in (S / "bhav").glob("*/*.txt"):
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if len(q) > 2 and q[2]:
                for w in q[2].split(";"):
                    if "=" in w: a, b = w.split("=", 1); K[N(a)][b.strip()] += 1
    return K
def dekho(r, a=1, b=9999):
    import bhandar as BH
    M, L = chhand(r); K = kosh(); B = BH.suchi(K); J = BH.suchi(BH.jod()); H = {(x[0], x[1]) for x in saral.padho(*r.split("/")) if x[2]["sr"] == "a"}; z0 = None; n = 0; diya = set()
    for z, j, c, y in L:
        if c: n += 1
        if not int(a) <= max(n, 1) <= int(b): continue
        if z != z0: print("@", z + 1, M[z].get("t") or ""); z0 = z
        if not c: print("  --", str(y.get("s") or y)[:120]); continue
        t = " / ".join(y["l"]); sj = []; anj = []
        for w in re.split(r"[\s।॥,;:!?/\-–“”\"']+", t):
            m = N(w)
            if len(m) > 2 and m not in diya:
                diya.add(m)
                if m in K: sj.append(w + "=" + "/".join(x for x, _ in K[m].most_common(2)))
                else:  # v110: मूल रूप से या भंडार से (~ = अंदाज़ा, छंद देखकर)
                    q = next((q for q in BH.mool(m) if q in B), None); g = next((g for g in BH.mool(m) if g in J), None)
                    if q or g: sj.append(w + "~" + (B[q] if q else J[g]).most_common(1)[0][0])
                    else: anj.append(w)
        print(f"#{c}{'✓' if (z, j) in H else ''} {t}" + ("\n   ~ " + "; ".join(sj) if sj else "") + ("\n   ? " + " ".join(anj) if anj else ""))
def tika(r):
    f = (Path(__file__).resolve().parent.parent.parent / "kaam/padhai") / f"note-{r.replace('/', '__')}.txt"
    return f.read_text(encoding="utf-8") if f.exists() else ""
def paket(*A):
    for r in A:
        k, i = r.split("/"); d = json.loads((S / f"rachna/{r}.json").read_text(encoding="utf-8")); print("\n==========", r, "|", d["शीर्षक"], "|", " ".join(d.get("परिचय", []))[:500]); a = S / f"arth/{r}.json"
        dekho(r)
        if a.exists():
            for q in json.loads(a.read_text(encoding="utf-8"))["p"]: print("  नोट", q[0] + 1, q[1], " ".join(str(v) for v in q[2].values())[:260])
        t = tika(r); print("--- टीका", len(t)); dekha = []
        for p in re.split(r"\n(?=@ )", t):  # एक ही पन्ने के कई चित्र: जो 60% पहले आ चुका, वह दोबारा नहीं
            g = {N(p)[x:x + 6] for x in range(0, max(1, len(N(p)) - 6))}
            if len(p) < 120 or any(len(g & h) > .6 * len(g) for h in dekha): continue
            dekha.append(g); print(p)
def bharo(*A):
    K = kosh(); ruka = 0
    for r in A:
        f = S / f"bhav/{r}.txt"; o = []
        for no, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            q = l.split("|")
            if re.match(r"#\d", l) and len(q) > 2 and q[2]:
                W = []
                for w in q[2].split(";"):
                    w = w.strip()
                    if w and "=" not in w:
                        m = K.get(N(w), {})
                        if len(m) == 1: w = f"{w}={next(iter(m))}"
                        else: print(r, "पंक्ति", no, w, "→", dict(m) or "शब्दकोश में नहीं"); ruka += 1
                    if w: W.append(w)
                q[2] = "; ".join(W); l = "|".join(q)
            o.append(l)
        if not ruka: f.write_text("\n".join(o) + "\n", encoding="utf-8")
    print("रुके हुए:", ruka, "" if ruka else "सब भर दिए")
def jaanch(*A):
    for r in A:
        M, L = chhand(r); C = [(z, j) for z, j, c, _ in L if c]; R = saral.padho(*r.split("/")); H = [(x[0], x[1]) for x in R if x[2]["sr"] == "a"]
        print(r, "छंद", len(C), "अर्थ", len(H), "छूटे", [C.index(c) + 1 for c in C if c not in H], "क्रम ठीक" if H == sorted(H) else "क्रम!")
        G = {}
        for w, b in re.findall(r"([^\s.,;]+?)\s*[-–—]{1,2}\s*([^.\-–—]{3,60})[.।]", tika(r)): G.setdefault(N(w), b.strip())
        D = collections.Counter(q["x"] for z, j, q in R if q["sr"] == "a"); print("   दोहराए भावार्थ:", [x[:40] for x, n in D.items() if n > 1]) if max(D.values(), default=0) > 1 else None
        for z, j, q in R:
            if q["sr"] == "a":
                t = " ".join(M[z]["p"][j]["l"]); n = C.index((z, j)) + 1
                if len(q["x"]) < .45 * len(t): print("   छोटा भावार्थ #", n, len(q["x"]), "/", len(t))
                if re.search(r"एआई|Claude|\bAI\b|[{}<>]|—", q["x"]): print("   मना निशान #", n)
        for z, j, q in R:
            if q["sr"] != "s": continue
            for w, b in (x.split(" = ", 1) for x in q["x"][len("कठिन शब्द: "):].split(" · ") if " = " in x):
                g = G.get(N(w))
                if g and len(N(w)) > 2 and not any(N(p)[:4] and N(p)[:4] in N(b) for p in re.split(r"[\s,]+", g) if len(N(p)) > 2): print(f"   टीका से मिलाओ #{C.index((z, j)) + 1} {w}: हमारा '{b}' | छपा '{g}'")
        for z, j, q in R:
            if q["sr"] != "s": continue
            t = N(" ".join(M[z]["p"][j]["l"])); W = [w.split(" = ")[0] for w in q["x"][len("कठिन शब्द: "):].split(" · ")]; B = [w for w in W if N(w) not in t and not all(N(p) in t for p in w.split())]
            if B: print("   #", C.index((z, j)) + 1, B)
def sudharo(*A):
    """कठिन शब्द की वर्तनी छंद से न मिले तो छंद का सबसे नज़दीकी शब्द लगाना (हर बदलाव छपता है; दूर का शब्द हो तो नहीं छूता)"""
    import difflib
    for r in A:
        M, L = chhand(r); T = {}
        for z, j, c, y in L:
            if c: T[(z + 1, c)] = " ".join(y["l"])
        f = S / f"bhav/{r}.txt"; o = []; z = 1
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|"); m = re.match(r"@(\d+)", l); g = re.match(r"#(\d+)\|", l)
            if m: z = int(m.group(1))
            t = T.get((z, int(g.group(1)))) if g else None
            if t and len(q) > 2 and q[2]:
                W = []; D = [w for w in re.split(r"[\s।॥,;:!?“”\"'\d]+", t) if w]
                for w in q[2].split(";"):
                    w = w.strip(); a, _, b = w.partition("=")
                    if a and N(a) not in N(t):
                        n = len(a.split()); C = [" ".join(D[i:i + n]) for i in range(len(D) - n + 1)]
                        k = max(C, key=lambda x: difflib.SequenceMatcher(None, N(a), N(x)).ratio()); s_ = difflib.SequenceMatcher(None, N(a), N(k)).ratio()
                        print(f"{r.split('/')[1]} #{g.group(1)} {a} → {k} ({s_:.2f})" + ("" if s_ >= .6 else "  हाथ से देखो"))
                        if s_ >= .6: w = f"{k}={b}"
                    W.append(w)
                q[2] = "; ".join(W); l = "|".join(q)
            o.append(l)
        f.write_text("\n".join(o) + "\n", encoding="utf-8")
def pehle(*A):
    """बाकी रचनाओं का क्रम: कितने छंद बाकी, कितनी टीका हाथ में, कितने % शब्द शब्दकोश में पहले से"""
    K = kosh(); R = []; ab = json.loads((S / "bhav/purani-baki.json").read_text(encoding="utf-8"))
    for r in ab:
        M, L = chhand(r); h = {(x[0], x[1]) for x in saral.padho(*r.split("/")) if x[2]["sr"] == "a"}; n = sum(1 for z, j, c, y in L if c and (z, j) not in h)
        w = {N(t) for z, j, c, y in L if c for t in re.split(r"[\s।॥,;:!?\-–“”‘’()\d]+", " ".join(y["l"])) if t}; R.append((n, r, len(tika(r)), round(100 * sum(x in K for x in w) / max(1, len(w)))))
    print("छंद | रचना | टीका के अक्षर | जाने हुए शब्द %")
    for x in sorted(R, key=lambda x: (-(x[2] > 1500), -x[3])): print(*x, sep=" | ")
def panna(kitab, a, b):
    """archive.org के छपे पन्ने देखने की कतार (cloud browser के browser_batch में सीधे चिपकाने लायक, 7-7 पन्ने): panna dli.ernet.536667 127 140"""
    P = list(range(int(a), int(b) + 1))
    for i in range(0, len(P), 7):
        print(json.dumps([x for n in P[i:i + 7] for x in ({"name": "browser_navigate", "input": {"url": f"https://archive.org/download/{kitab}/page/n{n}_w700.jpg"}}, {"name": "browser_take_screenshot", "input": {"region": [80, 60, 620, 940], "scale": 1}})]), "\n")
if __name__ == "__main__": {"panna": panna, "dekho": dekho, "jaanch": jaanch, "paket": paket, "bharo": bharo, "sudharo": sudharo, "pehle": pehle}[sys.argv[1]](*sys.argv[2:])
