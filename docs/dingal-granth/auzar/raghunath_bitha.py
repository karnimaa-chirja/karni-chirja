#!/usr/bin/env python3
"""रघुनाथ रूपक: मसौदे (raghunath_saf.py) में पन्नों से मिलाया मूल पाठ बिठाओ और बची छपाई-भूलें ठीक करो.
  python3 raghunath_bitha.py <मसौदा.txt> <मूल.txt: हर छंद एक पंक्ति> <path/raghunath-rupak-N.txt> ["पुराना=>नया" …]"""
import re, sys
a, m, o, *S = sys.argv[1:]; M = [l for l in open(m, encoding="utf-8").read().split("\n") if l.strip()]; it = iter(M); L = []
for l in open(a, encoding="utf-8").read().split("\n"):
    if l.startswith("*|"): l = "*|" + next(it)
    if l[:1] in "=~": l = l.replace("दोप", "दोष").replace("छद", "छंद")
    L.append(l)
assert next(it, None) is None, "मूल की पंक्तियाँ ज़्यादा हैं"
t = "\n".join(L)
for s in S: x, y = s.split("=>"); assert x in t, f"नहीं मिला: {x}"; t = t.replace(x, y)
open(o, "w", encoding="utf-8").write(t); print(len(M), "छंद बैठे;", "बचे {?}:", t.count("{?}"), [l[:60] for l in t.split("\n") if "{?}" in l], "दोप" in t)
