#!/usr/bin/env python3
"""औज़ारों की सूची (v118): docs/AUZAR.md के आख़िर की पूरी सूची अपने-आप बनाता है, ताकि कोई औज़ार किसी खाते से छिपा न रहे.
  python3 tools/auzar.py            → सूची ताज़ा करो (नया औज़ार बनाने के बाद)
  python3 tools/auzar.py <शब्द>     → किस औज़ार में यह बात है (जैसे: मिलान, वीडियो, तस्वीर)"""
import ast, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; F = R / "docs/AUZAR.md"; NISHAN = "<!-- यहाँ से नीचे अपने-आप: python3 tools/auzar.py -->"
KHANE = [("मुख्य औज़ार", "tools/*.py"), ("ग्रंथ के पन्नों से पाठ", "docs/dingal-granth/auzar/*.py"), ("संग्रह की Word फ़ाइलों से पाठ", "tools/sangrah-nikalo/*.py"), ("साथ-साथ पाठ का समय", "tools/saath-samay/*.py"), ("एक बार के, नमूने के लिए", "tools/purane/*.py")]


def kya(f):
    s = f.read_text(encoding="utf-8")
    try: d = ast.get_docstring(ast.parse(s))
    except SyntaxError: d = None
    d = d or next((l.lstrip("# ") for l in s.splitlines()[:8] if l.startswith("#") and not l.startswith("#!")), "")
    return re.sub(r"\s+", " ", d.strip().split("\n")[0]).replace("|", "/")[:230]


def suchi():
    import warnings; warnings.simplefilter("ignore"); return [(t, [(str(f.relative_to(R)), kya(f)) for f in sorted(R.glob(g))]) for t, g in KHANE]


if __name__ == "__main__":
    S = suchi()
    if len(sys.argv) > 1: [print(f"{a}: {b}") for _, L in S for a, b in L if sys.argv[1] in a + b + (R / a).read_text(encoding="utf-8")[:1500]]
    else:
        o = [NISHAN, "", "## 9. हर औज़ार की पूरी सूची", ""]
        for t, L in S: o += [f"### {t}", ""] + [f"- `{a}`: {b or '(विवरण फ़ाइल के भीतर)'}" for a, b in L] + [""]
        F.write_text(F.read_text(encoding="utf-8").split(NISHAN)[0].rstrip() + "\n\n" + "\n".join(o), encoding="utf-8"); print(sum(len(L) for _, L in S), "औज़ार")
