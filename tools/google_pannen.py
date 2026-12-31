"""v202: Google के लिए बने हुए हर पेज की कमी अपने-आप भरना (build.py आख़िर में चलाता है, sitemap से पहले).
जो नया पेज जुड़े वह भी अपने-आप आ जाए, हाथ से कुछ नहीं. सिर्फ़ वही लिखता है जो पेज पर सचमुच दिखता है:
1. जिस पेज पर schema.org नहीं → सूची वाले पेज पर CollectionPage + ItemList, कवि के पेज पर ProfilePage, पाठ पर CreativeWork; साथ में BreadcrumbList
2. विवरण 70 अक्षर से छोटा → उसी पेज के अपने पाठ से पूरा
पेज पर दिखने वाला एक शब्द भी नहीं बदलता. अलग से: python3 tools/google_pannen.py → सिर्फ़ गिनती"""
import html, json, re, sys
from pathlib import Path
SITE = "https://karni-chirja.web.app"
NAAM = {"sahitya": "साहित्य", "kosh": "ज्ञान-कोश", "samaj": "हमारी धरोहर", "mata": "माँ का गुणगान", "kalakar": "कलाकार", "vishay": "विषय", "chirja": "चिरजाएँ", "suno": "साहित्य सुनिए", "kavi": "कवि"}
saaf = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
def h1(h): m = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S); return saaf(m[1]) if m else ""
def bharo(OUT, likho=True):
    n = {"schema": 0, "विवरण": 0}; H1 = {}
    def naam(u):
        if u not in H1: f = OUT / u.strip("/") / "index.html"; H1[u] = h1(f.read_text(encoding="utf-8")) if f.exists() else ""
        return H1[u]
    for f in sorted(OUT.glob("**/index.html")):
        h = f.read_text(encoding="utf-8"); sir = h[:h.find("</head>")]
        if 'content="noindex' in sir or "</head>" not in h: continue
        u = "/" + "/".join(f.relative_to(OUT).parts[:-1]) + "/" if f.parent != OUT else "/"; h0 = h; t = h1(h)
        m = re.search(r'<meta name="description" content="([^"]*)"', sir); d = html.unescape(m[1]) if m else ""
        if m and len(d) < 70:
            app = h[h.find('id="app"'):]; app = re.sub(r"<(script|style|header|footer|nav|button|svg|details)\b.*?</\1>", " ", app, flags=re.S)
            P = [x for x in (saaf(y) for y in re.findall(r'<(?:p|b|h2|h3|span class="t")[^>]*>(.*?)</(?:p|b|h2|h3|span)>', app, re.S)) if len(x) > 8 and x not in d and x != t]; P = list(dict.fromkeys(P)); d2 = d
            for x in P:
                if len(d2) > 130: break
                d2 += " · " + x[:90]
            if len(d2) > len(d) + 10: d2 = d2[:170].rsplit(" ", 1)[0] if len(d2) > 170 else d2; h = h.replace(m[0], f'<meta name="description" content="{html.escape(d2)}"', 1); d = d2; n["विवरण"] += 1
        if "ld+json" not in h and t and u != "/":
            p = u.strip("/").split("/"); K = [("मुख्य", "/")]
            for i in range(1, len(p)):
                v = "/" + "/".join(p[:i]) + "/"; s = naam(v) or ""
                if s: K.append((s if i > 1 else NAAM.get(p[0], s), v))
            K.append((t, u)); A = []
            for a, b in re.findall(r'<a [^>]*href="(/[\w\-/]+/)"[^>]*>(.*?)</a>', h[h.find('id="app"'):], re.S):
                w = re.search(r"<b[^>]*>(.*?)</b>", b, re.S); w = saaf(w[1] if w else b)
                if a.startswith(u) or a.split("/")[1] in ("c", "kosh", "sahitya", "mata", "kalakar"):
                    if 2 < len(w) < 120 and a != u and a not in [x[0] for x in A] and a not in [x[1] for x in K]: A.append((a, w))
                if len(A) >= 30: break
            base = {"@context": "https://schema.org", "name": t, "description": d, "url": SITE + u, "inLanguage": "hi", "isAccessibleForFree": True, "isPartOf": {"@type": "WebSite", "name": "करणी माँ की चिरजाएँ", "url": SITE + "/"}}
            if re.match(r"/kosh/kavi/\d+/$", u): L = {**base, "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": t, "url": SITE + u}}
            elif re.search(r"/k/\d+/$", u) or not A: L = {**base, "@type": "CreativeWork", **({"isPartOf": {"@type": "Book", "name": K[-2][0], "url": SITE + K[-2][1]}} if len(K) > 3 else {})}
            else: L = {**base, "@type": "CollectionPage", "mainEntity": {"@type": "ItemList", "numberOfItems": len(A), "itemListElement": [{"@type": "ListItem", "position": i, "name": w, "url": SITE + a} for i, (a, w) in enumerate(A, 1)]}}
            B = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": s, "item": SITE + v} for i, (s, v) in enumerate(K, 1)]}
            h = h.replace("</head>", "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in (L, B)) + "</head>", 1); n["schema"] += 1
        if likho and h != h0: f.write_text(h, encoding="utf-8")
    print("  🌐 Google:", ", ".join(f"{k} {v} पेज" for k, v in n.items())); return n
if __name__ == "__main__": bharo(Path(__file__).resolve().parent.parent / "public", False)
