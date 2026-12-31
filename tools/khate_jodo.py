#!/usr/bin/env python3
"""एक ही गायक के दो-तीन खाते एक करना (v190): फ़ैसला data/khate-jodo.json में, चैनल और वीडियो देखकर; अंदाज़े से नहीं.
  python3 tools/khate_jodo.py dekho       → एक जैसे नाम वाले खाते, हर एक के चैनल और दो वीडियो के साथ (फ़ैसला पढ़कर)
  python3 tools/khate_jodo.py lagao       → data/khate-jodo.json लगाना: वीडियो बचने वाले खाते में, नाम हिंदी वाला, पुराना पता नए पर (firebase.json). दोबारा चलाना सुरक्षित
bhajan_import.py पुराने नाम इसी फ़ाइल से पहचानता है, इसलिए वही दूसरा खाता फिर नहीं बनता. वीडियो एक भी नहीं हटता: गिनती पहले-बाद में मिलाई जाती है."""
import collections, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; P = R / "data/bhajan.json"; J = R / "data/khate-jodo.json"; FB = R / "firebase.json"
NA = {"punam": "poonam", "poonamben": "poonam", "ghadvi": "gadhvi", "gadhavi": "gadhvi", "odedra": "odedara", "odedhra": "odedara", "gondliya": "gondaliya"}
saf = lambda s: re.sub(r"[\s़ँंः्]|जी$", "", re.sub(r" जी$", "", s)).replace("ी", "ि").replace("ू", "ु").replace("ण", "न")


def dekho():
    D = json.loads(P.read_text(encoding="utf-8")); K = D["कलाकार"]; V = collections.defaultdict(list); G = collections.defaultdict(set)
    alag = {frozenset(x) for x in json.loads(J.read_text(encoding="utf-8"))["अलग"]} if J.exists() else set()
    for x in D["भजन"]: V[x["कलाकार"]].append(x)
    for k, v in K.items():
        if v.get("समूह") == "चैनल" or not V[k]: continue
        if not re.match(r"k\d+$", k): G[re.sub(r"\d+$", "", k)].add(k)
        G["ह" + saf(v["नाम"])].add(k)
        if v["नाम"].replace("जी", "").isascii(): G["".join(NA.get(w, w) for w in re.sub(r"[^a-z ]", "", v["नाम"].lower()).split())].add(k)
    for S in sorted({frozenset(s) for s in G.values() if len(s) > 1} - alag, key=sorted):
        print("\n##", " | ".join(f"{k} = {K[k]['नाम']}" for k in sorted(S)))
        for k in sorted(S): print("  ", k, len(V[k]), dict(collections.Counter(x["चैनल"] for x in V[k]).most_common(3)), "::", " ~ ".join(x["शीर्षक"][:70] for x in V[k][:2]))


def lagao():
    D = json.loads(P.read_text(encoding="utf-8")); K = D["कलाकार"]; F = json.loads(J.read_text(encoding="utf-8")); N = {}; pehle = len(D["भजन"])
    for b, x in F["जोड़"].items():
        if b not in K: sys.exit(f"रुका: बचने वाला खाता {b} नहीं है")
        for p in x["पुराने"]:
            N[p] = b
            if p not in K: continue
            a = K.pop(p); x.setdefault("पुराने_नाम", []); n = a["नाम"].replace(" जी", "").strip()
            if n not in x["पुराने_नाम"]: x["पुराने_नाम"].append(n)
            if a.get("समूह") == "चारण" and K[b].get("समूह") != "चैनल": K[b]["समूह"] = "चारण"
            K[b]["प्राथमिकता"] = min(K[b].get("प्राथमिकता", 9), a.get("प्राथमिकता", 9))
            for q in ("⭐", "साहित्य"):
                if a.get(q) and not K[b].get(q): K[b][q] = a[q]
        n = K[b]["नाम"].replace(" जी", "").strip()
        if K[b]["नाम"] != x["नाम"]: x.setdefault("पुराने_नाम", []).append(n) if n not in x.get("पुराने_नाम", []) else 0; K[b]["नाम"] = x["नाम"]
    badle = 0
    for v in D["भजन"]:
        k = N.get(v["कलाकार"], v["कलाकार"]); i = re.search(r"[\w-]{11}$", v["यूट्यूब"])[0]; k = F["वीडियो"].get(i, k); badle += k != v["कलाकार"]; v["कलाकार"] = k
        if k not in K: sys.exit(f"रुका: {i} का खाता {k} नहीं है")
    assert len(D["भजन"]) == pehle
    B = json.loads(FB.read_text(encoding="utf-8")); H = B["hosting"]["redirects"]
    for h in H:
        if (m := re.fullmatch(r"/kalakar/(\w+)/", h["destination"])) and m[1] in N: h["destination"] = f"/kalakar/{N[m[1]]}/"
    S = {f"/kalakar/{p}{{,/**}}": b for p, b in N.items()}; H[:] = [h for h in H if h.get("source") not in S]
    H[:0] = [{"source": s, "destination": f"/kalakar/{b}/", "type": 301} for s, b in S.items()]
    FB.write_text(json.dumps(B, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); J.write_text(json.dumps(F, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    P.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8"); print(f"{len(N)} पुराने खाते {len(F['जोड़'])} में, {badle} वीडियो की जगह बदली, कुल वीडियो {pehle} वैसे ही")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("dekho", "lagao"): sys.exit(__doc__)
    globals()[a[0]]()
