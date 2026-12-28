#!/usr/bin/env python3
"""v114 — एक फ़ाइल में लिखी कई रचनाओं के अर्थ (=== पोस्ट, फिर "छंद|भावार्थ|शब्द|विचार|प्रसंग") को data/kosh/bhav/ में बाँटता है; पहरा अपने-आप लगता है.
python3 tools/kosh_kist.py <फ़ाइल>"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kosh, paath, kosh_arth as K
paath.load(K.ROOT, kosh.LOC); i = None; D = {}
for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if l.startswith("==="): i = int(l.split()[1]); D[i] = []; G = {n: L[0].split()[0] for n, L, _ in K.chhand(i)}
    elif l.strip():
        n, r = l.split("|", 1); q = (r.split("|") + [""] * 3)[:4]
        assert "—" not in l and l.count("|") <= 4, l[:60]
        q[1] = "; ".join(w.strip() for w in q[1].split(";")); D[i].append(f"#{n}:{G[int(n)]}|" + "|".join(q).rstrip("|"))
for i, L in D.items():
    r = paath.ROW[i]; (K.ROOT / f"data/kosh/bhav/{i}.txt").write_text(f"# {r['t']} · {r['p']}\n" + "\n".join(L) + "\n", encoding="utf-8")
print(len(D), "रचनाएँ", sum(map(len, D.values())), "छंद", *D)
