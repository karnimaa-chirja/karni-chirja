"""v181: शेयर की पूरी जाँच: हर तरह का पेज × हर लेआउट × दोनों नाप × दोनों लिपि. हर चीज़ पर 7+ लेआउट, 5 अलग संदेश, एक ही लिंक, गुजराती में देवनागरी न रहे, अक्षर बहुत छोटे न हों.
  python3 tools/share_jaanch.py [public]            → गिनती और गड़बड़
  python3 tools/share_jaanch.py [public] --dekho X  → X फ़ोल्डर में हर पेज की सब फ़ोटो एक साथ (देखने के लिए)"""
import base64, http.server, io, re, sys, threading
from pathlib import Path
R = Path(__file__).resolve().parent.parent
PEJ = {"chirja": "/c/12/", "saath": "/c/9/", "maa": "/mata/karni/", "maa2": "/mata/rajal/", "parcha": "/mata/karni/charitra/", "parcha2": "/mata/karni/charitra/#pc", "sunomaa": "/sahitya/suno/maa-karni/", "gkavi": "/samaj/kavi/", "kkavi": "/kosh/kavi/3/", "kalakar": "/kalakar/narayandan/", "kavi": "/sahitya/kesari-singh-ji/", "kavi2": "/sahitya/dula-kag/", "arth": "/sahitya/isardas-ji/hala-jhala/", "kagchhand": "/sahitya/dula-kag/kagvani-3/k/11/#gc", "chhand": "/sahitya/isardas-ji/hala-jhala/#gc", "hariras": "/sahitya/isardas-ji/hariras/", "gujarati": "/sahitya/dula-kag/kagvani-3/k/53/", "kosh": "/kosh/r/580/", "lekh": "/sahitya/", "vishay": "/vishay/veer-ras/", "tasveer": "/samaj/tasveer/shyamaldas/", "gaon": "/samaj/gaon/", "gram": "/samaj/gaon/bhadresh/", "special": "/special/", "jagran": "/jagran/", "aarti": "/aarti-darshan/", "suno": "/sahitya/suno/", "home": "/", "page": "/about/"}
JS = """async ([dekho, lipi]) => { const S = window.__kcSH, J = S._j, ch = location.hash === '#gc' ? document.querySelector('.gc .gn') : location.hash === '#pc' ? document.querySelector('.pc [data-sh]') : document.querySelector('.tsh'), it = S.itemOf(ch), A = await J.tayyar(it), LL = J.kaun(it, A), o = {k: it.k, u: it.u, t: it.t, L: LL, P: !!A.P, aur: (it.aur || []).length, baat: [it.jh, it.ar, it.n, it.by, /^(home|gaon|gram|vishay|special|page|parcha|maa|suno)$/.test(it.k) ? it.t : ''].join(' ¦ '), M: [0,1,2,3,4].map(n => S.patra(it, 0, n)), pura: S.patra(it, 1), nap: {}, img: []};
  for (const f of ['g', 's']) for (const l of LL) { const c = J.bana(it, l, f, A, dekho ? .3 : .2); o.nap[l + f] = +c.nap.toFixed(2); if (dekho) o.img.push([l + f, c.toDataURL('image/jpeg', .85)]); }
  c = J.bana(it, LL[0], 'g', A, 1); await new Promise((a, b) => c.toBlob(z => { o.kb = z.size >> 10; a(); }, 'image/jpeg', .9)); return o; }"""
def jaanch(OUT, dekho=None, sirf=None):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(s, *a, **k): super().__init__(*a, directory=str(OUT), **k)
        def log_message(s, *a): pass
    S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=S.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{S.server_port}"; bad = []; n_ = 0
    PX = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/"
    from PIL import Image
    im = Image.new("RGB", (480, 360), "#000"); im.paste("#7A5A8E", (0, 45, 480, 315)); b_ = io.BytesIO(); im.save(b_, "JPEG"); TH = b_.getvalue()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lipi in ("", "gu"):
            c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, service_workers="block"); c.route(re.compile(r"^https?://(?!127)"), lambda r: r.fulfill(body=TH, content_type="image/jpeg", headers={"access-control-allow-origin": "*"}) if "ytimg" in r.request.url else r.abort())
            c.add_init_script(f"try{{localStorage.setItem('kc_x','1')}}catch(e){{}}"); g = c.new_page(); E = []; g.on("pageerror", lambda e: E.append(str(e)[:160])); g.on("console", lambda m: E.append(m.text[:160]) if m.type == "warning" and "rror" in m.text else None)
            if lipi: g.goto(B + "/about/?lipi=gu"); g.wait_for_timeout(300)
            for nm, u in PEJ.items():
                if sirf and nm not in sirf: continue
                try:
                    g.goto(B + u); g.wait_for_timeout(500); g.evaluate("document.querySelector('.tsh').click()"); g.wait_for_function("window.__kcSH && document.querySelector('#shs')", timeout=15000)
                    if u[-3:] in ("#gc", "#pc"): g.evaluate("h=>{location.hash=h}", u[-3:])
                    o = g.evaluate(JS, [bool(dekho), lipi])
                except Exception as x: bad.append(f"शेयर {lipi or 'd'} {nm}: {str(x)[:200]} {E[-2:]}"); continue
                n_ += len(o["nap"]); W = f"शेयर {lipi or 'देव'} {nm} ({o['k']})"
                if lipi and nm == "kagchhand": o["baat"] = o["t"]  # यहाँ भाव पुस्तक की असली गुजराती टीका है; उसका "કે" गुजराती शब्द है, हिंदी नहीं
                if lipi and re.search(r"(^|[\s“])(હૈ|હૈં|ઔર|મેં|કો|સે|કા|કી|કે|પર ભી|થા|થે|વાલે|યહ|વહ|રચનાએઁ|રચનાએં|ચિરજાએઁ|ચિરજાએં)(?=[\s,.।:]|$)", re.sub("મુખ્ય રચનાઓ:.*|“[^”]*”", "", g.evaluate("s=>s", o["baat"]))) or lipi and re.search("[\u0904-\u0939]", re.sub("मुख्य रचनाएँ:.*|મુખ્ય રચનાઓ:.*|[^¦]* ¦ ?$", "", o["baat"]) if o["k"] not in ("kavi", "kalakar", "chirja", "saath", "arth", "rachna", "chhand", "lekh", "tasveer", "maa", "parcha", "suno", "vishay", "gram") else ""): bad.append(f"{W}: गुजराती शेयर में हिंदी बात: {o['baat'][:160]}")  # v182
                if len(o["L"]) < 7: bad.append(f"{W}: सिर्फ़ {o['L']}")
                if len(set(o["M"])) < 5: bad.append(f"{W}: संदेश एक जैसे")
                for i, m in enumerate(o["M"] + [o["pura"]]):
                    if m.count("https://") != 1 or "undefined" in m or "[object" in m: bad.append(f"{W} संदेश {i}: लिंक या पाठ गड़बड़: {m[:120]}")
                    if lipi and re.search("[\u0904-\u0939]", m): bad.append(f"{W} संदेश {i}: गुजराती में देवनागरी: {re.search('[\u0900-\u0939].{0,40}', m)[0]}")
                    if not lipi and re.search("[\u0a81-\u0aef]", m): bad.append(f"{W} संदेश {i}: देवनागरी में गुजराती")
                    if i < 5 and len(m) > 1100 and o["k"] != "jagran": bad.append(f"{W} संदेश {i}: बहुत लंबा {len(m)}")
                if not lipi and (z := re.search(r"पुस्तक की टीका|(?:^|\s)(?:छे|नथी|हती|एटले)(?=[\s.,)]|$)|[\d०-९] थी [\d०-९]", o["t"] + " ¦ " + (o["baat"].split(" ¦ ") + [""])[1])): bad.append(f"{W}: हिंदी शेयर के नाम या भाव में गुजराती वाक्य: {z[0]}")  # v191
                kam = {k: v for k, v in o["nap"].items() if v < .6}
                if kam: bad.append(f"{W}: अक्षर छोटे {kam}")
                if dekho:
                    D = Path(dekho); D.mkdir(exist_ok=True, parents=True); I = [Image.open(io.BytesIO(base64.b64decode(z.split(",")[1]))) for _, z in o["img"]]; k = len(o["L"]); w = 330; s = Image.new("RGB", (w * k, 412 + 584), "white")
                    for i, z in enumerate(I): s.paste(z, (w * (i % k), 412 if i >= k else 0))
                    s.save(D / f"{nm}-{lipi or 'd'}.jpg", quality=86); (D / f"{nm}-{lipi or 'd'}.txt").write_text("\n\n=====\n\n".join(o["M"]), encoding="utf-8"); print(nm, lipi, o["k"], o["L"], o["aur"], o["kb"], "KB", kam)
            if E: bad.append(f"शेयर {lipi or 'd'} त्रुटि: {E[:3]}")
            c.close()
        b.close()
    print(f"शेयर: {n_} फ़ोटो, {len(PEJ)} तरह के पेज, दोनों लिपि जाँचे"); return bad
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; d = a.pop() if "--dekho" in sys.argv else None
    B = jaanch(Path(a[0]) if a else R / "public", d); print("\n".join(B) or "✓ सब ठीक")
