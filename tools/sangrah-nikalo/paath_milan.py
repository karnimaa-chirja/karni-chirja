"""v73 — आयात की स्वतंत्र जाँच: Word फ़ाइल की हर पंक्ति, उसी क्रम में, data/kosh/paath/ या पुरानी रचना (data/sangrah) में है?

  python3 -I tools/sangrah-nikalo/paath_milan.py <खुली हुई ZIP का फ़ोल्डर>

paath_lao.py का कोई कोड यहाँ नहीं लिया गया: Word का XML यहाँ दूसरे तरीके से (सिर्फ़ w:t) पढ़ा जाता है, ताकि उसकी गलती यहाँ पकड़ी जाए.
जो पंक्ति न मिले उसका कारण नियम-फ़ाइल में होना चाहिए; "बिना कारण" 0 न हो तो यह फेल है."""
import collections, glob, html, json, re, sys, unicodedata, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
nz = lambda s: re.sub(r"[\s\u200b-\u200f\u202a-\u202e\ufeff\ufffc]+", "", unicodedata.normalize("NFC", s))
FON = re.compile(r"(?:\+?(?:91|९१)[\s-]?|0)?[6-9६-९][0-9०-९]{4}[\s-]?[0-9०-९]{5}|[\w.+-]+@[\w-]+\.[\w.]+")


def docx_lines(f):
    """[(रूप, पंक्ति)] — शीर्षक, नाम, तारीख़ और अपने-आप बनी विषय-सूची छोड़कर; 'स्रोत की जानकारी' से पहले तक"""
    root = ET.fromstring(zipfile.ZipFile(f).read("word/document.xml")); out = []; src = ""
    for p in root.iter(W + "p"):
        st = p.find(f"{W}pPr/{W}pStyle"); st = st.get(W + "val") if st is not None else ""; s = ""
        for x in p.iter():
            if x.tag == W + "t": s += x.text or ""
            elif x.tag == W + "br": s += "\n"
            elif x.tag == W + "tab": s += " "
            elif x.tag == W + "noBreakHyphen": s += "-"
        out.append((st, s))
    k = max((i for i, (_, s) in enumerate(out) if s.strip() == "स्रोत की जानकारी"), default=len(out))
    m = re.search(r"https://charans\.org/\S*", " ".join(s for _, s in out[k:])); u = m[0] if m else ""
    out = [x for i, x in enumerate(out) if not (x[1].strip() == "विषय-सूची" and x[0].startswith("Heading") and i + 1 < len(out) and out[i + 1][0] == "VishaySuchi")]
    k = max((i for i, (_, s) in enumerate(out) if s.strip() == "स्रोत की जानकारी"), default=len(out))
    return u, [(st, l) for st, s in out[:k] if st not in ("Title", "Byline", "VishaySuchi") for l in s.split("\n") if nz(l)]


def json_lines(P):
    o = []; tx = lambda h: [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in h.split("<br>")]
    for b in P:
        for h in ([b["x"]] if "x" in b else []) + b.get("l", []) + [q[2] for q in b.get("u", [])] + [c[0] for r in b.get("t", []) for c in r]: o += [l for l in tx(h) if nz(l)]
    return o


EMO = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d☆★]")
ay = lambda s: re.sub(r"[^\u0900-\u0963\u0970-\u097f\u0a80-\u0aefA-Za-z]", "", nz(EMO.sub("", s)))  # सिर्फ़ अक्षर: अंक, विराम, सजावट छोड़कर


def purani():
    """charans.org पता → उसकी पुरानी रचना के पेज का सारा पाठ (मूल + अर्थ)"""
    M = collections.defaultdict(str)
    for f in (REPO / "data/sangrah/rachna").glob("*/*.json"):
        r = json.loads(f.read_text(encoding="utf-8")); g = REPO / "data/sangrah/arth" / f.parent.name / f.name; A = json.loads(g.read_text(encoding="utf-8"))["p"] if g.exists() else []
        s = "\n".join([r["शीर्षक"], r.get("उपशीर्षक", ""), *(k.get("t", "") for k in r["खंड"]), *(l for k in r["खंड"] for x in k["p"] for l in ([x["s"]] if "s" in x else x.get("l") or [c for q in x["tb"] for c in q])), *json_lines([b for _, _, b in A])])
        for u, _ in r["स्रोत"]: M[u.split("#")[0]] += "\n" + s
    return M


if __name__ == "__main__":
    root = Path(sys.argv[1]); N = json.loads((REPO / "data/kosh/paath-niyam.json").read_text(encoding="utf-8"))
    u2i = {r["u"]: r["id"] for r in json.loads((REPO / "data/kosh/charans-org.json").read_text(encoding="utf-8"))["rows"]}
    c = collections.Counter(); bad = []; n = 0; PU = purani()
    for f in sorted(glob.glob(str(root / "**/*.docx"), recursive=True)):
        if "/00_START_HERE/" in f or "_var_Ganv" in f: continue
        u, D = docx_lines(f); i = u2i.get(u); k = str(i)
        if i is None or k in N["छोड़ी_पोस्ट"] or k in N["और_पेज"]: c["पूरी पोस्ट नियम से छूटी"] += 1; continue
        if not (REPO / f"data/kosh/paath/{i}.json").exists():  # पुरानी रचना: पाठ और अर्थ /sahitya/ के पेज पर
            assert u in PU, u; T = {nz(EMO.sub("", l)) for l in PU[u].split("\n")}; Y = ay(PU[u]); cl = [nz(a) for a in N["छोड़ी_पंक्ति"].get(k, [])]; n += 1; c["पुरानी रचनाओं की पोस्ट"] += 1
            for st, l in D:
                z = nz(l); c["पंक्तियाँ"] += 1; c["अक्षर"] += len(z)
                if nz(EMO.sub("", l)) in T: c["अक्षरशः मिली"] += 1
                elif re.fullmatch(r"\[(चित्र|वीडियो[^:\]]*):.*\]", l.strip()): c["चित्र/वीडियो की जगह"] += 1
                elif ay(l) in Y: c["अक्षर मिले, विराम/अंक मूल पाठ वाले"] += 1
                elif FON.search(l) and ay(FON.sub("", l))[:12] in Y: c["नंबर/ईमेल कटा"] += 1
                else: bad.append((i, st, l[:90], "पुरानी रचना"))
            continue
        J = [nz(l) for l in json_lines(json.loads((REPO / f"data/kosh/paath/{i}.json").read_text(encoding="utf-8"))["p"])]; j = 0; n += 1
        cl = [nz(a) for a in N["छोड़ी_पंक्ति"].get(k, [])]; ka = [nz(a) for a in N["काटी_बात"].get(k, [])]; sb = k in N["सूची_बदली"]
        for st, l in D:
            z = nz(l); c["पंक्तियाँ"] += 1; c["अक्षर"] += len(z)
            if j < len(J) and J[j] == z: j += 1; c["अक्षरशः मिली"] += 1; continue
            if j + 1 < len(J) and J[j] + J[j + 1] == z: j += 2; c["बीच में चित्र, इसलिए दो पंक्तियाँ"] += 1; continue
            if re.fullmatch(r"\[(चित्र|वीडियो[^:\]]*):.*\]", l.strip()): c["चित्र/वीडियो की जगह"] += 1; continue
            if any(z.startswith(a[:-1]) if a.endswith("…") else z == a for a in cl): c["नियम से छूटी पंक्ति"] += 1; continue
            if any(a in z for a in ka):
                for a in ka: z = z.replace(a, "")
                if J[j] == z: j += 1; c["वाक्य का हिस्सा कटा"] += 1; continue
            if FON.search(l):
                y = J[j] if j < len(J) else ""; it = iter(z)
                if y and all(q in it for q in y) and len(z) - len(y) <= sum(len(nz(m[0])) for m in FON.finditer(l)) + 24: j += 1; c["नंबर/ईमेल कटा"] += 1; continue
                if len(nz(FON.sub("", l))) < 40: c["सिर्फ़ नंबर/ईमेल वाली पंक्ति"] += 1; continue
            if sb and j < len(J) and z not in J[j:j + 1]: c["अधूरी सूची की पंक्ति"] += 1; continue
            bad.append((i, st, l[:90], J[j][:40] if j < len(J) else "—"))
        if j != len(J): bad.append((i, "JSON में ज़्यादा", J[j][:80], ""))
    print(n, "दस्तावेज़", dict(c)); print("बिना कारण:", len(bad))
    for b in bad[:40]: print("  ✗", *b, sep=" | ")
    sys.exit(bool(bad))
