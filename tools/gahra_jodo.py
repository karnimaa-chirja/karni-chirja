#!/usr/bin/env python3
"""गहरा किया अर्थ जोड़ना (v129): फ़ाइल में सिर्फ़ बदले हुए छंद लिखो, बाकी जैसे हैं वैसे रहते हैं.
  python3 tools/gahra_jodo.py <फ़ाइल>   → kaam/kist/gahra-sab.txt, फिर python3 tools/kist.py lagao <वही>
पंक्ति: छंद|भावार्थ|शब्द=अर्थ (नए; पुराने बने रहते हैं)|विचार|प्रसंग. ख़ाली खाना = पहले वाला."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kist as T, kosh, paath


def jodo(f):
    paath.load(T.R, kosh.LOC); N, i = {}, None
    for no, l in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
        if l.startswith("==="): i = int(l.split()[1]); N[i] = {}
        elif l.strip():
            k, b, *x = l.split("|"); assert k not in N[i], f"{i} #{k} दो बार"
            while len(x) > 3 and "" in x: x.remove("")  # ख़ाली खाने ज़्यादा लगे हों
            x += [""] * (3 - len(x)); N[i][k] = [b, *x]
    o = []
    for i, Q in N.items():
        P = T.likha(i); 
        for k in [k for k in Q if k not in P and k.split(".")[0] in P]: P[k] = ["", "", "", ""]  # इकट्ठा अर्थ था, अब हर दोहे का अलग
        for k in {k.split(".")[0] for k in Q if "." in k} & set(P):
            x = P.pop(k); P[k + ".1"][2:] = x[2:]; T_ = {n: " ".join(L) for n, L, _ in T.K.dohe(i, T.K.chhand(i))}
            for n in P:
                if n.startswith(k + "."): P[n][1] = "; ".join(w for w in x[1].split("; ") if w.split("=")[0].strip() in T_.get(n, ""))
        g = set(Q) - set(P); assert not g, f"{i}: ऐसा छंद नहीं {g}"
        for k, (b, s, v, p) in Q.items(): a = P[k]; P[k] = [b or a[0], "; ".join(filter(None, (a[1], s))), v or a[2], p or a[3]]
        o += [f"=== {i}", *("|".join([k, *q]) for k, q in P.items())]
    out = T.GHAR / "gahra-sab.txt"; out.write_text("\n".join(o) + "\n", encoding="utf-8"); print(f"{len(N)} रचनाएँ, {sum(map(len, N.values()))} छंद बदले → {out}")


if __name__ == "__main__": jodo(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
