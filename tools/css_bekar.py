#!/usr/bin/env python3
"""v176: CSS का वज़न हद पार करे तो: वे नियम ढूँढता और हटाता है जिनकी class न किसी बने पेज में है, न app.js आदि में.
  python3 tools/css_bekar.py <public>        सूची · … <public> hatao   src/app.css और src/jharokha.css से हटाओ
सिर्फ़ वही नियम हटता है जिसका हर selector बेकार हो; बाद में पूरी जाँच (kist.py pakka) ज़रूरी"""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; P = Path(sys.argv[1]); H = set()
for f in P.rglob("*.html"):
    for x in re.findall(r'class="([^"]*)"|class=([\w-]+)', f.read_text()): H.update((x[0] or x[1]).split())
J = "".join(f.read_text() for f in [*P.glob("*.js"), *(R / "src").glob("*.js")])
W = set(re.findall(r"[A-Za-z_][\w-]*", J)); PRE = {x for x in re.findall(r"([A-Za-z][\w-]*-)[\"'`$]", J)}  # "mph-"+… जैसे जोड़े हुए नाम
bekar = lambda c: c not in H and c not in W and not any(c.startswith(p) for p in PRE)
n = b = 0; G = set()
for f in ("app.css", "jharokha.css"):
    s = (R / "src" / f).read_text()
    def ek(m):
        global n, b
        sel = m[1]
        if sel.lstrip().startswith("@") or "/*" in sel: return m[0]
        # खाली/कोष्ठक के भीतर के अल्पविराम पर न टूटे
        L = re.split(r",(?![^(\[]*[)\]])", sel); ok = [x for x in L if not any(bekar(c) for c in re.findall(r"\.([A-Za-z_][\w-]*)", re.sub(r":(not|is|where)\([^)]*\)", "", x)))]
        if len(ok) == len(L): return m[0]
        G.update(c for x in L for c in re.findall(r"\.([A-Za-z_][\w-]*)", x) if bekar(c)); t = ",".join(ok) + "{" + m[2] + "}" if ok else ""; n += 1; b += len(m[0]) - len(t); return t
    s2 = re.sub(r"([^{}]+)\{([^{}]*)\}", ek, s)
    if "hatao" in sys.argv: (R / "src" / f).write_text(s2)
print(n, "नियम,", b, "अक्षर; class:", " ".join(sorted(G)))
