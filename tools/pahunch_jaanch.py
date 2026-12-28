"""Google के नज़रिए से पूरी बनी साइट की जाँच (v140). check_site.py हर build में चलाता है; अलग से: python3 tools/pahunch_jaanch.py
देखता है: शीर्षक (है, दोहराया नहीं, बहुत लंबा नहीं), विवरण (है, 50 अक्षर से कम नहीं, दोहराया नहीं), canonical अपना ही पता, एक ही h1, schema.org का JSON सही, og:image, और खोज से छुपा (noindex) पेज sitemap में न हो.
रोकता है: जो Google को सचमुच भटकाए. बाकी गिनकर बताता है. "पहले नंबर" का वादा कोई औज़ार नहीं कर सकता."""
import collections, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "public"; SITE = "https://karni-chirja.web.app"
def jaanch():
    S = set(re.findall(r"<loc>" + re.escape(SITE) + r"([^<]*)</loc>", "".join(f.read_text(encoding="utf-8") for f in OUT.glob("sitemap*.xml")))); bad, T, D, G = [], collections.defaultdict(list), collections.defaultdict(list), collections.Counter()
    for u in sorted(S):
        f = OUT / u.strip("/") / "index.html"
        if not u.endswith("/"): continue
        if not f.exists(): bad.append(f"sitemap में है, पेज नहीं: {u}"); continue
        h = f.read_text(encoding="utf-8"); g = lambda r: html.unescape((re.search(r, h) or ["", ""])[1]); t, d = g(r"<title>([^<]*)</title>"), g(r'<meta name="description" content="([^"]*)"'); T[t].append(u); D[d].append(u)
        if not t or not d: bad.append(f"शीर्षक या विवरण नहीं: {u}")
        if g(r'<link rel="canonical" href="([^"]*)"') != SITE + u: bad.append(f"canonical अलग: {u}")
        if 'content="noindex' in h: bad.append(f"noindex पेज sitemap में: {u}")
        n = len(re.findall(r"<h1[ >]", h)); G["h1 एक नहीं"] += n != 1; G["विवरण छोटा"] += len(d) < 50; G["विवरण लंबा"] += len(d) > 320; G["शीर्षक लंबा"] += len(t) > 110; G["झलक का चित्र नहीं"] += 'property="og:image"' not in h
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try: j = json.loads(x); G["schema " + str(j.get("@type"))] += 1
            except Exception: bad.append(f"schema.org टूटा: {u}")
    G["दोहराया शीर्षक"] = sum(len(v) for v in T.values() if len(v) > 1); G["दोहराया विवरण"] = sum(len(v) for v in D.values() if len(v) > 1)
    if G["दोहराया शीर्षक"]: bad.append("एक ही शीर्षक दो पेजों पर: " + str([v[:2] for v in T.values() if len(v) > 1][:4]))
    return bad, len(S), G, [v for v in D.values() if len(v) > 1]
if __name__ == "__main__":
    b, n, G, D = jaanch(); print(n, "पते |", dict(G)); print("दोहराए विवरण:", [v[:3] for v in D][:12]); print("\n".join(b[:20]) or "✓ रुकावट नहीं"); sys.exit(bool(b))
