"""v89 — sitemap भागों में. तारीख़ तभी बदले जब पेज का पढ़ने वाला पाठ बदले (data/naksha-tarikh.json: पता → [पाठ की छाप, तारीख़]).
v136: हर पते के साथ पाठ की छाप भी (<!--…-->, खोज-इंजन इसे नहीं पढ़ते): एक ही दिन दो बार deploy हो तब भी suchna.py बदले पेज पहचाने.
CHABI = IndexNow की खुली चाबी (गुप्त नहीं, साइट पर /<चाबी>.txt में सबको दिखती है)."""
import datetime, hashlib, html, json, re
import patti
from collections import defaultdict
CHABI = "7c1e5a94b2d84f6fa03c9be2d1785e60"
BHAG = (("chirja", ("", "c", "chirja", "about", "bhav", "jagran", "special", "pasand", "youtube", "aarti-darshan")), ("maa", ("mata",)), ("gayak", ("kalakar",)), ("sahitya", ("sahitya", "vishay", "samaj")), ("kosh", ("kosh",)))


FOOT0 = '''<div class="foot"><span class="fj">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</span><br>संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br><a class="fwa" href="https://wa.me/919509553600?text=%E0%A4%9C%E0%A4%AF%20%E0%A4%AE%E0%A4%BE%E0%A4%A4%E0%A4%BE%E0%A4%9C%E0%A5%80%20%E0%A4%B0%E0%A5%80%20%E0%A4%B8%E0%A4%BE%2C%20%E0%A4%9A%E0%A4%BF%E0%A4%B0%E0%A4%9C%E0%A4%BE%20%E0%A4%B8%E0%A4%BE%E0%A4%87%E0%A4%9F%20%E0%A4%95%E0%A5%87%20%E0%A4%B2%E0%A4%BF%E0%A4%8F%20%E0%A4%B8%E0%A5%81%E0%A4%9D%E0%A4%BE%E0%A4%B5%3A%20"><svg class="ic" aria-hidden="true"><use href="#i-chat"/></svg> सुझाव / संपर्क: 9509553600</a> · <a href="/about/">परिचय</a></div>'''
def chhap(h):
    m = re.search(r'<div id="app">(.*)</div><nav|<div id="app">(.*)', h, re.S); h = m[1] or m[2] if m else h
    h = re.sub(r'<div class="foot">.*?</div>', lambda m: FOOT0, h, flags=re.S)  # v156: नीचे का नाम-नंबर भी रूप है; पुराना रूप रखते हैं ताकि छाप वही रहे
    # v140: ऊपर की पट्टी, बटन और खिसकने वाली पट्टियाँ रूप हैं, पाठ नहीं: उनके बदलने से हर पेज की तारीख़ न बदले. छाप के आगे "v" = यह नया तरीका
    h = re.sub(r'<header class="top.*?</header>|<button\b.*?</button>', " ", h, flags=re.S); z = 0; o = []
    for m in re.finditer(r'<div class="(?:[^"]* )?(?:hs|bjr)(?: [^"]*)?"[^>]*>', h):
        if m.start() < z or "fpt" in m[0]: continue
        j = patti.band_kahan(h, m.end())
        if j: o.append(h[z:m.start()]); z = j
    h = "".join(o) + h[z:]
    h = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", h, flags=re.S); h = html.unescape(re.sub(r"<[^>]+>", " ", h))
    h = re.sub(r"[\d.,]+ (?:करोड़|लाख|हज़ार)?\s*(?:बार|वीडियो)", " ", h)  # सुनने की गिनती बदलने से तारीख़ न बदले
    return "v" + hashlib.md5(" ".join(h.split()).encode()).hexdigest()[:10]


def likho(OUT, ROOT, SITE, urls, purani):
    f = ROOT / "data/naksha-tarikh.json"; T = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    aaj = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5.5)).date().isoformat(); N, B = {}, defaultdict(list)
    for u in dict.fromkeys(urls):
        c = chhap((OUT / u.strip("/") / "index.html").read_text(encoding="utf-8")); o = T.get(u)
        N[u] = o if o and o[0] == c else [c, aaj if T else purani(u)]
        k = u.strip("/").split("/")[0]; B[next((b for b, L in BHAG if k in L), "chirja")].append(u)
    f.write_text("{\n" + ",\n".join(f"{json.dumps(u, ensure_ascii=False)}:{json.dumps(x)}" for u, x in sorted(N.items())) + "\n}\n", encoding="utf-8")
    X = '<?xml version="1.0" encoding="UTF-8"?>\n'; NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'; I = ""
    for b, _ in BHAG:
        L = B[b]; extra = ""
        (OUT / f"sitemap-{b}.xml").write_text(f"{X}<urlset {NS}>" + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{N[u][1]}</lastmod><!--{N[u][0]}--></url>" for u in L) + f"{extra}</urlset>\n", encoding="utf-8")
        I += f"<sitemap><loc>{SITE}/sitemap-{b}.xml</loc><lastmod>{max(N[u][1] for u in L)}</lastmod></sitemap>"
    (OUT / "sitemap.xml").write_text(f"{X}<sitemapindex {NS}>{I}</sitemapindex>\n", encoding="utf-8")
    (OUT / f"{CHABI}.txt").write_text(CHABI, encoding="utf-8")
    print(f"  🗺 sitemap: {len(N)} पेज, {len(B)} भाग; आज बदले {sum(x[1] == aaj for x in N.values())}")
