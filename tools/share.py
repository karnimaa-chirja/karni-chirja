"""v158: शेयर की बात (data/share.txt) और शेयर की जाँच. नियम docs/share-prompt.md; संदेश और फ़ोटो src/share.js बनाता है."""
import html, json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; _X = {}
def _n(s): return re.sub(r"[^\u0900-\u097f]", "", re.sub(r"<sup>.*?</sup>|\[\^?\d+\]|\\n", "", s))
def granth(base, d):
    """ग्रंथ के पते से data-sx; पंक्ति ग्रंथ के अपने पाठ में न मिले तो build रुके"""
    if not _X:
        for l in (R / "data/share.txt").read_text(encoding="utf-8").splitlines():
            if l.strip() and l[0] != "#": k, b, p = l.split("|"); _X[k] = (b, [x.strip() for x in p.split("¦") if x.strip()])
    x = _X.get(base.replace("/sahitya/", "").strip("/"))
    if not x: return ""
    T = _n(json.dumps(d, ensure_ascii=False, default=lambda z: list(z) if isinstance(z, set) else str(z)))
    for p in x[1]: assert _n(p) in T, f"data/share.txt: {base} के पाठ में यह पंक्ति नहीं: {p}"
    return f' data-sx="{html.escape(x[0] + (chr(10) * 2 + chr(10).join(x[1]) if x[1] else ""), quote=True)}"'
def jaanch(OUT):
    """check_site: हर बड़े पेज के शेयर में बात हो; share.js में कोई किस्म अधूरी न हो"""
    bad = []; s = (R / "src/share.js").read_text(encoding="utf-8")
    for k in ("chirja", "chhand", "rachna", "arth", "kavi", "kalakar", "maa", "jagran", "home", "lekh"):
        if not re.search(rf'\b{k}: \["[^"]+", "[^"]+", "[^"]+"\]', s): bad.append(f"share.js: {k} का संदेश अधूरा")
    for f in (OUT / "sahitya").glob("*/*/index.html"):
        m = re.search(r'<div class="shr noprint" data-su="([^"]+)"[^>]*>', f.read_text(encoding="utf-8"))
        if m and "suno" not in m[1] and "data-sx" not in m[0]: bad.append(f"शेयर में बात नहीं: {m[1]} (data/share.txt या jhalak.txt में लिखो)")
    return bad[:6]
