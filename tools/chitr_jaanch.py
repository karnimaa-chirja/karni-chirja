#!/usr/bin/env python3
"""v178 — तस्वीरों की जाँच, जैसे आदमी देखता है: हर मुख्य पेज नीचे तक, और हर आड़ी पट्टी आख़िर तक खिसकाकर.
चलाना: python3 tools/chitr_jaanch.py [पता …]   (पते न दो तो सब मुख्य पेज, हर माँ और कागवाणी)
पकड़ता है: अपनी कोई तस्वीर जो नहीं उतरी या ख़ाली रही, और माँ का कार्ड जिसमें तस्वीर ही नहीं. YouTube के थंबनेल यहाँ नहीं देखे जाते."""
import functools, http.server, re, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path(__file__).resolve().parent.parent / "public"
BINA = {"suva", "birvad"}  # इन माँओं की तस्वीर अभी मिली ही नहीं; मिले तो यहाँ से हटाओ
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
JS = """async () => {
  const z = t => new Promise(r => setTimeout(r, t));
  for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await z(60); }
  for (const p of document.querySelectorAll('.hs,.shw,.prr')) { if (p.scrollWidth < p.clientWidth + 20) continue; p.scrollIntoView({block:'center'}); await z(50); for (let k = 0; k < 60; k++) { const x = p.scrollLeft; p.scrollLeft = x + p.clientWidth * .9; await z(70); if (p.scrollLeft === x) break; } }
  await z(500); const o = [];
  for (const i of document.querySelectorAll('img')) { const s = i.currentSrc || i.src || '', l = i.getAttribute('data-lz') || i.getAttribute('data-src'); if (/ytimg/.test(s + l)) continue; if (l && !i.closest('.shw,details:not([open])')) o.push('नहीं उतरी: ' + l); else if (s && !s.startsWith('data:') && i.complete && !i.naturalWidth) o.push('टूटी: ' + s.replace(location.origin, '')); }
  for (const a of document.querySelectorAll('.mj .mph')) o.push('माँ की तस्वीर नहीं: ' + a.className.split('mph-')[1]);
  return o; }"""
def dekho(L=None):
    L = L or ["/", "/chirja/", "/kalakar/", "/special/", "/sahitya/", "/about/", "/samaj/", "/samaj/tasveer/", "/samaj/tasveer/dula-kag/", "/sahitya/dula-kag/", "/sahitya/dula-kag/kagvani-3/", "/sahitya/dula-kag/kagvani-4/", *(f"/mata/{p.parent.name}/" for p in sorted((OUT / "mata").glob("*/index.html")))]
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(OUT))); threading.Thread(target=s.serve_forever, daemon=True).start(); G = {}; bina = set()
    with sync_playwright() as p:
        b = p.chromium.launch(); c = b.new_context(viewport={"width": 390, "height": 780}, is_mobile=True, has_touch=True, service_workers="block"); c.route(re.compile(r"^https?://(?!127)"), lambda r: r.abort())
        for u in L:
            if not (OUT / u.strip("/") / "index.html").exists(): continue
            g = c.new_page(); g.on("pageerror", lambda e, u=u: G.setdefault(u, []).append(f"JS: {e}")); g.goto(f"http://127.0.0.1:{s.server_port}{u}"); g.wait_for_timeout(300)
            for x in dict.fromkeys(g.evaluate(JS)):
                if x.startswith("माँ की") and x.split(": ")[1] in BINA: bina.add(x.split(": ")[1])
                else: G.setdefault(u, []).append(x)
            g.close()
    for u, x in G.items(): print("✗", u, *x[:8], sep="\n    ")
    print(f"{'✗' if G else '✓'} तस्वीरें: {len(L)} पेज आख़िर तक खिसकाकर देखे, गड़बड़ {sum(map(len, G.values()))}" + (f"; जिनकी तस्वीर मिलनी बाकी: {', '.join(sorted(bina))}" if bina else "")); return not G
if __name__ == "__main__": sys.exit(not dekho(sys.argv[1:]))
