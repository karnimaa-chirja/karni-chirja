"""/feed.xml (v140): जिन पेजों का पाठ हाल में बदला या जुड़ा, उनकी फ़ीड. Google और दूसरे खोजने वाले इसे पढ़कर नए पेज जल्दी पाते हैं; पाठ नहीं, सिर्फ़ नाम, कवि, पता और तारीख़.
तारीख़ वही जो sitemap में (data/naksha-tarikh.json)."""
import html, json, re
KIS = re.compile(r"^/(?:kosh/r/\d+|c/\d+|sahitya/[^/]+/[^/]+|mata/[^/]+|vishay/[^/]+)/$")
def likho(OUT, ROOT, SITE, NAME, n=60):
    f = ROOT / "data/naksha-tarikh.json"; T = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    P = T.get("पेज", T); d = lambda v: v if isinstance(v, str) else (v[-1] if isinstance(v, list) and isinstance(v[-1], str) and v[-1][:2] == "20" else next((x for x in (v if isinstance(v, list) else v.values()) if isinstance(x, str) and re.match(r"20\d\d-", x)), ""))
    L = sorted(((d(v), u) for u, v in P.items() if KIS.match(u) and (OUT / u.strip("/") / "index.html").exists()), reverse=True)[:n]; e = html.escape; o = []
    for t, u in L:
        h = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"); g = lambda r: (re.search(r, h) or [0, ""])[1]
        o.append(f'<entry><title>{g(r"<meta property=.og:title. content=.([^>]*?).>")}</title><link href="{SITE}{u}"/><id>{SITE}{u}</id><updated>{t[:10]}T00:00:00+05:30</updated><summary>{g(r"<meta name=.description. content=.([^>]*?).>")}</summary></entry>')
    (OUT / "feed.xml").write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="hi"><title>{e(NAME)}</title><id>{SITE}/</id><link href="{SITE}/"/><link rel="self" href="{SITE}/feed.xml"/><updated>{(L[0][0][:10] if L else "2026-12-28")}T00:00:00+05:30</updated><author><name>विक्रम चारण</name></author>' + "".join(o) + '</feed>\n', encoding="utf-8")
