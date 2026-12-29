"""v171: "समय की चौकी" — विक्रम जी का पेज (artifact), जहाँ एक-एक वीडियो की पंक्तियों का समय दो तरह से भरता है: AI Studio में पेस्ट करके, या कान से सुनकर दबाते हुए.
  python3 tools/chauki.py banao          → docs/chauki/kaam.json (बाकी वीडियो और पाठ; पेज इसी को पढ़ता है)
  python3 tools/chauki.py lo <फ़ाइल…>     → पेज के जवाब (db "jawab" से उतारे JSON) data/*/kacha में; फिर chirja_samay.py milao, chhand_samay.py milao
  python3 tools/chauki.py besura <फ़ाइल>  → "आवाज़ सुरीली नहीं" वाली सूची (db "rai")
पेज का पता docs/chauki/README.md में. जवाब: {"v","k":"chirja|chhand","i","m":"kaan|मॉडल","d","L":[[सेकंड,"si-li"|0|-1]]}"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chirja_samay as CS
CH = (CS.K, CS.panktiyan, CS.suchi, CS.load, CS.dhancha)  # chhand_samay इन्हें बदल देता है, इसलिए पहले रख लो
import chhand_samay as C
ROOT = CS.ROOT; DER = .3  # कान से दबाने में लगने वाली देर (सेकंड)


def ghar(k, sab=CH):
    """चिरजा या छंद: (kacha, panktiyan, suchi, load)"""
    kk = sab if k == "chirja" else (C.K, C.panktiyan, C.suchi, C.load, C.dhancha)
    CS.K, CS.panktiyan, CS.suchi, CS.load, CS.dhancha = kk; return kk


def banao():
    J = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8")); o = []
    ho = J("data/chirja-samay/samay.json"); _, P, S, _, _ = ghar("chirja")
    B = J("data/bhajan.json")["कलाकार"]
    for w, n, v, d, k in CS.paanch():  # v172: हर चिरजा के सबसे ज़्यादा सुने पाँच गायक, जो अभी पक्के नहीं
        if v in ho: continue
        g = B.get(k, k) if isinstance(B, dict) else k; g = g.get("नाम", k) if isinstance(g, dict) else g
        t = re.split("[।॥]", next((l for _, l in P(n) if len(l) > 18), P(n)[0][1]))[0].strip(" ,")[:70]
        o.append({"v": v, "k": "chirja", "i": n, "t": f"{n}. {t}", "g": g, "w": w, "d": int(d), "p": P(n)})
    ho = J("data/chhand-samay/samay.json"); R = {r[0]: r for r in J("data/sahitya-video.json")}; _, P, S, _, _ = ghar("chhand")
    for _, i, v, d in sorted(S(), key=lambda x: -R[x[2]][4]):
        if v not in ho: o.append({"v": v, "k": "chhand", "i": i, "t": R[v][1][:110], "g": R[v][2], "d": int(d), "p": P(i)})
    f = ROOT / "docs/chauki/kaam.json"; f.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in o) + "\n]\n", encoding="utf-8")
    print(len(o), "वीडियो:", sum(x["k"] == "chirja" for x in o), "चिरजा के,", sum(x["k"] == "chhand" for x in o), "छंद के;", f.stat().st_size // 1024, "KB")


def lo(*F):
    for f in F:
        X = json.loads(Path(f).read_text(encoding="utf-8")); X = X if isinstance(X, list) else X.get("documents") or [X]
        for x in X:
            x = dict(x.get("data", x)); x["L"] = json.loads(x["L"]) if isinstance(x["L"], str) else x["L"]; K, P, S, load, _ = ghar(x["k"]); v, d, i = x["v"], x["d"], x["i"]
            if (v, i) not in {(s[2], s[1]) for s in S()}: print("✗ सूची में नहीं:", v, i); continue
            pk = {a for a, _ in P(i)}; kaan = x["m"] == "kaan"
            L = [[max(0, round(s - DER * kaan, 2)), n] for s, n in x["L"] if n in (0, -1) or n in pk]; J = load(v); J.setdefault("n", i); J.setdefault("d", d)
            nm = ["kaan", "kaan-pakka"] if kaan else ["app-" + x["m"]]  # कान से सुना हुआ अकेला ही गवाह काफ़ी है, इसलिए दो बार
            J["bar"] = [b for b in J["bar"] if b["m"] not in nm]
            for b in J["bar"]: q, h, _ = CS.jodi(L, b["L"], d); print(f"  {v} {x['m']} / {b['m']}: सहमति {q:.2f}, हिस्सा {h:.2f}")
            J["bar"] += [{"t": m, "m": m, "L": L} for m in nm]; K.mkdir(parents=True, exist_ok=True)
            (K / f"{v}.json").write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8"); print("✓", i, v, x["m"], len(L), "समय")


def besura(f):
    """पेज की "आवाज़ सुरीली नहीं" (db "rai") → data/chirja-samay/besura.json; paanch() इन्हें छोड़कर अगला गायक लेता है"""
    X = json.loads(Path(f).read_text(encoding="utf-8")); X = X if isinstance(X, list) else X.get("documents") or [X]
    p = ROOT / "data/chirja-samay/besura.json"; V = sorted({x.get("data", x)["v"] for x in X}); p.write_text(json.dumps(V), encoding="utf-8"); print(len(V), "आवाज़ें नहीं लगेंगी")


if __name__ == "__main__":
    c = sys.argv[1:]
    if c[:1] == ["banao"]: banao()
    elif c[:1] == ["lo"] and c[1:]: lo(*c[1:])
    elif c[:1] == ["besura"] and c[1:]: besura(c[1])
    else: sys.exit(__doc__)
