#!/usr/bin/env python3
"""दूसरी राय (v175): एक ही छंदों पर दो खातों ने अलग-अलग अर्थ लिखे हों, तो दूसरा बेकार नहीं: उससे लगे हुए अर्थ की जाँच और भराई.
  python3 tools/doosri_raay.py milao <natija-*.txt>          → /home/claude/kaam/raay.txt: (1) शब्द, जिनके अर्थ दोनों में अलग (2) हमारे "(पक्का नहीं)" जिन पर दूसरे को शक नहीं (3) भावार्थ जो सबसे अलग
  python3 tools/doosri_raay.py bharo <गहरा-फ़ाइल> <natija-*.txt> → सूखे छंदों (विचार और प्रसंग दोनों ख़ाली) में दूसरे का विचार/प्रसंग, और छूटे कठिन शब्द: gahrai.py lagao वाली फ़ाइल
(1) से (3) पढ़कर तय करो और सुधार उसी गहरा-फ़ाइल में लिखो (पोस्ट, छंद|भावार्थ|-शब्द; शब्द=अर्थ|विचार|प्रसंग); फिर python3 tools/doosri_raay.py lagao <गहरा-फ़ाइल>. औज़ार ख़ुद किसी अर्थ को नहीं बदलता."""
import collections, re, sys
from pathlib import Path
import kist as T, natija_parakh as N
from kist import R, nf, paath, kosh
GHAR = Path("/home/claude/kaam"); PN = "पक्का नहीं"


def shabd_of(s): return {nf(a.strip()): (a.strip(), b.strip()) for a, _, b in (w.partition("=") for w in s.split(";")) if b}


def jodi(F):
    """(पोस्ट, छंद, हमारा, उनका, मूल) हर उस छंद पर जो दोनों में है"""
    paath.load(R, kosh.LOC); chhute = []
    for i, Q in N.padho(F).items():
        A, C = T.likha(i), T.chhand_of(i)
        for k, q in Q.items():
            if k in A: yield i, k, A[k], q, " / ".join(C[k][0]) if k in C else ""
            else: chhute.append(f"{i}#{k}")
    print("हमारे यहाँ नहीं:", len(chhute), *chhute[:12], file=sys.stderr)


def milao(F):
    G = collections.defaultdict(collections.Counter); o0, o1, o2, o3, n = [], [], [], [], 0
    for f in (R / "data/kosh/bhav").glob("*.txt"):
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for k, (a, b) in shabd_of(q[2]).items(): G[k][b] += 1
    SAB = list(jodi(F)); H = collections.defaultdict(set); GG = {k: set().union(*(N.shabd(x) for x in c)) for k, c in G.items()}  # पर्याय: दो अर्थ-शब्द, जो दो या ज़्यादा अलग कठिन शब्दों के नीचे साथ आए
    for i, k, a, b, mool in SAB:
        for w, (_, q) in shabd_of(b[1]).items(): GG.setdefault(w, set()).update(N.shabd(q))
    for w, S in GG.items():
        if len(S) < 25:
            for x in S: H[x].add(w)
    paryay = lambda p, q: any(len(H[x] & H[y]) > 1 for x in N.shabd(p) for y in N.shabd(q))
    for i, k, a, b, mool in SAB:
        n += 1; X, Y = shabd_of(a[1]), shabd_of(b[1])
        for w in X.keys() & Y.keys():
            p, q = X[w][1], Y[w][1]
            if N.milta(p, q) or N.milta(q, p) or nf(q) == w or paryay(p, q): continue
            c = G[w].most_common(4); hm, un = (sum(m for x, m in G[w].items() if N.milta(z, x) or paryay(z, x)) for z in (p, q)); (o1 if un <= hm else o0).append(f"{i}#{k} {X[w][0]}: हम={p} | वे={q} | कोश: {', '.join(f'{x}×{m}' for x, m in c)} | {next((y for y in mool.split(' / ') if w in nf(y)), '')[:70]}")
        if PN in a[0] and PN not in b[0] + b[3]: o2.append(f"{i}#{k}\n   मूल: {mool[:330]}\n   हम: {a[0]}\n   वे: {b[0]}")
        A, B = N.shabd(re.sub(r"\(पक्का.*?\)", "", a[0])), N.shabd(re.sub(r"\(पक्का.*?\)", "", b[0])); m = sum(any(x[:3] == y[:3] for y in B) for x in A) / max(1, len(A)); o3.append((m, f"{i}#{k} मेल {m:.2f}\n   मूल: {mool[:330]}\n   हम: {a[0]}\n   वे: {b[0]}"))
    o3.sort(key=lambda x: x[0]); f = GHAR / "raay.txt"
    f.write_text("\n".join([f"## 0. शब्द: कोश उनके साथ ({len(o0)})", *o0, f"## 1. शब्द ({len(o1)})", *o1, f"## 2. हमें शक, उन्हें नहीं ({len(o2)})", *o2, "## 3. सबसे अलग भावार्थ", *(x for m, x in o3 if m < .34)]) + "\n", encoding="utf-8")
    print(f"{n} छंद मिलाए: शब्द: कोश उनके साथ {len(o0)}, बाकी अलग {len(o1)}, शक वाले {len(o2)}, भावार्थ बहुत अलग {sum(m < .34 for m, _ in o3)} → {f}")


def bharo(out, F):
    G = collections.defaultdict(lambda: collections.defaultdict(set))  # शब्द → अर्थ → किन पोस्टों में
    for f in (R / "data/kosh/bhav").glob("*.txt"):
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for k, (a, b) in shabd_of(q[2]).items(): G[k][b].add(f.stem)
    pusht = lambda i, w, q: any(N.hisse(q) & N.hisse(x) and P - {str(i)} for x, P in G[w].items())  # किसी और रचना में भी यही अर्थ हो, तभी
    o, cur, v, s = [], None, 0, 0
    for i, k, a, b, mool in jodi(F):
        X = shabd_of(a[1]); naye = [f"{p}={q}" for w, (p, q) in shabd_of(b[1]).items() if w not in X and nf(p) != nf(q) and len(w) > 2 and PN not in q and not any(w in x or x in w for x in X) and p in mool and pusht(i, w, q)]
        vi, pr = ("", "") if a[2] or a[3] else (b[2].strip(), b[3].strip())
        if not (naye or vi or pr): continue
        if i != cur: o.append(f"=== {i}"); cur = i
        o.append(f"{k}||{'; '.join(naye)}|{vi}|{pr}"); v += bool(vi or pr); s += len(naye)
    Path(out).write_text("\n".join(o) + "\n", encoding="utf-8"); print(f"{v} सूखे छंदों में विचार/प्रसंग, {s} छूटे शब्द → {out}")


def lagao(f):
    """गहरा-फ़ाइल को लगे हुए अर्थ में मिलाओ: ख़ाली खाना = पहले वाला रहे; "-शब्द" = पुराना हटे. gahrai.py की बही नहीं छूता (बाकी सूखे छंद अनदेखे ही गिने जाएँ)"""
    paath.load(R, kosh.LOC); D, i = {}, None
    for l in Path(f).read_text(encoding="utf-8").splitlines():
        if l.startswith("==="): i = int(l.split()[1]); D.setdefault(i, {})
        elif l.strip(): k, *x = l.split("|"); assert len(x) <= 4 and k not in D[i], l[:60]; D[i][k] = x + [""] * (4 - len(x))
    o, n = [], 0
    for i, Q in D.items():
        P, C = T.likha(i), T.chhand_of(i)
        for k, (b, s, v, p) in Q.items():
            a = P[k]; hat = {x.strip()[1:] for x in s.split(";") if x.strip().startswith("-")}; W = [x.strip() for x in a[1].split(";") if x.strip() and x.split("=")[0].strip() not in hat]; hai = {x.split("=")[0].strip() for x in W}
            W += [x.strip() for x in s.split(";") if x.strip() and not x.strip().startswith("-") and x.split("=")[0].strip() not in hai]; P[k] = [b or a[0], "; ".join(W), v or a[2], p or a[3]]; n += 1
        kram = {k: j for j, k in enumerate(C)}; o += [f"=== {i}", *("|".join([k, *q]) for k, q in sorted(P.items(), key=lambda x: kram.get(x[0], 9999)))]
    out = T.GHAR / "raay-sab.txt"; out.write_text("\n".join(o) + "\n", encoding="utf-8"); T.lagao(out); print(f"दूसरी राय से {n} छंद बेहतर")


if __name__ == "__main__":
    c = sys.argv[1:]
    if c[:1] == ["milao"] and c[1:]: milao(c[1:])
    elif c[:1] == ["bharo"] and c[2:]: bharo(c[1], c[2:])
    elif c[:1] == ["lagao"] and c[1:]: lagao(c[1])
    else: sys.exit(__doc__)
