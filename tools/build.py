"""Build public/ from data/chirja.json.  Usage: python3 tools/build.py [SITE_URL]"""
import collections, hashlib, html, json, os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://karni-chirja.web.app").rstrip("/")
OUT = ROOT / "public"
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
# v21: हर चिरजा/भजन की एक ही "मुख्य माँ" — टेर में जो माँ सबसे पहले आए (करणी माँ की चिरजा में "देवल" = माँ की माता, तो करणी)
import re as _re0
PRIM = [("करणी", "karni", r"करणी|करनी|करनल|करन्नल|करनला|करणला|किनियाण|मेहाई|देशनोक|देशाण|आईनाथ|डाढाळी|डाढाली|કરણી|કરની|\bkarni|deshnok"),
        ("आवड़", "aavad", r"आवड़|आवड|तेमड|तनोट|स्वांगिया|આવડ|\baa?wa?d\b|aavad|aawad|temde|tanot"), ("हिंगलाज", "hinglaj", r"हिंगलाज|हिंगळाज|હિંગળાજ|હિંગલાજ|hinglaj"),
        ("राजल", "rajal", r"राजल(?![^\s।,|\-])|રાજલ|\brajal"), ("देवल", "deval", r"देवल(?![^\s।,|\-])|દેવલ(?![^\s।,|\-])|\bdeval\b|\bdewal\b"),
        ("बायण", "bayan", r"बायण|બાયણ|\bbayan|biyan"), ("इंद्र बाईसा", "indra-baisa", r"इंद्र|इन्द्र|ઈન્દ્ર|\bindra|\binder\b"),
        ("चंदू", "chandu", r"चंदू|चन्दू|ચંદુ|chandu"), ("चाळकनेची", "chalkanechi", r"चा[ळल]कने|chalkan"),
        ("सोनल", "sonal", r"सोनल|સોનલ|\bsonal"), ("मोगल", "mogal", r"मोगल|મોગલ|\bmogal"), ("खोडियार", "khodiyar", r"खोडियार|खोडल|ખોડિયાર|ખોડલ|khodiyar"),
        ("सैणी", "saini", r"सैणी|सेणी|\bsaini")]
WARTA = r"वार्ता|વાર્તા|વાર્તા|लोकवार्ता|डायरो|ડાયરો|वक्तव्य|વક્તવ્ય|आशीर्वचन|આર્શિવચન|આશીર્વચન|ashirvachan|प्रवचन|પ્રવચન|ફરજો|कथा|કથા|speech|interview|इंटरव्यू|समाचार|news"
def prim_of(t):
    best = None
    for nm, sl, rx in PRIM:
        m = _re0.search(rx, t or "", _re0.I)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), nm, sl)
    if best and best[1] == "देवल" and _re0.search(PRIM[0][2], t, _re0.I):
        return ("करणी", "karni")
    return best and (best[1], best[2])
for c in D:
    c["tags_all"] = c["tags"]
    p_ = prim_of(c["t"])
    c["tags"] = [p_[0] if p_ else c["tags"][0]]
NAME = "करणी माँ की चिरजाएँ"
CREDIT = "संकलन एवं सेवा: विक्रम चारण, बाड़मेर (राजस्थान)"

try:  # v40: weasyprint न हो तो पहले से बने PDF वैसे ही रखो
    from weasyprint import HTML, CSS
except ImportError:
    import subprocess as _sp0
    HTML = CSS = None
    _chg = _sp0.run(["git", "status", "--porcelain", "--", "data/chirja.json", "data/chirja-layout.json", "data/sahitya"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if _chg:
        raise SystemExit("weasyprint नहीं है और पाठ-डेटा बदला है — पुराने PDF गलत हो जाएँगे:\n" + _chg)
_OLDPDF = {} if HTML else {p_.relative_to(OUT).as_posix(): p_.read_bytes() for p_ in OUT.rglob("*.pdf")}
_poster = (OUT / "poster.pdf").read_bytes() if (OUT / "poster.pdf").exists() else None  # poster.py से बना, मिटना नहीं चाहिए
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "fonts").mkdir(parents=True)
for f in ("mb.woff2",):
    shutil.copy(ROOT / "fonts" / f, OUT / "fonts" / f)
shutil.copy(ROOT / "src/app.css", OUT / "app.css")
shutil.copy(ROOT / "src/app.js", OUT / "app.js")
shutil.copy(ROOT / "src/vendor/qr.js", OUT / "qr.js")
shutil.copy(ROOT / "src/vendor/fb.js", OUT / "fb.js")  # v35 खाते: Firebase auth+firestore (ज़रूरत पर ही लोड)  # QR बनाने के लिए (शेयर-पत्र खुलने पर ही लोड)
ASSET_V = hashlib.sha1((ROOT / "src/app.css").read_bytes() + (ROOT / "src/app.js").read_bytes() + (ROOT / "data/chirja.json").read_bytes()).hexdigest()[:8]
# पंक्ति अंदर खिसकी है या नहीं (मूल docx के हिसाब से) — पाठ नहीं बदलता, सिर्फ़ सजावट
LAYOUT = json.load(open(ROOT / "data/chirja-layout.json", encoding="utf-8")) if (ROOT / "data/chirja-layout.json").exists() else {}
def ytcard(v, k, name, up, title, n, label=None, start=0):
    return (f'<button class="yt bj" type="button" data-v="{v}" data-n="{n}" data-k="{k}" data-a="{e(name)}" data-t="{e(title)}"' + (f' data-s="{start}"' if start else "") + f' aria-label="{e(name)} की आवाज़ में सुनें">'
            f'<img src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span>'
            f'<b>{e(label or name)}</b><small>{e(up)}</small></button>')
def vfmt(n):
    """6,00,088 → "6 लाख", 45,300 → "45 हज़ार" """
    if n >= 100000: return f"{n / 100000:.1f}".rstrip("0").rstrip(".") + " लाख"
    if n >= 1000: return f"{n // 1000} हज़ार"
    return str(n)
def hot_html():
    """🔥 सच में सबसे ज़्यादा सुनी गई: हर चिरजा का सबसे ज़्यादा देखा गया वीडियो (शायद वाले नहीं), फिर उन्हीं में ऊपर से 8"""
    best = []
    for n, l in YV.items():
        ok = [r for r in l if r[5] and r[6] != "अन्य"]  # शायद/गैर-चारण नहीं (विक्रम जी का अंतिम निर्णय)
        if ok:
            r = max(ok, key=lambda r: r[5]); best.append((r[5], n, r))
    seen_v, b2 = set(), []
    for x in sorted(best, reverse=True):
        if x[2][0] not in seen_v:  # एक ही संग्रह-वीडियो कई चिरजाओं में न दोहराए
            seen_v.add(x[2][0]); b2.append(x)
    best = b2[:8]
    if not best:
        return ""
    cards = "".join(f'<div class="kc">{ytcard(r[0], r[1], r[2], f"▶ {vfmt(r[5])} बार सुना गया", r[4], n, f"चिरजा {n} · {r[2]}", r[7])}<a class="kread" href="/c/{n}/">{e(next(c["t"] for c in D if c["n"] == n))} ›</a></div>' for v_, n, r in best)
    return f'<div class="sech"><h2>सबसे ज़्यादा सुनी गई</h2><a href="/kalakar/">कलाकार ›</a></div><div class="bjr hot">{cards}</div>'
# 🎵 भजन: data/bhajan.json — हर चिरजा के साथ कलाकारों के YouTube भजन
import re as _re
BHJ = json.load(open(ROOT / "data/bhajan.json", encoding="utf-8")) if (ROOT / "data/bhajan.json").exists() else {"कलाकार": {}, "भजन": []}
KAL = BHJ["कलाकार"]
def _ytid(x):
    m = _re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", x) or _re.fullmatch(r"[\w-]{11}", x.strip())
    return m.group(1) if m and m.groups() else (m.group(0) if m else None)
def _rank(b):
    """v23.1 — ⭐ (नारायणदान जी, रतनदान जी, गोविंददान जी) → अपने चारण कलाकार → चैनल → दूसरे; "शायद" वाले हमेशा बाद में; बराबरी में ज़्यादा सुने गए पहले"""
    k = KAL[b["कलाकार"]]
    grp = {"चारण": 0, "चैनल": 1}.get(k.get("समूह", "चारण"), 2)
    return (1 if b.get("शायद") else 0, 0 if (b.get("⭐") or k.get("⭐")) else 1, grp, -int(b.get("views") or 0), -int(b.get("likes") or 0))
YV, ALLB = {}, []
for _b in sorted(BHJ["भजन"], key=_rank):
    _v = _ytid(_b["यूट्यूब"]); _k = _b["कलाकार"]
    assert _v and _k in KAL, f"भजन में गलती: {_b}"
    _row = [_v, _k, KAL[_k]["नाम"], KAL[_k].get("उपाधि", ""), _b.get("शीर्षक", ""), int(_b.get("views") or 0),
            "अन्य" if (KAL[_k].get("समूह") == "अन्य" or _b.get("शायद")) else "", int(_b.get("शुरू") or 0)]
    ALLB.append((_b, _row))
    if _b.get("चिरजा"):
        YV.setdefault(_b["चिरजा"], []).append(_row)
def _extra(c):
    x = {}
    if str(c["n"]) in LAYOUT: x["in"] = LAYOUT[str(c["n"])]
    if c["n"] in YV: x["yv"] = YV[c["n"]]
    return x
(OUT / "data.json").write_text(json.dumps([dict(c, **_extra(c)) for c in D], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
KCNT = {k: sum(1 for b, _ in ALLB if b["कलाकार"] == k) for k in KAL}
KVIEWS = collections.Counter()
for _b2, _r2 in ALLB:
    KVIEWS[_b2["कलाकार"]] += _r2[5]
KORDER = sorted([k for k in KAL if KCNT[k]], key=lambda k: (0 if KAL[k].get("⭐") else 1, {"चारण": 0, "चैनल": 1}.get(KAL[k].get("समूह", "चारण"), 2), -KVIEWS[k]))  # कलाकार भी: कुल सुने जाने के क्रम से
KPH = {}
for b_, r_ in ALLB:
    if not b_.get("शायद") and (b_["कलाकार"] not in KPH or r_[5] > KPH[b_["कलाकार"]][1]):
        KPH[b_["कलाकार"]] = (r_[0], r_[5])
for b_, r_ in ALLB:
    KPH.setdefault(b_["कलाकार"], (r_[0], r_[5]))
(OUT / "kalakar.json").write_text(json.dumps([[k, KAL[k]["नाम"], KAL[k].get("उपाधि", ""), KCNT[k], (KPH.get(k, ("",))[0])] for k in KORDER], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
e = html.escape

# 🎙 ऑडियो: assets/audio/ → /audio/ (मूल रिकॉर्डिंग data/audio-orig/ में, साइट पर नहीं)
if (ROOT / "assets/audio").is_dir():
    (OUT / "audio").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/audio").glob("*"):
        if f.suffix.lower() in (".m4a", ".mp3", ".ogg"):
            shutil.copy(f, OUT / "audio" / f.name)
# तस्वीरें: assets/img/ में तय नाम की फ़ाइल डालो, अपने आप लग जाएगी (docs/photos.md)
IMG = set()
if (ROOT / "assets/img").is_dir():
    for f in (ROOT / "assets/img").rglob("*"):
        if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            rel = f.relative_to(ROOT / "assets/img").as_posix()
            (OUT / "img" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, OUT / "img" / rel)
            IMG.add(rel)
            if f.suffix.lower() in (".jpg", ".jpeg", ".png") and f.stat().st_size > 60_000:  # भारी फ़ोटो का हल्का WebP
                from PIL import Image as _I
                w = rel.rsplit(".", 1)[0] + ".webp"
                _im = _I.open(f).convert("RGB"); _im.thumbnail((1080, 1080)); _im.save(OUT / "img" / w, "WEBP", quality=74, method=4)
                IMG.add(w)
def img(stem):
    """stem जैसे 'hero' या 'devi/karni' — jpg/png/webp में जो मिले उसका पता, नहीं तो None."""
    for ext in (".webp", ".jpg", ".jpeg", ".png"):
        if stem + ext in IMG:
            return f"/img/{stem}{ext}"
    return None
(OUT / "img").mkdir(exist_ok=True)
(OUT / "img/orn.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><g fill="none" stroke="#F3C969" stroke-width="1.2" opacity=".55">'
    + "".join(f'<ellipse rx="13" ry="40" transform="rotate({a}) translate(0,-48)"/>' for a in range(0, 360, 22))
    + "".join(f'<ellipse rx="7" ry="20" transform="rotate({a+11}) translate(0,-26)"/>' for a in range(0, 360, 22))
    + '<circle r="94"/><circle r="90" stroke-dasharray="2 4"/><circle r="12"/><circle r="5" fill="#F3C969"/></g></svg>', encoding="utf-8")

# देवी के नाम: हमेशा आदर से — आगे "श्री", पीछे "माँ" (data.json के tag वैसे ही, सिर्फ़ दिखाने में)
DEVI = [("करणी", "karni", "श्री करणी माँ"), ("आवड़", "aavad", "श्री आवड़ माँ"), ("हिंगलाज", "hinglaj", "श्री हिंगलाज माँ"), ("राजल", "rajal", "श्री राजल माँ"),
        ("देवल", "deval", "श्री देवल माँ"), ("बायण", "bayan", "श्री बायण माँ"), ("इंद्र बाईसा", "indra-baisa", "श्री इंद्र बाईसा"), ("माताजी", "mataji", "श्री माताजी")]
DN = {t: n for t, _, n in DEVI}
def dcirc(t):
    """गोल बटन के अंदर पूरा नाम: श्री / नाम / माँ"""
    if t == "इंद्र बाईसा":
        return '<span class="dn"><i>श्री</i><b>इंद्र</b><i>बाईसा</i></span>'
    mid = t if t != "माताजी" else "माताजी"
    return f'<span class="dn"><i>श्री</i><b>{e(mid)}</b>' + ('<i>माँ</i>' if t != "माताजी" else "") + '</span>'

JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div>'
FOOT = (f'<div class="foot"><span class="fj">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</span><br>संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br>'
        '<a class="fwa" href="https://wa.me/919509553600?text=%E0%A4%9C%E0%A4%AF%20%E0%A4%AE%E0%A4%BE%E0%A4%A4%E0%A4%BE%E0%A4%9C%E0%A5%80%20%E0%A4%B0%E0%A5%80%20%E0%A4%B8%E0%A4%BE%2C%20%E0%A4%9A%E0%A4%BF%E0%A4%B0%E0%A4%9C%E0%A4%BE%20%E0%A4%B8%E0%A4%BE%E0%A4%87%E0%A4%9F%20%E0%A4%95%E0%A5%87%20%E0%A4%B2%E0%A4%BF%E0%A4%8F%20%E0%A4%B8%E0%A5%81%E0%A4%9D%E0%A4%BE%E0%A4%B5%3A%20">💬 सुझाव / संपर्क: 9509553600</a> · <a href="/about/">परिचय</a></div>')


def ti(k):
    return f'<svg class="ti" viewBox="0 0 24 24" aria-hidden="true">{TI[k]}</svg>'
TI = {'home': '<path d="M4 11.5 12 5l8 6.5V20h-5.5v-5h-5v5H4z"/>', 'diya': '<path d="M12 3c2 2.4 2.6 3.7 2.6 5a2.6 2.6 0 0 1-5.2 0c0-1.300.6-2.600 2.600-5zM3 13h18c-.8 4-4.300 6-9 6s-8.200-2-9-6zM8.500 21h7"/>', 'book': '<path d="M12 6.500C10 5 7 4.500 3.500 4.500v13.500c3.500 0 6.500.5 8.500 2 2-1.500 5-2 8.500-2V4.500C17 4.500 14 5 12 6.500zm0 0V20"/>', 'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3"/>', 'user': '<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/>', 'share': '<path d="M12 15V4m0 0L8 8m4-4 4 4M5 13v7h14v-7"/>'}
TABS = ('<nav class="tabbar noprint" aria-label="मेन्यू">' + "".join(
    f'<a href="{u}" data-tab="{u}"{x}>{ti(k)}<span>{t}</span></a>' for u, k, t, x in (("/", "home", "मुख्य", ""), ("/chirja/", "diya", "चिरजाएँ", " data-go"), ("/sahitya/", "book", "साहित्य", ""), ("/kalakar/", "mic", "कलाकार", ""), ("/khata/", "user", "खाता", ' id="tabacc"')))
    + f'<button class="tsh" type="button" data-sh="sheet" aria-label="यह पेज शेयर करें — WhatsApp, लिंक, QR">{ti("share")}<span>शेयर</span></button></nav>')


# 📊 Google Analytics (v32): data/site.json → "ga4"; ख़ाली हो तो कुछ नहीं जुड़ता
GA_ID = (json.load(open(ROOT / "data/site.json", encoding="utf-8")).get("ga4") or "").strip() if (ROOT / "data/site.json").exists() else ""
GA_HEAD = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
           f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());'
           f'gtag("config","{GA_ID}",{{allow_google_signals:false,allow_ad_personalization_signals:false}});</script>') if _re0.match(r"^G-[A-Z0-9]{4,}$", GA_ID) else ""


# 👤 v35 खाते: data/site.json → "firebase": {apiKey, authDomain, projectId, appId, …} हो तभी चालू
FB_CONF = json.load(open(ROOT / "data/site.json", encoding="utf-8")).get("firebase") if (ROOT / "data/site.json").exists() else None
FB_HEAD = f'<script>window.KC_FB={json.dumps(FB_CONF)};</script>' if FB_CONF and FB_CONF.get("apiKey") else ""
GA_HEAD = GA_HEAD + FB_HEAD


HZ = '<div class="hz"><button class="usb" type="button" aria-label="सब में खोजें">🔍</button><button class="aab" type="button" aria-label="अक्षर और रंग">Aa</button></div>'
def page(path, title, desc, body, extra_head=""):
    body = _re0.sub(r'<div class="hz">.*?</div>', HZ, body, count=1)  # v40: हर पेज की ऊपर की पट्टी एक जैसी
    if _re0.search(r'class="?hsub', body):
        body = body.replace('<header class="top"', '<header class="top hs2"', 1)
    canon = SITE + path
    doc = f"""<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}"><meta name="theme-color" content="#7B1E1E">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/og.jpg?v={ASSET_V}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta property="og:locale" content="hi_IN">
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-192.png">
<meta name="robots" content="max-image-preview:large">
<link rel="stylesheet" href="/app.css?v={ASSET_V}">{GA_HEAD}{extra_head}
<script>try{{var m=localStorage.getItem("dark");if(m==="1")document.documentElement.classList.add("dark");if(m==="2")document.documentElement.classList.add("bw");var f=localStorage.getItem("fs");if(f)document.documentElement.style.setProperty("--fs",f+"px")}}catch(e){{}}</script>
</head><body><div id="app">{body}</div>{TABS}<script src="/app.js?v={ASSET_V}" defer></script></body></html>"""
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(doc, encoding="utf-8")


def stanzas(c):
    """पारंपरिक रूप: "अंतरा" जैसे शीर्षक नहीं, मूल docx की तरह दूसरी पंक्ति अंदर खिसकी।"""
    ind, k, parts = LAYOUT.get(str(c["n"]), []), 0, []
    for si, s in enumerate(c["s"]):
        lines = ""
        for li, l in enumerate(s["l"]):
            lines += f'<div class="ln{" in" if k < len(ind) and ind[k] else ""}" id="l{si}-{li}"><span>{e(l)}</span></div>'
            k += 1
        lab = '<div class="h">दोहा</div>' if s["k"] == "दोहा" else ""
        parts.append(f'<div class="st{" tek" if s["k"] == "टेर" else ""}">{lab}{lines}</div>')
    return '<div class="paper">' + "".join(parts) + "</div>"


# मुख पेज (static; app.js सिर्फ़ नंबर-डिब्बा और "आज की चिरजा" चलाता है)
def pban(stem):
    """पेज के ऊपर की बड़ी तस्वीर (assets/img/page/<stem>.jpg) — हो तो दिखे, न हो तो कुछ नहीं"""
    u = img("page/" + stem)
    return f'<div class="pban"><img src="{u}" alt="" fetchpriority="high"></div>' if u else ""
def pic(stem, cls, alt=""):
    u = img(stem)
    return f'<img class="{cls}" src="{u}" alt="{e(alt)}" loading="lazy">' if u else ""

cnt = {t: sum(1 for c in D if t in c["tags"]) for t, _, _ in DEVI}
hero_img = img("hero")
devi_tiles = "".join(
    f'<a class="dt" href="/chirja/?d={t}"><span class="dc dc-{slug}">{pic("devi/" + slug, "dimg", name) or dcirc(t)}</span>'
    f'<b>{e(name)}</b><small>{cnt[t]} चिरजाएँ</small></a>' for t, slug, name in DEVI if cnt.get(t))
aaj = json.dumps([[c["n"], c["t"], c["tags"]] for c in D], ensure_ascii=False, separators=(",", ":"))
home_ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "inLanguage": "hi", "creator": {"@type": "Person", "name": "विक्रम चारण"}}, ensure_ascii=False)
devi_stories = "".join(
    f'<a class="dv" href="/chirja/?d={t}"><span class="dc dc-{slug}">{pic("devi/" + slug, "dimg", name) or dcirc(t)}</span>'
    f'<b>{e(name)}</b><small>{cnt[t]} चिरजाएँ</small></a>' for t, slug, name in DEVI if cnt.get(t))
sant_img, book_img = img("sant/isardas-ji"), img("granth/isardas-battisi")
# मुख पेज का साहित्य-भाग: data/sahitya से अपने आप (नई किताब डालते ही यहाँ भी दिखेगी)
sys.path.insert(0, str(ROOT / "tools"))
import sahitya
sahitya.GVIDS = [b_["ग्रंथ"].replace(" ", "") for b_, _ in ALLB if b_.get("ग्रंथ")]
HOME_SAH = ""
for st_ in sahitya.load(ROOT):
    simg = img(f"sant/{st_.id}")
    HOME_SAH += (f'<a class="card srow" href="/sahitya/{st_.id}/">' + (f'<img class="sp" src="{simg}" alt="">' if simg else f'<span class="sp pf">{e(st_.name.replace("महात्मा ", "")[0])}</span>') +
                 f'<span class="ax"><b>{e(st_.name)}</b><small>{e(" · ".join(b_.d["शीर्षक"] for b_ in st_.books))}</small></span><i class="cv">›</i></a>')
    for b_ in st_.books:
        bimg = img(f"granth/{b_.id}")
        HOME_SAH += (f'<a class="card srow" href="{b_.base}">' + (f'<img class="cov xs" src="{bimg}" alt="">' if bimg else '<span class="cov xs cf"></span>') +
                     f'<span class="ax"><b>{e(b_.d["शीर्षक"])}</b><small>{e(sahitya.book_line(b_))}</small></span><i class="cv">›</i></a>')

# चिरजा सूची /chirja/ (app.js इसे खोज के साथ दोबारा बनाता है)
rows = "".join(f'<li><a href="/c/{c["n"]}/"><span class="n">{c["n"]}</span><span><span class="t">{e(c["t"])}</span><span class="tags">{" · ".join(DN.get(t, t) for t in c["tags"])}</span></span>' + (f'<i class="vc">▶ {len(YV[c["n"]])}</i>' if c["n"] in YV else "") + '</a></li>' for c in D)
page("/chirja/", f"सभी {len(D)} चिरजाएँ — देवी अनुसार, खोजें | {NAME}", f"करणी, आवड़, हिंगलाज, राजल, देवल माता की {len(D)} चिरजाएँ — पहले अक्षर या English से खोजें।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>चिरजाएँ</h1></div>{HZ}</header><div class="wrap"><div class="box"><ul class="list">{rows}</ul></div><p><a href="/karni-chirja.pdf">पूरी पुस्तक PDF</a></p>{FOOT}</div>')

def gal(cards, key, first=36):
    """बड़ी सूची: पहले 36 कार्ड पेज में, बाकी /more/<key>.json से "और दिखाएँ" दबाने पर (पेज हल्का रहे)"""
    if len(cards) <= first + 8:
        return f'<div class="kgal">{"".join(cards)}</div>'
    (OUT / "more").mkdir(exist_ok=True)
    (OUT / "more" / f"{key}.json").write_text(json.dumps(cards[first:], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return f'<div class="kgal">{"".join(cards[:first])}</div><button class="more" type="button" data-more="/more/{key}.json">▼ और {len(cards) - first} वीडियो दिखाएँ</button>'
MATA_RX = [("करणी", "karni", r"करणी|करनी|करनल|करन्नल|किनियाण|मेहाई|आईनाथ|डाढाळी|डाढाली|देशनोक|देशाण"), ("आवड़", "aavad", r"आवड|आवड़|तेमड|तनोट|स्वांगिया|सांगिया"),
           ("हिंगलाज", "hinglaj", r"हिंगलाज|हिंगळाज|हिंगऴाज"), ("राजल", "rajal", r"राजल"), ("देवल", "deval", r"देवल"), ("बायण", "bayan", r"बायण"),
           ("इंद्र बाईसा", "indra-baisa", r"इंद्र|इन्द्र"), ("चंदू", "chandu", r"चंदू|चन्दू"), ("चाळकनेची", "chalkanechi", r"चा[ळल]कने"), ("सोनल", "sonal", r"सोनल"),
           ("मोगल", "mogal", r"मोगल|मोगल"), ("खोडियार", "khodiyar", r"खोडियार|खोडल"), ("सैणी", "saini", r"सैणी|सेणी"), ("माताजी", "mataji", r"माताजी|जगदम्बा|भवानी|अम्बे")]
def mata_of(x):
    for nm, sl, rx in MATA_RX:
        if _re.search(rx, x):
            return nm, sl
    return None
MDN = lambda nm: DN.get(nm) or ("श्री " + nm if "बाईसा" in nm else f"श्री {nm} माँ")
CT = {c["n"]: c["t"] for c in D}
CTAGS = {c["n"]: c["tags"] for c in D}
CPRIM = {c["n"]: c["tags"][0] for c in D}
SLUG = {nm: sl for nm, sl, _ in PRIM}; SLUG["माताजी"] = "mataji"
def bprim(b_):
    """चिरजा की एक ही मुख्य माँ: चिरजा नंबर → उसकी माँ; वरना रचना/शीर्षक में सबसे पहले आई माँ; वरना Perplexity का पहला देवी-नाम"""
    if b_.get("चिरजा") in CPRIM:
        t = CPRIM[b_["चिरजा"]]; return (t, SLUG.get(t, "mataji"))
    if b_.get("प्रकार") == "वार्ता" or _re0.search(WARTA, b_.get("शीर्षक", "") + " " + b_.get("रचना", ""), _re0.I):
        return None  # भाषण/कथा/वक्तव्य — माँ के चिरजाओं में नहीं
    return prim_of(b_.get("रचना", "")) or prim_of(b_.get("शीर्षक", ""))  # नाम साफ़ लिखा हो तभी; अंदाज़े से नहीं
MATA = {}
for b_, r_ in ALLB:
    m_ = bprim(b_)
    if m_: MATA.setdefault(m_, []).append((b_, r_))
MORDER = sorted(MATA, key=lambda m: ([x[1] for x in PRIM] + ["mataji"]).index(m[1]) if m[1] in [x[1] for x in PRIM] + ["mataji"] else 99)
def mcard(b_, r_, show_artist=True):
    lab = ("चिरजा " + str(b_["चिरजा"])) if b_.get("चिरजा") else (b_.get("रचना") or r_[4] or r_[2])[:60]
    links = []
    if b_.get("चिरजा"):
        links.append(f'<a class="kread" href="/c/{b_["चिरजा"]}/">📖 चिरजा {b_["चिरजा"]}: {e(CT.get(b_["चिरजा"], ""))} — पाठ के साथ ›</a>')
    elif b_.get("बोल"):
        links.append(f'<a class="kread" href="{e(b_["बोल"])}" target="_blank" rel="noopener">📖 बोल पढ़ें ↗</a>')
    meta = " · ".join(x for x in ([f'<a href="/kalakar/{r_[1]}/">🎤 {e(r_[2])}</a>'] if show_artist else []) + ([f"✍️ {e(b_['रचनाकार'])}"] if b_.get("रचनाकार") else []))
    return f'<div class="kc">{ytcard(r_[0], r_[1], r_[2], f"{vfmt(r_[5])} बार सुना गया" if r_[5] else r_[3], r_[4], b_.get("चिरजा", ""), lab, r_[7])}' + (f'<span class="kmeta">{meta}</span>' if meta else "") + "".join(links) + '</div>'
import sys as _sy; _sy.path.insert(0, str(ROOT / "tools")); import sahitya
def _mchips(mine):
    c_ = collections.Counter(m_ for m_ in (bprim(b_) for b_, _ in mine) if m_)
    return ('<div class="chips wrapc mch">' + "".join(f'<a class="chip" href="/mata/{sl}/">🙏 {MDN(nm)} <small>{n}</small></a>' for (nm, sl), n in c_.most_common()) + '</div>') if c_ else ""
# chirja pages
def bhajan_block(n):
    l = YV.get(n)
    if not l:
        return ""
    main = [x for x in l if x[6] != "अन्य"]; oth = [x for x in l if x[6] == "अन्य"]
    cards = lambda xs: "".join(ytcard(x[0], x[1], x[2], x[3], x[4], n, None, x[7]) for x in xs)
    return (f'<div class="bhj" id="bhj{n}"><div class="bhh">🎵 सुनें — {len(l)} वीडियो <small>टैप करें, वीडियो चलता रहेगा, पाठ साथ पढ़ें</small></div>'
            f'<div class="bjr">{cards(main)}</div>' + (f'<details class="bjo"><summary>🎤 अन्य कलाकार ({len(oth)})</summary><div class="bjr">{cards(oth)}</div></details>' if oth else "") + '</div>')
def listen_pill(n):
    """पाठ के ऊपर एक पंक्ति: सबसे ऊपर वाले कलाकार की आवाज़ में सुनें + सारे वीडियो नीचे"""
    l = [x for x in YV.get(n, []) if x[6] != "अन्य"] or YV.get(n, [])
    if not l:
        return ""
    x = l[0]
    return (f'<div class="lsn noprint"><button class="yt bj lp" type="button" data-v="{x[0]}" data-n="{n}" data-k="{x[1]}" data-a="{e(x[2])}" data-t="{e(x[4])}"' + (f' data-s="{x[7]}"' if x[7] else "")
            + f'><i>▶</i><span>सुनें · {e(x[2])}</span></button><a class="lall" href="#bhj{n}">सभी {len(YV[n])} ↓</a></div>')
def mata_more(c):
    for t in c["tags"]:
        m_ = (t, SLUG.get(t, "mataji"))
        if m_ in MATA:
            return f'<a class="mmore noprint" href="/mata/{m_[1]}/">🙏 {MDN(m_[0])} — सभी चिरजाएँ, कलाकार और {len(MATA[m_])} वीडियो ›</a>'
    return ""
def same_mata(c, k=3):
    """उसी माँ की अगली चिरजाएँ (घूमकर)"""
    l = [x for x in D if x["tags"][0] == c["tags"][0]]; i = l.index(c)
    return [l[(i + j) % len(l)] for j in range(1, min(k, len(l) - 1) + 1)]
def related(c):
    """v41: चिरजा → गाने वाले, इसी माँ की और चिरजाएँ, माँ का पेज, देवियांण"""
    t = c["tags"][0]; sing = {}
    for x in sorted(YV.get(c["n"], []), key=lambda x: x[6] == "अन्य"):
        sing.setdefault(x[1], x[2])
    h = '<section class="jud noprint"><h3>इससे जुड़ा</h3>'
    if sing:
        h += '<div class="chips judk">' + "".join(f'<a class="chip" href="/kalakar/{k}/">🎤 {e(nm)}</a>' for k, nm in list(sing.items())[:10]) + '</div>'
    sm = same_mata(c)
    if sm:
        h += '<ul class="list card">' + "".join(f'<li><a href="/c/{x["n"]}/"><span class="n">{x["n"]}</span><span><span class="t">{e(x["t"])}</span></span><i class="cv">›</i></a></li>' for x in sm) + '</ul>'
    m_ = MATA.get((t, SLUG.get(t, "mataji")), [])
    return h + (f'<div class="duo"><a class="dcard" href="/mata/{SLUG.get(t, "mataji")}/"><b>{MDN(t)}</b><small>सभी चिरजाएँ, कलाकार, {len(m_)} वीडियो</small></a>'
                '<a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>देवियांण</b><small>महात्मा ईसरदास जी</small></a></div></section>')
def kosh_more(c):
    """चिरजा पेज के नीचे: ज्ञान-कोश में इसी देवी की और रचनाएँ (65 वाली सूची अलग ही रहती है)"""
    if not (ROOT / "data/kosh/charans-org.json").exists():
        return ""
    t = c["tags"][0] if c["tags"] else "माताजी"
    return f'<a class="card srow kosh-cta" href="/chirja/?d={t}#kdevi"><span class="n">📚</span><span class="ax"><b>{DN.get(t, t)} की और रचनाएँ</b><small>ज्ञान-कोश से — चिरजाएँ, गीत, छंद, वीडियो</small></span><i class="cv">›</i></a>'
for c in D:
    n = c["n"]
    ld = json.dumps({"@context": "https://schema.org", "@type": "MusicComposition", "name": f"चिरजा {n} — {c['t']}", "alternateName": f"Karni Mata Chirja {n}", "genre": "चिरजा", "inLanguage": "raj", "about": [{"@type": "Thing", "name": t + (" माता" if t != "माताजी" else "")} for t in c["tags"]], "lyrics": {"@type": "CreativeWork", "text": "\n".join(l for s_ in c["s"] for l in s_["l"])}, "url": f"{SITE}/c/{n}/", "isPartOf": {"@type": "Book", "name": NAME}}, ensure_ascii=False)
    nav = (f'<a href="/c/{n-1}/">← {n-1}</a>' if n > 1 else "") + '<a href="/chirja/">सूची</a>' + (f'<a href="/c/{n+1}/">{n+1} →</a>' if n < len(D) else "")
    body = (f'<header class="top"><a class="back" href="/chirja/" aria-label="सूची">‹</a><div class="tt">{JAI}<h1>चिरजा {n}</h1></div><div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button><button class="md hmd" type="button" aria-label="रंग-मोड बदलें">🌙</button></div></header>'
            f'<div class="wrap"><h2 class="ctitle">{e(c["t"])}</h2><div class="dtags">{"".join(f'<a href="/mata/{SLUG.get(t, "mataji")}/">{DN.get(t, t)} ›</a>' for t in c["tags"])}</div>'
            f'{listen_pill(n)}<div class="lyr">{stanzas(c)}</div>{bhajan_block(n)}{related(c)}{kosh_more(c)}<div class="nav">{nav}</div>{FOOT}</div>')
    page(f"/c/{n}/", f"चिरजा {n} — {c['t']} | {NAME}", f"चिरजा {n}: {c['t']} — {' , '.join(c['tags'])} माता की चिरजा। Karni Mata chirja {n} lyrics in Hindi/Rajasthani.", body, f'<script type="application/ld+json">{ld}</script>')

# 🎵 कलाकार पेज — क्रम: ⭐ → प्राथमिकता → सबसे ज़्यादा सुने गए
KURLS = []
# कलाकार की पहचान-तस्वीर: उनके सबसे ज़्यादा सुने गए वीडियो का YouTube थंबनेल (YouTube से ही, कॉपी नहीं)
def kav(k, cls="kav"):
    v_ = KPH.get(k, ("", 0))[0]
    return f'<img class="{cls}" src="https://i.ytimg.com/vi/{v_}/mqdefault.jpg" alt="" loading="lazy" decoding="async">' if v_ else f'<span class="{cls} pf">{e(KAL[k]["नाम"][:1])}</span>'
KTOP = [k for k in KORDER if KAL[k].get("समूह", "चारण") == "चारण"]
def _kli(k):
    if KAL[k].get("समूह", "चारण") == "चारण":
        return f'<li><a href="/kalakar/{k}/">{kav(k, "kav sm")}<span><span class="t">{"⭐ " if KAL[k].get("⭐") or KAL[k].get("प्राथमिकता", 9) == 1 else ""}{e(KAL[k]["नाम"])}</span><span class="tags">{e(KAL[k].get("उपाधि", ""))} · {KCNT[k]} वीडियो</span></span><i class="cv">›</i></a></li>'
    return f'<li><a href="/kalakar/{k}/"><span class="n">{"⭐" if KAL[k].get("⭐") or KAL[k].get("प्राथमिकता", 9) == 1 else ("📺" if KAL[k].get("समूह") == "चैनल" else "🎤")}</span><span><span class="t">{e(KAL[k]["नाम"])}</span><span class="tags">{e(KAL[k].get("उपाधि", ""))} · {KCNT[k]} वीडियो</span></span><i class="cv">›</i></a></li>'
_kg = [("🙏 चारण कलाकार", [k for k in KORDER if KAL[k].get("समूह", "चारण") == "चारण"]), ("📺 चैनल", [k for k in KORDER if KAL[k].get("समूह") == "चैनल"]), ("🎤 अन्य कलाकार", [k for k in KORDER if KAL[k].get("समूह") == "अन्य"])]
KSTRIP = lambda ks: '<div class="hs kst">' + "".join(f'<a class="ka" href="/kalakar/{k}/">{kav(k)}<b>{e(KAL[k]["नाम"].replace(" जी", ""))}</b><small>{KCNT[k]} वीडियो</small></a>' for k in ks) + '</div>'
def _kgrp(i, g, ks):
    li = [_kli(k) for k in ks]
    ul = lambda x: f'<ul class="list">{"".join(x)}</ul>'
    if i == 0:  # चारण कलाकार हमेशा खुले; पहले 30, बाकी एक टैप पर
        return f'<h2 class="sec" id="kg0">{g} <small class="cnt">{len(ks)}</small></h2><div class="box kbx">{ul(li[:30])}' + (f'<details class="kdx"><summary>और {len(li) - 30} चारण कलाकार</summary>{ul(li[30:])}</details>' if len(li) > 30 else "") + '</div>'
    return f'<details class="box kbx kdg" id="kg{i}"><summary>{g} <small class="cnt">{len(ks)}</small></summary>{ul(li)}</details>'
_klist = ('<div class="kfs"><input class="kf" id="kfind" type="search" autocomplete="off" placeholder="कलाकार या चैनल का नाम लिखें…" aria-label="कलाकार खोजें"><p class="khead" id="kfc" hidden></p></div>'
          + "".join(_kgrp(i, g, ks) for i, (g, ks) in enumerate(_kg) if ks))
page("/kalakar/", f"चिरजा गायक — चिरजाएँ सुनें | {NAME}", "करणी माँ की चिरजाएँ और चारण साहित्य गाने वाले कलाकार — उनकी आवाज़ में सुनें, पाठ साथ पढ़ें।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>🎤 चिरजा गायक</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya>{pban("kalakar")}{_klist}{FOOT}</div>')
KURLS.append("/kalakar/")
CT = {c["n"]: c["t"] for c in D}
for k in KORDER:
    v = KAL[k]
    mine = [(b_, r_) for b_, r_ in ALLB if b_["कलाकार"] == k]
    groups = {}
    for b_, r_ in mine:
        _m = None if b_.get("चिरजा") else bprim(b_)
        g = "🪔 चिरजाएँ" if b_.get("चिरजा") else ("📜 " + b_["ग्रंथ"] if b_.get("ग्रंथ") else (f"🙏 {MDN(_m[0])}" if _m else "🎶 और चिरजाएँ व साहित्य"))
        groups.setdefault(g, []).append((b_, r_))
    html_ = ""
    for g in sorted(groups, key=lambda x: (not x.startswith("🪔"), not x.startswith("📜"), x)):
        _gi = list(groups).index(g)
        html_ += f'<h2 class="sec">{g} <small class="cnt">{len(groups[g])}</small></h2>' + gal([mcard(b_, r_, False) for b_, r_ in groups[g]], f"k-{k}-{_gi}")
    # v41: इनकी गाई चिरजाएँ (पाठ), ग्रंथ, और उसी माँ को गाने वाले चारण कलाकार
    _ns = sorted({b_["चिरजा"] for b_, _ in mine if b_.get("चिरजा")})
    _li = [f'<li><a href="/c/{n_}/"><span class="n">{n_}</span><span><span class="t">{e(CT[n_])}</span></span><i class="cv">›</i></a></li>' for n_ in _ns]
    read_ = (f'<h2 class="sec">📖 इनकी गाई चिरजाएँ पढ़ें <small class="cnt">{len(_li)}</small></h2><div class="box kbx"><ul class="list">{"".join(_li[:4])}</ul>' + (f'<details class="kdx"><summary>बाकी {len(_li) - 4} चिरजाएँ</summary><ul class="list">{"".join(_li[4:])}</ul></details>' if len(_li) > 4 else "") + '</div>') if _li else ""
    _gr = {b_["ग्रंथ"].replace(" ", "") for b_, _ in mine if b_.get("ग्रंथ")}
    for st_ in sahitya.load(ROOT) if _gr else []:
        for bk_ in st_.books:
            if any(bk_.d["शीर्षक"].replace(" ", "").startswith(g_) for g_ in _gr):
                read_ += f'<a class="card srow" href="{bk_.base}"><span class="n">📜</span><span class="ax"><b>{e(bk_.d["शीर्षक"])} — पूरा पाठ</b><small>{e(st_.name)}</small></span><i class="cv">›</i></a>'
    _tm = collections.Counter(m_ for m_ in (bprim(b_) for b_, _ in mine) if m_).most_common(1)
    _pool = {r_[1] for _, r_ in MATA[_tm[0][0]]} if _tm else set(KTOP)
    _ok = [x for x in KORDER if x != k and x in _pool and KAL[x].get("समूह", "चारण") == "चारण"][:12]
    if len(_ok) < 6: _ok += [x for x in KTOP if x != k and x not in _ok][:12 - len(_ok)]
    others = f'<div class="sech"><h2>{(MDN(_tm[0][0][0]) + " को गाने वाले और कलाकार") if _tm else "और कलाकार"}</h2><a href="/kalakar/">सभी ›</a></div>' + KSTRIP(_ok)
    page(f"/kalakar/{k}/", f"{v['नाम']} — {v.get('उपाधि', '')} | चिरजा | {NAME}", f"{v['नाम']} ({v.get('उपाधि', '')}) की आवाज़ में करणी माँ की चिरजाएँ और चारण साहित्य — सुनें और पाठ पढ़ें।",
         f'<header class="top"><a class="back" href="/kalakar/" aria-label="कलाकार">‹</a><div class="tt">{JAI}<h1>🎤 {e(v["नाम"])}</h1><div class="hsub">{e(v.get("उपाधि", ""))} · {len(mine)} वीडियो</div></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>' f'<div class="khero">{kav(k, "kav lg")}<span><b>{e(v["नाम"])}</b><small>{e(v.get("उपाधि", ""))} · {len(mine)} वीडियो</small><button class="yt bj kplay" type="button" data-v="{KPH.get(k, ("",))[0]}" data-k="{k}" data-a="{e(v["नाम"])}" data-t="">▶ सबसे लोकप्रिय चिरजा सुनें</button></span></div>'
         f'{_mchips(mine)}{read_}{html_}' + others + f'{FOOT}</div>')
    KURLS.append(f"/kalakar/{k}/")

def mstrip(skip=""):
    """माँ के पेजों की पट्टी — माँ, साहित्य और कोश सब जगह यही"""
    return '<div class="chips mstr">' + "".join(f'<a class="chip" href="/mata/{sl}/">{MDN(nm)}</a>' for nm, sl in MORDER if sl != skip) + '</div>'
# 🙏 माँ-वार भजन (v19): हर भजन अपनी माँ के पेज पर भी — चिरजा का tag या CSV का "देवी" खाना
TAGSET = {t for c in D for t in c["tags"]}
for (nm, sl), l in MATA.items():
    ours = [x for x in l if x[0].get("चिरजा")]; more = [x for x in l if not x[0].get("चिरजा")]
    sec = lambda t, xs, j: (f'<h2 class="sec">{t} <small class="cnt">{len(xs)}</small></h2>' + gal([mcard(b_, r_) for b_, r_ in xs], f"m-{sl}-{j}")) if xs else ""
    path_ = [c for c in D if c["tags"][0] == nm]
    _row = lambda c: f'<li><a href="/c/{c["n"]}/"><span class="n">{c["n"]}</span><span><span class="t">{e(c["t"])}</span></span>' + (f'<i class="vc">▶ {len(YV[c["n"]])}</i>' if c["n"] in YV else '<i class="cv">›</i>') + '</a></li>'
    _ka = collections.Counter(r_[1] for _, r_ in l)
    _kk = sorted(_ka, key=lambda k: (KAL[k].get("समूह", "चारण") != "चारण", KAL[k].get("प्राथमिकता", 9), -_ka[k]))[:20]
    hub = '<nav class="hub" aria-label="इस पेज पर">' + (f'<a href="#padhen">पढ़ें <small>{len(path_)}</small></a>' if path_ else "") + f'<a href="#kalakar">कलाकार <small>{len(_ka)}</small></a><a href="#sunen">सुनें <small>{len(l)}</small></a><a href="#sahitya">साहित्य</a></nav>'
    top = ""
    if path_:
        top += f'<h2 class="sec" id="padhen">📖 पढ़ें और साथ गाएँ <small class="cnt">{len(path_)} चिरजाएँ</small></h2><div class="box kbx"><ul class="list">{"".join(_row(c) for c in path_[:6])}</ul>' + (f'<details class="kdx"><summary>बाकी {len(path_) - 6} चिरजाएँ</summary><ul class="list">{"".join(_row(c) for c in path_[6:])}</ul></details>' if len(path_) > 6 else "") + '</div>'
    top += '<h2 class="sec" id="kalakar">🎤 इस माँ के कलाकार</h2><div class="hs kst">' + "".join(f'<a class="ka" href="/kalakar/{k}/">{kav(k)}<b>{e(KAL[k]["नाम"].replace(" जी", ""))}</b><small>{_ka[k]} वीडियो</small></a>' for k in _kk) + '</div><span id="sunen"></span>'
    sah_ = ('<h2 class="sec" id="sahitya">📚 साहित्य व ज्ञान-कोश</h2><div class="duo">'
            '<a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>📜 देवियांण</b><small>महात्मा ईसरदास जी</small></a>'
            + (f'<a class="dcard" href="/chirja/?d={nm}#kdevi"><b>📚 और रचनाएँ</b><small>{MDN(nm)} — गीत, छंद, लेख</small></a><a class="dcard" href="/kosh/maa/"><b>📚 ज्ञान-कोश</b><small>कवियों की स्तुतियाँ</small></a><a class="dcard" href="/chirja/"><b>🪔 सभी {len(D)} चिरजाएँ</b><small>नंबर से खोलें</small></a>' if nm in TAGSET else '<a class="dcard" href="/kosh/"><b>📚 ज्ञान-कोश</b><small>कवि, ग्रंथ, गीत, छंद</small></a>') + '</div>')
    page(f"/mata/{sl}/", f"{MDN(nm)} — चिरजा व स्तुति | {NAME}", f"{MDN(nm)} की चिरजाएँ और स्तुतियाँ — चारण कलाकारों की आवाज़ में सुनें, पाठ पढ़ें।",
         f'<header class="top"><a class="back" href="/mata/" aria-label="माँ">‹</a><div class="tt">{JAI}<h1>{MDN(nm)}</h1></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{pban("mata-" + sl) or (f'<div class="pban sq"><img src="{img("devi/" + sl)}" alt="{MDN(nm)}"></div>' if img("devi/" + sl) else "")}{hub}{top}{sec("▶ हमारी चिरजाएँ सुनें", ours, 1)}{sec("🎶 और चिरजाएँ व स्तुतियाँ", more, 2)}{sah_}<h2 class="sec">और देवी शक्तियाँ</h2>{mstrip(sl)}{FOOT}</div>')
    KURLS.append(f"/mata/{sl}/")
_mimg = lambda nm, sl: img("devi/" + sl) or f"https://i.ytimg.com/vi/{max(MATA[(nm, sl)], key=lambda x: x[1][5])[1][0]}/mqdefault.jpg"
_npath = collections.Counter(c["tags"][0] for c in D)
_mt = "".join(f'<a class="mt" href="/mata/{sl}/"><img src="{_mimg(nm, sl)}" alt="" loading="lazy" decoding="async"><span><b>{MDN(nm)}</b><small>' + (f'{_npath[nm]} चिरजाएँ · ' if _npath.get(nm) else "") + f'{len(MATA[(nm, sl)])} वीडियो</small></span></a>' for nm, sl in MORDER)
page("/mata/", f"माँ का गुणगान — {len(MORDER)} देवी शक्तियाँ | {NAME}", "करणी, आवड़, हिंगलाज, देवल, राजल, इंद्र बाईसा, चंदू माँ — हर माँ की चिरजाएँ और स्तुतियाँ एक जगह।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>माँ का गुणगान</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya>{pban("mata")}<div class="mgrid mts">{_mt}</div>{FOOT}</div>')
KURLS.append("/mata/")
_sb = []
for b_, r_ in ALLB:
    _m = bprim(b_)
    _lab = ("चिरजा " + str(b_["चिरजा"]) + ": " + CT.get(b_["चिरजा"], "")) if b_.get("चिरजा") else (b_.get("रचना") or r_[4])
    _sb.append([r_[0], _lab[:80], r_[1], r_[7], b_.get("चिरजा", ""), _m[1] if _m else ""])
(OUT / "search-bhajan.json").write_text(json.dumps(_sb, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(OUT / "mata.json").write_text(json.dumps({nm: [sl, len(MATA[(nm, sl)]), MDN(nm)] for nm, sl in MORDER}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


# 🏠 मुख्य पेज (v21): खोज → माँ के नाम ⟷ कलाकारों के नाम (उल्टी दिशा) → पसंद → सुनें → माँ → कलाकार → पढ़ें
def _topv(l):
    return max(l, key=lambda x: x[1][5])[1][0]
_ar = "".join(f'<a class="rn rka" href="/kalakar/{k}/">{kav(k, "kav xs")}{e(KAL[k]["नाम"].replace(" जी", ""))}</a>' for k in KTOP[:30])
ARING = f'<div id="ringk"><div class="ring rk" aria-label="कलाकार"><div class="rt">{_ar}{_ar}</div></div></div>'
MTILES = '<div class="hs mts">' + "".join(f'<a class="mt" href="/mata/{sl}/"><img src="{img("devi/" + sl) or f"https://i.ytimg.com/vi/{_topv(MATA[(nm, sl)])}/mqdefault.jpg"}" alt="" loading="lazy" decoding="async"><span><b>{MDN(nm)}</b><small>' + (f"{_npath[nm]} चिरजाएँ · " if _npath.get(nm) else "") + f'{len(MATA[(nm, sl)])} वीडियो</small></span></a>' for nm, sl in MORDER if len(MATA[(nm, sl)]) >= 5) + '</div>'
_books = [b_ for st_ in sahitya.load(ROOT) for b_ in st_.books]
_books.sort(key=lambda b_: {"hariras": 0, "deviyaan": 1}.get(b_.id, 9))
HBOOKS = '<div class="hs hbk">' + "".join(f'<a class="hb" href="{b_.base}">' + (f'<img class="cov" src="{img("granth/" + b_.id)}" alt="" loading="lazy">' if img("granth/" + b_.id) else f'<span class="cov cf"><span>{e(b_.d["शीर्षक"])}</span></span>') + f'<b>{e(b_.d["शीर्षक"])}</b></a>' for b_ in _books) + '</div>'
DOORS = "".join(f'<a class="door" href="{u}">{ic}<b>{t}</b><small>{x}</small></a>' for u, ic, t, x in (
    ("/chirja/", ti("diya"), "चिरजाएँ", f"{len(D)} पाठ"), ("/mata/", '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7V2.500h4M12 7c-.8 2.800-4 4-4 7h8c0-3-3.200-4.200-4-7zM5 14h14M6.500 14v7M17.500 14v7M4 21h16M10 21v-2.500a2 2 0 0 1 4 0V21"/></svg>', "माँ का गुणगान", f"{len(MORDER)} देवी शक्तियाँ"),
    ("/kalakar/", ti("mic"), "कलाकार", f"{len(ALLB):,} वीडियो"), ("/sahitya/", ti("book"), "साहित्य", f"{len(_books)} ग्रंथ"),
    ("/kosh/", '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4v16H5zM9 4h4v16H9zM13.500 5l3.800-1 3.700 15-3.800 1z"/></svg>', "ज्ञान-कोश", "कवि · छंद"), ("/pasand/", '<svg class="ti" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20S4 15 4 9.300A4.300 4.300 0 0 1 12 7a4.300 4.300 0 0 1 8 2.300C20 15 12 20 12 20z"/></svg>', "मेरी पसंद", "प्लेलिस्ट")))
# v42: चलती फ़ोटो-पट्टी — [चित्र, नाम, छोटी पंक्ति, पता]; नई फ़ोटो devi/ या slide/ में डालते ही अपने-आप
def _sl():
    L = [("hero", "जागरण में सब साथ गाएँ", f"{len(D)} चिरजाएँ, एक जगह", "/chirja/")]
    L += [("devi/" + sl, MDN(nm), (f"{_npath[nm]} चिरजाएँ · " if _npath.get(nm) else "") + f"{len(MATA[(nm, sl)])} वीडियो", f"/mata/{sl}/") for nm, sl in MORDER]
    L += [("seg-chirja", "अपने कलाकारों की आवाज़ में", f"{len(KORDER)} कलाकार और चैनल", "/kalakar/"), ("seg-sahitya", "हरिरस और देवियांण", "मूल पाठ, अर्थ सहित", "/sahitya/"), ("sant/isardas-ji", "महात्मा ईसरदास जी", "ग्रंथ, आरती और वाणी", "/sahitya/isardas-ji/")]
    L += [("slide/" + x, "", "", "/chirja/") for x in sorted({r_[6:].rsplit(".", 1)[0] for r_ in IMG if r_.startswith("slide/")})]
    out = []
    for stem, t, x, u in L:
        src = img(stem)
        if not src: continue
        im = Image.open(OUT / src.lstrip("/")).convert("RGB"); im.thumbnail((760, 760))  # फ़ोन जितनी — कम डेटा
        f_ = OUT / "img/s" / (stem.replace("/", "-") + ".webp"); f_.parent.mkdir(exist_ok=True); im.save(f_, "WEBP", quality=72, method=4)
        out.append((f"/img/s/{f_.name}", t, x, u, im.width < im.height * 1.2))
    return out
from PIL import Image
SLIDES = _sl()
_si_ = lambda i, u: f'src="{u}" fetchpriority="high"' if i == 0 else f'data-src="{u}"'
SHOW = ('<div class="show" id="show" role="region" aria-label="चित्र"><div class="shw">' + "".join(
    f'<a class="sld{" on" if i == 0 else ""}{" tall" if tall else ""}" href="{u}"><img {_si_(i, src)} alt="{e(t)}" decoding="async">' + (f'<span class="cap"><b>{e(t)}</b><small>{e(x)} ›</small></span>' if t else "") + '</a>' for i, (src, t, x, u, tall) in enumerate(SLIDES))
    + '</div><i class="ptl" aria-hidden="true">' + "<i></i>" * 6 + '</i><div class="dots" aria-hidden="true">' + "".join(f'<i{" class=on" if i == 0 else ""}></i>' for i in range(len(SLIDES))) + '</div></div>') if SLIDES else ""
_stp = lambda d, t: f'<li><svg class="ti" viewBox="0 0 24 24" aria-hidden="true">{d}</svg><span>{t}</span></li>'
STEPS = ('<ol class="steps">' + _stp('<path d="M4 10v4h3l7 4.500v-13L7 10zM17.500 9a4 4 0 0 1 0 6M20 6.500a8 8 0 0 1 0 11"/>', "एक जन नंबर बोले") + _stp('<rect x="7" y="2.500" width="10" height="19" rx="2.200"/><path d="M10 8h4M10 11h4M10 14h2.500"/>', "सब फ़ोन में लिखें")
         + _stp('<circle cx="12" cy="8" r="3"/><circle cx="5" cy="10" r="2.200"/><circle cx="19" cy="10" r="2.200"/><path d="M6.500 20c.3-4 2.500-6 5.500-6s5.200 2 5.500 6M1.800 18c.2-2.600 1.500-4 3.700-4M22.200 18c-.2-2.600-1.500-4-3.700-4"/>', "सब साथ गाएँ") + '</ol>')
HOME = (
    f'<header class="top home"><span class="logo">माँ</span><div class="tt">{JAI}<h1>{NAME}</h1></div>{HZ}</header>'
    '<div class="wrap" data-home>'
    '<section class="hero">' + SHOW +
    f'<div class="hx"><label class="hl" for="ni"><b>नंबर बोलिए, सब साथ गाइए</b><small>जागरण में सबके फ़ोन पर एक ही चिरजा के बोल, कोई पीछे न छूटे</small></label>{STEPS}'
    f'<form class="numbar" id="nf" action="/chirja/"><input id="ni" aria-label="चिरजा नंबर" name="n" type="number" inputmode="numeric" min="1" max="{len(D)}" placeholder="1–{len(D)}"><button>खोलें</button></form></div></section>'
    '<button class="usbig" type="button" aria-label="सब में खोजें"><span class="ui">🔍</span><span class="tw" id="tw">माँ की आराधना खोजें…</span></button>'
    f'<nav class="doors" aria-label="मुख्य द्वार">{DOORS}</nav>'
    '<div class="card aaj" id="cont"></div><div class="card aaj" id="aaj"></div>'
    '<div class="duo" id="duo"></div>'
    '<div id="ringh"></div>' + ARING +
    '<div id="hfav"></div>' + hot_html() +
    f'<div class="sech"><h2>माँ का गुणगान</h2><a href="/mata/">सभी {len(MORDER)} ›</a></div>{MTILES}'
    f'<div class="sech"><h2>प्रमुख कलाकार</h2><a href="/kalakar/">सभी {len(KORDER)} ›</a></div>{KSTRIP(KTOP[:16])}'
    f'<div class="sech"><h2>साहित्य</h2><a href="/sahitya/">सब ›</a></div>{HBOOKS}'
    f'<a class="card srow" href="/karni-chirja.pdf"><span class="n">📕</span><span class="ax"><b>पूरी पुस्तक PDF</b><small>सभी {len(D)} चिरजाएँ — छापें या फ़ोन में रखें</small></span><i class="cv">›</i></a>'
    f'<script id="aajd" type="application/json">{aaj}</script>{FOOT}</div>')
page("/", f"{NAME} — जागरण में सब साथ गाएँ 🙏", f"जागरण में चिरजा के बोल अब हर भक्त के मोबाइल में — {len(D)} चिरजाएँ, {len(ALLB):,} चिरजा चारण कलाकारों की आवाज़ में, हर माँ के चिरजा अलग, महात्मा ईसरदास जी का साहित्य। नंबर बोलिए, सब साथ गाइए। बिना नेट भी चले।",
     HOME, f'<script type="application/ld+json">{home_ld}</script>')

# ❤️ मेरी पसंद (JS से भरता है, फ़ोन में सेव)
page("/khata/", f"मेरा खाता | {NAME}", "अपना खाता — पसंद के वीडियो, प्लेलिस्ट और रचनाएँ हमेशा सुरक्षित।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>👤 मेरा खाता</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><div id="khata"></div><h2 class="sec">❤️ मेरी पसंद</h2><div id="pasand"></div>{FOOT}</div>')
page("/pasand/", f"मेरी पसंद | {NAME}", "आपकी पसंद की चिरजाएँ, छंद और रचनाएँ — एक जगह।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>❤️ मेरी पसंद</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><p class="intro">जो वीडियो, चिरजा, छंद या रचना पसंद आए, उस पर ♡ दबाइए — सब यहाँ एक जगह, और पसंद के वीडियो आपकी अपनी प्लेलिस्ट बन जाते हैं। (यह सूची आपके फ़ोन में ही रहती है)</p><div id="pasand"></div>{FOOT}</div>')

# 🔐 v35 मालिक का पेज — मेन्यू/sitemap में नहीं; असली ताला firestore.rules में
page("/sankalankarta/", f"संकलनकर्ता | {NAME}", "—",
     f'<header class="top"><a class="back" href="/about/" aria-label="परिचय">‹</a><div class="tt">{JAI}<h1>🔐 संकलनकर्ता</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><div id="malik"><p class="intro">लोड हो रहा है…</p></div>{FOOT}</div>', '<meta name="robots" content="noindex,nofollow">')

# about
page("/about/", f"इस साइट के बारे में | {NAME}", "करणी माँ की चिरजाएँ — उद्देश्य और संकलन।",
     f'<header class="top"><a class="back" href="/" aria-label="सूची">‹</a><div class="tt">{JAI}<h1>साइट के बारे में</h1></div><div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button><button class="md hmd" type="button" aria-label="रंग-मोड बदलें">🌙</button></div></header>'
     f'<div class="wrap" id="about-tpl"><div class="box"><h2 class="sec" style="margin-top:0">🪔 उद्देश्य</h2>'
     f'<p>यह साइट करणी माँ, आवड़ माँ और चारण परंपरा की देवियों की चिरजाओं, तथा महात्मा ईसरदास जी जैसे संत-कवियों के साहित्य को एक जगह, सरल रूप में हर किसी तक पहुँचाने का एक छोटा-सा प्रयास है। उद्देश्य इतना ही है कि यह ज्ञान बिना किसी रुकावट के बहता रहे — मंदिर हो, घर हो या रात का जागरण, कोई भी फ़ोन पर बोल खोलकर सबके साथ गा सके, सुन सके और पढ़ सके।</p>'
     f'<p>हर चिरजा का एक स्थायी नंबर है; सामूहिक पाठ में बस नंबर बोलिए, सब वही चिरजा खोल लेंगे। हरिरस, देवियांण जैसे अमर ग्रंथ मूल पाठ और अर्थ के साथ यहाँ हैं, और कवियों की अपनी आवाज़ में रचनाएँ भी सुनी जा सकती हैं। पाठ जैसा स्रोत में मिला, वैसा ही रखा गया है — उसका एक अक्षर भी बिना जाँचे नहीं बदला जाता।</p>'
     f'<p>जो रचना मन को छू जाए, उसे एक बटन से आगे भेजिए, ताकि यह धरोहर अगली पीढ़ी तक पहुँचे। यह सेवा निःशुल्क है, और आगे और रचनाएँ व ग्रंथ जुड़ते रहेंगे।</p>'
     f'<h2 class="sec">👤 अपना खाता और आपकी जानकारी</h2><p style="font-size:15px">खाता बनाना आपकी मर्ज़ी है। खाते में आपका शुभ नाम, गाँव और मोबाइल नंबर रहता है, ताकि फ़ोन बदलने पर भी आपकी पसंद और प्लेलिस्ट सुरक्षित रहे। मोबाइल नंबर आपकी पहचान है और PIN आपका ताला — कोई दूसरा आपका नंबर डालकर आपकी जानकारी नहीं देख सकता। यह जानकारी संकलनकर्ता विक्रम चारण के पास रहती है, जो समाज, जागरण व नई रचनाओं की सूचना के लिए आपसे संपर्क कर सकते हैं; यह किसी और को बेची या दी नहीं जाती। "मेरा खाता" में जाकर आप कभी भी अपना खाता और सारी जानकारी हमेशा के लिए मिटा सकते हैं।</p>'
     f'<h2 class="sec"><a class="sklink" href="/sankalankarta/">संकलनकर्ता</a></h2><p><b>विक्रम चारण</b><br>पुत्र श्री कुंपदान जी मुहड़<br>गाँव- धारोई, बाड़मेर (राजस्थान)</p>'
     f'<p>📞 मोबाइल / WhatsApp: <a href="tel:+919509553600"><b>9509553600</b></a><br><a class="btn go" style="margin-top:8px" href="https://wa.me/919509553600">💬 WhatsApp पर सुझाव भेजें</a></p>'
     f'<p>कोई चिरजा, छंद, साहित्य या भूल-सुधार हो तो ज़रूर बताइए — साइट और अच्छी बनेगी।</p>'
     + (f'<p style="font-size:14px;color:var(--mute)">📊 साइट को बेहतर बनाने के लिए Google Analytics से गिनती होती है (कितने लोग आए, कौन-सी रचना पढ़ी गई)। आपका नाम या नंबर नहीं लिया जाता।</p>' if GA_HEAD else '') + f'<p><b>{CREDIT}</b></p><p style="font-size:15px;color:var(--mute)">पाठ जैसे स्रोत पुस्तिका में मिला, वैसा ही रखा गया है। कवियों की रचनाएँ उन्हीं की हैं।</p></div>{FOOT}</div>')

# साहित्य (data/sahitya/ की हर किताब अपने आप)
SAH = sahitya.build(ROOT, OUT, page, JAI, FOOT, img, SITE)
import kosh
# सर्व-खोज के लिए साहित्य का हल्का सूचकांक: [पता, ग्रंथ, छंद-नाम, मूल पाठ]
_si = []
for _s in sahitya.load(ROOT):
    for _b in _s.books:
        for _n, _c, _kk in _b.chh:
            _si.append([_b.chh_url(_n), _b.d["शीर्षक"], sahitya.chhand_label(_c), " / ".join(sahitya.plain(l) for l in _c.get("मूल_पाठ", []))])
(OUT / "search-sahitya.json").write_text(json.dumps(_si, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
KOSH = kosh.build(ROOT, OUT, page, JAI, FOOT)
# v29: ज्ञान-कोश अब साहित्य के अंदर — /sahitya/ में संतों के नीचे कोश की टाइलें अपने-आप
_sp = OUT / "sahitya/index.html"
if _sp.exists() and kosh.TILES:
    _sp.write_text(_sp.read_text(encoding="utf-8").replace("<!--KOSH-->", '<h2 class="sec">📚 ज्ञान-कोश</h2><p class="intro">चारण साहित्य की सम्पूर्ण सूची — कवि, ग्रंथ, विधा, चिरजा-वीडियो।</p>'
        + kosh.TILES + '<p><a class="btn go" href="/kosh/">📚 पूरा ज्ञान-कोश खोलें व खोजें →</a></p>', 1), encoding="utf-8")  # ज्ञान-कोश: सिर्फ़ सूची + लिंक (docs/kosh-prompt.md)
# संत-पेज पर उनसे जुड़ी ज्ञान-कोश सामग्री (रचनाएँ, लेख, वीडियो) — आपस में जुड़ाव
for _sid, _rx in {"isardas-ji": "ईसरदास|इसरदास|ईशरदास|इशरदास"}.items():
    _f = OUT / "sahitya" / _sid / "index.html"
    _x = kosh.RELATED(_rx, "ईसरदास जी — लेख, रचनाएँ, वीडियो")
    if _f.exists() and _x:
        _h = _f.read_text(encoding="utf-8")
        _i = _h.rfind('<div class="foot">')
        _f.write_text(_h[:_i] + _x + _h[_i:], encoding="utf-8")
# v41: साहित्य और ज्ञान-कोश के हर पेज से माँ, चिरजाएँ और ग्रंथ तक
def _before_foot(f, x):
    h_ = f.read_text(encoding="utf-8"); i_ = h_.rfind('<div class="foot">')
    f.write_text(h_[:i_] + x + h_[i_:], encoding="utf-8")
_mx = '<h2 class="sec">माँ का गुणगान — सुनें और पढ़ें</h2>' + mstrip()
_cards = lambda *c: '<div class="duo">' + "".join(f'<a class="dcard" href="{u}"><b>{t}</b><small>{x}</small></a>' for u, t, x in c) + '</div>'
_cz = ("/chirja/", f"🪔 {len(D)} चिरजाएँ", "पाठ और वीडियो साथ"); _sz = ("/sahitya/", "📜 हरिरस · देवियांण", "मूल पाठ और अर्थ"); _kz = ("/kalakar/", "🎤 कलाकार", f"{len(ALLB):,} वीडियो"); _oz = ("/kosh/", "📚 ज्ञान-कोश", "कवि, गीत, छंद")
for _f in (OUT / "kosh").rglob("index.html"):
    _h1 = _re.search(r"<h1>([^<]*)", _f.read_text(encoding="utf-8")).group(1)
    _is = '<a class="card srow" href="/sahitya/isardas-ji/"><span class="n">📜</span><span class="ax"><b>महात्मा ईसरदास जी के ग्रंथ — पूरा पाठ</b><small>हरिरस · देवियांण, अर्थ सहित</small></span><i class="cv">›</i></a>' if "ईसरदास" in _h1 else ""
    _before_foot(_f, _is + _mx + _cards(_cz, _sz))
for _f in (OUT / "sahitya").rglob("index.html"):
    _d = len(_f.relative_to(OUT / "sahitya").parts)
    _t = _f.read_text(encoding="utf-8")
    _dv = "/deviyaan/" in _f.as_posix()
    if _d <= 3:  # सूची, संत, ग्रंथ
        _before_foot(_f, (_mx if _dv or _d == 1 else "") + _cards(_cz, _kz if _d == 1 or _dv else _oz))
    else:  # छंद/खंड: छोटा
        _before_foot(_f, _cards(("/mata/", "🙏 माँ का गुणगान", f"{len(MORDER)} देवी शक्तियाँ") if _dv else _cz, _oz))
if _poster:
    (OUT / "poster.pdf").write_bytes(_poster)

# 404
page("/404/", f"पेज नहीं मिला | {NAME}", "यह पेज नहीं मिला।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>पेज नहीं मिला</h1></div></header>'
     '<div class="wrap" data-sahitya><div class="box" style="text-align:center;padding:26px 16px"><div style="font-size:46px">🙏</div><h2 style="margin:8px 0">यह पेज नहीं मिला</h2>'
     '<p class="intro">पता बदल गया होगा या गलत लिखा है। नीचे से आगे बढ़िए।</p>'
     f'<p><a class="btn go" href="/">🏠 मुख्य पेज</a></p><p><a href="/chirja/">🪔 सभी {len(D)} चिरजाएँ</a> · <a href="/sahitya/">📜 साहित्य</a> · <a href="/kosh/">📚 ज्ञान-कोश</a></p></div>{FOOT}</div>')
(OUT / "404.html").write_text((OUT / "404/index.html").read_text(encoding="utf-8").replace('<meta name="robots" content="max-image-preview:large">', '<meta name="robots" content="noindex">'), encoding="utf-8")
shutil.rmtree(OUT / "404")

# manifest + icons
(OUT / "manifest.webmanifest").write_text(json.dumps({"id": "/", "name": NAME, "short_name": "चिरजाएँ", "description": "करणी माँ, आवड़ माँ की चिरजाएँ और चारण साहित्य — नंबर से खोलें, बिना नेट पढ़ें", "categories": ["books", "lifestyle"], "lang": "hi", "dir": "ltr", "orientation": "portrait", "start_url": "/?src=app", "scope": "/", "display": "standalone",
    "shortcuts": [{"name": "चिरजाएँ", "url": "/chirja/"}, {"name": "साहित्य", "url": "/sahitya/"}, {"name": "ज्ञान-कोश", "url": "/kosh/"}], "background_color": "#FFF8E7", "theme_color": "#7B1E1E",
    "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, ensure_ascii=False), encoding="utf-8")
from PIL import Image, ImageDraw, ImageFont
for sz in (192, 512):
    im = Image.new("RGB", (sz, sz), "#7B1E1E")
    d = ImageDraw.Draw(im)
    d.ellipse([sz * .08, sz * .08, sz * .92, sz * .92], fill="#E2711D")
    f = ImageFont.truetype(str(ROOT / "fonts/mb.ttf"), int(sz * .42), layout_engine=ImageFont.Layout.RAQM)
    d.text((sz / 2, sz * .5), "माँ", font=f, fill="#FFF8E7", anchor="mm")
    im.save(OUT / f"icon-{sz}.png")

# WhatsApp/Facebook शेयर-चित्र og.jpg (1200x630)
W_, H_ = 1200, 630
og = Image.new("RGB", (W_, H_), "#7B1E1E")
_bg = img("devi/karni") or hero_img
if _bg:
    hb = Image.open(OUT / _bg.lstrip("/")).convert("RGB")
    r_ = max(W_ / hb.width, H_ / hb.height); hb = hb.resize((int(hb.width * r_) + 1, int(hb.height * r_) + 1))
    og.paste(hb, ((W_ - hb.width) // 2, (H_ - hb.height) // 2))
    # बाएँ से गहरा मैरून → दाएँ मंदिर साफ़ दिखे
    sh = Image.new("RGB", (W_, H_), "#2a0c06"); mk = Image.new("L", (W_, H_))
    md_ = ImageDraw.Draw(mk)
    for x in range(W_):
        md_.line([(x, 0), (x, H_)], fill=int(235 * max(0, 1 - x / (W_ * .78)) ** 1.1))
    og = Image.composite(sh, og, mk)
d = ImageDraw.Draw(og)
fj = ImageFont.truetype(str(ROOT / "fonts/m.ttf"), 30, layout_engine=ImageFont.Layout.RAQM)
fh = ImageFont.truetype(str(ROOT / "fonts/mb.ttf"), 84, layout_engine=ImageFont.Layout.RAQM)
fm = ImageFont.truetype(str(ROOT / "fonts/mb.ttf"), 46, layout_engine=ImageFont.Layout.RAQM)
fs_ = ImageFont.truetype(str(ROOT / "fonts/mb.ttf"), 34, layout_engine=ImageFont.Layout.RAQM)
d.text((64, 110), "जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़", font=fj, fill="#F3C969")
d.text((64, 165), NAME, font=fh, fill="#FFF8E7")
d.text((64, 290), "जागरण में सब साथ गाएँ", font=fm, fill="#FFD27A")
d.text((64, 370), f"{len(D)} चिरजाएँ  ·  {len(ALLB):,} चिरजा  ·  {len(KTOP)} चारण कलाकार", font=fs_, fill="#FFE2B8")
d.text((64, 418), "हर माँ के चिरजा  ·  ईसरदास जी का साहित्य", font=fs_, fill="#FFE2B8")
d.rounded_rectangle([60, 520, 470, 578], 14, fill="#E8741A")
d.text((84, 528), SITE.replace("https://", ""), font=fj, fill="#FFFFFF")
og.save(OUT / "og.jpg", quality=86)

# sitemap, robots, llms.txt
urls = ["/", "/chirja/", "/about/"] + [f"/c/{c['n']}/" for c in D] + SAH + KOSH + ["/pasand/"] + KURLS
import subprocess, datetime
def gdate(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ""
    return out or datetime.date.today().isoformat()
d_chirja, d_site = gdate("data/chirja.json"), gdate("src")
def lastmod(u):
    if u.startswith("/c/") or u == "/chirja/":
        return d_chirja
    if u.startswith("/sahitya/"):
        parts = u.strip("/").split("/")
        return gdate("data/sahitya/" + "/".join(parts[1:3])) if len(parts) >= 3 else gdate("data/sahitya")
    return d_site
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{lastmod(u)}</lastmod></url>" for u in urls) + f"<url><loc>{SITE}/karni-chirja.pdf</loc></url></urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
(OUT / "llms.txt").write_text(f"# {NAME}\n\n> करणी माता और आवड़ माता की {len(D)} चिरजाएँ (Charan devotional songs, Rajasthani). हर चिरजा का स्थायी नंबर है। {CREDIT}\n\n" + "\n".join(f"- [चिरजा {c['n']}: {c['t']}]({SITE}/c/{c['n']}/)" for c in D) + (f"\n\n## साहित्य\n\n- [संतों के ग्रंथ]({SITE}/sahitya/)\n" + "\n".join(f"- [{t}]({SITE}{u})" for t, u in sahitya.LLMS) if SAH else "") + "\n", encoding="utf-8")

# PDF — ऐतिहासिक किनारे वाले पेज (assets/pdf/frame.svg): पूरी पुस्तक, हर चिरजा अलग, हर ग्रंथ अलग
font = (ROOT / "fonts/m.ttf").as_uri(); fontb = (ROOT / "fonts/mb.ttf").as_uri(); frame = (ROOT / "assets/pdf/frame.svg").as_uri()
PDF_CSS = f"""@font-face{{font-family:M;src:url({font});font-weight:400}}@font-face{{font-family:M;src:url({fontb});font-weight:700}}
@page{{size:A4;margin:24mm 22mm 24mm;background:url({frame}) no-repeat;background-size:210mm 297mm;background-position:-22mm -24mm;
 @top-center{{content:"॥ जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़ ॥";font-family:M;font-size:9pt;color:#9a6a1f;padding-top:6mm}}
 @bottom-center{{content:string(ft) " · " counter(page);font-family:M;font-size:8.5pt;color:#7a5a3a;padding-bottom:5mm}}}}
@page:first{{@top-center{{content:none}}}}
body{{font-family:M;font-size:15pt;line-height:1.62;color:#24140a}}
.ft{{string-set:ft content();font-size:0;line-height:0;height:0;overflow:hidden}}.ks{{margin-top:8mm}}.ks h2{{border-top:.3mm solid #c9a76a;padding-top:4mm}}
.cover{{text-align:center;padding-top:42mm;page-break-after:always}}.cover h1{{font-size:32pt;color:#7B1E1E;margin:8mm 0 3mm;line-height:1.25}}
.cover .om{{font-size:30pt;color:#B8862B}}.jai{{color:#C2410C;font-size:13pt}}.sub{{font-size:14pt;color:#5a3a1a}}
.cr{{margin-top:34mm;font-size:12pt;line-height:1.7}}.cr b{{color:#7B1E1E;font-size:14pt}}.url{{color:#7a5a3a;font-size:12pt}}
.orn{{color:#B8862B;letter-spacing:3mm;font-size:12pt;margin:5mm 0}}
.tocw{{page-break-after:always}}.toc{{font-size:12pt;line-height:1.5;border-bottom:.2mm dotted #c9a76a;padding:.6mm 0}}
h2{{color:#7B1E1E;font-size:19pt;margin:0 0 1mm;text-align:center}}h3{{color:#7B1E1E;font-size:15pt;margin:5mm 0 2mm;border-bottom:.3mm solid #B8862B}}
.tg{{color:#8a6a3a;font-size:11pt;margin:0 0 4mm;text-align:center}}
section{{page-break-before:always}}.st{{margin:0 0 4mm;break-inside:avoid}}.st.tek{{background:rgba(226,113,29,.12);padding:2mm 3mm;border-left:1mm solid #C2410C}}
.h{{font-size:10pt;color:#7B1E1E;font-weight:700}}.ln{{padding-left:6mm;text-indent:-6mm}}.ln.in{{padding-left:18mm}}
.ch{{break-inside:avoid;margin:0 0 5mm}}.ch .lb{{font-weight:700;color:#7B1E1E;font-size:12pt}}.mool{{font-size:15pt;margin:1mm 0 1.5mm}}
.ar{{font-size:11.5pt;line-height:1.55;color:#3d2a18;background:rgba(184,134,43,.08);padding:1.5mm 3mm}}.ar b{{color:#7B1E1E}}
.pr{{font-size:12pt;line-height:1.6;margin:0 0 3mm}}.end{{text-align:center;color:#B8862B;margin-top:8mm}}"""
CREDIT_PDF = f"<b>संकलन एवं सेवा: विक्रम चारण</b><br>पुत्र श्री कुंपदान जी मुहड़, गाँव- धारोई<br>बाड़मेर (राजस्थान) · सुझाव: 9509553600"
def pdf(html_body, out, foot):
    out.parent.mkdir(parents=True, exist_ok=True)
    if HTML is None:
        k_ = out.relative_to(OUT).as_posix()
        if k_ not in _OLDPDF:
            raise SystemExit(f"weasyprint नहीं है और पुराना PDF भी नहीं: {k_}")
        out.write_bytes(_OLDPDF[k_])
        return
    HTML(string=f'<html lang="hi"><body><span class="ft">{e(foot)}</span>{html_body}</body></html>').write_pdf(out, stylesheets=[CSS(string=PDF_CSS)])
def cover(title, sub):
    return (f'<div class="cover"><div class="om">॥ श्री ॥</div><p class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</p><h1>{e(title)}</h1><p class="sub">{e(sub)}</p>'
            f'<div class="orn">✦ ✦ ✦</div><p class="cr">{CREDIT_PDF}</p><p class="url">{SITE.replace("https://", "")}</p></div>')
def chirja_sec(c):
    return f'<section><h2>चिरजा {c["n"]}</h2><h2 style="font-size:16pt">{e(c["t"])}</h2><p class="tg">{" · ".join(DN.get(t, t) for t in c["tags"])}</p>{stanzas(c)}<div class="end">॥ जय माँ ॥</div></section>'
toc = "".join(f'<div class="toc">{c["n"]}. {e(c["t"])}</div>' for c in D)
pdf(cover(NAME, f"{len(D)} चिरजाएँ") + f'<div class="tocw"><h2>सूची</h2>{toc}</div>' + "".join(chirja_sec(c) for c in D), OUT / "karni-chirja.pdf", NAME)
for c in D:  # हर चिरजा का अपना PDF
    pdf(chirja_sec(c).replace("<section>", '<section style="page-break-before:auto">') + f'<p class="tg" style="margin-top:10mm">{CREDIT_PDF}<br>{SITE.replace("https://", "")}/c/{c["n"]}/</p>',
        OUT / "pdf/c" / f'{c["n"]}.pdf', f'चिरजा {c["n"]} · {NAME}')
def sah_items(items):
    h = ""
    for x in items:
        if "मूल_पाठ" in x:
            mp = x["मूल_पाठ"]
            lines = mp if sahitya.is_lines(mp) else [mp]
            h += f'<div class="ch"><div class="lb">{e(sahitya.chhand_label(x))}</div><div class="mool">' + "".join(f'<div class="ln">{e(sahitya.plain(l))}</div>' for l in lines) + "</div>"
            vy = x.get("व्याख्या") or []
            if vy:
                h += '<div class="ar"><b>अर्थ:</b> ' + " ".join(e(sahitya.plain(v)) for v in vy) + "</div>"
            h += "</div>"
        elif "पाठ" in x:
            pp = x["पाठ"]
            if sahitya.is_lines(pp):
                h += '<div class="pr">' + "<br>".join(e(sahitya.plain(l)) for l in pp) + "</div>"
            else:
                h += f'<div class="pr">{e(sahitya.plain(pp))}</div>'
        elif "सामग्री" in x:
            h += (f'<h3>{e(x.get("शीर्षक", ""))}</h3>' if x.get("शीर्षक") else "") + sah_items(x["सामग्री"])
    return h
SAH_PDF, SAH_TOP = {}, {}
for _s in sahitya.load(ROOT):
    for _b in _s.books:
        d_ = _b.d
        body = cover(d_["शीर्षक"], (d_.get("उपशीर्षक", "") + " · " + d_.get("रचयिता", _s.name)).strip(" ·"))
        body += f'<div class="tocw"><h2>विषय-सूची</h2>' + "".join(f'<div class="toc">{i}. {e(k["शीर्षक"])}</div>' for i, k in enumerate(d_["खंड"], 1)) + "</div>"
        body += "".join(f'<div class="ks"><h2>{e(k["शीर्षक"])}</h2>{sah_items(k.get("सामग्री", []))}</div>' for k in d_["खंड"])
        pdf(body, OUT / "pdf" / f"{_b.id}.pdf", f'{d_["शीर्षक"]} · {_s.name}')
        SAH_PDF[_b.base] = f"/pdf/{_b.id}.pdf"
        # 🎵 इस ग्रंथ के भजन (data/bhajan.json में "ग्रंथ") — ग्रंथ-पेज पर सबसे ऊपर, हर छंद-पेज पर "🎵 सुनें" बटन
        _gn = d_["शीर्षक"].replace(" ", "")
        _gv = [(b_, r_) for b_, r_ in ALLB if b_.get("ग्रंथ") and (_gn.startswith(b_["ग्रंथ"].replace(" ", "")) or b_["ग्रंथ"].replace(" ", "").startswith(_gn))]
        if _gv:
            SAH_TOP[_b.base] = (_gv, d_["शीर्षक"])
# ग्रंथ के हर पेज के बटनों में उसी ग्रंथ का PDF लिंक
for _base, _pu in SAH_PDF.items():
    _tv = SAH_TOP.get(_base)
    _btn = ""
    if _tv:
        _r = _tv[0][0][1]
        _btn = (f'<button class="yt bj bjs" type="button" data-v="{_r[0]}" data-n="" data-k="{_r[1]}" data-a="{e(_r[2])}" data-t="{e(_r[4])}"' + (f' data-s="{_r[7]}"' if _r[7] else "")
                + f' aria-label="चिरजा सुनें">🎵 सुनें</button><a class="bjall" href="{_base}#bhj">▶ {len(_tv[0])}</a>')
    for _f in (OUT / _base.strip("/")).rglob("index.html"):
        _h = _f.read_text(encoding="utf-8")
        if 'id="fvs"' in _h:
            _h = _h.replace('♡ पसंद</button></div>', f'♡ पसंद</button><a class="pdfb" href="{_pu}" download>📕 PDF</a>{_btn}</div>', 1)
        if _tv and _f.parent == OUT / _base.strip("/") and '<nav class="rtoc' in _h:  # ग्रंथ-पेज: सबसे ऊपर चिरजा
            _row = (f'<div class="bhj" id="bhj"><div class="bhh">🎵 {e(_tv[1])} — सुनें · {len(_tv[0])} वीडियो <small>टैप करें, नीचे वीडियो चलेगा, ऊपर पाठ पढ़ते रहें</small></div><div class="bjr">'
                    + "".join(ytcard(r_[0], r_[1], r_[2], r_[3], r_[4], "", (r_[2]), r_[7]) for b_, r_ in _tv[0] if r_[6] != "अन्य") + "</div>"
                    + (lambda o: f'<details class="bjo"><summary>🎤 अन्य ({len(o)})</summary><div class="bjr">{"".join(ytcard(r_[0], r_[1], r_[2], r_[3], r_[4], "", r_[2], r_[7]) for b_, r_ in o)}</div></details>' if o else "")([x for x in _tv[0] if x[1][6] == "अन्य"]) + "</div>")
            _h = _h.replace('<nav class="rtoc', _row + '<nav class="rtoc', 1)
        _f.write_text(_h, encoding="utf-8")

# PDF लिंक पर संस्करण (?v=) — पुराना PDF फ़ोन/ब्राउज़र की याद से न खुले
_pv = hashlib.sha1(b"".join(p_.read_bytes()[:4096] + str(p_.stat().st_size).encode() for p_ in sorted(OUT.rglob("*.pdf")))).hexdigest()[:8]
for _f in OUT.rglob("*.html"):
    _h = _f.read_text(encoding="utf-8")
    _h2 = _re.sub(r'(href="[^"?]+\.pdf)"', rf'\1?v={_pv}"', _h)
    if _h2 != _h:
        _f.write_text(_h2, encoding="utf-8")
# version.json: खुला पुराना पेज इसे देखकर खुद को नया कर लेता है
(OUT / "version.json").write_text(json.dumps({"v": ASSET_V}), encoding="utf-8")

# service worker (version = content hash)
h = hashlib.sha1()
for f in ("app.js", "app.css", "data.json", "index.html"):
    h.update((OUT / f).read_bytes())
ver = h.hexdigest()[:10]
(OUT / "sw.js").write_text(f"""const V="kc-{ver}",CORE=["/","/manifest.webmanifest","/icon-192.png"];
self.addEventListener("install",e=>{{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!=="kc-pages").map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener("fetch",e=>{{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin||new URL(r.url).pathname.startsWith("/audio/"))return;
if(r.mode==="navigate"){{e.respondWith(fetch(r.url,{{cache:"no-cache",credentials:"same-origin"}}).then(res=>{{const c=res.clone();caches.open("kc-pages").then(x=>x.put(r,c));return res}}).catch(()=>caches.match(r,{{ignoreSearch:true}}).then(m=>m||caches.match("/"))));return}}
e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{if(res.ok){{const c=res.clone();caches.open(V).then(x=>x.put(r,c))}}return res}})))}});
""", encoding="utf-8")
total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
print("built", len(urls), "pages; pdf", (OUT / "karni-chirja.pdf").stat().st_size // 1024, "KB; total", total // 1024, "KB; sw", ver)
