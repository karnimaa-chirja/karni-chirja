"""Build public/ from data/chirja.json.  Usage: python3 tools/build.py [SITE_URL]"""
import hashlib, html, json, os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://karni-chirja.web.app").rstrip("/")
OUT = ROOT / "public"
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
NAME = "करणी माँ की चिरजाएँ"
CREDIT = "संकलन एवं सेवा: विक्रम चारण, बाड़मेर (राजस्थान)"

_poster = (OUT / "poster.pdf").read_bytes() if (OUT / "poster.pdf").exists() else None  # poster.py से बना, मिटना नहीं चाहिए
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "fonts").mkdir(parents=True)
for f in ("m.woff2", "mb.woff2"):
    shutil.copy(ROOT / "fonts" / f, OUT / "fonts" / f)
shutil.copy(ROOT / "src/app.css", OUT / "app.css")
shutil.copy(ROOT / "src/app.js", OUT / "app.js")
(OUT / "data.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
e = html.escape
JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div>'
FOOT = f'<div class="foot">संकलन एवं सेवा: <b>विक्रम चारण</b>, बाड़मेर (राजस्थान)<br><a href="/about/">इस साइट के बारे में</a></div>'


def page(path, title, desc, body, extra_head=""):
    canon = SITE + path
    doc = f"""<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}"><meta name="theme-color" content="#7B1E1E">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/icon-512.png"><meta property="og:locale" content="hi_IN">
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-192.png">
<link rel="preload" href="/fonts/m.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/app.css">{extra_head}
<script>try{{if(localStorage.getItem("dark")==="1")document.documentElement.classList.add("dark");var f=localStorage.getItem("fs");if(f)document.documentElement.style.setProperty("--fs",f+"px")}}catch(e){{}}</script>
</head><body><div id="app">{body}</div><script src="/app.js" defer></script></body></html>"""
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(doc, encoding="utf-8")


def stanzas(c):
    a, parts = 0, []
    for si, s in enumerate(c["s"]):
        if s["k"] == "अंतरा":
            a += 1
        lab = f"अंतरा {a}" if s["k"] == "अंतरा" else s["k"]
        pre = "टे" if s["k"] == "टेर" else str(a) if s["k"] == "अंतरा" else "दो" if s["k"] == "दोहा" else ""
        lines = "".join(f'<div class="ln" id="l{si}-{li}"><i>{pre + "." + str(li + 1) if pre else ""}</i><span>{e(l)}</span></div>' for li, l in enumerate(s["l"]))
        parts.append(f'<div class="st{" tek" if s["k"] == "टेर" else ""}"><div class="h">{lab}</div>{lines}</div>')
    return "".join(parts)


# home
rows = "".join(f'<li><a href="/c/{c["n"]}/"><span class="n">{c["n"]}</span><span><span class="t">{e(c["t"])}</span><span class="tags">{" · ".join(c["tags"])}</span></span></a></li>' for c in D)
home_ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "inLanguage": "hi", "creator": {"@type": "Person", "name": "विक्रम चारण"}}, ensure_ascii=False)
page("/", f"{NAME} — {len(D)} चिरजा, नंबर से खोजें", f"करणी माता और आवड़ माता की {len(D)} चिरजाएँ (चरजा) — नंबर से खोलें, पहले अक्षर से खोजें, बड़े अक्षर, ऑफलाइन, PDF डाउनलोड। Karni Mata chirja lyrics.",
     f'<header class="top">{JAI}<h1>{NAME}</h1></header><div class="wrap"><p>करणी माता और आवड़ माता की {len(D)} चिरजाएँ। हर चिरजा का एक स्थायी नंबर है। Karni Mata &amp; Aavad Mata chirja (charja) lyrics.</p><a class="box slink" href="/sahitya/">📚 साहित्य: ईसरदास जी और अन्य संतों के ग्रंथ →</a><div class="box"><ul class="list">{rows}</ul></div><p><a href="/karni-chirja.pdf">पूरी पुस्तक PDF</a></p>{FOOT}</div>',
     f'<script type="application/ld+json">{home_ld}</script>')

# chirja pages
for c in D:
    n = c["n"]
    ld = json.dumps({"@context": "https://schema.org", "@type": "MusicComposition", "name": f"चिरजा {n} — {c['t']}", "inLanguage": "raj", "about": c["tags"], "url": f"{SITE}/c/{n}/", "isPartOf": {"@type": "Book", "name": NAME}}, ensure_ascii=False)
    nav = (f'<a href="/c/{n-1}/">← {n-1}</a>' if n > 1 else "") + '<a href="/">सूची</a>' + (f'<a href="/c/{n+1}/">{n+1} →</a>' if n < len(D) else "")
    body = (f'<header class="top"><div class="row"><a class="back" href="/" aria-label="सूची">←</a><div>{JAI}<h1>चिरजा {n}</h1></div></div></header>'
            f'<div class="wrap"><h2 style="margin:4px 0 2px;font-size:22px;line-height:1.4">{e(c["t"])}</h2><div class="tags" style="margin-bottom:12px">{" · ".join(c["tags"])} · Karni Mata chirja {n}</div>'
            f'<div class="lyr">{stanzas(c)}</div><div class="nav">{nav}</div>{FOOT}</div>')
    page(f"/c/{n}/", f"चिरजा {n} — {c['t']} | {NAME}", f"चिरजा {n}: {c['t']} — {' , '.join(c['tags'])} माता की चिरजा। Karni Mata chirja {n} lyrics in Hindi/Rajasthani.", body, f'<script type="application/ld+json">{ld}</script>')

# about
page("/about/", f"इस साइट के बारे में | {NAME}", "करणी माँ की चिरजाएँ — उद्देश्य और संकलन।",
     f'<header class="top"><div class="row"><a class="back" href="/" aria-label="सूची">←</a><div>{JAI}<h1>साइट के बारे में</h1></div></div></header>'
     f'<div class="wrap" id="about-tpl"><div class="box"><p>यह साइट करणी माँ, आवड़ माँ और चारण परंपरा की देवियों की चिरजाओं को एक जगह, सरल रूप में सबके लिए उपलब्ध कराने का प्रयास है, ताकि मंदिर में, घर में या सामूहिक पाठ में कोई भी फोन पर आसानी से पढ़कर गा सके।</p>'
     f'<p>हर चिरजा का एक स्थायी नंबर है। सामूहिक पाठ में बस नंबर बोलिए, सब वही चिरजा खोल लेंगे।</p>'
     f'<p>हमारी सांस्कृतिक धरोहर आगे बढ़े, यही उद्देश्य है। आगे महात्मा ईसरदास जी का देवियाण और अन्य डिंगल साहित्य भी जोड़ा जाएगा।</p>'
     f'<p><b>{CREDIT}</b></p><p style="font-size:15px;color:var(--mute)">पाठ जैसे स्रोत पुस्तिका में मिला, वैसा ही रखा गया है। कवियों की रचनाएँ उन्हीं की हैं।</p></div>{FOOT}</div>')

# साहित्य (data/sahitya/ की हर किताब अपने आप)
sys.path.insert(0, str(ROOT / "tools"))
import sahitya
SAH = sahitya.build(ROOT, OUT, page, JAI, FOOT)
if _poster:
    (OUT / "poster.pdf").write_bytes(_poster)

# 404
(OUT / "404.html").write_text((OUT / "index.html").read_text(encoding="utf-8"), encoding="utf-8")

# manifest + icons
(OUT / "manifest.webmanifest").write_text(json.dumps({"name": NAME, "short_name": "चिरजाएँ", "lang": "hi", "start_url": "/", "scope": "/", "display": "standalone", "background_color": "#FFF8E7", "theme_color": "#7B1E1E",
    "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, ensure_ascii=False), encoding="utf-8")
from PIL import Image, ImageDraw, ImageFont
for sz in (192, 512):
    im = Image.new("RGB", (sz, sz), "#7B1E1E")
    d = ImageDraw.Draw(im)
    d.ellipse([sz * .08, sz * .08, sz * .92, sz * .92], fill="#E2711D")
    f = ImageFont.truetype(str(ROOT / "fonts/mb.ttf"), int(sz * .42), layout_engine=ImageFont.Layout.RAQM)
    d.text((sz / 2, sz * .5), "माँ", font=f, fill="#FFF8E7", anchor="mm")
    im.save(OUT / f"icon-{sz}.png")

# sitemap, robots, llms.txt
urls = ["/", "/about/"] + [f"/c/{c['n']}/" for c in D] + SAH
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
(OUT / "llms.txt").write_text(f"# {NAME}\n\n> करणी माता और आवड़ माता की {len(D)} चिरजाएँ (Charan devotional songs, Rajasthani). हर चिरजा का स्थायी नंबर है। {CREDIT}\n\n" + "\n".join(f"- [चिरजा {c['n']}: {c['t']}]({SITE}/c/{c['n']}/)" for c in D) + ("\n\n## साहित्य\n\n- [संतों के ग्रंथ]({SITE}/sahitya/)" if SAH else "") + "\n", encoding="utf-8")

# book PDF
from weasyprint import HTML, CSS
font = (ROOT / "fonts/m.ttf").as_uri(); fontb = (ROOT / "fonts/mb.ttf").as_uri()
toc = "".join(f'<div class="toc"><span>{c["n"]}. {e(c["t"])}</span></div>' for c in D)
chs = "".join(f'<section><h2>चिरजा {c["n"]}</h2><p class="tg">{" · ".join(c["tags"])}</p>{stanzas(c)}</section>' for c in D)
book = f"""<html lang="hi"><body><div class="cover"><p class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</p><h1>{NAME}</h1><p>{len(D)} चिरजाएँ</p><p class="cr">{CREDIT}</p><p class="url">{SITE.replace('https://','')}</p></div>
<div class="tocw"><h2>सूची</h2>{toc}</div>{chs}</body></html>"""
css = f"""@font-face{{font-family:M;src:url({font});font-weight:400}}@font-face{{font-family:M;src:url({fontb});font-weight:700}}
@page{{size:A4;margin:16mm 16mm 18mm;@bottom-center{{content:"{NAME} · " counter(page);font-family:M;font-size:9pt;color:#7a6553}}}}
body{{font-family:M;font-size:15pt;line-height:1.6;color:#1a1008}}
.cover{{text-align:center;padding-top:60mm;page-break-after:always}}.cover h1{{font-size:34pt;color:#7B1E1E;margin:10mm 0 4mm}}.jai{{color:#E2711D;font-size:14pt}}.cr{{margin-top:40mm;font-weight:700}}.url{{color:#7a6553}}
.tocw{{page-break-after:always}}.toc{{font-size:12pt;line-height:1.5}}h2{{color:#7B1E1E;font-size:20pt;margin:0 0 1mm}}.tg{{color:#7a6553;font-size:11pt;margin:0 0 3mm}}
section{{page-break-before:always}}.st{{margin:0 0 4mm;break-inside:avoid}}.st.tek{{background:#FDEBD3;padding:2mm 3mm;border-radius:2mm}}.h{{font-size:10pt;color:#7B1E1E;font-weight:700}}
.ln{{display:flex}}.ln i{{font-style:normal;font-size:8pt;color:#9a8673;width:9mm;flex:none;padding-top:2mm}}"""
HTML(string=book).write_pdf(OUT / "karni-chirja.pdf", stylesheets=[CSS(string=css)])

# service worker (version = content hash)
h = hashlib.sha1()
for f in ("app.js", "app.css", "data.json", "index.html"):
    h.update((OUT / f).read_bytes())
ver = h.hexdigest()[:10]
(OUT / "sw.js").write_text(f"""const V="kc-{ver}",CORE=["/","/app.css","/app.js","/data.json","/fonts/m.woff2","/fonts/mb.woff2","/manifest.webmanifest","/icon-192.png"];
self.addEventListener("install",e=>{{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!=="kc-pages").map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener("fetch",e=>{{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
if(r.mode==="navigate"){{e.respondWith(fetch(r).then(res=>{{const c=res.clone();caches.open("kc-pages").then(x=>x.put(r,c));return res}}).catch(()=>caches.match(r,{{ignoreSearch:true}}).then(m=>m||caches.match("/"))));return}}
e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{if(res.ok){{const c=res.clone();caches.open(V).then(x=>x.put(r,c))}}return res}})))}});
""", encoding="utf-8")
total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
print("built", len(urls), "pages; pdf", (OUT / "karni-chirja.pdf").stat().st_size // 1024, "KB; total", total // 1024, "KB; sw", ver)
