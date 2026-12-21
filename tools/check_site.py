"""टूट-जाँच (v40): python3 tools/check_site.py [--quick]
public/ के हर पेज के अंदरूनी लिंक, 65 /c/N/ पते, चिरजा-पाठ, और हर तरह के पेज पर 360/390 px में JS error व बाहर निकलता हिस्सा."""
import functools, html, http.server, json, re, sys, threading
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "public"; bad = []
def exists(u):
    u = unquote(re.split(r"[?#]", u)[0]).lstrip("/"); p = OUT / u
    return p.is_file() or (p / "index.html").is_file() or u.startswith("sahitya/isardas-ji/hariras-kh/")
seen = {}; pages = list(OUT.rglob("index.html")); more = list((OUT / "more").glob("*.json"))
for f in pages + more:
    t = f.read_text(encoding="utf-8").replace('\\"', '"')
    ids = set(re.findall(r'\bid="([^"]+)"', t))
    for u in set(re.findall(r'(?:href|src|data-more|data-flow)="([^"]+)"', t)):
        u = html.unescape(u)
        if u.startswith("#"):
            if f.suffix == ".html" and u[1:] and unquote(u[1:]) not in ids: bad.append(f"टूटा # {u} — {f.relative_to(OUT)}")
        elif u.startswith("/") and not u.startswith("//"):
            if u not in seen: seen[u] = exists(u)
            if not seen[u]: bad.append(f"टूटा लिंक {u} — {f.relative_to(OUT)}")
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
lines = {c["n"]: [l for s in c["s"] for l in s["l"]] for c in D}
if sorted(lines) != list(range(1, 66)): bad.append("65 चिरजाओं के नंबर ठीक नहीं")
for n, L in lines.items():
    p = OUT / f"c/{n}/index.html"
    got = [html.unescape(x) for x in re.findall(r'<div class="ln[^"]*" id="l\d+-\d+"><span>(.*?)</span></div>', p.read_text(encoding="utf-8"), re.S)] if p.exists() else None
    if got != L: bad.append(f"चिरजा {n}: पाठ अलग या पेज नहीं")
print(f"लिंक: {len(pages)} पेज, {len(seen)} अलग पते; 65 चिरजा-पाठ जाँचे; गड़बड़ {len(bad)}")
# v41: जुड़ाव-नाप — मुख्य पेज से हर पेज तक रास्ता, और किस प्रकार के पेज से किस तक
import collections
KIND = {"c": "चिरजा", "chirja": "चिरजा", "mata": "माँ", "kalakar": "कलाकार", "sahitya": "साहित्य", "kosh": "कोश"}
kind = lambda u: KIND.get(u.strip("/").split("/")[0], "अन्य")
G = {}
for f in pages:
    t = f.read_text(encoding="utf-8")
    if '<nav class="tabbar' not in t: continue
    b = t[t.index('<div id="app">'):t.index('<nav class="tabbar')]
    for m in re.findall(r'data-more="([^"?]+)', b): b += (OUT / m.strip("/")).read_text(encoding="utf-8").replace('\\"', '"')
    for m in re.findall(r'data-flow="([^"?]+)', b): b += "".join(f'href="{x["u"]}"' for x in json.load(open(OUT / m.strip("/"), encoding="utf-8"))["items"])
    u = "/" if f.parent == OUT else "/" + f.parent.relative_to(OUT).as_posix() + "/"
    G[u] = {unquote(re.split("[?#]", html.unescape(x))[0]) for x in re.findall(r'href="(/[^"]*)"', b)}
dist = {"/": 0}; q = ["/"]
for u in q:
    for v in G.get(u, ()):
        if v in G and v not in dist: dist[v] = dist[u] + 1; q.append(v)
OKL = {"/khata/", "/sankalankarta/"}  # नीचे की पट्टी से / जान-बूझकर छिपा
for u in G:
    if u not in dist and u not in OKL: bad.append(f"अकेला पेज (कोई रास्ता नहीं): {u}")
print(f"जुड़ाव: {len(dist)} पेज, सबसे दूर {max(dist.values())} टैप")
K5 = ["चिरजा", "माँ", "कलाकार", "साहित्य", "कोश"]
for a in K5:
    us = [u for u in G if kind(u) == a]
    print(f"  {a} ({len(us)}): " + " · ".join(f"{b} {sum(any(kind(v) == b and v != u for v in G[u]) for u in us)}" for b in K5))
if "--quick" not in sys.argv:
    from playwright.sync_api import sync_playwright
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(OUT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{srv.server_port}"
    P = ["/", "/chirja/", "/chirja/?d=करणी", "/sahitya/", "/sahitya/isardas-ji/", "/sahitya/isardas-ji/hariras/", "/sahitya/isardas-ji/deviyaan/", "/sahitya/isardas-ji/hariras/9/", "/sahitya/mahadan-ji/isardas-vani/", "/sahitya/mahadan-ji/isardas-aarti/",
         "/kosh/", "/kalakar/", "/kalakar/narayandan/", "/khata/", "/pasand/", "/about/", "/mata/", "/sankalankarta/"] + [f"/mata/{x.name}/" for x in sorted((OUT / "mata").iterdir()) if x.is_dir()] + [f"/c/{n}/" for n in range(1, 66)]
    JS = """()=>{const W=innerWidth,o=[];for(const x of document.querySelectorAll('#app *,.tabbar *')){const r=x.getBoundingClientRect();if(!r.width||r.right<=W+1)continue;let c=0;for(let q=x.parentElement;q;q=q.parentElement)if(getComputedStyle(q).overflowX!='visible'){c=1;break}if(!c)o.push(x.className||x.tagName)}return [document.documentElement.scrollWidth-W,o.slice(0,3)]}"""
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (360, 390):
            c = b.new_context(viewport={"width": w, "height": 780}, is_mobile=True, has_touch=True, service_workers="block")
            c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            for u in P:
                g = c.new_page(); er = []; g.on("pageerror", lambda x: er.append(str(x)[:120]))
                g.goto(base + u, wait_until="load"); g.wait_for_timeout(250)
                m = re.match(r"/c/(\d+)/", u)
                if m:
                    try:
                        g.wait_for_selector("#flow article", timeout=4000)
                        L = g.evaluate("n=>[...document.querySelectorAll('#flow article[data-n=\"'+n+'\"] .ln span')].map(x=>x.textContent)", m.group(1))
                        if L != lines[int(m.group(1))]: bad.append(f"{u} {w}px: स्क्रीन पर पाठ अलग")
                    except Exception as x: bad.append(f"{u} {w}px: पाठ नहीं खुला {str(x)[:60]}")
                sw, off = g.evaluate(JS)
                if sw > 0 or off: bad.append(f"{u} {w}px: बाहर निकला {sw}px {off}")
                if er: bad.append(f"{u} {w}px: JS {er}")
                g.close()
            c.close()
        b.close()
    print(f"स्क्रीन: {len(P)} पेज × 360/390 px जाँचे")
print("\n".join(bad[:40]) or "✓ सब ठीक"); sys.exit(1 if bad else 0)
