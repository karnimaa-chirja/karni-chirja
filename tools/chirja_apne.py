#!/usr/bin/env python3
"""अपने ही वीडियो में छूटी चिरजाएँ (v153): साइट पर पहले से रखे वीडियो के शीर्षक (देवनागरी और अंग्रेज़ी, दोनों अक्षर) उन चिरजाओं से मिलाना जिन पर पक्का वीडियो नहीं है.
  python3 tools/chirja_apne.py [नंबर,नंबर…] [सीमा=0.6]   → उम्मीदवार; फ़ैसला पढ़कर. नया संग्रह जुड़े तो हर बार चलाओ (दिसंबर 2026 में 66-165 के लिए यह छूट गया था)
  python3 tools/chirja_apne.py bol                       → YouTube के विवरण (data/gherav/api, 1.38 लाख) में लिखे बोल हर चिरजा के पूरे पाठ से मिलाना: सबसे पक्का सबूत
  python3 tools/chirja_apne.py lagao <फ़ैसले.json>          → {"पक्का": {"नंबर": [वीडियो id…]}, "शायद": {…}, "गायक": {id: कलाकार-id}} को data/bhajan.json में भरना. वीडियो पहले से हो तो उसी कार्ड में नंबर, दूसरा कार्ड नहीं; नया हो तो yt-pakka.csv से
मिलान व्यंजनों के ढाँचे से: "मेहा घर हिलमिल" = "meha ghar hilmil" = m g hlml."""
import collections, csv, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
DV = dict(zip("कखगघचछजझटठडढणतथदधनपफबभमयरलवशषसहळऴ", "k k g g c c j j t t d d n t t d d n p p b b m y r l b s s s h l l".split()))
def dev(w): return "".join(DV.get(c, "") for c in w.replace("़", "").replace("ज्ञ", "ग").replace("क्ष", "क"))
def rom(w):
    w = w.lower().replace("chh", "c").replace("ch", "c").replace("sh", "s").replace("ph", "p").replace("f", "p").replace("x", "k").replace("z", "j").replace("q", "k").replace("w", "b").replace("v", "b")
    w = re.sub(r"(?<=[kgcjtdpb])h", "", w); return re.sub(r"[^kgcjtdnpbmyrlsh]", "", w)
def sada(s): s = re.sub(r"[mny](?=[a-z])", lambda m: m[0], s); return re.sub(r"(.)\1+", r"\1", s)
def shabd(t):
    t = re.sub(r"[#@]\S+", " ", t or ""); return [x for x in [sada(dev(w)) for w in re.findall(r"[ऀ-ॿ]+", t)] + [sada(rom(w)) for w in re.findall(r"[A-Za-z]{2,}", t)] if x]
AAM = set(shabd("जी ए ओ हे रे री रा थे म्हारी म्हारे मोरी माँ मां मात अम्बे करणी करनल सा है में की का के मैया अम्बा माता ने सूं पर तेरा थारो थारी तोरा तेरी आप आज सब मन एक"))
def milo(cunoo=None, had=.6):
    C = json.loads((R / "data/chirja.json").read_text()); B = json.loads((R / "data/bhajan.json").read_text()); K = B["कलाकार"]; pk = {x["चिरजा"] for x in B["भजन"] if x.get("चिरजा") and not x.get("शायद")}
    V = {}
    for x in B["भजन"]:
        if not x.get("ग्रंथ"): V.setdefault(x["यूट्यूब"], (x, set(shabd(x["शीर्षक"]))))
    for c in C:
        if (cunoo and c["n"] not in cunoo) or (not cunoo and c["n"] in pk): continue
        P = []
        for s in c["s"][:3]:
            for l in s["l"][:3]:
                w = list(dict.fromkeys(shabd(re.sub(r"[॥।(\[].*", "", l)))); k = [x for x in w if x not in AAM and len(x) > 1]
                if len(k) >= 2: P.append((l, w, k))
        for u, (x, T) in V.items():
            b = (0, "")
            for l, w, k in P:
                h = [y for y in k if y in T]
                if len(h) >= 2 and sum(map(len, h)) >= 5: b = max(b, (len(h) / len(k) + .001 * len(h), l))
            if b[0] >= had: yield c["n"], round(b[0], 2), u, x, K[x["कलाकार"]]["नाम"], b[1]
def bol():
    C = json.loads((R / "data/chirja.json").read_text()); S = {}; G = {}; I = collections.defaultdict(set); dekha = set()
    for x in json.loads((R / "data/bhajan.json").read_text())["भजन"]: S.setdefault(x["यूट्यूब"][-11:], []).append(x)
    for c in C:
        G[c["n"]] = {k for s in c["s"] for l in s["l"] for k in shabd(l) if len(k) >= 3 and k not in AAM}
        for k in G[c["n"]]: I[k].add(c["n"])
    I = {k: v for k, v in I.items() if len(v) <= 25}; M = {n: sum(k in I for k in w) for n, w in G.items()}
    for f in sorted((R / "data/gherav/api").glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            u = (r.get("youtube_link") or "")[-11:]; t = f"{r['वीडियो_शीर्षक']} {r.get('विवरण') or ''}"
            if not u or u in dekha or len(t) < 120: continue
            dekha.add(u); ct = collections.Counter(n for k in set(shabd(t)) for n in I.get(k, ()))
            (n, h), *b = ct.most_common(2) or [(0, 0)]; h2 = b[0][1] if b else 0
            if h >= 7 and h / M[n] >= .25 and h > h2 * 1.5: yield n, h, M[n], h2, u, S.get(u), r


def lagao(F):
    P = json.loads(Path(F).read_text()); J = R / "data/bhajan.json"; B = json.loads(J.read_text()); L = B["भजन"]; K = B["कलाकार"]; S = {}; g = collections.Counter()
    for x in L: S.setdefault(x["यूट्यूब"][-11:], []).append(x)
    Y = {r["id"]: r for r in csv.DictReader(open(R / "data/gherav/yt-pakka.csv", encoding="utf-8"))}; T = {c["n"]: c for c in json.loads((R / "data/chirja.json").read_text())}
    for x in csv.DictReader(open(R / "data/gherav/api/gali46.csv", encoding="utf-8")): Y.setdefault(x["youtube_link"][-11:], {"चलेगा": "?", "शीर्षक": x["वीडियो_शीर्षक"], "चैनल": x["चैनल"], "views": x["views"], "likes": x["likes"], "तारीख": x["अपलोड_तारीख"], "अवधि": x["अवधि"]})
    K.update(P.get("नए_कलाकार", {}))
    for st in ("पक्का", "शायद"):
        for n, ids in P[st].items():
            n = int(n)
            for u in ids:
                X = S.get(u, []); x = next((y for y in X if y.get("चिरजा") == n), None)
                if x is None: x = next((y for y in X if not y.get("चिरजा") and not y.get("ग्रंथ")), None); g["नंबर भरा"] += x is not None
                elif st == "शायद" and not x.get("शायद"): continue
                if x is None and X: x = dict(X[0]); L.append(x); X.append(x); g["दूसरी चिरजा के लिए"] += 1
                if x is None:
                    r = Y[u]; assert r["चलेगा"] in "1?", u + " साइट पर नहीं चलता"; k = P["गायक"][u]; assert k in K, k
                    x = {"यूट्यूब": f"https://youtu.be/{u}", "कलाकार": k, "शीर्षक": r["शीर्षक"], "प्रकार": "चिरजा", "चैनल": r["चैनल"], "views": int(r["views"] or 0), "likes": int(r["likes"] or 0), "तारीख": r["तारीख"], "अवधि": r["अवधि"]}
                    if (T[n].get("tags") or ["माताजी"])[0] != "माताजी": x["देवी"] = T[n]["tags"][:1]
                    L.append(x); S[u] = [x]; g["नया वीडियो"] += 1
                x["चिरजा"] = n; g[st] += 1
                if st == "शायद": x["शायद"] = True
                elif x.pop("शायद", None): g["शायद से पक्का"] += 1
    for u, dv in P.get("बिना_नंबर", {}).items():  # चिरजा हमारे संग्रह में नहीं, पर वीडियो अच्छा है
        if u in S: continue
        r = Y[u]
        x = {"यूट्यूब": f"https://youtu.be/{u}", "कलाकार": P["गायक"][u], "शीर्षक": r["शीर्षक"], "प्रकार": "चिरजा", "चैनल": r["चैनल"], "views": int(r["views"] or 0), "likes": int(r["likes"] or 0), "तारीख": r["तारीख"], "अवधि": r["अवधि"], **({"देवी": dv} if dv else {})}
        L.append(x); S[u] = [x]; g["बिना नंबर, नया"] += 1
    for u, k in P["गायक"].items():
        assert k in K, k
        for x in S.get(u, []):
            if x["कलाकार"] != k: x["कलाकार"] = k; g["गायक सुधरा"] += 1
    J.write_text(json.dumps(B, ensure_ascii=False, indent=1)); print(dict(g))


if __name__ == "__main__":
    if sys.argv[1:2] == ["bol"]:
        for n, h, m, h2, u, X, r in sorted(bol(), key=lambda y: (y[0], -y[1])): print(f"{n} {h}/{m} (दूसरी {h2}) {u} {'साइट:' + str([(y.get('चिरजा'), bool(y.get('शायद'))) for y in X]) if X else 'साइट पर नहीं'} {r['वीडियो_शीर्षक'][:80]} | {r['चैनल'][:20]} {r['अवधि']} {r['views']}")
        sys.exit()
    if sys.argv[1:2] == ["lagao"]: lagao(sys.argv[2]); sys.exit()
    n = {int(x) for x in sys.argv[1].split(",")} if sys.argv[1:] and sys.argv[1] != "-" else None
    for a, s, u, x, k, l in sorted(milo(n, float(sys.argv[2]) if sys.argv[2:] else .6), key=lambda y: (y[0], -y[1])): print(f"{a} {s} {u[-11:]} [{x.get('चिरजा') or ''}{'?' if x.get('शायद') else ''}] {x['शीर्षक'][:95]} | {k} ⇐ {l[:55]}")
