#!/usr/bin/env python3
"""v179 — लिपि और चौड़ाई की जाँच: मूल गुजराती रचना का हर पेज फ़ोन के आकार में, देवनागरी और गुजराती दोनों में खोलकर।
चलाना: python3 tools/lipi_jaanch.py [पते …]
पकड़ता है: (1) पहली बार देवनागरी न खुले; (2) पाठ सिकुड़ी पट्टी में हो; (3) देवनागरी में गुजराती अक्षर बचे, या गुजराती में मूल पाठ न दिखे; (4) पंक्ति या मूल पाठ की गिनती दोनों में अलग।"""
import functools, http.server, re, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path(__file__).resolve().parent.parent / "public"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
JS = r"""v => { const r = document.querySelector('.ptx[data-lp]'); if (!r) return null; const p = r.getAttribute('data-lp'); if (v) r.setAttribute('data-lp', v);
  document.documentElement.classList.remove('noar','arbh'); const o = {p, w: [], g: [], n: 0};
  r.querySelectorAll('.gc,.mtl').forEach(x => x.style.contentVisibility = 'visible');
  r.querySelectorAll('.gc').forEach(c => { let k = 0; c.querySelectorAll('.ln').forEach(l => { const b = l.getBoundingClientRect(); if (!b.height) return; k++; if (b.width < c.clientWidth * .75) o.w.push(Math.round(b.width) + 'px ' + l.textContent.slice(0, 40)); }); o.n += k; if (!k) o.w.push('ख़ाली छंद ' + c.id); });
  const t = document.createTreeWalker(r, 4); let n; while (n = t.nextNode()) if (/[\u0A80-\u0AFF]/.test(n.data) && !n.parentElement.closest('.lpp') && n.parentElement.getClientRects().length) o.g.push(n.data.trim().slice(0, 60)); return o; }"""
def dekho(L=None):
    L = L or sorted("/" + str(f.parent.relative_to(OUT)) + "/" for f in OUT.glob("sahitya/**/index.html") if 'class="ptx" data-lp=' in f.read_text(encoding="utf-8"))
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(OUT))); threading.Thread(target=s.serve_forever, daemon=True).start(); G = {}
    with sync_playwright() as p:
        b = p.chromium.launch(); c = b.new_context(viewport={"width": 390, "height": 780}, is_mobile=True, has_touch=True, service_workers="block"); c.route(re.compile(r"^https?://(?!127)|\.(webp|jpg|png)"), lambda r: r.abort()); g = c.new_page()
        for u in L:
            g.goto(f"http://127.0.0.1:{s.server_port}{u}", wait_until="load"); d = g.evaluate(JS, ""); x = G.setdefault(u, [])
            if not d: x.append("लिपि का पाठ नहीं मिला"); continue
            if d["p"] != "d": x.append("पहली बार देवनागरी नहीं: " + d["p"])
            d = g.evaluate(JS, "d"); q = g.evaluate(JS, "g")
            x += ["सिकुड़ा: " + y for y in d["w"][:3] + q["w"][:3]] + ["देवनागरी में गुजराती: " + y for y in d["g"][:4]]
            if d["n"] != q["n"] or not d["n"]: x.append(f"पंक्तियाँ अलग: {d['n']} / {q['n']}")
            if not q["g"]: x.append("गुजराती में मूल पाठ नहीं")
    G = {u: x for u, x in G.items() if x}
    for u, x in list(G.items())[:25]: print("✗", u, *x, sep="\n    ")
    print(f"{'✗' if G else '✓'} लिपि: {len(L)} पेज दोनों लिपियों में देखे, गड़बड़ वाले {len(G)}"); return not G
if __name__ == "__main__": sys.exit(not dekho(sys.argv[1:]))
