"""v73 — पुरानी रचनाओं में v70 में छूटे अर्थ, शब्दार्थ, टिप्पणी, भूमिका, चित्र और तालिकाएँ वापस लाना.

  python3 tools/sangrah-nikalo/arth_lao.py        (paath_lao.py के ठीक बाद चलाएँ)

data/kosh/paath/<पोस्ट>.json (पूरा दस्तावेज़) और data/sangrah/rachna/ (मूल पाठ) को पंक्ति-पंक्ति मिलाता है.
जो पंक्ति मूल पाठ में नहीं, वह data/sangrah/arth/<कवि>/<रचना>.json में: [खंड, उसके बाद किस क्रम के टुकड़े के नीचे (-1 = सबसे ऊपर), खंड-डेटा].
मूल पाठ की फ़ाइलें नहीं बदलतीं. मिलाने के बाद उन पोस्ट की paath फ़ाइल हट जाती है (पाठ दो जगह न रहे), सिवाय "अपना_पेज" वाली के."""
import collections, difflib, html, json, re, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
EMO = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d☆★]")
zz = lambda s: re.sub(r"[\s\u200b-\u200f\u202a-\u202e\ufeff]+", "", unicodedata.normalize("NFC", EMO.sub("", s)))
yy = lambda s: re.sub(r"[^\u0900-\u0963\u0970-\u097f\u0a80-\u0aefA-Za-z]", "", zz(s))  # अंक और विराम भी हटाकर
sada = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h))


def tukde(P):
    """खंड → [(खंड-क्रम, जगह, html, सादा पाठ)] एक-एक पंक्ति"""
    for i, b in enumerate(P):
        if "x" in b:
            for j, h in enumerate(b["x"].split("<br>")): yield i, ("x", j), h, sada(h)
        for j, h in enumerate(b.get("l", [])): yield i, ("l", j), h, sada(h)
        for j, q in enumerate(b.get("u", [])): yield i, ("u", j), q[2], sada(q[2])
        for j, r in enumerate(b.get("t", [])):
            for k, c in enumerate(r):
                for m, h in enumerate(c[0].split("<br>")): yield i, ("t", j, k, m), h, sada(h)
        if not set(b) & {"x", "l", "u", "t"}: yield i, ("*",), "", ""


def milao(D, R):
    """D, R: सामान्य की हुई पंक्तियाँ. लौटाता है: D की हर पंक्ति → R की पंक्ति या None"""
    M = [None] * len(D)
    for a, b, n in difflib.SequenceMatcher(None, D, R, False).get_matching_blocks():
        for k in range(n):
            if D[a + k]: M[a + k] = b + k
    # बीच की खाली जगहों में: एक पंक्ति कई टुकड़ों से बनी (निशान + पद), या ज़रा-सा फ़र्क
    used = {m for m in M if m is not None}; i = 0
    while i < len(D):
        if M[i] is not None or not D[i]: i += 1; continue
        lo = max((m for m in M[:i] if m is not None), default=-1); hi = min((m for m in M[i:] if m is not None), default=len(R))
        G = [r for r in range(lo + 1, hi) if r not in used]; d = yy(D[i]); ok = None
        for x in range(len(G)):
            for y in range(x + 1, min(x + 6, len(G)) + 1):
                s = "".join(yy(R[r]) for r in G[x:y])
                if s and (s == d or (len(d) > 12 and difflib.SequenceMatcher(None, s, d, False).ratio() > .86)): ok = G[x:y]; break
            if ok: break
        if not ok and len(d) >= 6:  # उलटा: मूल पाठ की एक पंक्ति दस्तावेज़ की कई पंक्तियों से
            for r in G:
                k = i; s = ""
                while k < len(D) and len(s) < len(yy(R[r])): s += yy(D[k]); k += 1
                if k > i + 1 and difflib.SequenceMatcher(None, s, yy(R[r]), False).ratio() > .92:
                    for q in range(i, k): M[q] = r
                    used.add(r); ok = []; break
        if ok: M[i] = ok[-1]; used.update(ok)
        i += 1
    return M


def main():
    K = {r["u"]: r["id"] for r in json.loads((ROOT / "data/kosh/charans-org.json").read_text(encoding="utf-8"))["rows"]}
    N = json.loads((ROOT / "data/kosh/paath-niyam.json").read_text(encoding="utf-8")); apna = set(map(int, N["अपना_पेज"])); hatao = set(); tot = c = 0; RN = []; bache = []
    for f in sorted((ROOT / "data/sangrah/rachna").glob("*/*.json")):
        r = json.loads(f.read_text(encoding="utf-8")); H = r["खंड"]; S = [u.split("#")[0] for u, _ in r["स्रोत"]]; out = []; ids = []
        joda = [(S[k], [k]) for k in range(len(H))] if len(S) > 1 else [(S[0], list(range(len(H))))]
        shir = {zz(x) for x in [r["शीर्षक"], r.get("उपशीर्षक", ""), *(m.get("t", "") for m in H)] if x}
        for u, ks in joda:
            i = K[u]; ids.append(i); P = json.loads((ROOT / f"data/kosh/paath/{i}.json").read_text(encoding="utf-8"))["p"]
            D = list(tukde(P)); RL = [(k, j, l) for k in ks for j, x in enumerate(H[k]["p"]) for l in ([x["s"]] if "s" in x else x.get("l") or [c for q in x["tb"] for c in q])]
            M = milao([zz(d[3]) for d in D], [zz(l) for _, _, l in RL])
            mil = {m for m in M if m is not None}; nahi = [RL[q] for q in range(len(RL)) if q not in mil and zz(RL[q][2])]
            if nahi: bache.append((r["कवि"], r["id"], len(nahi), len(RL), [l[:44] for _, _, l in nahi[:4]]))
            a = next((q for q, m in enumerate(M) if m is not None), 0); z = max((q for q, m in enumerate(M) if m is not None), default=-1)
            jag, nb = (ks[0], -1), {}
            for q, (d, m) in enumerate(zip(D, M)):
                if m is not None: jag = RL[m][:2]; continue
                bi, pos, h, t = d
                if pos[0] != "*" and (not zz(t) or zz(t) in shir and q < a): continue
                if i in apna and not a < q < z: continue
                nb.setdefault((bi, jag), []).append((pos, h))
            for (bi, jag), L in nb.items():
                b = P[bi]; fl = {k: b[k] for k in ("c", "r", "q", "in") if k in b}
                if "hr" in b: continue
                if "t" in b: x = {"t": [[c for c in r_] for r_ in b["t"]], **({"hd": 1} if "hd" in b else {})} if len({p[1:3] for p, _ in L}) >= .5 * sum(map(len, b["t"])) else {"l": [h for _, h in L]}
                elif "l" in b: x = {"l": [h for _, h in L], **fl}
                elif "u" in b: x = {"u": [b["u"][p[1]] for p, _ in L]}
                elif "x" in b: x = {**({"h": b["h"]} if "h" in b else {}), **({"i": b["i"]} if "i" in b else {}), "x": "<br>".join(h for _, h in L), **fl}
                else: x = b
                out.append([*jag, x])
            if i not in apna: hatao.add(i)
        g = ROOT / "data/sangrah/arth" / r["कवि"] / f'{r["id"]}.json'
        if out:
            g.parent.mkdir(parents=True, exist_ok=True); g.write_text(json.dumps({"पोस्ट": ids, "p": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); c += 1
            n = sum(len(sada(h)) for _, _, x in out for h in [x.get("x", "")] + x.get("l", []) + [q[2] for q in x.get("u", [])] + [y[0] for q in x.get("t", []) for y in q]); tot += n; RN.append((n, r["कवि"], r["id"], len(out)))
        elif g.exists(): g.unlink()
    print(f"{c} रचनाओं में छूटी बातें जुड़ीं, {tot:,} अक्षर"); print("मूल पाठ की पंक्तियाँ जो दस्तावेज़ में नहीं मिलीं:", len(bache))
    for b in bache: print("  ", *b)
    for x in sorted(RN, reverse=True)[:14]: print("  ", *x)
    if __import__("sys").argv[1:] == ["--pakka"]:
        for i in hatao: (ROOT / f"data/kosh/paath/{i}.json").unlink(missing_ok=True)
        print(len(hatao), "पोस्ट की paath फ़ाइल हटी (पाठ अब रचना के पेज पर)")


if __name__ == "__main__": main()
