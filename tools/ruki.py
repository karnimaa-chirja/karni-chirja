"""पुरखों की कोई तस्वीर (पेज समेत) कुछ समय साइट से रोकना, और हाँ मिलने पर एक ही कमांड से वापस लाना. कुछ मिटता नहीं.
उपयोग: python3 tools/ruki.py roko bassi-tamrapatra "परिवार की लिखित हाँ बाकी"  |  kholo bassi-tamrapatra  |  haal
रुकी चीज़ data/ruki/ में (डेटा, गुजराती बोल और चित्र); साइट, sitemap और खोज में कहीं नहीं आती."""
import json, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R / "data/ruki"; T = R / "data/sangrah/tasveer.json"; G = R / "data/share-gu.txt"; A = R / "assets/purani"; N = A / "naap.json"


def chitr(t, kahan):
    return [f for i in [t["id"]] + [a["id"] for a in t.get("और", [])] for f in kahan.glob(i + "*.webp") if f.stem in (i, i + "-s", i + "-chehra")]


def likho(p, x, i=None): p.write_text(json.dumps(x, ensure_ascii=False, indent=i) + ("\n" if i else ""), encoding="utf-8")


def main(k="haal", i="", karan=""):
    D.mkdir(exist_ok=True); f = D / f"{i}.json"
    if k == "haal":
        for g in D.glob("*.json"): x = json.loads(g.read_text(encoding="utf-8")); print("रुकी:", g.stem, "|", x["कारण"])
        return
    J = json.loads(T.read_text(encoding="utf-8")); L = J["तस्वीर"]; M = json.loads(N.read_text(encoding="utf-8")); gu = G.read_text(encoding="utf-8").splitlines(True); url = f"/samaj/tasveer/{i}/|"
    if k == "roko":
        n = next(n for n, t in enumerate(L) if t["id"] == i); t = L.pop(n); C = chitr(t, A)
        ids = [t["id"]] + [a["id"] for a in t.get("और", [])]
        likho(f, {"कारण": karan, "जगह": n, "तस्वीर": t, "नाप": {a: M.pop(a) for a in ids if a in M}, "गुजराती": [l for l in gu if l.startswith(url)]}, 1)
        gu = [l for l in gu if not l.startswith(url)]; [shutil.move(c, D / c.name) for c in C]
    else:
        x = json.loads(f.read_text(encoding="utf-8")); t = x["तस्वीर"]; L.insert(x["जगह"], t); M.update(x["नाप"]); gu += x["गुजराती"]
        [shutil.move(c, A / c.name) for c in chitr(t, D)]; f.unlink()
    likho(T, J, 1); likho(N, M); G.write_text("".join(gu), encoding="utf-8"); print(k, i, "✓")


if __name__ == "__main__": main(*sys.argv[1:])
