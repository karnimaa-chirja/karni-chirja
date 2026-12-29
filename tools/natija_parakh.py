"""दूसरे खाते से आए अर्थ (natija-*.txt) की परख, लगाने से पहले. kist.py lagao ढाँचा जाँचता है; यह बात जाँचता है.
  python3 tools/natija_parakh.py <natija-*.txt>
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
def milta(a, b):
    A, B = shabd(a), shabd(b)
    return any(x == y or (min(len(x), len(y)) > 2 and (x[:3] == y[:3])) for x in A for y in B)

def padho(F):
    D, i = {}, None
    for f in F:
        for l in Path(f).read_text(encoding="utf-8").splitlines():
            if l.startswith("==="): i = int(l.split()[1]); D.setdefault(i, {})
            elif re.match(r"[\d.]+\|", l): q = (l.split("|") + [""] * 4)[:5]; D[i][q[0].strip()] = q[1:]
    return D

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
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
