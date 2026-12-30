"""v71 — पुरखों की तस्वीरें: /samaj/tasveer/ (सूची, सिर्फ़ छोटी तस्वीरें) और /samaj/tasveer/<id>/ (हर एक का अपना पेज, बड़ी तस्वीर वहीं).

डेटा data/sangrah/tasveer.json; तैयार तस्वीरें assets/purani/ (औज़ार tools/sangrah-nikalo/tasveer.py).
लोड का नियम: बड़ी तस्वीर सिर्फ़ उसी के पेज पर; सूची, कवि और शाखा के पेज पर -s या -chehra. पूरी स्क्रीन वाला कोड src/tasveer.js, छूने पर ही उतरता है.
जुड़ाव डेटा से: तस्वीर ⇄ परिवार ⇄ कवि का पेज ⇄ रचना ⇄ शाखा ⇄ कोश के लेख ⇄ गाँव."""
import html, json, re
from urllib.parse import quote
import kosh, ui

e = html.escape
B = "/samaj/tasveer/"
T, VARG, NAAP, KT = {}, [], {}, {}  # तस्वीर · खाने · नाप {id: [चौड़ाई, ऊँचाई, झलक, मूल चौड़ाई, मूल ऊँचाई]} · कवि → तस्वीर
SITE = ""
patA = lambda i: f"{B}{i}/"


def load(ROOT):
    if T: return
    J = json.loads((ROOT / "data/sangrah/tasveer.json").read_text(encoding="utf-8")); VARG.extend(J["वर्ग"])
    NAAP.update(json.loads((ROOT / "assets/purani/naap.json").read_text(encoding="utf-8")))
    for t in J["तस्वीर"]: T[t["id"]] = t; t.get("कवि") and KT.setdefault(t["कवि"], t)


def ginti(): return len(T), sum(1 + len(t.get("और", [])) for t in T.values())


# ---------- छोटे टुकड़े ----------
def badi(i, alt, pehli=False):
    """बड़ी तस्वीर, पूरी चौड़ाई में; छूते ही पूरी स्क्रीन. उतरने तक उसी की धुंधली झलक"""
    w, h, jh = NAAP[i][:3]
    return (f'<a class="bada" href="/img/purani/{i}.webp" data-bada="{e(alt)}"><img src="/img/purani/{i}.webp" alt="{e(alt)}" width="{w}" height="{h}"'
            + (' fetchpriority="high"' if pehli else ' loading="lazy"') + f' decoding="async" style="background-image:url(data:image/webp;base64,{jh})"></a>')
def frem(t, cls="", nata=""):
    """सूची का चौखटा: कील और डोरी से टँगी छोटी तस्वीर"""
    return (f'<a class="tfr{cls}" id="{t["id"]}" href="{patA(t["id"])}"><span class="tfi"><img src="/img/purani/{t["id"]}-s.webp" alt="{e(t["नाम"])}" width="400" height="500" loading="lazy" decoding="async"></span>'
            + (f'<em>{e(nata)}</em>' if nata else "") + f'<b>{e(t["नाम"])}</b><small>{e(t["काल"])}</small></a>')
def gol(t): return f'<img class="sp xs" src="/img/purani/{t["id"]}-chehra.webp" alt="{e(t["नाम"])}" width="240" height="240" loading="lazy" decoding="async">'
def pankti(t, x): return f'<a class="card srow rst" href="{patA(t["id"])}">{gol(t)}<span class="ax"><b>{e(t["नाम"])}</b><small>{e(x)}</small></span><i class="cv">›</i></a>'
def kvg(t): return f'<a class="kvg" href="{patA(t["id"])}">{gol(t).replace("sp xs", "sp")}<b>{e(re.sub(r"^(ठाकुर|कविराजा|महाकवि|स्वामी|श्रीमती|कुंवर) ", "", t["नाम"]).split(" (")[0])}</b><small>{e(t["काल"])}</small></a>'
def gaon(t):
    if t.get("गाँव"): return t["गाँव"]
    g = t.get("सूची"); return g[0].replace(" भीमावत", "") + " (" + ", ".join(dict.fromkeys(x for x in g[1:] if x)) + ")" if g else ""


def patti(L=None):
    """चारण समाज के पेज पर: गोल चेहरे"""
    return '<div class="hs kvs">' + "".join(kvg(t) for t in T.values() if t["वर्ग"] != "panna") + '</div>'


def kavi_foto(k):
    """कवि के पेज पर: उनकी तस्वीर का रास्ता (तस्वीर छोटी; बड़ी अपने पेज पर)"""
    t = KT.get(k["id"])
    return (f'<h2 class="sec">{"पोथी का पन्ना" if t["वर्ग"] == "panna" else "पुरानी तस्वीर"}</h2><a class="card tpl" href="{patA(t["id"])}"><img src="/img/purani/{t["id"]}-s.webp" alt="{e(t["नाम"])}" width="400" height="500" loading="lazy" decoding="async">'
            f'<span class="ax"><b>{e(t["नाम"])}</b><small>{e(t["पंक्ति"])}</small><em>बड़ी तस्वीर और कहानी ›</em></span></a>') if t else ""


def kavi_parivar(k, have):
    """कवि के पेज पर: परिवार के वे लोग, जिनका अपना कवि-पेज नहीं पर तस्वीर है"""
    t = KT.get(k["id"]); L = []
    if t and t["वर्ग"] != "panna": L = [(T[i], x) for i, x in t.get("रिश्ते", []) if T[i].get("कवि") not in have and T[i].get("कवि") != k["id"]]
    for q in T.values():
        for i, x in q.get("कवि_रिश्ते", []):
            if i == k["id"] and x.startswith("पिता"): L.append((q, "पुत्र (गोद लिए)"))
    return "".join(pankti(q, x) for q, x in L if q["वर्ग"] != "panna")


def shakha(w, nk):
    """शाखा के पेज पर: उस शाखा के पुरखे, जिनका कवि-पेज नहीं"""
    return [kvg(t) for t in T.values() if (t["वर्ग"] != "panna" or t.get("शाखा_में")) and not t.get("कवि") and nk(t.get("शाखा") or "").split()[:1] == [nk(w)]]


def dhaancha(ROOT, S):
    """डेटा की जाँच: फ़ाइल, रिश्ते, कवि, रचना, गाँव; कुछ न मिले तो build रुके"""
    P = ROOT / "assets/purani"; G = {tuple(g[:3]) for g in S.GN["गाँव"]}; V = {v[0] for v in VARG}
    for t in T.values():
        i = t["id"]; assert (P / f"{i}-s.webp").exists() and t["वर्ग"] in V, f"तस्वीर: {i}"
        for j in [i] + [a["id"] for a in t.get("और", [])]: assert (P / f"{j}.webp").exists() and j in NAAP, f"तस्वीर की फ़ाइल: {j}"
        assert t["वर्ग"] == "panna" or (P / f"{i}-chehra.webp").exists(), f"चेहरा: {i}"
        for j, _ in t.get("रिश्ते", []): assert j in T, f"रिश्ता: {i} → {j}"
        for j, _ in t.get("कवि_रिश्ते", []): assert j in S.KV, f"कवि: {i} → {j}"
        assert not t.get("कवि") or t["कवि"] in S.KV; assert not t.get("रचना") or tuple(t["रचना"]) in S.RC
        assert not t.get("सूची") or tuple(S._nk(x) for x in t["सूची"]) in G, f'गाँव-निर्देशिका में नहीं: {i} {t["सूची"]}'


# ---------- पेज ----------
def build(S, put, crumbs, bc, K, site):
    """S = sangrah module. सूची-पेज और हर पुरखे का पेज"""
    global SITE; SITE = site
    n, nf = ginti(); ext = "charans.org"
    def khana(v):
        L = [t for t in T.values() if t["वर्ग"] == v[0]]; adha = lambda j: " mid" if (v[0] == "barhath" and j in (0, len(L) - 1)) or (v[0] != "barhath" and len(L) % 2 and j == len(L) - 1) else ""
        return (f'<section class="tdw"><h2>{e(v[1])}</h2><p>{e(v[2])}</p><div class="tgr">' + "".join(frem(t, adha(j), t.get("नाता", "") if v[0] == "barhath" else "") for j, t in enumerate(L)) + '</div></section>')
    bhejo = lambda x, u: f'<a class="card srow rst tbj noprint" href="https://wa.me/919509553600?text={quote(x + chr(10) + SITE + u)}" target="_blank" rel="noopener"><span class="n">{ui.ic("wa")}</span><span class="ax"><b>आपके घर में ऐसी तस्वीर है?</b><small>पुरखों की पुरानी तस्वीर, पोथी या पत्र WhatsApp पर भेजिए</small></span><i class="cv">›</i></a>'
    put(B, "पुरखों की तस्वीरें — चारण कवि, क्रांतिकारी और हस्तलिखित पोथियाँ", "कविराजा श्यामलदास, हिंगलाजदान कविया, केसरीसिंह बारहठ और उनका परिवार, महाकवि सूर्यमल्ल का अपने हाथ से लिखा पत्र और संवत 1601 का ताम्रपत्र। हर तस्वीर बड़ी और साफ़।",
        crumbs(("/samaj/", "चारण समाज"), (None, "पुरखों की तस्वीरें")) + f'<p class="intro">तस्वीर दबाइए, वह अपने पेज पर बड़ी खुलेगी, परिचय के साथ।</p>' + "".join(map(khana, VARG))
        + bhejo("जय माता जी री सा। मेरे पास पुरखों की यह पुरानी तस्वीर है:", B)
        + f'<p class="gsrc">तस्वीरें {ext} के लेखों, डॉ. मोहनलाल जिज्ञासु की ‘चारण साहित्य का इतिहास’ और बारहठ परिवार पर छपी पुस्तक से। हमने सिर्फ़ उन्हें बड़ा और साफ़ किया है, चेहरा कहीं नहीं बदला।</p>',
        "/samaj/", "पुरखों की तस्वीरें", f"{nf} तस्वीरें, पत्र और पोथियाँ", [bc(("चारण समाज", "/samaj/"), ("पुरखों की तस्वीरें", B))])
    S.ENT.append(["page", B, "पुरखों की तस्वीरें", f"{nf} तस्वीरें, पत्र और पोथियाँ", "purkhe photo फोटो फ़ोटो चित्र पुरानी तस्वीर पूर्वज ताम्रपत्र"])

    ids = list(T)
    for j, t in enumerate(T.values()):
        i = t["id"]; u = patA(i); naam = t["नाम"]; panna = t["वर्ग"] == "panna"; k = S.KV.get(t.get("कवि", "")); w, h = NAAP[i][:2]
        w0 = S._nk(t.get("शाखा") or " ").split()[:1]; sh = next((s for s in S.SH if S._nk(s["नाम"]).split()[:1] == w0), None)
        tathy = [("काल", e(t["काल"]) if re.match(r"\d|संवत \d+ –|देहांत", t["काल"]) and not panna else ""), ("शाखा", (f'<a href="/samaj/shakha/#{S.sid(sh)}">{e(t["शाखा"])}</a>' if sh else e(t.get("शाखा", "")))), ("गाँव", e(gaon(t))), ("चित्र", e(t.get("चित्र", "")))]
        aur = "".join(f'<figure class="tau">{badi(a["id"], a["पंक्ति"].split("। ")[0].rstrip("।"))}<figcaption>{e(a["पंक्ति"])}' + "".join(f'<q>{e(x)}</q>' for x in a.get("पाठ", [])) + '</figcaption></figure>' for a in t.get("और", []))
        r = S.RC.get(tuple(t.get("रचना", ())))
        nate = "".join(pankti(T[x], y) for x, y in t.get("रिश्ते", [])) + "".join(S.krow(S.KV[x], y) for x, y in t.get("कवि_रिश्ते", []))
        rx = t.get("लेख"); L = [x for x in K if rx and re.search(S._nk(rx), S._nk(x["t"]))]
        pb, ab = ids[j - 1] if j else None, ids[j + 1] if j + 1 < len(ids) else None
        put(u, f'{naam} — {"पुराना पन्ना" if panna else "पुरानी तस्वीर और परिचय"}', f'{naam} ({t["काल"]}): {t["परिचय"][0][:140]}',
            crumbs(("/samaj/", "चारण समाज"), (B, "पुरखों की तस्वीरें"), (None, naam))
            + f'<div class="tdw tek1"><div class="tbd">{badi(i, naam, True)}</div><p class="tch">{ui.ic("search")} तस्वीर छूकर पूरी स्क्रीन पर देखें</p><h2>{e(naam)}</h2><p>{e(t["काल"] if t["काल"] not in t["पंक्ति"] else "")}<br>{e(t["पंक्ति"])}</p><div class="shr noprint" data-su="{u}" data-st="{e(naam)}"></div></div>'
            + '<div class="box kprc">' + "".join(f"<p>{e(x)}</p>" for x in t["परिचय"]) + "<dl>" + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in tathy if b) + "</dl></div>"
            + (f'<h2 class="sec">इसी पन्ने का पूरा पाठ</h2><div class="books">{S.card(r, False)}</div>' if r else "")
            + (f'<h2 class="sec">{"और पन्ने" if panna and not t.get("शाखा_में") else "और तस्वीरें"} <small class="cnt">{len(t["और"])}</small></h2>{aur}' if aur else "")
            + (f'<h2 class="sec">{"जिनसे जुड़ा है" if panna else "परिवार और साथी"}</h2>{nate}' if nate else "")
            + (f'<h2 class="sec">इनकी रचनाएँ</h2>{S.krow(k, f"{len(S.KRC[k['id']])} रचना{'एँ' if len(S.KRC[k['id']]) > 1 else ''}, पूरे पाठ के साथ")}' if k else "")
            + (f'<h2 class="sec">इनकी रचना</h2><div class="books">{"".join(S.card(S.RC[tuple(x)], False) for x in t["रचनाएँ"])}</div>' if t.get("रचनाएँ") else "")  # v88: जिनका अपना कवि-पेज नहीं
            + (f'<div class="chips wrapc vjd">{"".join(map(S.vchip, t["विषय"]))}</div>' if t.get("विषय") else "")
            + kosh.hissa(L, "इन पर लेख और रचनाएँ", 6)
            + '<div class="nav">' + (f'<a href="{patA(pb)}">← पिछली</a>' if pb else "") + f'<a href="{B}#{i}">सभी तस्वीरें</a>' + (f'<a href="{patA(ab)}">अगली →</a>' if ab else "") + '</div>'
            + bhejo(f"जय माता जी री सा। मेरे पास {naam} की और साफ़ तस्वीर है:", u), B, naam, "" if panna else t["काल"],
            [{"@context": "https://schema.org", "@type": "ImageObject", "name": naam, "description": t["पंक्ति"], "contentUrl": f"{SITE}/img/purani/{i}.webp", "width": w, "height": h, "inLanguage": "hi", "url": SITE + u}, bc(("चारण समाज", "/samaj/"), ("पुरखों की तस्वीरें", B), (naam, u))])
        S.ENT.append(["page" if panna else "sant", u, naam, f'{t["काल"]} · {t["पंक्ति"]}', " ".join(["तस्वीर फोटो photo", t.get("शाखा", ""), gaon(t)])])
