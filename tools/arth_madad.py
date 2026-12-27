#!/usr/bin/env python3
"""अर्थ लिखने का मददगार (v105).
python3 tools/arth_madad.py dekho <कवि/रचना> [से] [तक]  → जिन छंदों पर अर्थ बाकी है: पाठ + अपने शब्दकोश से मिले अर्थ
python3 tools/arth_madad.py jaanch <कवि/रचना>…          → छूटे छंद, क्रम, कठिन शब्द छंद में हैं या नहीं
python3 tools/arth_madad.py paket <कवि/रचना>…           → एक साथ: छंद + पुराने नोट + छपी टीका (पोथीघर से) + सुझाव
python3 tools/arth_madad.py bharo <कवि/रचना>…           → कठिन शब्दों में अकेला लिखा शब्द शब्दकोश से भरना (सिर्फ़ जिसका एक ही अर्थ हो; बाकी पर रुकता है)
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
    M, L = chhand(r); K = kosh(); H = {(x[0], x[1]) for x in saral.padho(*r.split("/")) if x[2]["sr"] == "a"}; z0 = None; n = 0; diya = set()
    for z, j, c, y in L:
        if c: n += 1
        if not int(a) <= max(n, 1) <= int(b): continue
        if z != z0: print("@", z + 1, M[z].get("t") or ""); z0 = z
        if not c: print("  --", str(y.get("s") or y)[:120]); continue
        t = " / ".join(y["l"]); sj = []
        for w in re.split(r"[\s।॥,;:!?/\-–“”\"']+", t):
            m = N(w)
            if len(m) > 2 and m in K and m not in diya: diya.add(m); sj.append(w + "=" + "/".join(x for x, _ in K[m].most_common(2)))
        print(f"#{c}{'✓' if (z, j) in H else ''} {t}" + ("\n   ~ " + "; ".join(sj) if sj else ""))
def tika(r):
    f = Path("/home/claude/kaam/padhai") / f"note-{r.replace('/', '__')}.txt"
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
if __name__ == "__main__": {"dekho": dekho, "jaanch": jaanch, "paket": paket, "bharo": bharo}[sys.argv[1]](*sys.argv[2:])
