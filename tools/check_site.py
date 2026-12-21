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
