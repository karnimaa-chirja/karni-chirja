#!/usr/bin/env python3
"""v177: साइट के अपने डेटा से Perplexity के नए सवाल 30, 31, 32 बनाना और बही में जोड़ना (एक बार; जो सवाल बही में है उसे छोड़ देता है).
  python3 tools/pplx_naye.py
30 = जिन कवियों का जन्म-देहांत साइट पर नहीं · 31 = जिन मूल रचनाओं का कोई वीडियो नहीं · 32 = "(पक्का नहीं)" वाले कठिन शब्द
31 में हर रचना की तीन अलग जगह की पंक्तियाँ जाती हैं: सिर्फ़ शुरू की पंक्ति देने पर Perplexity सही वीडियो भी छोड़ देता है (चिरजा 123, v177)"""
import collections, glob, json, re, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools"))
import pplx_kaam as K, kosh_arth as A
S = R / "data/gherav/sawal"; nf = lambda s: unicodedata.normalize("NFC", s); J = lambda p: json.loads((R / p).read_text(encoding="utf-8")); saaf = lambda s: re.sub(r"[|\n]+", " ", s).strip()


def kavi(k=120):
    puchhe = " ".join(x["नाम"] for i, x in K.lo()["काम"].items() if i.split(".")[0] in ("27", "29")); D = J("data/kavi-kosh/kavi.json"); o = []
    for x in D["कवि"]:
        nm = x["नाम"].split(" (")[0]
        if x.get("जन्म") or x.get("देहांत") or x.get("पता") or not (x.get("परिचय") and x.get("रचना")) or nm in puchhe: continue
        g = " ".join(filter(None, [x.get("गाँव"), f"({x['पास']})" if x.get("पास") else "", x.get("राज")])); o.append((-(len(x["परिचय"]) + 40 * x["रचना"].count(";")), f"{nm} | {x.get('लिखा') or D['शाखाएँ'].get(x.get('शाखा'), 'शाखा पता नहीं')}, {g} | रचनाएँ: {saaf(x['रचना'])[:110]} | {saaf(x['परिचय'])[:120]} | हमारे यहाँ k{x['n']}"))
    return [x for _, x in sorted(o)[:k]]


def video(k=100):
    hai = {str(x) for r in J("data/sahitya-video.json") for f in r[6:9] for x in f}; V = J("data/sangrah/video.json")["वीडियो"]; KV = {k["id"]: k["नाम"] for k in J("data/sangrah/kavi.json")["कवि"]}; o = []
    for f in sorted(glob.glob(str(R / "data/sangrah/rachna/*/*.json"))):
        r = json.loads(Path(f).read_text(encoding="utf-8")); i = "/".join(f.split("/")[-2:])[:-5]
        if i in V or r.get("वीडियो") or {i, r["id"]} & hai or r["कवि"] == "dula-kag": continue
        L = [saaf(l) for h in r["खंड"] for q in h.get("p", []) for l in q.get("l", []) if len(l) > 18]
        if len(L) < 6: continue
        o.append((dict(स्तुति=0, छंद=0, अष्टक=0, पद=0, नाराच=0, सवैया=1, दूहा=1, सोरठा=1, कवित्त=2, छप्पय=2).get(r.get("विधा"), 3), i, f"{r['शीर्षक']} | {KV.get(r['कवि'], r['कवि'])} | " + " / ".join(L[j][:80] for j in (0, len(L) // 3, 2 * len(L) // 3)) + f" | हमारे यहाँ {i}"))
    return [x for *_, x in sorted(o)[:k]]


def shabd(k=204):
    puchhe = {x["नाम"].split(" ")[0] for i, x in K.lo()["काम"].items() if i.startswith("28.")}; G = collections.defaultdict(list); A.kosh.load(R); A.paath.load(R, A.kosh.LOC)
    for f in sorted((R / "data/kosh/bhav").glob("*.txt"), key=lambda f: int(f.stem)):
        C = None
        if int(f.stem) not in A.paath.HAI: continue
        for l in f.read_text(encoding="utf-8").splitlines():
            B = [(w, re.sub(r"[()\"]|पक्का नहीं:?", "", t)) for t in re.findall(r"[^।.|]*पक्का नहीं[^।.|]*", l) for w in re.findall(r'"([^"\s]+)"', t)]
            for w, a in B:
                w = w.strip(); n = l.lstrip("#").split("|")[0].split(":")[0].strip()
                if not re.fullmatch(r"[ऀ-ॿ]{3,}", w) or w in puchhe: continue
                if C is None: H = A.chhand(int(f.stem)); C = {str(a_): b for a_, b, _ in H}
                p = next((x for x in C.get(n.split(".")[0], []) if nf(w) in nf(x)), "")
                if p: G[w].append((saaf(a)[:90], saaf(p)[:120], f.stem))
    o = sorted(G.items(), key=lambda x: (-len(x[1]), x[0]))[:k]; print("शब्द", len(G), "में से", len(o), "; सबसे ज़्यादा बार:", [(w, len(L)) for w, L in o[:8]])
    return [f"{w} | {L[0][1]} | {L[0][0] or 'पता नहीं'} | हमारे यहाँ {L[0][2]}" for w, L in o]


SAW = {"30": ("kavi-janm-dehant", "कवियों के जन्म, देहांत और छपी पुस्तकें", "कवि | शाखा, गाँव | रचनाएँ | पहचान | हमारा नंबर", kavi), "31": ("rachna-video", "मूल रचनाओं के वीडियो", "रचना | कवि | तीन अलग जगह की पंक्तियाँ | हमारा पता", video), "32": ("kathin-shabd-2", "और कठिन शब्द", "शब्द | वह पंक्ति जिसमें आया | हमारा अंदाज़ा | रचना नंबर", shabd)}
if __name__ == "__main__":
    D = K.lo()
    for q, (f, naam, sir, fn) in SAW.items():
        if q in D["सवाल"]: print(f"सवाल {q} पहले से है"); continue
        L = fn(); fl = f"perplexity-{q}-{f}.txt"; (S / fl).write_text(f"{naam}\n\n=== {sir} ===\n" + "\n".join(f"1.{n} {x}" for n, x in enumerate(L, 1)) + "\n", encoding="utf-8")
        D["सवाल"][q] = {"नाम": naam, "फ़ाइल": fl, "दिया": K.ab(), "जवाब": []}
        for n, x in enumerate(L, 1): D["काम"][f"{q}.1.{n}"] = {"नाम": x.split(" | ")[0] + " · " + x.split(" | ")[-1], "स्थिति": "माँगा"}
        print(q, naam, len(L))
    K.rakho(D)
