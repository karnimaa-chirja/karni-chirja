"""v80 — भगत बापू दुला भाया काग का कोश: /sahitya/dula-kag/. जीवन और ग्रंथ data/kag/kag.json से; आवाज़ और वीडियो suno से; रचनाएँ और लेख ज्ञान-कोश से (जोड़ अपने-आप).
कवि की बाकी बातें data/sangrah/kavi.json में ("पेज": "kag"). शर्त (विक्रम जी, 26-12-2026): आभार और kagsahitya.org का नाम हर हाल में रहे"""
import json, re
import ui
from html import escape as e
D, B = {}, "/sahitya/dula-kag/"; SWAR = "दुला भाया “काग” (मूल आवाज़)"


def load(ROOT):
    if not D: D.update(json.loads((ROOT / "data/kag/kag.json").read_text(encoding="utf-8")))
    return D


def abhar(cls="box"):
    return (f'<div class="{cls} kgab"><p><b>आभार:</b> {e(D["आभार"])}</p><p class="kgl"><a class="btn go" href="{D["लिंक"]}" target="_blank" rel="noopener">kagsahitya.org खोलें</a></p>'
            '<p>इस पेज पर कुछ जोड़ना या सुधारना हो तो विक्रम चारण से बात करें: <a href="https://wa.me/919509553600">9509553600</a></p></div>')


def build(put, crumbs, bc, S, suno, k, tuk, own):
    """S = sangrah, k = कवि, tuk = जुड़ाव वाले हिस्से, own = कोश में उनकी रचनाएँ"""
    mool = suno.SWAR.get(SWAR, []); aur = [r for r in suno.KAVI.get(k["id"], []) if r[2] != SWAR]
    tathy = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in D["तथ्य"])
    jivan = "".join(f'<h3>{e(t)}</h3>' + "".join(f"<p>{e(p)}</p>" for p in P) for t, P in D["जीवन"])
    jivan = jivan.replace("झवेरचंद मेघाणी", '<a href="/sahitya/meghani-zaverchand/">झवेरचंद मेघाणी</a>', 1)
    gr = "".join(f'<li><b>{e(s) or "–"}</b><span>{e(n)}{f" <small>{e(x)}</small>" if x else ""}</span></li>' for s, n, x in D["ग्रंथ"])
    nav = [("awaz", "आवाज़"), ("jivan", "जीवन"), ("granth", "ग्रंथ"), ("rachna", "रचनाएँ")]
    put(B, "भगत बापू दुला भाया काग — जीवन, मूल आवाज़ और कागवाणी", "पद्मश्री लोककवि दुला भाया काग (काग बापू): उनकी अपनी आवाज़ की रिकॉर्डिंग, जीवन, कागवाणी के आठ भाग और रचनाएँ, हिंदी में।",
        crumbs(("/sahitya/", "साहित्य"), (None, k["नाम"]))
        + f'<div class="santhero">{S.chehra(k, "sp big")}<div><h2>{e(k["नाम"])}</h2><small>{e(k["काल"])} · लोककवि, पद्मश्री</small></div></div>'
        + f'<nav class="hub" aria-label="इस पेज पर">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in nav) + '</nav>'
        + f'<div class="box kprc kgp"><p>{e(k["परिचय"])}</p><dl>{tathy}</dl></div>'
        + suno.patti("दुला भाया काग की मूल आवाज़ में", mool, "kag-mool", 8, sab="/sahitya/suno/dula-kag/", ids=' id="awaz"')
        + f'<h2 class="sec" id="jivan">जीवन</h2><article class="box kjv">{jivan}</article>'
        + f'<h2 class="sec" id="granth">कागवाणी और दूसरे ग्रंथ</h2><div class="box kjv"><h3>कागवाणी</h3><p>{e(D["कागवाणी"])}</p></div><ul class="box rkh">{gr}</ul>'
        + suno.kosh.hissa(own, "रचनाएँ पढ़िए", 8, False).replace('<h2 class="sec">', '<h2 class="sec" id="rachna">', 1)
        + suno.patti("काग बापू की रचनाएँ और उन पर, दूसरों की आवाज़ में", aur, "kag-aur", 10)
        + abhar() + tuk, "/sahitya/#kavi", "दुला भाया काग", "भगत बापू, पद्मश्री", ld=[{"@context": "https://schema.org", "@type": "Person", "name": "Dula Bhaya Kag", "alternateName": ["दुला भाया काग", "काग बापू", "भगत बापू", "દુલા ભાયા કાગ"], "birthPlace": "Sodvadari, Gujarat", "deathDate": "1977-02-22", "award": "Padma Shri (1962)", "sameAs": ["https://en.wikipedia.org/wiki/Dula_Bhaya_Kag", D["लिंक"]]},
        bc(("साहित्य", "/sahitya/"), (k["नाम"], B))])
    return ["sant", B, k["नाम"], f'{e(k["काल"])} · जीवन, मूल आवाज़ और रचनाएँ', "काग बापू भगत बापू कागवाणी kag bapu dula bhaya kag kagvani दुला भाई काग कागधाम मजादर દુલા ભાયા કાગ કાગબાપુ કાગવાણી"]


def tile(S, k, n):
    """/sahitya/ पर संतों के साथ"""
    return f'<a class="card srow rst" href="{B}">{S.chehra(k, "sp xs")}<span class="ax"><b>{e(k["नाम"])}</b><small>जीवन, {n} रिकॉर्डिंग मूल आवाज़ में, कागवाणी</small></span><i class="cv">›</i></a>'


def jaanch(OUT):
    t = (OUT / B.strip("/") / "index.html").read_text(encoding="utf-8"); g = []
    for x in ("kagsahitya.org", "आभार", "9509553600", *[p for _, P in D["जीवन"] for p in P[:1]]):
        if e(x) not in t and re.sub("झवेरचंद मेघाणी.*", "", e(x)) not in t: g.append(f"काग के पेज पर नहीं: {x[:60]}")
    return g
