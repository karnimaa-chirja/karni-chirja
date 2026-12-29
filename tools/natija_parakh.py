"""दूसरे खाते से आए अर्थ (natija-*.txt) की परख, लगाने से पहले. kist.py lagao ढाँचा जाँचता है; यह बात जाँचता है.
  python3 tools/natija_parakh.py <natija-*.txt>
  python3 tools/natija_parakh.py sudhar <सुधार-फ़ाइल> <natija-*.txt>   (v173) पढ़कर मिली भूलें ठीक करना: हर पंक्ति "पोस्ट#छंद|पुराना|नया"; पुराना ठीक एक बार न मिले तो कुछ नहीं बदलता
1. शब्द: उनका अर्थ हमारे अपने कोश के अर्थ से बिल्कुल अलग हो (हमारे यहाँ 3+ बार एक ही बात)
2. बाहर की बात: भावार्थ, विचार या प्रसंग में ऐसी संख्या या साल, जो उस पोस्ट के पाठ में नहीं
3. विषय: हर रचना अभी किन विषयों से जुड़ी है (बिना विषय वाली पहले)
हर इशारा पढ़कर तय करो; औज़ार कुछ नहीं बदलता. विषय जोड़ना: फ़ाइल में "=== पोस्ट" के नीचे "विषय: a b"."""
import collections, difflib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kist as T
from kist import R, K, nf, paath, kosh

ANK = str.maketrans("०१२३४५६७८९૦૧૨૩૪૫૬૭૮૯", "0123456789" * 2)
CHHOTE = set("का के की को से में पर ने वाला वाली वाले हे है और या एक करने होना करना हुआ हुई किया लिए यानी नाम माँ माता देवी".split())
def shabd(s): return {re.sub("[ािीुूेैोौंँः़]+$", "", nf(x)) for x in re.findall(r"[^\s,;()\"]+", s) if x not in CHHOTE}
def hisse(s): return {nf(x).strip() for x in re.split(r"[,;/]|यानी", s.replace("शायद", "")) if x.strip()}
def milta(a, b):
    if hisse(a) & hisse(b): return True  # v174: "माँ", "की", "एक" जैसे छोटे अर्थ, जिन्हें shabd() छोड़ देता है
    A, B = shabd(a), shabd(b)
    return any(x == y or (min(len(x), len(y)) > 2 and (x[:3] == y[:3])) for x in A for y in B)

def padho(F):
    D, i = {}, None
    for f in F:
        for l in Path(f).read_text(encoding="utf-8").splitlines():
            if l.startswith("==="): i = int(l.split()[1]); D.setdefault(i, {})
            elif re.match(r"[\d.]+\|", l): q = (l.split("|") + [""] * 4)[:5]; D[i][q[0].strip()] = q[1:]
    return D

def sudhar(sf, F):
    S = [l.split("|") for l in Path(sf).read_text(encoding="utf-8").splitlines() if l.strip() and l[0] != "#"]; T_ = {f: Path(f).read_text(encoding="utf-8").split("\n") for f in F}; bh = []
    for x in S:
        if len(x) < 3: bh.append("ढाँचा: " + "|".join(x)); continue
        k, a, b = x[0], x[1], "|".join(x[2:]); mila = 0
        for L in T_.values():
            cur = ""
            for n, l in enumerate(L):
                if l.startswith("=== "): cur = l[4:].split()[0]
                elif f"{cur}#{l.split('|')[0]}" == k and l.count(a) == 1: L[n] = l.replace(a, b); mila += 1
        if mila != 1: bh.append(f"{k}: पुराना {mila} बार मिला: {a[:50]}")
    if bh: sys.exit("✗ कुछ नहीं बदला:\n" + "\n".join(bh))
    for f, L in T_.items(): Path(f).write_text("\n".join(L), encoding="utf-8")
    print(f"✓ {len(S)} सुधार, {len({x[0] for x in S})} छंद"); chihn(F)


def chihn(F):
    """v174: कठिन शब्द का ' वैसा करो जैसा छंद में छपा है (’ या ‘), ताकि "देख'र" कटकर "देख" न बने"""
    paath.load(R, kosh.LOC); n = 0
    for f in F:
        L = Path(f).read_text(encoding="utf-8").split("\n"); cur = None
        for j, l in enumerate(L):
            if l.startswith("=== "): cur = int(l[4:].split()[0]); C = T.chhand_of(cur); continue
            q = l.split("|")
            if len(q) < 3 or "'" not in q[2]: continue
            P = "\n".join(C.get(q[0], ([""],))[0]); W = q[2].split("; ")
            for m, w in enumerate(W):
                a, _, b = w.partition("=")
                for c in "’‘´`":
                    if "'" in a and a not in P and a.replace("'", c) in P: W[m] = a.replace("'", c) + "=" + b; n += 1; break
            q[2] = "; ".join(W); L[j] = "|".join(q)
        Path(f).write_text("\n".join(L), encoding="utf-8")
    print(f"✓ {n} शब्दों का चिह्न छंद जैसा")


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "sudhar": sudhar(sys.argv[2], sys.argv[3:]); sys.exit()
    paath.load(R, kosh.LOC); D = padho(sys.argv[1:]); G = collections.defaultdict(collections.Counter)
    for f in [*(R / "data/kosh/bhav").glob("*.txt"), *(R / "data/sangrah/bhav").glob("*/*.txt")]:
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for j in q[2].split(";"):
                    a, _, b = j.partition("=")
                    if b and " " not in a.strip() and "पक्का नहीं" not in b: G[nf(a.strip())][b.strip()] += 1
    PAR = collections.defaultdict(set)  # पर्याय: जो अर्थ हमारे कोश में किसी एक शब्द के नीचे साथ आए
    for c in G.values():
        S = set().union(*(shabd(x) for x in c)) if len(c) < 40 else set()
        for x in S: PAR[x] |= S
    print("## 1. शब्द"); n = 0
    for i, Q in D.items():
        C = T.chhand_of(i)
        for k, q in Q.items():
            for w in q[1].split(";"):
                a, _, b = w.partition("="); a, b = a.strip(), b.strip(); c = G.get(nf(a))
                if not c or sum(c.values()) < 3 or len(nf(a)) < 3 or nf(a) == nf(b) or any(milta(b, x) for x in c): continue
                B = shabd(b); KO = set().union(*(shabd(x) for x in c))
                if any(PAR[x] & KO for x in B) or difflib.SequenceMatcher(None, nf(a), nf(b.split(",")[0])).ratio() > .6: continue
                P = next((x for x in C.get(k, ([""],))[0] if nf(a) in nf(x)), ""); n += 1
                print(f"{i}#{k} {a}={b} | कोश: {', '.join(x for x, _ in c.most_common(3))} | {P.strip()[:75]}")
    print(f"-- {n}\n## 2. बाहर की संख्या")
    for i, Q in D.items():
        P = (R / f"data/kosh/paath/{i}.json").read_text(encoding="utf-8").translate(ANK) + json.dumps(paath.ROW[i], ensure_ascii=False).translate(ANK)
        for k, q in Q.items():
            for t in (q[0], q[2], q[3]):
                for x in re.findall(r"\d{3,}", t.translate(ANK)):
                    if x not in P: print(f"{i}#{k} {x}: …{t[max(0, t.translate(ANK).find(x) - 60):][:130]}")
    print("## 3. विषय")
    for i in sorted(D, key=lambda i: (len(T.vishay(i).split()), i)): print(i, paath.ROW[i]["t"][:46], "|", paath.ROW[i]["p"][:16], "|", T.vishay(i))
