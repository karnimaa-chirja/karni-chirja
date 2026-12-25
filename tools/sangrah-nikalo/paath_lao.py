"""v73 — संग्रह की हर Word फ़ाइल का पूरा पाठ, अर्थ समेत, साइट के डेटा में.

  python3 -I tools/sangrah-nikalo/paath_lao.py <खुली हुई ZIP का फ़ोल्डर>

बनाता है: data/kosh/paath/<पोस्ट>.json (पाठ) और repo के बाहर <फ़ोल्डर>/../chitra.json (किस चित्र की ज़रूरत है).
नियम (क्या नहीं लगता और क्यों): data/kosh/paath-niyam.json. ZIP और Word फ़ाइलें इस repo में कभी नहीं.
पाठ का एक अक्षर नहीं बदलता; सिर्फ़ फ़ोन नंबर/ईमेल हटते हैं (bina_number) और नियम-फ़ाइल में लिखी पंक्तियाँ. मिलान: paath_milan.py

एक पोस्ट: {"id", "p": [खंड]}. खंड:
  {"h": 1-4, "x": html}            शीर्षक          {"x": html}                अनुच्छेद
  {"l": [html, …]}                 पंक्तियाँ (पद्य, या पद्य के साथ अर्थ)
  {"u": [[चिह्न, स्तर, html], …]}  सूची            {"t": [[[html, चौड़ाई, ऊँचाई], …], …], "hd": 1}  तालिका
  {"i": [नाम, चौ, ऊँ, विवरण], "x"?: नीचे की पंक्ति}  चित्र   {"y": वीडियो}   {"hr": 1}
  साथ में: "c": 1 बीच में, "r": 1 दाएँ, "q": 1 उद्धरण, "in": 1 अंदर खिसका
html में सिर्फ़ b i u sup sub a br img. a का पता "k:<पोस्ट>" (हमारा पेज), "c:/पता/" (हमारा पेज, पते से) या http(s) (बाहर, नियम-फ़ाइल की छूट से)."""
import collections, glob, hashlib, html, json, os, re, subprocess, sys, unicodedata, zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse, parse_qs
from lxml import etree

REPO = Path(__file__).resolve().parents[2]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R_ = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
SRC = "https://charans.org"
OBJ = "\ufffc"
e = lambda s: html.escape(s, quote=False)
UNK = collections.Counter()


# ---------- Word पढ़ना ----------
def on(rp, t):
    x = rp.find(W + t) if rp is not None else None
    return x is not None and x.get(W + "val") not in ("0", "false", "none")


def runs(par, z, rel):
    """[(पाठ, रूप, लिंक)], [(चित्र की फ़ाइल, hash, विवरण)]"""
    T, im = [], []
    def run(r, link=None):
        rp = r.find(W + "rPr"); f = "".join(t for t in "biu" if on(rp, t))
        va = rp.find(W + "vertAlign") if rp is not None else None
        if va is not None: f += {"superscript": "^", "subscript": "_"}.get(va.get(W + "val"), "")
        s = ""
        for x in r:
            if x.tag == W + "t": s += x.text or ""
            elif x.tag == W + "br": s += "\n"
            elif x.tag == W + "tab": s += "\t"
            elif x.tag == W + "noBreakHyphen": s += "-"
            elif x.tag == W + "drawing":
                n = "word/" + rel[x.find(".//" + A + "blip").get(R_ + "embed")][0]; dp = x.find(".//" + WP + "docPr")
                im.append((n, hashlib.md5(z.read(n)).hexdigest(), dp.get("descr") or "")); s += OBJ
            elif x.tag not in (W + "rPr", W + "lastRenderedPageBreak"): UNK[x.tag] += 1
        if s: T.append((s, f.replace("u", "") if link else f, link))
    for c in par:
        if c.tag == W + "r": run(c)
        elif c.tag == W + "hyperlink":
            i = c.get(R_ + "id"); l = rel[i][0] if i else "#" + (c.get(W + "anchor") or "")
            for r in c.iter(W + "r"): run(r, l)
        elif c.tag not in (W + "pPr", W + "bookmarkStart", W + "bookmarkEnd", W + "proofErr"): UNK[c.tag] += 1
    return T, im


def padho(p):
    """एक docx → (खंडों की सूची, स्रोत की जानकारी)"""
    z = zipfile.ZipFile(p); rel = {r.get("Id"): (r.get("Target"), r.get("TargetMode")) for r in etree.fromstring(z.read("word/_rels/document.xml.rels"))}
    NM = {}
    if "word/numbering.xml" in z.namelist():
        n = etree.fromstring(z.read("word/numbering.xml"))
        ab = {a.get(W + "abstractNumId"): {l.get(W + "ilvl"): (l.find(W + "numFmt").get(W + "val"), l.find(W + "lvlText").get(W + "val")) for l in a.findall(W + "lvl")} for a in n.findall(W + "abstractNum")}
        NM = {u.get(W + "numId"): ab[u.find(W + "abstractNumId").get(W + "val")] for u in n.findall(W + "num")}
    out, ct = [], collections.defaultdict(int)
    for b in etree.fromstring(z.read("word/document.xml")).find(W + "body"):
        if b.tag == W + "p":
            pp = b.find(W + "pPr"); g = lambda t: pp.find(W + t) if pp is not None else None
            st = g("pStyle"); x = dict(s=st.get(W + "val") if st is not None else "")
            x["r"], x["im"] = runs(b, z, rel)
            if g("jc") is not None: x["jc"] = g("jc").get(W + "val")
            if g("ind") is not None: x["in"] = 1
            if g("numPr") is not None:
                i, v = (g("numPr").find(W + t).get(W + "val") for t in ("numId", "ilvl")); f, tx = NM[i][v]
                for k in [k for k in ct if k[0] == i and int(k[1]) > int(v)]: del ct[k]
                ct[i, v] += 1; c = ct[i, v]
                x["num"] = ["•" if f == "bullet" and v == "0" else "–" if f == "bullet" else re.sub(r"%\d", str(c) if f == "decimal" else chr(96 + c), tx), int(v)]
            out.append(x)
        elif b.tag == W + "tbl":
            rows = []
            for tr in b.iter(W + "tr"):
                row = []
                for tc in tr.findall(W + "tc"):
                    pr = tc.find(W + "tcPr"); gs, vm = (pr.find(W + t) if pr is not None else None for t in ("gridSpan", "vMerge"))
                    T, I = [], []
                    for q in tc.findall(W + "p"):
                        t, im = runs(q, z, rel); T += ([("\n", "", None)] if T else []) + t; I += im
                    row.append(dict(r=T, im=I, cs=int(gs.get(W + "val")) if gs is not None else 1, vm=None if vm is None else vm.get(W + "val") or "cont"))
                h = tr.find(W + "trPr"); rows.append((h is not None and h.find(W + "tblHeader") is not None, row))
            out.append(dict(s="TABLE", rows=rows))
        elif b.tag != W + "sectPr": UNK[b.tag] += 1
    k = [i for i, x in enumerate(out) if x["s"] != "TABLE" and "".join(t for t, _, _ in x["r"]).strip() == "स्रोत की जानकारी"]
    cut = k[-1] if k else len(out); src = {}
    for x in out[cut:]:
        for _, r in x.get("rows", []):
            c = ["".join(t for t, _, _ in q["r"]) for q in r]
            if len(c) > 1: src[c[0]] = " ".join(c[1:])
    return out[:cut], src


# ---------- फ़ोन नंबर और ईमेल ----------
_N = r"(?:\+?(?:91|९१)[\s-]?|0)?[6-9६-९][0-9०-९]{4}[\s-]?[0-9०-९]{5}(?![0-9०-९])"
_M = r"[\w.+-]+@[\w-]+\.[\w.]*\w"
_L = r"(?:कानाबाती|संपर्क(?:\s*सूत्र)?|मो(?:बाइल)?(?:\s*(?:नं|नंबर|न))?|મો(?:બાઇલ)?(?:\s*નંબર)?|फोन|फ़ोन|दूरभाष|ई-?मेल|e-?mail|email|phone|वॉट्सऐप|व्हाट्सएप)"
NUM = re.compile(r"(?<![0-9०-९])" + _N)
MAIL = re.compile(_M)
_X = f"(?:{_N}|{_M})"
AKELA = re.compile(rf"^[\s(]*(?:{_L}\s*[.:–—-]*\s*)*{_X}(?:\s*[,/]\s*(?:{_L}\s*[.:–—-]*\s*)?{_X})*[\s.)]*$", re.I)  # पंक्ति में सिर्फ़ संपर्क है
BEECH = re.compile(rf"\s*[(]\s*(?:{_L}\s*[.:–—-]*\s*)*{_X}\s*[)]|(?:\s*[,–—-]\s*|\s+)?(?:{_L}\s*[.:–—-]*\s*)*(?<![0-9०-९]){_X}(?:\s*,\s*(?:{_L}\s*[.:–—-]*\s*)*{_X})*", re.I)


def bina_number(s):
    """पंक्ति से फ़ोन नंबर और ईमेल हटाना; पंक्ति में और कुछ न हो तो None"""
    if not (NUM.search(s) or MAIL.search(s)): return s
    if AKELA.match(s): return None
    return BEECH.sub("", s).rstrip()


# ---------- साइट के रूप में ----------
class Bana:
    def __init__(s, root, niyam, u2i, p2i, imgs):
        s.root, s.nm, s.u2i, s.p2i, s.imgs = root, niyam, u2i, p2i, imgs
        s.chhuta = collections.defaultdict(list); s.need = {}; s.links = collections.Counter()
        s.bahar = tuple(niyam["बाहर_रहे"]); s.chh = set(niyam["छोड़े_चित्र"])

    def href(s, l, path):
        """docx का लिंक → हमारा पता, बाहर का पता, या None (सादे अक्षर); वीडियो हो तो ('y', id)"""
        if l.startswith(("#", "mailto")): return None
        if not l.startswith("http"):
            p = os.path.normpath(os.path.join(os.path.dirname(path), unquote(l.split("#")[0]))); i = s.p2i.get(unicodedata.normalize("NFC", p))
            s.links["docx" if i else "फ़ाइल"] += 1; return f"k:{i}" if i else None
        u = urlparse(l); n = u.netloc.replace("www.", "")
        if n in ("youtube.com", "youtu.be"):
            v = parse_qs(u.query).get("v", [None])[0] or (u.path.strip("/") if n == "youtu.be" else None); s.links["वीडियो" if v else "चैनल"] += 1
            return ("y", re.split(r"[&?]", v)[0]) if v else None
        if n == "charans.org": s.links["charans"] += 1; return "c:" + unquote(u.path) if "wp-content" not in u.path else None
        if n.endswith(s.bahar): s.links["बाहर"] += 1; return l
        s.links["सादा " + n] += 1; return None

    def chitra(s, im, i, path=""):
        """चित्र की प्रविष्टि; न लगने वाला हो तो None"""
        n, h, d = im
        if h in s.chh: s.chhuta["चित्र"].append((i, h, d)); return None
        s.need.setdefault(h, dict(f=[path, n], k=[]))["k"].append((i, d)); return h

    def tukde(s, T, path, V):
        """runs → पंक्तियाँ; हर पंक्ति [(पाठ, रूप, लिंक)]"""
        L = [[]]
        for t, f, l in T:
            a = s.href(l, path) if l else None
            if isinstance(a, tuple): V.append(a[1]); a = None
            for j, x in enumerate(t.split("\n")):
                if j: L.append([])
                if x: L[-1].append((x, f, a))
        return L

    def html(s, L):
        """एक पंक्ति के टुकड़े → html, बिना आगे-पीछे की खाली जगह; खाली हो तो "" """
        tx = "".join(t for t, _, _ in L); s2 = bina_number(tx)
        if s2 is None: s.chhuta["नंबर"].append(1); return ""
        if s2 != tx:  # नंबर कटा: उतनी जगह के अक्षर टुकड़ों से निकालो
            s.chhuta["नंबर"].append(1); keep = _rakho(tx, s2); q = 0; N = []
            for t, f, a in L: N.append(("".join(c for j, c in enumerate(t, q) if keep[j]), f, a)); q += len(t)
            L = N
        L = [[t, f, a] for t, f, a in L if t]
        while L and not L[0][0].lstrip(): L.pop(0)
        while L and not L[-1][0].rstrip(): L.pop()
        if not L: return ""
        L[0][0] = L[0][0].lstrip(); L[-1][0] = L[-1][0].rstrip(); M = []
        for t, f, a in L:
            if not t.strip(): f = "" if not M or M[-1][1] != f else f
            if M and M[-1][1:] == [f, a]: M[-1][0] += t
            else: M.append([t, f, a])
        o = ""
        for t, f, a in M:
            t = e(t.replace("\t", " "))
            for k, g in (("^", "sup"), ("_", "sub"), ("u", "u"), ("i", "i"), ("b", "b")):
                if k in f: t = f"<{g}>{t}</{g}>"
            o += f'<a href="{html.escape(a)}">{t}</a>' if a else t
        return o


def _rakho(a, b):
    """a से कुछ टुकड़े हटाकर b बना है; a के कौन-से अक्षर बचे"""
    import difflib
    k = [False] * len(a)
    for x, y, n in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
        for j in range(x, x + n): k[j] = True
    assert "".join(c for c, y in zip(a, k) if y) == b, (a, b)
    return k


PH = re.compile(r"^\[(चित्र|वीडियो(?: YouTube video player)?|बाहरी पन्ना): ?(.*)\]$")


def post(S, i, B, path):
    """एक दस्तावेज़ → खंड"""
    nm, P = S.nm, []
    cl = nm["छोड़ी_पंक्ति"].get(str(i), []); chh = lambda t: any(t.startswith(a[:-1]) if a.endswith("…") else t == a for a in cl); kaat = nm["काटी_बात"].get(str(i), []); suchi = nm["सूची_बदली"].get(str(i))
    pura = lambda x: "".join(t for t, _, _ in x["r"])
    if suchi:  # पन्नों वाली अधूरी सूची की जगह हमारी पूरी सूची का एक लिंक
        N, j = [], 0
        while j < len(B):
            if B[j].get("num") or B[j].get("in"):
                k = j
                while k < len(B) and (B[k].get("num") or B[k].get("in")): k += 1
                if any(pura(x).strip() == ">>" for x in B[j:k]):
                    S.chhuta["सूची"].append((i, k - j)); N.append(dict(s="KAD", url=suchi)); j = k; continue
            N.append(B[j]); j += 1
        B = N
    seen_n = 0
    for bi, x in enumerate(B):
        st = x["s"]
        if st.startswith("Heading") and pura(x).strip() == "विषय-सूची" and bi + 1 < len(B) and B[bi + 1]["s"] == "VishaySuchi": continue  # ZIP बनाने वाले की अपने-आप बनी सूची का शीर्षक
        if st in ("Title", "Byline", "VishaySuchi") or (st == "Normal" and not x["r"]): continue
        if st == "KAD":
            if P[-1:] and "a" in P[-1]: continue
            P.append({"a": x["url"]}); continue
        if st == "Nishan":
            seen_n += 1
            if seen_n > 1 and P: P.append({"hr": 1})
            continue
        if st == "TABLE":
            rows, V = [], []; up = {}
            for h, r in x["rows"]:
                row, c = [], 0
                for q in r:
                    if q["vm"] == "cont" and c in up: up[c][2] += 1; c += q["cs"]; continue
                    L = [S.html(l) for l in S.tukde(q["r"], path, V)]; t = "<br>".join(L)
                    while t.endswith("<br>"): t = t[:-4]
                    for im in q["im"]:
                        g = S.chitra(im, i, path); t = t.replace(OBJ, f'<img src="{g}">' if g else "", 1)
                    cell = [t, q["cs"], 1]; row.append(cell)
                    if q["vm"]: up[c] = cell
                    else: up.pop(c, None)
                    c += q["cs"]
                rows.append(row)
            z = next((j for j, k in enumerate(rows[0]) if chh(" ".join(re.sub("<[^>]+>", "", k[0]).split()))), None)  # सिर्फ़ नंबरों वाला खाना, जो अब खाली है
            if z is not None: assert all(r[z][0] in ("", "**") for r in rows[1:]), i; rows = [r[:z] + r[z + 1:] for r in rows]
            rows = [[(k if len(k) > 1 or k[1:] else k)[:1] if k[1] == k[2] == 1 else k for k in r] for r in rows]
            P.append({"t": rows, **({"hd": 1} if x["rows"][0][0] else {})}); P += [{"y": v} for v in V]; continue
        for a in kaat:
            s = pura(x); j = s.find(a)
            if j >= 0:
                q, N = 0, []
                for y, f, l in x["r"]: N.append(("".join(c for z, c in enumerate(y, q) if not j <= z < j + len(a)), f, l)); q += len(y)
                x["r"] = N; S.chhuta["कटा"].append((i, a))
        V, ims = [], iter(x["im"]); L = S.tukde(x["r"], path, V)
        fl = {**({"c": 1} if x.get("jc") == "center" else {"r": 1} if x.get("jc") == "right" else {}), **({"q": 1} if st == "Uddharan" else {}), **({"in": 1} if x.get("in") and not x.get("num") else {})}
        kaccha, buf = [], []  # kaccha: [("l", पंक्तियाँ) | ("i", चित्र) | ("y", वीडियो)]
        def nikas():
            nonlocal buf
            if buf: kaccha.append(("l", buf)); buf = []
        for l in L:
            t = "".join(a for a, _, _ in l).strip(); m = PH.match(t)
            if chh(" ".join(t.split())): S.chhuta["पंक्ति"].append((i, t)); continue
            if m and m[1] == "चित्र":
                nikas(); f = S.imgs.get(re.sub(r"-\d+x\d+(?=\.\w+$)", "", m[2].strip()))
                if f and f[1] not in S.chh: S.need.setdefault(f[1], dict(f=[f[0]], k=[]))["k"].append((i, m[2])); kaccha.append(("i", f[1]))
                else: S.chhuta["चित्र"].append((i, f and f[1], m[2]))
                continue
            if m and m[1].startswith("वीडियो"):
                nikas(); u = urlparse(m[2]); kaccha.append(("y", parse_qs(u.query)["v"][0])); continue
            assert not m, (i, t)
            if OBJ in t:  # चित्र पंक्ति के बीच में हो तो पाठ उसके पहले और बाद में
                cur = []
                for a, f, h in l:
                    for j, part in enumerate(a.split(OBJ)):
                        if j:
                            y = S.html(cur); cur = []
                            if y: buf.append(y)
                            nikas(); g = S.chitra(next(ims), i, path)
                            if g: kaccha.append(("i", g))
                        if part: cur.append((part, f, h))
                y = S.html(cur)
                if y: buf.append(y)
                continue
            y = S.html(l)
            if y: buf.append(y)
            elif not t: nikas()  # खाली पंक्ति = नया छंद
        nikas(); num = x.get("num")
        for k, v in kaccha:
            if k == "i":
                P.append({"i": v}); continue
            if k == "y": P.append({"y": v}); continue
            if st.startswith("Heading"): P.append({"h": int(st[-1]), "x": "<br>".join(v), **fl})
            elif st == "ChitraParichay" and P and "i" in P[-1] and "x" not in P[-1]: P[-1]["x"] = "<br>".join(v)
            elif num:
                it = [num[0], num[1], "<br>".join(v)]; num = ["", num[1]]
                if P and "u" in P[-1]: P[-1]["u"].append(it)
                else: P.append({"u": [it]})
            elif len(v) == 1 and st != "Kavya": P.append({"x": v[0], **fl})
            else: P.append({"l": v, **fl})
        P += [{"y": v} for v in dict.fromkeys(V)]
    while P and "hr" in P[-1]: P.pop()
    return P


def pdf_panne(S, i, root):
    """पोस्ट में लगी PDF पुस्तक के पन्ने (हाथ की छपी पुस्तक के स्कैन) चित्र बनकर"""
    d = root.parent / f"pdf-{i}"; d.mkdir(exist_ok=True); f = root / "12_IMAGES_AND_MEDIA/Downloads" / S.nm["pdf_पन्ने"][str(i)]
    if not any(d.iterdir()): subprocess.run(["pdfimages", "-j", str(f), str(d / "p")], check=True)
    o = []
    for g in sorted(d.iterdir()):
        h = hashlib.md5(g.read_bytes()).hexdigest(); S.need.setdefault(h, dict(f=[str(g)], k=[]))["k"].append((i, "पन्ना")); o.append({"i": h})
    return o


def main(root):
    root = Path(root).resolve(); nm = json.loads((REPO / "data/kosh/paath-niyam.json").read_text(encoding="utf-8"))
    R = json.loads((REPO / "data/kosh/charans-org.json").read_text(encoding="utf-8"))["rows"]; u2i = {r["u"]: r["id"] for r in R}
    files = [p for p in sorted(glob.glob(str(root / "**/*.docx"), recursive=True)) if "/00_START_HERE/" not in p and "_var_Ganv" not in p]
    IM = {}
    for f in glob.glob(str(root / "12_IMAGES_AND_MEDIA/Original_Images/**/*"), recursive=True):
        if os.path.isfile(f): IM.setdefault(os.path.basename(f), (f, hashlib.md5(open(f, "rb").read()).hexdigest()))
    D, p2i = {}, {}
    for f in files:
        B, src = padho(f); u = src["मूल पन्ना"].strip(); i = u2i.get(u); rp = unicodedata.normalize("NFC", os.path.relpath(f, root))
        if i is None: assert u.replace(SRC, "") in nm["छोड़े_पते"], u; continue
        assert i not in D, (i, f); D[i] = (B, os.path.relpath(f, root), src); p2i[rp] = i
    S = Bana(root, nm, u2i, p2i, IM); out = REPO / "data/kosh/paath"; out.mkdir(exist_ok=True); purane = set(out.glob("*.json")); n = ch = 0
    for i, (B, path, src) in sorted(D.items()):
        if str(i) in nm["छोड़ी_पोस्ट"] or str(i) in nm["और_पेज"]: continue
        P = post(S, i, B, path); P += pdf_panne(S, i, root) if str(i) in nm["pdf_पन्ने"] else []; f = out / f"{i}.json"; J = {"id": i, "भेजा": (src.get("लेखक (साइट के अनुसार)") or "").strip(), "p": P}
        f.write_text(json.dumps(J, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); purane.discard(f); n += 1; ch += f.stat().st_size
    for x in nm["और_चित्र"]: S.need.setdefault(IM[x][1], dict(f=[IM[x][0]], k=[]))["k"].append((0, x))
    for f in purane: f.unlink()
    (root.parent / "chitra.json").write_text(json.dumps({"चाहिए": S.need, "छोड़े": S.chhuta["चित्र"]}, ensure_ascii=False), encoding="utf-8")
    print(f"{n} पोस्ट, {ch / 1e6:.1f} MB; चित्र {len(S.need)}; अनजान टैग {dict(UNK)}; लिंक {dict(S.links)}")
    print({k: len(v) for k, v in S.chhuta.items()})


if __name__ == "__main__": main(sys.argv[1])
