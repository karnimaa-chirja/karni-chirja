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


def path_(OUT, u):
    h = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"); i = h.find(A); j = h.find(B, i)
    assert 0 < i < j, f"khula: {u} पर पाठ नहीं मिला"; h = h[i:j + len(B)]
    return h.replace('href="#c', f'href="{u}#c')


def bharo(OUT):
    n = 0
    for d in ("sahitya", "kosh/kavi"):
        for f in Path(OUT, d).rglob("index.html"):
            h = f.read_text(encoding="utf-8")
            if "data-khula=" not in h: continue
            def x(m):
                return f'<div class="khl" data-khu="{m[1]}" data-kht="{m[2]}" data-khb="{m[3]}">{path_(OUT, m[1])}</div>'
            f.write_text(RX.sub(x, h), encoding="utf-8"); n += 1
    print(f"  📖 सीधे खुली पुस्तकें: {n} पेज"); return n


def jaanch(OUT, bad):
    for d in ("sahitya", "kosh/kavi"):
        for f in Path(OUT, d).rglob("index.html"):
            if "data-khula=" in f.read_text(encoding="utf-8"): bad.append(f"ख़ाली पुस्तक: {f}")
