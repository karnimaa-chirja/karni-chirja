#!/usr/bin/env python3
"""v114 — charans.org का आज का पाठ हमारे डेटा से मिलाओ (GitHub Action से चलता है; .github/workflows/samagam.yml).
नतीजा data/kosh/milan/post.csv: सिर्फ़ पोस्ट का नंबर और गिनती. पाठ, नाम या पंक्ति न सहेजता है, न छापता है (फ़ोन नंबर हो सकते हैं)."""
import collections, csv, html, json, re, time, unicodedata, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parent.parent; A = "https://charans.org/wp-json/wp/v2/"


def lao(u, n=4):
    for i in range(n):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "karni-chirja.web.app milan"}), timeout=90) as r: return r.read()
        except Exception as x:
            print("  …", type(x).__name__, getattr(x, "code", "")); time.sleep(8 * (i + 1))


def nz(s):
    """सिर्फ़ अक्षर: बिंदी, ळ/ल, खाली जगह और चिह्न का फ़र्क नहीं गिनते"""
    s = unicodedata.normalize("NFD", s).replace("\u093c", "").replace("ळ", "ल").replace("\u0933", "ल").replace("ँ", "ं")
    return "".join(c for c in s.lower() if unicodedata.category(c)[0] in "LMN")


def panktiyan(h):
    h = re.sub(r"(?s)<(script|style|noscript).*?</\1>", "", h)
    h = re.sub(r"(?i)<br\s*/?>|</(p|li|td|th|h\d|div|blockquote|figcaption|tr)>", "\n", h)
    for l in html.unescape(re.sub(r"<[^>]+>", "", h)).split("\n"):
        if l.strip(): yield " ".join(l.split())


def shabd(o):
    if isinstance(o, str): yield re.sub(r"<[^>]+>", "", o)
    elif isinstance(o, (list, dict)):
        for x in (o.values() if isinstance(o, dict) else o): yield from shabd(x)


def fail(f): return nz(html.unescape("".join(shabd(json.loads(f.read_text(encoding="utf-8"))))))


def milao():
    sab = "\n".join(fail(f) for f in sorted((R / "data").rglob("*.json")) if "gherav" not in f.parts and f.name != "charans-org.json")
    apna = {f.stem: fail(f) for f in (R / "data/kosh/paath").glob("*.json")}; print("हमारा पाठ", len(sab), "अक्षर")
    G, T = [], collections.Counter()
    for kism in ("posts", "pages"):
        for n in range(1, 60):
            b = lao(f"{A}{kism}?per_page=50&page={n}&_fields=id,content", 4 if n == 1 else 2)
            if not b: break
            J = json.loads(b)
            for p in J:
                i = str(p["id"]); me = apna.get(i, ""); L = [l for l in panktiyan(p["content"]["rendered"]) if len(nz(l)) > 3]; m = 0; K = collections.Counter(); JG = []
                for j, l in enumerate(L, 1):
                    z = nz(l)
                    if z in me or z in sab: continue
                    t = [x for x in (nz(x) for x in re.split(r"[।॥|,;.:–—-]+", l)) if len(x) > 3]  # हमारे यहाँ टुकड़ों में हो सकती है
                    if not t or not all(x in me or x in sab for x in t):
                        m += 1; JG.append(j); K["फ़ोन/ईमेल" if re.search(r"(?:[\d०-९][\s-]?){10}|@|(?i:whats|mobile|contact)|मोबाइल|मोबाईल|संपर्क|सम्पर्क|फोन", l) else "अंग्रेज़ी" if not re.search(r"[\u0900-\u0aff]", l) else "पाठ"] += 1
                T.update({"पोस्ट": 1, "पंक्ति": len(L), "नहीं मिली": m})
                if m or not L: G.append([i, len(L), m, len(re.findall(r"<img", p["content"]["rendered"])), int(bool(me)), " ".join(f"{k}:{v}" for k, v in K.items()), " ".join(map(str, JG[:30]))])
            print(kism, n, dict(T), flush=True); time.sleep(2)
            if len(J) < 50: break
    d = R / "data/kosh/milan"; d.mkdir(exist_ok=True)
    with open(d / "post.csv", "w", encoding="utf-8", newline="") as w: csv.writer(w).writerows([["id", "पंक्तियाँ", "नहीं मिलीं", "चित्र", "कोश-पेज", "किस्म", "कौन-सी पंक्ति"]] + G)
    (d / "kul.json").write_text(json.dumps(T, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__": milao()
