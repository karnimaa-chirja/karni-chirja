#!/usr/bin/env python3
"""भंडार (v110): बड़ी लैब/आर्काइव वाला तरीका, अपने ही 1,600 रचनाओं के भंडार पर.
python3 tools/bhandar.py samanantar [कवि/रचना …]  → जिन रचनाओं का अर्थ बाकी है, उनकी पंक्तियाँ ज्ञान-कोश के किस लेख में अर्थ के साथ आती हैं (मिलता पाठ, parallel text)
python3 tools/bhandar.py shabd <शब्द> …           → वह शब्द जहाँ-जहाँ आया: पंक्ति + उसका अर्थ (concordance)
python3 tools/bhandar.py kosh                     → पूरे भंडार से शब्द=अर्थ के जोड़ निकालकर /tmp/bhandar-kosh.json (arth_madad इसे सुझाव में दिखाता है)
python3 tools/bhandar.py anjan <कवि/रचना>         → जिन शब्दों का अर्थ कहीं नहीं मिला, और वे भंडार में कितनी बार आए
python3 tools/bhandar.py takkar <कवि/रचना> …     → दोहरी जाँच: जिस शब्द का अर्थ हमने यहाँ कुछ और लिखा, दूसरी रचनाओं में कुछ और (v112)
सब सुझाव हैं: अर्थ छंद देखकर ही चुनो. किसी लेखक का अर्थ मिले तो श्रेय उन्हीं का."""
import json, re, sys, glob, collections, unicodedata as U
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools"))
import arth_madad as A
S = A.S; N = A.N; V = lambda s: re.sub(r"[^क-ह]", "", U.normalize("NFD", s).replace("ळ", "ल"))
saf = lambda s: re.sub(r"<[^>]+>", " ", s).replace("\xa0", " ")
def lekh():
    for f in glob.glob(str(R / "data/kosh/paath/*.json")):
        d = json.loads(Path(f).read_text(encoding="utf-8")); yield d
def samanantar(*W):
    W = W or json.loads((S / "bhav/purani-baki.json").read_text(encoding="utf-8")); I = collections.defaultdict(set); T = {}
    for d in lekh():
        P = d["p"]
        for i, y in enumerate(P):
            for l in y.get("l", []):
                v = V(saf(l))
                for k in range(0, len(v) - 9): I[v[k:k + 10]].add((d["id"], i))
        T[d["id"]] = d
    for r in W:
        M, L = A.chhand(r); H = {(x[0], x[1]) for x in A.saral.padho(*r.split("/")) if x[2]["sr"] == "a"}; C = collections.defaultdict(dict); n = 0
        for z, j, c, y in L:
            if not c or (z, j) in H: continue
            n += 1; v = V(" ".join(y["l"])); G = collections.Counter(q for k in range(0, len(v) - 9) for q in I.get(v[k:k + 10], ()))
            for (p, i), m in G.items():
                if m >= 5 and m > .25 * len(v): C[p][n] = i
        for p, D in sorted(C.items(), key=lambda q: -len(q[1]))[:3]:
            P = T[p]["p"]; a = sum(1 for i in D.values() if any("x" in y and len(saf(y["x"])) > 40 for y in P[i + 1:i + 3]))
            if a: print(f"{r} | {n} बाकी | लेख {p} ({T[p].get('भेजा', '')}) | मिले {len(D)} | पास में अर्थ/गद्य {a}")
def jod():
    K = collections.defaultdict(collections.Counter); w = r"[\u0900-\u0963\u0970-\u097f]"
    p1 = re.compile(rf"(?:^|[;।,(\n]|\d[.)]?)\s*({w}{{2,}}(?: {w}{{2,}})?)\s*=\s*({w}[^=;।\n()]{{1,40}}?)(?=[;।,\n)]|$)"); p2 = re.compile(rf"(?:^|[;।\n]|\d[.)]?)\s*({w}{{2,}})\s*[-–—:]\s*({w}[^=;।\n()\-–—:]{{1,30}}?)(?=[;।\n)]|$)")
    for d in lekh():
        for y in d["p"]:
            x = saf(y.get("x", "") or "\n".join(y.get("l", [])))
            g = bool(re.search("शब्दार्थ|सबदारथ|कठिन शब्द|अरथाव", x))
            for m in p1.finditer(x): K[N(m[1])][m[2].strip()] += 1
            if g or len(p2.findall(x)) >= 3:
                for m in p2.finditer(x): K[N(m[1])][m[2].strip()] += 1
    for f in (S / "arth").glob("*/*.json"):
        for q in json.loads(f.read_text(encoding="utf-8")).get("p", []):
            x = saf(str(q[2].get("x", "")) if isinstance(q[2], dict) else "")
            for m in p1.finditer(x): K[N(m[1])][m[2].strip()] += 1
            for m in p2.finditer(x): K[N(m[1])][m[2].strip()] += 1
    return K
ANT = ["ियोड़ा", "ियोड़ी", "ियोड़ो", "ियांह", "ियाह", "ियां", "ियो", "ियौ", "िया", "ांह", "ांरी", "ांरा", "ांरो", "ांनूं", "ां", "ाह", "ेह", "ीह", "ड़ा", "ड़ी", "ड़ो", "णो", "ण", "ती", "तां", "ता", "ंत", "हि", "सूं", "रो", "री", "रा", "रे", "रै", "ै", "ो", "ौ", "ा", "ी", "े", "ि", "ु", "ू"]
def mool(m):
    """शब्द का मूल रूप: राजस्थानी के आख़िरी प्रत्यय हटाकर (नियम वाला lemmatizer)"""
    o = [m]
    for a in ANT:
        a = N(a)
        if a and m.endswith(a) and len(V(m[:-len(a)])) >= 2: o.append(m[:-len(a)])
    return o
def suchi(K):
    B = collections.defaultdict(collections.Counter)
    for k, c in K.items():
        for q in mool(k)[:4]: B[q].update(c)
    return B
def kosh():
    K = jod(); Path("/tmp/bhandar-kosh.json").write_text(json.dumps({k: dict(v) for k, v in K.items()}, ensure_ascii=False)); print("भंडार के जोड़:", len(K), "| अपना शब्दकोश:", len(A.kosh()))
def pankti():
    for f in sorted((S / "rachna").glob("*/*.json")):
        r = f.parent.name + "/" + f.stem; M, L = A.chhand(r); H = {(x[0], x[1]): x[2]["x"] for x in A.saral.padho(*r.split("/")) if x[2]["sr"] == "a"}
        for z, j, c, y in L:
            if c: yield r + f" #{c}", " / ".join(y["l"]), H.get((z, j), "")
    for d in lekh():
        P = d["p"]
        for i, y in enumerate(P):
            if "l" in y: yield f"लेख {d['id']}", " / ".join(saf(l) for l in y["l"]), next((saf(q["x"])[:260] for q in P[i + 1:i + 2] if "x" in q), "")
def shabd(*W):
    L = list(pankti())
    for w in W:
        m = N(w); O = [x for x in L if any(N(t) == m for t in re.split(r"[\s।॥,;:!?/\-–“”\"']+", x[1]))]; O.sort(key=lambda x: (not x[2], len(x[1]))); print(f"\n### {w}: {len(O)} जगह")
        for a, b, c in O[:5]:
            t = b.split(" / "); i = next((i for i, q in enumerate(t) if m in N(q)), 0); print(f"- {a}: {t[i][:110]}" + (f"\n    ↳ {c[:200]}" if c else ""))
def anjan(r, kam=1):
    K = A.kosh(); B = suchi(K); J = suchi(jod()); C = collections.Counter(N(t) for _, b, _ in pankti() for t in re.split(r"[\s।॥,;:!?/\-–“”\"']+", b)); M, L = A.chhand(r); O = {}
    for z, j, c, y in L:
        if c:
            for t in re.split(r"[\s।॥,;:!?/\-–“”\"'\d]+", " ".join(y["l"])):
                m = N(t)
                if len(m) > 2 and m not in K and not any(q in B or q in J for q in mool(m)): O.setdefault(t, [c, C[m]])
    print(len(O), "अनजान:", " ".join(f"{t}(#{a},{b})" for t, (a, b) in sorted(O.items(), key=lambda q: -q[1][1])))
def takkar(*W):
    """आर्काइव वाली दोहरी जाँच: एक ही शब्द के अलग-अलग अर्थ आमने-सामने; फ़ैसला छंद देखकर हाथ से"""
    G = collections.defaultdict(list); w = lambda x: {V(t)[:3] for t in re.split(r"[\s,]+", x) if len(V(t)) > 1}
    for f in (S / "bhav").glob("*/*.txt"):
        r = f.parent.name + "/" + f.stem
        for l in f.read_text(encoding="utf-8").split("\n"):
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for j in q[2].split(";"):
                    a, _, b = j.strip().partition("=")
                    if b: G[N(a)].append((r, q[0], a, b.strip()))
    n = 0
    for m, L in G.items():
        U1 = [x for x in L if x[0] in W]; D = [x for x in L if x[0] not in W]
        for x in U1:
            if D and not any(w(x[3]) & w(y[3]) or x[3] == y[3] for y in D):
                n += 1; print(f"{x[0].split('/')[1]} {x[1]} {x[2]}={x[3]}  ⇄  " + " / ".join(f"{b}×{c}" for b, c in collections.Counter(y[3] for y in D).most_common(4)))
    print(n, "शब्द देखने हैं")
if __name__ == "__main__": {"takkar": takkar, "samanantar": samanantar, "shabd": shabd, "kosh": kosh, "anjan": anjan}[sys.argv[1]](*sys.argv[2:])
