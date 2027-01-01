"""v142 — कवि का सम्मान: हर कवि और हर रचना का रूप एक ही जगह (sangrah.py, sahitya.py, kosh.py, paath.py, kag.py, suno.py सब यहीं से लेते हैं).
क्रम, जो कभी न बदले: सम्मान-पट्ट → पूरा परिचय (बंद) → सुनहरी पोथियाँ → पाण्डुलिपि के पन्ने (गीत, छंद, दोहे) → लेख → उन पर साहित्य → वीडियो → अन्य जानकारी (बंद).
ख्याति के सुनहरे अक्षर data/sangrah/khyati.json से: सिर्फ़ पक्की जानकारी, गढ़ना मना."""
import json, re
from collections import defaultdict
from html import escape as e
import ui
PADYA = ("चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल")
KALAM = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.500 3C13.500 3.300 8.500 8 7 15.500M7 15.500 4 21M7 15.500c6 .8 11.500-3.500 13.500-12.500M8.500 12l5-1M10.500 8.300l5.200-.8M11.500 20.500H20"/></svg>'
KH, ROOT_, MUKH = {}, [None], {}


def load(ROOT):
    if not KH: KH.update(json.loads((ROOT / "data/sangrah/khyati.json").read_text(encoding="utf-8"))); ROOT_[0] = ROOT
    return KH
def sp_pate():
    """v179 (निर्देश 6): जिन रचनाओं में पाठ आवाज़ के साथ चलता है, उनके पते; सूची में उन पर बैंगनी ★"""
    if not SPP:
        SPP.update({"/sahitya/isardas-ji/hariras/", "/sahitya/isardas-ji/deviyaan/"}); f = ROOT_[0] / "data/chhand-samay/samay.json"
        if f.exists():
            import paath
            for x in json.loads(f.read_text(encoding="utf-8")).values(): SPP.add(paath.pata(int(x["i"][2:])) if x["i"].startswith("k/") else f'/sahitya/{x["i"]}/')
    return SPP
SPP = set()
def tara(u): return '<i class="stx" title="सुनते हुए पढ़िए">★</i>' if ROOT_[0] and u in sp_pate() else ""
def khyati(k): return KH.get(k) or KH.get("k:" + k) or ["", ""]
def tamga(svg="", cls="sp"):
    """जिनकी तस्वीर नहीं: अकेला अक्षर नहीं, उनके विषय का सुनहरा चिह्न"""
    return f'<span class="{cls} pf pk">{svg or KALAM}</span>'


def saaf(t, nm=""):
    """पोथी पर लिखने का नाम: कवि का नाम, जो शीर्षक में दोबारा जुड़ा हो, हटा दो (पोस्ट का अपना शीर्षक पेज के नाम और खोज में वैसा ही रहता है)"""
    P = re.split(r"\s+[–—-]\s+", t.strip()); W = [w for w in re.split(r"[\s“”\"().]+", nm) if len(w) > 2 and w not in ("कवि", "जनकवि", "महाकवि", "स्वामी", "महात्मा", "भक्तिमति", "कविराजा")]
    K = [P[0]] + [x for x in P[1:] if not re.search(r"कवि|रचित|कृत|दान|सिंह|સિંહ|કવિ", x) and not any(w in x for w in W)]
    return " – ".join(K).strip(" :।") or t


def badi(c):
    """v179: कार्ड और पट्ट पर कटा हुआ छोटा चेहरा नहीं, पूरी तस्वीर (400×500)"""
    m = re.search(r"/img/purani/([\w-]+)-chehra\.webp", c)
    return re.sub(r'width="240" height="240"', 'width="400" height="500"', c.replace(m[0], f"/img/purani/{m[1]}-s.webp")) if m and ROOT_[0] and (ROOT_[0] / f"assets/purani/{m[1]}-s.webp").exists() else c
def patta(naam, chehra, kis, kal="", ginti="", x="", pata="", kaam=()):
    """सम्मान-पट्ट: गहरी लकड़ी पर सुनहरे अक्षर"""
    chehra = badi(chehra); u, y, *z = khyati(kis); kal = kal or (z[0] if z else "")
    if pata:  # v143: कवि को आगे पहुँचाने का बटन; चित्र सुनहरे अक्षरों वाला (app.js pothiPhoto)
        sx = "\n".join(z for z in (khyati(kis)[0], khyati(kis)[1], " · ".join(y_ for y_ in (kal, ginti) if y_), ("मुख्य रचनाएँ: " + ", ".join(kaam[:4])) if kaam else "") if z)
        x += f'<div class="pts noprint" data-su="{pata}" data-st="{e(naam)}" data-sx="{e(sx)}"><button type="button" data-sh="sheet">{ui.ic("share")} इनकी वाणी आगे पहुँचाइए</button></div>'
    return (f'<section class="ptb"><div class="ptn">{chehra}<h2>{e(naam)}</h2>' + (f'<p class="ptu">{e(u)}</p>' if u else "") + (f'<p class="pty">{e(y)}</p>' if y else "")
            + (f'<p class="ptk">{e(" · ".join(x_ for x_ in (kal, ginti) if x_))}</p>' if kal or ginti else "") + f'{x}</div></section>')
def patt(u, chehra, naam, kis, ginti="", rachna=(), cls=""):
    """सूची में कवि का छोटा ताम्रपत्र. cls "kh" = चौकोर (तीन की कतार): नाम, मुख्य रचना; फ़ोटो सिर्फ़ असली"""
    if cls == "kh": return f'<a class="kpt kh{" lb" if len(naam) > 17 else ""}" href="{u}">{"" if "pk" in chehra.split(">")[0] else chehra}<span><b>{re.sub(r"(\S+ (?:जी|बाई))(?=\s|$)", r'<span class="nw">\1</span>', e(naam))}</b>' + (f'<em>{e(rachna[0])}</em>' if rachna else "") + '</span></a>'
    return f'<a class="kpt {cls}" href="{u}">{chehra}<span><b>{e(naam)}</b>' + (f'<em>{e(khyati(kis)[0])}</em>' if khyati(kis)[0] else "") + f'<small>{e(ginti)}{" · " + e(", ".join(rachna[:3])) + (" …" if len(rachna) > 3 else "") if rachna else ""}</small></span></a>'
def kard(u, chehra, naam, kis, ginti="", rachna=()):
    """v179: कवि का पूरा कार्ड (निर्देश 15, 18): बड़ी फ़ोटो या बीच में नाम, सुनहरे अक्षर, और नीचे खिसकने वाली रचनाएँ जो सीधे खुलें. rachna: [(नाम, पता)]"""
    chehra = badi(chehra); pk = "pk" in chehra.split(">")[0]; R = list(dict.fromkeys(rachna))
    return (f'<article class="kvc{" bn" if pk else ""}"><a class="kvh" href="{u}">{"" if pk else chehra}<span><b>{e(naam)}</b>' + (f'<em>{e(khyati(kis)[0])}</em>' if khyati(kis)[0] else "") + (f'<small>{e(ginti)}</small>' if ginti else "") + '</span></a>'
            + (f'<div class="kvr">{"".join(f"""<a{' class="kvp"' if tara(w) else ""} href="{w}">{tara(w)}{e(t)}</a>""" for t, w in R[:8])}{f"""<a class="kvs" href="{u}">सब {len(R)} ›</a>""" if len(R) > 8 else ""}</div>' if R else "") + '</article>')
def dibba(naam, andar, cls=""): return f'<details class="kdx prc {cls}"><summary>{naam}</summary><div class="prd">{andar}</div></details>' if andar.strip() else ""


def pothi(t, u, chhota="", bada=False):
    n = len(t); return f'<a class="po{" pos" if tara(u) else ""}" href="{u}">{tara(u)}<span class="pn ch{" lm" if n > 22 else ""}"><b>{e(t if n <= 48 else t[:46].rsplit(" ", 1)[0] + "…")}</b></span>' + (f'<small>{e(chhota)}</small>' if chhota else "") + '</a>'
def almari(L, naam="", n=0, ids=""):
    """सुनहरी पोथियों की अलमारी: L = pothi() की सूची"""
    if not L: return ""
    h = f'<h2 class="sec sna"{ids}>{naam}{f""" <small class="cnt">{n or len(L)}</small>""" if (n or len(L)) > 1 else ""}</h2>' if naam else ""
    return h + f'<div class="pgr{" ek" if len(L) == 1 else ""}">{"".join(L[:12])}</div>' + (f'<details class="kdx kdb"><summary>और {len(L) - 12} पोथियाँ</summary><div class="pgr">{"".join(L[12:])}</div></details>' if len(L) > 12 else "")


def pehli(i):
    """कोश की रचना की पहली दो पंक्तियाँ: पन्ना देखते ही रस आए"""
    import paath
    f = ROOT_[0] / f"data/kosh/paath/{i}.json"
    if not f.exists(): return []
    for b in json.loads(f.read_text(encoding="utf-8"))["p"]:
        L = [paath.sada(x).strip() for x in b.get("l", [])]; L = [x for x in L if len(re.sub(r"[\W\d_०-९]", "", x)) > 12 and not paath.LEB.match(x)]
        if L: return [x if len(x) < 64 else x[:60].rsplit(" ", 1)[0] + "…" for x in L[:2]]
    return []
def panna(r, kosh, kaun=False):
    """पाण्डुलिपि का एक पन्ना"""
    u = kosh.LOC[r["u"].replace(kosh.SRC, "")]; L = pehli(r["id"]); m = " · ".join(x for x in (r["v"], r["p"].split(" “")[0] if kaun else "", "अर्थ सहित" if r["id"] in kosh.ARTH else "", "वीडियो" if r["yt"] else "") if x)
    return f'<a class="plp" href="{u}"><b>{e(saaf(r["t"], r["p"]))}</b>' + (f'<q>{"<br>".join(map(e, L))}</q>' if L else "") + f'<small>{e(m)}</small></a>'
def lekh(r, kosh, kaun=False):
    u = kosh.LOC[r["u"].replace(kosh.SRC, "")]; return f'<a class="lkh" href="{u}"><i>{KALAM}</i><span><b>{e(saaf(r["t"], r["p"] if not kaun else ""))}</b><small>{e(" · ".join(x for x in (r["v"], r["p"].split(" “")[0] if kaun else "") if x))}</small></span></a>'
def panne(rs, naam, kosh, n=6, kaun=False, ids=""):
    if not rs: return ""
    return (f'<h2 class="sec"{ids}>{naam} <small class="cnt">{len(rs)}</small></h2><div class="plg">{"".join(panna(r, kosh, kaun) for r in rs[:n])}</div>'
            + (f'<details class="kdx"><summary>बाकी {len(rs) - n} देखें</summary><ul class="list klist">{"".join(kosh.row(r, kaun) for r in rs[n:])}</ul></details>' if len(rs) > n else ""))
def lekhan(rs, naam, kosh, n=6, kaun=False):
    if not rs: return ""
    return (f'<h2 class="sec">{naam} <small class="cnt">{len(rs)}</small></h2><div class="lkg">{"".join(lekh(r, kosh, kaun) for r in rs[:n])}</div>'
            + (f'<details class="kdx"><summary>बाकी {len(rs) - n} देखें</summary><ul class="list klist">{"".join(kosh.row(r, kaun) for r in rs[n:])}</ul></details>' if len(rs) > n else ""))


def pramukh(rs, n=6):
    """मुख्य रचनाएँ: जो सबसे ज़्यादा सुनी गई, जिनका अर्थ लिखा है, जो बड़ी हैं. नियम से, हाथ से नहीं"""
    import kosh, suno
    def ank(r): return (max((x[4] for x in suno.KAAM.get(f"k/{r['id']}", [])), default=0) + (2000 if r["yt"] else 0) + (1500 if r["id"] in kosh.ARTH else 0), -r["id"])
    P = sorted((r for r in rs if r["v"] in PADYA), key=ank, reverse=True); return P[:n] if len(P) > n + 1 else P
def apni(r, n):
    """जीवनी ख़ुद इसी व्यक्ति की है? (अक्षर दो तरह से लिखे होते हैं, जैसे ड़; इसलिए पहले एक जैसे)"""
    import unicodedata; N = lambda x: unicodedata.normalize("NFC", x)
    return N(n.split("“")[0].split()[-1]) in N(r["t"])


def kosh_rachna(rs, kosh, mukhya=True):
    """ज्ञान-कोश वाली रचनाएँ: मुख्य सुनहरी पोथी में, बाकी विधा से पाण्डुलिपि में, गद्य लेख में"""
    ek_ = [r for r in rs if r["v"] in PADYA]
    if mukhya and len(ek_) == 1 and (u := kosh.LOC[ek_[0]["u"].replace(kosh.SRC, "")]).startswith("/kosh/r/"):  # v202: एक ही रचना है तो खुली हुई; v205: साथ में लेख या जीवनी हो तब भी, वे उसके नीचे
        import khula; r = ek_[0]; t = saaf(r["t"], r["p"])
        return (f'<div class="box binfo gbi mukh khm"><h2 class="pn ch mk{" lm" if len(t) > 26 else ""}{" xm" if len(t) > 52 else ""}" id="rachna"><b>{e(t)}</b></h2><small class="bcount">{r["v"]}</small></div>' + khula.jagah(u, e(t), e(r["p"]))
                + f'<p class="khp"><a class="chip" href="{u}">इस रचना का पेज: वीडियो और संदर्भ ›</a></p>' + kosh_rachna([x for x in rs if x is not r], kosh, False))
    M = pramukh(rs) if mukhya else []; hai = {r["id"] for r in M}; G = defaultdict(list)
    for r in rs:
        if r["id"] not in hai: G[r["v"]].append(r)
    o = almari([pothi(saaf(r["t"], r["p"]), kosh.LOC[r["u"].replace(kosh.SRC, "")], r["v"] + (" · अर्थ सहित" if r["id"] in kosh.ARTH else "")) for r in M], "मुख्य रचनाएँ" if len(M) > 1 else "रचना", ids=' id="rachna"')
    ek = [r for v in PADYA for r in G[v]]
    if len(ek) <= 14: o += panne(ek, "और रचनाएँ" if M else "गीत, छंद और दोहे", kosh, 14)
    else:
        for v in PADYA: o += panne(G[v], {"गीत": "गीत", "छंद": "छंद", "दोहे": "दोहे और सोरठे", "काव्य": "काव्य", "कविता": "कविताएँ", "चिरजा": "चिरजाएँ"}.get(v, v), kosh, 6)
    return o + lekhan([r for v in kosh.VORDER if v not in PADYA and v != "जीवनी" for r in G[v]] + [r for v in G if v not in kosh.VORDER for r in G[v]], "लेख और बातां", kosh) + lekhan([r for r in G["जीवनी"] if not apni(r, r["p"])], "इनकी लिखी जीवनियाँ", kosh)  # v205: पहले ये चुपचाप छूट जाती थीं


def mukh(t, up, chhota, kavi, share, suno_=False, bhag=False, jh=""):
    """रचना का मुखपृष्ठ: बड़ी सुनहरी पोथी पर नाम, नीचे कवि"""
    return (f'<div class="box binfo gbi mukh"><h2 class="pn ch mk{" lm" if len(t) > 26 else ""}{" xm" if len(t) > 52 else ""}"><b>{e(t)}</b></h2>' + f'<div class="mkr">{kavi}{share}</div>'  # v202: नाम के ठीक नीचे सिर्फ़ कवि
            + (f'<p class="sub">{up}</p>' if up else "") + f'<small class="bcount">{chhota}</small>' + jh + ('<a class="snb noprint" href="#sunie">' + ui.ic("play") + ' सुनिए</a>' if suno_ else "") + '</div>')
