#!/usr/bin/env python3
"""अपने ही वीडियो में छूटी चिरजाएँ (v153): साइट पर पहले से रखे वीडियो के शीर्षक (देवनागरी और अंग्रेज़ी, दोनों अक्षर) उन चिरजाओं से मिलाना जिन पर पक्का वीडियो नहीं है.
  python3 tools/chirja_apne.py [नंबर,नंबर…] [सीमा=0.6]   → उम्मीदवार; फ़ैसला पढ़कर. नया संग्रह जुड़े तो हर बार चलाओ (दिसंबर 2026 में 66-165 के लिए यह छूट गया था)
मिलान व्यंजनों के ढाँचे से: "मेहा घर हिलमिल" = "meha ghar hilmil" = m g hlml."""
import json, re, sys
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
if __name__ == "__main__":
    n = {int(x) for x in sys.argv[1].split(",")} if sys.argv[1:] and sys.argv[1] != "-" else None
    for a, s, u, x, k, l in sorted(milo(n, float(sys.argv[2]) if sys.argv[2:] else .6), key=lambda y: (y[0], -y[1])): print(f"{a} {s} {u[-11:]} [{x.get('चिरजा') or ''}{'?' if x.get('शायद') else ''}] {x['शीर्षक'][:95]} | {k} ⇐ {l[:55]}")
