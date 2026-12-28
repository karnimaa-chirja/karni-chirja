#!/usr/bin/env python3
"""v114 — ज्ञान-कोश (charans.org वाला संग्रह) की कविताओं के अर्थ.
  python3 tools/kosh_arth.py                    → docs/arth-kosh-suchi.md: किस कवि और रचना में कितने छंद बाकी
  python3 tools/kosh_arth.py dekho <पोस्ट> …     → हर छंद अपने अंक और पहरे के साथ (लिखने के लिए)
  python3 tools/kosh_arth.py jaanch <पोस्ट> …    → छूटे छंद, अनजान शब्द
डेटा data/kosh/bhav/<पोस्ट>.txt, रूप tools/paath.py: bhav_padho()."""
import collections, json, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kosh, paath
ROOT = Path(__file__).resolve().parent.parent
PADYA = ("काव्य", "कविता", "दोहे", "गीत", "छंद", "कवित्त-सवैया", "चिरजा", "ग़ज़ल")


def chhand(i):
    """→ [(अंक, [पंक्तियाँ], मूल लेखक का अर्थ नीचे है?)] ठीक उसी गिनती से जो पेज पर है"""
    P = paath.khand(ROOT, i)["p"]; kul = json.dumps(P, ensure_ascii=False)
    if sum(len(paath.sada(x)) for x in re.findall(r"<b>(.*?)</b>", kul)) > .5 * sum(map(len, paath.panktiyan(P))): P = json.loads(re.sub(r"</?b>", "", kul))
    R = paath.Rup(); h = "".join(R.ek(b) for b in P); o = []
    for m in re.finditer(r'<div class="gc" id="c(\d+)">(.*?)<a class="gn"[^>]*></a></div>(<p class="mtl)?', h, re.S):
        o.append((int(m[1]), [paath.sada(x).strip() for x in re.findall(r'<div class="ln[^"]*">(.*?)</div>', m[2], re.S)], bool(m[3])))
    return o


def suchi():
    YH = json.loads((ROOT / "data/kosh/yahan.json").read_text(encoding="utf-8"))["यहाँ"]  # इनका अर्थ वाला पाठ साहित्य में है
    D = collections.defaultdict(list)
    for i in sorted(paath.HAI):
        r = paath.ROW[i]
        if r["v"] not in PADYA or r["u"].replace(kosh.SRC, "") in YH: continue
        C = chhand(i); B = paath.bhav_padho(ROOT, i); D[r["p"] or "(नाम नहीं)"].append((i, r["t"], r["v"], len(C), sum(m or n in B for n, _, m in C)))
    n = sum(x[3] for L in D.values() for x in L); a = sum(x[4] for L in D.values() for x in L)
    o = ["# ज्ञान-कोश की कविताओं में अर्थ (अपने-आप बनती है: python3 tools/kosh_arth.py)", "", f"कुल {sum(map(len, D.values()))} रचनाएँ, {n} छंद। अर्थ {a} पर, **{n - a} बाकी**।", ""]
    for p, L in sorted(D.items(), key=lambda x: -sum(y[3] - y[4] for y in x[1])):
        b = sum(y[3] - y[4] for y in L)
        if b: o += [f"## {p}: {b} बाकी", ""] + [f"- {i} · {t} · {v} · {k - z}/{k}" for i, t, v, k, z in L if z < k] + [""]
    (ROOT / "docs/arth-kosh-suchi.md").write_text("\n".join(o) + "\n", encoding="utf-8"); print(o[2])


if __name__ == "__main__":
    paath.load(ROOT, kosh.LOC); K = sys.argv[1:]
    if not K: suchi()
    elif K[0] == "dekho":
        for i in map(int, K[1:]):
            r = paath.ROW[i]; print(f"\n=== {i} {r['t']} | {r['p']} | {r['v']}")
            for n, L, m in chhand(i): print(f"#{n}:{L[0].split()[0]}{' [अर्थ है]' if m else ''} " + " / ".join(L))
    else:
        for i in map(int, K[1:]):
            B = paath.bhav_padho(ROOT, i); C = chhand(i); T = paath._nz(" ".join(x for _, L, _ in C for x in L)); print(i, "छूटे", [n for n, _, m in C if n not in B and not m], "फ़ालतू", [n for n in B if n not in {c[0] for c in C}])
            H = {n: unicodedata.normalize("NFD", paath._nz("".join(L))) for n, L, _ in C}
            for l in (ROOT / f"data/kosh/bhav/{i}.txt").read_text(encoding="utf-8").splitlines():
                q = l.split("|")
                if l.startswith("#") and len(q) > 2:
                    n = int(q[0][1:].split(":")[0])
                    for w in q[2].split(";"):
                        a = unicodedata.normalize("NFD", paath._nz(w.split("=")[0].split(",")[0]))
                        if a and a not in H.get(n, ""): print("   शब्द छंद में नहीं:", n, w.split("=")[0])
