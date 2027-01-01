"""v205: फ़ोन जैसे ब्राउज़र में पेज सचमुच खोलकर देखना कि पढ़ने वाले को पाठ दिखता है या नहीं (HTML में होना काफ़ी नहीं; CSS या app.js छिपा दे तो भी पकड़े).
  python3 tools/khula_dekho.py [public] [कितने kosh/r]  → ख़ाली दिखता पढ़ने का पन्ना, JS की ग़लती, 390 px से बाहर जाता पेज"""
import http.server, random, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
P = Path(sys.argv[1] if len(sys.argv) > 1 else "public"); N = int(sys.argv[2]) if len(sys.argv) > 2 else 250
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(P), **k)
    def log_message(s, *a): pass
def patte():
    K = ["/" + str(f.parent.relative_to(P)) + "/" for d in ("sahitya", "kosh/kavi", "kosh/r", "vishay", "mata", "samaj", "special", "jagran", "bhav") for f in P.joinpath(d).rglob("index.html")]
    R = [u for u in K if u.startswith("/kosh/r/")]; B = [u for u in K if not u.startswith(("/kosh/r/", "/samaj/tasveer")) and not ("/k/" in u and not u.endswith("/k/1/"))]; random.seed(5); return B + random.sample(R, min(N, len(R)))
JS = """()=>{const o=[];document.querySelectorAll('.ptx,.rread,.khl').forEach(e=>{if(e.closest('details:not([open])'))return;const t=e.innerText.replace(/\\s/g,''),r=e.getBoundingClientRect();if((t.length<40&&!e.querySelector('img,[data-v]'))||r.height<40)o.push('ख़ाली दिखता है: '+e.className.slice(0,20)+' '+t.length)});
if(document.documentElement.scrollWidth>innerWidth+1)o.push('चौड़ाई '+document.documentElement.scrollWidth);if(document.querySelector('.wrap')&&document.querySelector('.wrap').innerText.trim().length<60)o.push('पूरा पेज ख़ाली');return o}"""
def kaam(U, B):
    bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(); c = b.new_context(viewport={"width": 390, "height": 800}, is_mobile=True, has_touch=True, service_workers="block"); c.route(lambda u: "127.0.0.1" not in u, lambda r: r.abort())
        g = c.new_page(); E = []; g.on("pageerror", lambda e: E.append(str(e)[:120]))
        for u in U:
            E.clear()
            try: g.goto(B + u, wait_until="load", timeout=20000); g.wait_for_timeout(120); bad += [(u, x) for x in g.evaluate(JS) + ["JS: " + x for x in E]]
            except Exception as x: bad.append((u, "नहीं खुला: " + str(x)[:80]))
    return bad
if __name__ == "__main__":
    http.server.ThreadingHTTPServer.handle_error = lambda *a: None  # अगले पेज पर जाते समय अधूरी फ़ाइल का शोर नहीं
    S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=S.serve_forever, daemon=True).start(); U = patte(); n = 4
    with ThreadPoolExecutor(n) as ex: bad = sum(ex.map(lambda i: kaam(U[i::n], f"http://127.0.0.1:{S.server_port}"), range(n)), [])
    print(f"{len(U)} पेज फ़ोन की तरह खोले; {len(bad)} दोष"); print("\n".join(f"  ✗ {a}: {b}" for a, b in bad[:60])); sys.exit(bool(bad))
