#!/usr/bin/env python3
"""v114 — एक फ़ाइल में लिखी कई रचनाओं के अर्थ (=== पोस्ट, फिर "छंद|भावार्थ|शब्द|विचार|प्रसंग"; एक साथ छपे दोहे "3.12|…") को data/kosh/bhav/ में बाँटता है; पहरा अपने-आप लगता है.
python3 tools/kosh_kist.py <फ़ाइल>"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kosh, paath, kosh_arth as K
paath.load(K.ROOT, kosh.LOC); i = None; D = {}
for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if l.startswith("==="): i = int(l.split()[1]); D[i] = []; C = K.chhand(i); G = {str(n): L[0].split()[0] for n, L, _ in C} | {f"{n}.{k}": L[J[0]].split()[0] for n, L, _ in C for k, J in enumerate(paath.tukde(L, paath.jodi(K.ROOT, i, n)), 1)}
    elif l.strip():
        n, r = l.split("|", 1); q = (r.split("|") + [""] * 3)[:4]
        assert "—" not in l and l.count("|") <= 4, l[:60]
        g = G[n.strip()].replace("|", "¦")  # v122: छंद "||" से शुरू हो तो खंभा अलगाव न बने
        q[1] = "; ".join(w.strip() for w in q[1].split(";")); D[i].append(f"#{n.strip()}:{g}|" + "|".join(q).rstrip("|"))
for i, L in D.items():
    r = paath.ROW[i]; N = [l[1:].split(":")[0] for l in L]; assert len(N) == len(set(N)) and not ({n.split(".")[0] for n in N if "." in n} & set(N)), f"{i}: एक ही छंद पर दो अर्थ"
    F = K.ROOT / f"data/kosh/bhav/{i}.txt"; H = {l[1:].split(":")[0]: l for l in F.read_text(encoding="utf-8").splitlines() if re.match(r"#\d", l)} if F.exists() else {}  # पहले से लिखा हुआ मिटे नहीं (किस्तों में लिख सकें)
    T = {n.split(".")[0] for n in N if "." in n}; H = {n: l for n, l in H.items() if n not in N and n not in T and not ("." in n and n.split(".")[0] in N)}
    L = sorted([*L, *H.values()], key=lambda l: [int(x) for x in l[1:].split(":")[0].split(".")])
    (K.ROOT / f"data/kosh/bhav/{i}.txt").write_text(f"# {r['t']} · {r['p']}\n" + "\n".join(L) + "\n", encoding="utf-8")
print(len(D), "रचनाएँ", sum(map(len, D.values())), "छंद", *D)
