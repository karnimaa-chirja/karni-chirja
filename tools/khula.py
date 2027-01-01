"""v202 (विक्रम जी): "पुस्तक खोलते हैं तो सीधा ही पुस्तक खुल जानी चाहिए"; कवि की एक ही रचना हो तो परिचय के नीचे वही खुली मिले.
jagah(पता) पेज में जगह छोड़ता है; build के अंत में bharo(OUT) उसी पते के बने हुए पेज से पाठ (अर्थ समेत) उठाकर वहाँ रखता है.
इसलिए पाठ एक ही जगह बनता है, यहाँ अलग नहीं लिखा जाता. नई रचना या नया कवि जुड़े तो अपने-आप."""
import re
from pathlib import Path
A, B = '<div class="ptx"', "</article></div>"
RX = re.compile(r'<div data-khula="([^"]+)" data-kht="([^"]*)" data-khb="([^"]*)"></div>')


def jagah(u, t="", by=""): return f'<div data-khula="{u}" data-kht="{t}" data-khb="{by}"></div>'


def kavi(r, e, KR, S):
    """कवि के पेज पर अकेली रचना: सोने की पोथी पर नाम, और नीचे पाठ"""
    M = r["खंड"]; b = S.base(r); n = len(M); k = S.KV[r["कवि"]]["नाम"]
    return (f'<div class="box binfo gbi mukh khm"><h2 class="pn ch mk{" lm" if len(r["शीर्षक"]) > 26 else ""}" id="rachna"><b>{e(r["शीर्षक"])}</b></h2>' + (f'<p class="sub">{e(r["उपशीर्षक"])}</p>' if r.get("उपशीर्षक") else "")
            + f'<small class="bcount">{e(r["विधा"])} · {S.ginti(r)}</small></div>' + jagah(b + ("k/1/" if n > 1 else ""), e(r["शीर्षक"]), e(k))
            + (f'<div class="nav"><a href="{b}#suchi">सूची, {n} भाग</a><a href="{b}k/2/">अगला भाग →</a></div>' if n > 1 else "") + f'<p class="khp"><a class="chip" href="{b}">इस रचना का पेज: वीडियो, श्रेय और संदर्भ ›</a></p>')


def sant(b, KR, ginti):
    """v205: साहित्य के पुराने ढाँचे (tools/sahitya.py) वाले कवि की अकेली पुस्तक"""
    t = b.d["शीर्षक"]; k = b.sant.name; e = KR.e
    return (f'<div class="box binfo gbi mukh khm"><h2 class="pn ch mk{" lm" if len(t) > 26 else ""}" id="rachna"><b>{e(t)}</b></h2>' + (f'<p class="sub">{e(b.d["उपशीर्षक"])}</p>' if b.d.get("उपशीर्षक") else "") + f'<small class="bcount">{e(ginti)}</small></div>'
            + jagah(b.base, e(t), e(k)) + f'<p class="khp"><a class="chip" href="{b.base}">इस रचना का पेज: वीडियो, श्रेय और संदर्भ ›</a></p>')


def pura(h, i):
    """i से शुरू होने वाला <div> अपने बंद होने तक"""
    n = 0
    for m in re.finditer(r"<div\b|</div>", h[i:]):
        n += 1 if m[0] != "</div>" else -1
        if not n: return h[i:i + m.end()]
    raise AssertionError("khula: <div> बंद नहीं हुआ")


LK = re.compile(r'<h2 class="sec[^"]*"[^>]*>((?:(?!</h2>).)*?)(?: <small class="cnt">1</small>)?</h2><div class="(?:lkg|pnn|pan|pgr|plg)[^"]*">((?:(?!<h2|<details).)*?)</div>(?=<h2|<details|<div class="nav|<p|<section|<a class="card|\s*$)', re.S)
def ekla(OUT):
    """v205: ज्ञान-कोश में जिसका एक ही लेख, बात या जीवनी है, वह भी नाम की अकेली पंक्ति नहीं, खुला हुआ पाठ"""
    n, baki = 0, []
    for f in sorted(Path(OUT, "kosh/kavi").glob("*/index.html")):
        h = f.read_text(encoding="utf-8"); i = h.find('<div class="wrap'); j = h.find('<h2 class="sec">माँ का गुणगान', i); a = h[i:j]
        if "data-khula=" in a or j < 0: continue
        L = list(dict.fromkeys(re.findall(r'href="(/(?:kosh/r/\d+|sahitya/[\w-]+/[\w-]+)/)"', a)))
        if len(L) != 1: continue
        m = next((m for m in LK.finditer(a) if L[0] in m[2]), None)
        if not m and (m := re.search(r'<a class="card srow" href="' + re.escape(L[0]) + r'">(?:(?!</a>).)*<b>(?:(?!</a>).)*</a>', a, re.S)):  # सिर्फ़ "पूरा परिचय" की पंक्ति थी: वही जीवनी यहीं खुले
            g = (Path(OUT) / L[0].strip("/") / "index.html").read_text(encoding="utf-8"); t = re.search(r"<h1[^>]*>(.*?)</h1>", g, re.S)[1]; x = None
        elif m: t = re.search(r"<b>(.*?)</b>", m[2], re.S)[1]; x = re.search(r"<small>(.*?)</small>", m[2], re.S)
        if not m: baki.append("/" + str(f.parent.relative_to(OUT)) + "/"); continue
        k = re.search(r"<h2[^>]*>(.*?)</h2>", a, re.S)[1]; k = re.sub("<[^>]+>", "", k)
        naya = (f'<div class="box binfo gbi mukh khm"><h2 class="pn ch mk{" lm" if len(t) > 26 else ""}{" xm" if len(t) > 52 else ""}" id="rachna"><b>{t}</b></h2>' + (f'<small class="bcount">{x[1]}</small>' if x else "") + "</div>" + jagah(L[0], t, k) + f'<p class="khp"><a class="chip" href="{L[0]}">इसका अपना पेज ›</a></p>')
        b = a[:m.start()] + naya + a[m.end():]; b = re.sub(r'<a class="card srow" href="' + re.escape(L[0]) + r'">.*?</a>', "", b, count=1, flags=re.S)
        f.write_text(h[:i] + b + h[j:], encoding="utf-8"); n += 1
    print(f"  📖 अकेला लेख खुला: {n} पेज" + (f"; बचे {baki}" if baki else "")); return n


def path_(OUT, u):
    h = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8")
    if (i := h.find('<div class="rread lyr')) > 0:  # पुराना ढाँचा: अर्थ का बटन साथ वाले डिब्बे में
        x = pura(h, p) if 0 < (p := h.rfind(A, 0, i)) else pura(h, i); return x.replace('href="#', f'href="{u}#')
    i = h.find(A); j = h.find(B, i)
    assert 0 < i < j, f"khula: {u} पर पाठ नहीं मिला"; h = h[i:j + len(B)]
    return h.replace('href="#c', f'href="{u}#c')


def bharo(OUT):
    ekla(OUT); n = 0
    for d in ("sahitya", "kosh/kavi"):
        for f in Path(OUT, d).rglob("index.html"):
            h = f.read_text(encoding="utf-8")
            if "data-khula=" not in h: continue
            def x(m):
                return f'<div class="khl" data-khu="{m[1]}" data-kht="{m[2]}" data-khb="{m[3]}">{path_(OUT, m[1])}</div>'
            h = RX.sub(x, h); i = h.find('<div class="khl"'); k = pura(h, i)
            for v in set(re.findall(r'data-v="([^"]+)"', k)):  # v205: खुले पाठ में जो वीडियो है वह नीचे की पट्टी में दोबारा नहीं
                def y(m):
                    c = int(m[2]) - 1; b = re.sub(r'<div class="kc"><button[^>]*data-v="' + re.escape(v) + r'"(?:(?!</button>).)*</button></div>', "", m[3], flags=re.S)
                    return m[0] if b == m[3] else "" if not c else m[1] + str(c) + b
                z = i + len(k); h = h[:z] + re.sub(r'(<h2 class="sec"[^>]*>(?:(?!</h2>).)*?<small class="cnt">)(\d+)(</small></h2><div class="hs gvs[^"]*"[^>]*>(?:<div class="kc">(?:(?!</button>).)*</button></div>)+(?:</div>)?)', y, h[z:], flags=re.S)
            f.write_text(h, encoding="utf-8"); n += 1
    print(f"  📖 सीधे खुली पुस्तकें: {n} पेज"); return n


def jaanch(OUT, bad):
    for d in ("sahitya", "kosh/kavi", "kosh/r"):
        for f in Path(OUT, d).rglob("index.html"):
            h = f.read_text(encoding="utf-8")
            if "data-khula=" in h: bad.append(f"ख़ाली पुस्तक: {f}")
            for i in [m.start() for m in re.finditer(r'<div class="(?:ptx|rread)\b', h)]:  # v205: विक्रम जी ने पकड़ा: पढ़ने का पन्ना हो पर उसमें पाठ, चित्र या वीडियो न हो
                x = pura(h, i)
                if "<img" not in x and "data-v=" not in x and len(re.sub(r"<[^>]+>|\s", "", x)) < 40: bad.append(f"पढ़ने का पन्ना ख़ाली: {f}")
            if f.parent.parent.name == "kavi" and "khl" not in h and len(set(re.findall(r'href="(/kosh/r/\d+/)"', h[h.find('<div class="wrap'):h.find("माँ का गुणगान")]))) == 1 and "/sahitya/" not in h[h.find('<section class="ptb"'):h.find("माँ का गुणगान")]: bad.append(f"एक ही रचना है, पर खुली नहीं: {f}")
    import kosh  # v205: किसी कवि की कोई रचना, लेख या जीवनी उसके अपने पेज से चुपचाप न छूटे (28 जीवनियाँ छूटी मिली थीं)
    R_ = Path(__file__).resolve().parent.parent; N, S, _ = kosh.pate(R_); H = {}
    for r in kosh.load(R_)["rows"]:
        g = Path(OUT, f"sahitya/{S[r['p']]}" if r["p"] in S else f"kosh/kavi/{N[r['p']]}", "index.html") if r["p"] else None
        if g and g.exists() and Path(OUT, "kosh/r", str(r["id"]), "index.html").exists():
            H.setdefault(g, g.read_text(encoding="utf-8"))
            if f"/kosh/r/{r['id']}/" not in H[g]: bad.append(f"कवि के पेज से छूटी रचना: {r['p']}: {r['t'][:50]}")
