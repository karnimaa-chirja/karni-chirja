#!/usr/bin/env python3
"""अर्थ लिखने का मददगार (v105).
python3 tools/arth_madad.py dekho <कवि/रचना> [से] [तक]  → जिन छंदों पर अर्थ बाकी है: पाठ + अपने शब्दकोश से मिले अर्थ
python3 tools/arth_madad.py jaanch <कवि/रचना>…          → छूटे छंद, क्रम, कठिन शब्द छंद में हैं या नहीं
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
def jaanch(*A):
    for r in A:
        M, L = chhand(r); C = [(z, j) for z, j, c, _ in L if c]; R = saral.padho(*r.split("/")); H = [(x[0], x[1]) for x in R if x[2]["sr"] == "a"]
        print(r, "छंद", len(C), "अर्थ", len(H), "छूटे", [C.index(c) + 1 for c in C if c not in H], "क्रम ठीक" if H == sorted(H) else "क्रम!")
        for z, j, q in R:
            if q["sr"] != "s": continue
            t = N(" ".join(M[z]["p"][j]["l"])); W = [w.split(" = ")[0] for w in q["x"][len("कठिन शब्द: "):].split(" · ")]; B = [w for w in W if N(w) not in t and not all(N(p) in t for p in w.split())]
            if B: print("   #", C.index((z, j)) + 1, B)
if __name__ == "__main__": {"dekho": dekho, "jaanch": jaanch}[sys.argv[1]](*sys.argv[2:])
