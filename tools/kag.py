"""v80 — भगत बापू दुला भाया काग का कोश: /sahitya/dula-kag/ (v83 से एक ही पेज: सुनने वाला पेज और रिकॉर्डिंग की सूची भी यहीं).
data/kag/kag.json = जीवन, ग्रंथ, रचनाएँ · data/kag/awaz.json = ट्रस्ट के पास रखी 64 रिकॉर्डिंग · data/kag/samuh.json = कौन-सा वीडियो किस पट्टी में · कवि की पहचान data/sangrah/kavi.json ("पेज": "kag").
वीडियो suno की सूची से, रचनाएँ और लेख ज्ञान-कोश से, जोड़ अपने-आप. शर्त (विक्रम जी, 26-12-2026): साइट निःशुल्क, और आभार व kagsahitya.org हर हाल में रहे (जाँच में पकड़ा जाता है)"""
import json, re
from pathlib import Path
import parche, ui
import kavi_rup as KR
from html import escape as e
D, B = {}, "/sahitya/dula-kag/"; SWAR = "दुला भाया “काग” (मूल आवाज़)"
MEGH = '<a href="/sahitya/meghani-zaverchand/">झवेरचंद मेघाणी</a>'


def load(ROOT):
    if not D: D.update(json.loads((ROOT / "data/kag/kag.json").read_text(encoding="utf-8")), S=json.loads((ROOT / "data/kag/samuh.json").read_text(encoding="utf-8")), A=json.loads((ROOT / "data/kag/awaz.json").read_text(encoding="utf-8"))["सूची"])
    return D


# v178: पुराने पेज के गीत → मूल कागवाणी में उसी का पेज (पंक्ति मिलाकर)
GEET = {"शून्य तणो सरवाळो": "kagvani-3/k/74/", "ऊडी जाओ पंखी": "kagvani-3/k/53/", "हीराना वेपारीने": "kagvani-4/k/30/", "जीवनमां फेरफार": "kagvani-4/k/25/", "सुखड घसाई गई": "kagvani-4/k/105/", "रावणनी व्यथा": "kagvani-4/k/45/"}
def IK(): import sangrah; return sangrah.IK
def abhar():
    return (f'<div class="box kgab"><p><b>आभार:</b> {e(D["आभार"])}</p><a class="btn go" href="{D["लिंक"]}" target="_blank" rel="noopener">kagsahitya.org खोलें</a>'
            '<p>इस पेज पर कुछ जोड़ना या सुधारना हो तो विक्रम चारण को बताएँ: <a href="https://wa.me/919509553600">9509553600</a></p></div>')
def n_awaz(): return sum(len(x[2]) for L in D["A"].values() for x in L)
def sun(v, t, n="यहीं सुनिए"):  # v156: बटन नहीं, वीडियो की तस्वीर सामने
    return (f'<button class="yt bj kgs kgv" data-v="{v}" data-n="" data-k="" data-a="दुला भाया काग" data-t="{e(t)}" type="button" aria-label="{e(t)}: {n}"><img src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180">'
            f'<i class="pb">{ui.ic("play")}</i>' + (f'<span>{n}</span>' if n.startswith("भाग") else "") + '</button>')
def shreni(L):
    """एक ही कार्यक्रम के भाग साथ और क्रम से; बाकी ज़्यादा सुने पहले"""
    k = lambda r: re.sub(r"\s*·? ?भाग \d+$", "", r[1]); M = {}
    for r in L: M[k(r)] = max(M.get(k(r), 0), r[4])
    return sorted(L, key=lambda r: (-M[k(r)], k(r), int((re.search(r"भाग (\d+)$", r[1]) or [0, 0])[1])))


TS = {"रामायण के प्रसंग": "Ramayan Prasango", "महाभारत और धर्म": "Mahabharat Prasango", "दूसरे प्रसंग और छंद": "Anya Prasango", "लोकगीत": "Lokgeet", "लोककथाएँ": "Lokvarta", "दुहे और सवैये": "Duha"}
def player(R):
    """v83: आकाशवाणी की रिकॉर्डिंग. आवाज़ ट्रस्ट की साइट से ही बजती है (उनकी साइट अपना पेज हमारे पेज के अंदर नहीं खुलने देती, 26-12-2026 को जाँचा); हमारे पास नकल नहीं, इसलिए सीधा लिंक"""
    def bhag(x):
        P = x[2]; w = " · ".join((f"भाग {b}: " if b else "") + d for b, d, _ in P); y = [(b, v) for b, _, v in P if v in R]
        return f'<div class="kvk"><h3>{e(x[0])}</h3>{f"<p>{e(x[1])}</p>" if x[1] else ""}<p class="kvp">{w}</p>' + (f'<div class="kgx">{"".join(sun(v, x[0], f"भाग {b} यहीं सुनिए" if b else "यहीं सुनिए") for b, v in y)}</div>' if y else "") + "</div>"
    u = D["आवाज़_लिंक"]; sidha = lambda h: f'{u}#:~:text={TS[h].replace(" ", "%20")}'
    CH = {"रामायण के प्रसंग": "dhanush", "महाभारत और धर्म": "rath", "दूसरे प्रसंग और छंद": "mala", "लोकगीत": "dhol", "लोककथाएँ": "book", "दुहे और सवैये": "patti"}
    def khana(h, L):
        n = sum(len(x[2]) for x in L); p = parche.P.get(CH[h]) or IK().get(CH[h]) or parche.P["flower"]
        return (f'<details class="akv"><summary><i><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></i><b>{e(h)}</b><small>{n} रिकॉर्डिंग</small></summary>'
                f'<div class="akl"><a class="btn go" href="{sidha(h)}" target="_blank" rel="noopener">{ui.ic("play")} ये {n} रिकॉर्डिंग सुनिए</a>{"".join(map(bhag, L))}</div></details>')
    return (f'<h2 class="sec" id="recording">आकाशवाणी का ख़ज़ाना <small class="cnt">{n_awaz()} रिकॉर्डिंग</small></h2><p class="intro">काग बापू की अपनी आवाज़, छह खानों में। खाना खोलिए तो उसकी हर रिकॉर्डिंग का नाम और विषय। आवाज़ ट्रस्ट की साइट पर बजती है, जिन्होंने इसे सँभालकर रखा।</p>'
            f'<div class="akg">{"".join(khana(h, L) for h, L in D["A"].items())}</div>')


def build(put, crumbs, bc, S, suno, k, tuk, own):
    """S = sangrah, k = कवि, tuk = जुड़ाव वाले हिस्से, own = ज्ञान-कोश में उनकी रचनाएँ"""
    R = {r[0]: r for r in suno.R if r[1]}; G = {g: [R[v] for v in D["S"][g] if v in R] for g in ("mool", "rambhai", "dayro", "vandana")}; alag = {r[0] for L in G.values() for r in L}
    gaai = [r for r in suno.KAVI.get(k["id"], []) if r[0] not in alag and r[1]]; kp = lambda i: suno.C["kosh_pata"](i)
    tathy = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in D["तथ्य"])
    jivan = "".join(f'<h3>{e(t)}</h3>' + "".join(f"<p>{e(p)}</p>" for p in P) for t, P in D["जीवन"]).replace("झवेरचंद मेघाणी", MEGH, 1)
    bb = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s))  # v154: हर भाग दबाने पर खुले, अंदर क्या है अपने शब्दों में
    bnaam = lambda n, t: t.split(": ")[0] if ": " in t else f"कागवाणी, भाग {n}"
    kv = "".join(f'<details class="akv"><summary><i><svg viewBox="0 0 24 24" aria-hidden="true">{IK().get("book") or parche.P["flower"]}</svg></i><b>{n}. {e(bnaam(n, t))}</b><small>{e(t.split(": ", 1)[-1])}{f" · {s}" if s else ""}</small></summary>'
                 f'<div class="akl"><div class="kvk">{"".join(f"<p>{bb(x)}</p>" for x in D["भाग_में"][n])}{f'<a class="btn go" href="{B}kagvani-{n}/">पूरी पुस्तक पढ़िए</a>' if n in ("3", "4") else ""}</div></div></details>' for n, s, t in D["कागवाणी"])
    gr = "".join(f'<li><b>{s or "·"}</b><span>{e(n)}{f"<small>{e(t)}</small>" if t else ""}</span></li>' for n, s, t in D["ग्रंथ"])
    def rch(n, bh, j):
        if n in GEET: return f'<div class="kvk"><h3>{e(n)}</h3>{f"<p>{e(bh)}</p>" if bh else ""}<div class="kgx"><a class="kvl" href="{B}{GEET[n]}">मूल पाठ और अर्थ ›</a>{sun(j[1], n) if j[0] == "y" and j[1] in R else ""}</div></div>'
        x = f'<a class="kvl" href="{kp(j[1])}">पाठ पढ़ें ›</a>' if j[0] == "k" and kp(j[1]) else sun(j[1], n) if j[0] == "y" and j[1] in R else ""
        sv = next((r[0] for r in suno.KAAM.get(f"k/{j[1]}", []) if r[0] in R), "") if j[0] == "k" else ""
        return f'<div class="kvk"><h3>{e(n)}</h3>{f"<p>{e(bh)}</p>" if bh else ""}<div class="kgx">{x}{sun(sv, n, "सुनिए") if sv else ""}</div></div>'
    lnk = {x[2][1] for x in D["रचनाएँ"] if x[2][0] == "k"}; aur = [r for r in own if r["id"] not in lnk]
    nav = [("mool", "मूल पुस्तक"), ("rachna", "रचनाएँ"), ("granth", "कागवाणी"), ("awaz", "मूल आवाज़"), ("recording", "आकाशवाणी"), ("suniye", "गायक")]
    P = [S.po(r, False, True) for r in S.KRC[k["id"]]] + [KR.pothi(n, kp(j[1]), bh) for n, bh, j in D["रचनाएँ"] if j[0] == "k" and kp(j[1])] + [KR.pothi(KR.saaf(r["t"], "दुला भाया काग"), suno.kosh.LOC[r["u"].replace(suno.kosh.SRC, "")], r["v"]) for r in aur]
    BP = [x for x in D["बिना_पाठ"] if x[0] not in GEET]; D["रचनाएँ"] += [[n, t, ["-", 0]] for n, t in D["बिना_पाठ"] if n in GEET and not any(q[0] == n for q in D["रचनाएँ"])]
    git = [x for x in D["रचनाएँ"] if not (x[2][0] == "k" and kp(x[2][1]))]
    put(B, "भगत बापू दुला भाया काग — मूल आवाज़, जीवन और कागवाणी, हिंदी में", "पद्मश्री लोककवि दुला भाया काग (काग बापू): उनकी अपनी आवाज़ की रिकॉर्डिंग, जीवन, कागवाणी के आठ भाग और प्रसिद्ध रचनाओं का भाव, हिंदी में।",
        crumbs(("/sahitya/", "साहित्य"), (None, k["नाम"]))
        + KR.patta(k["नाम"], S.chehra(k, "sp big"), "dula-kag", k["काल"] + " · मजादर (कागधाम)", f"{len(P)} रचनाएँ यहाँ", pata="/sahitya/dula-kag/")
        + '<nav class="hub" aria-label="इस पेज पर">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in nav) + '</nav>' + mool_pustak(S)
        + KR.dibba("पूरा परिचय और जीवन", f'<div class="kprc kgp"><p>{e(k["परिचय"])}</p><dl>{tathy}</dl></div><article class="kjv" id="jivan">{jivan}</article>')
        + KR.almari(P, "काग की पोथियाँ", ids=' id="rachna"')
        + f'<h2 class="sec" id="granth">कागवाणी के आठ भाग</h2><p class="intro">भाग दबाइए, उसमें क्या है वह सरल हिंदी में खुलेगा।</p><div class="akg">{kv}</div>' + KR.dibba(f"उनके दूसरे {len(D['ग्रंथ'])} ग्रंथ", f'<ul class="kagl sl">{gr}</ul>')
        + (f'<h2 class="sec">प्रसिद्ध गीत</h2><div class="kkb kgr kgt">{"".join(rch(*x) for x in git)}</div>' if git else "")
        + KR.dibba(f"और {len(BP)} गीत, पाठ जुड़ना बाकी", '<div class="kkb kgr">' + "".join(f'<div class="kvk"><h3>{e(n)}</h3><p>{e(t)}</p></div>' for n, t in BP) + '</div>')
        + suno.patti("दुला भाया काग की मूल आवाज़ में", G["mool"], "kag-mool", 20, ids=' id="awaz"') + player(R)
        + suno.patti("काग की वाणी, गायकों की आवाज़ में", gaai, "kag-gaai", 10, ids=' id="suniye"')
        + suno.patti("पुत्र रामभाई काग की आवाज़ में", shreni(G["rambhai"]), "kag-ram", 10) + suno.patti("पुराने डायरे, 1985 से 1998", shreni(G["dayro"]), "kag-dayro", 10)
        + suno.patti("काग वंदना, अवॉर्ड और व्याख्यान", G["vandana"], "kag-vandana", 10)
        + abhar() + tuk, "/sahitya/#kavi", "दुला भाया काग", "भगत बापू, पद्मश्री",
        ld=[{"@context": "https://schema.org", "@type": "Person", "name": "Dula Bhaya Kag", "alternateName": ["दुला भाया काग", "काग बापू", "भगत बापू", "દુલા ભાયા કાગ"], "deathDate": "1977-02-22", "award": "Padma Shri (1962)", "sameAs": ["https://en.wikipedia.org/wiki/Dula_Bhaya_Kag", D["लिंक"]]}, bc(("साहित्य", "/sahitya/"), (k["नाम"], B))])

    return ["sant", B, k["नाम"], f'{k["काल"]} · मूल आवाज़, जीवन और रचनाएँ', "काग बापू भगत बापू कागवाणी kag bapu dula bhaya kag kagvani kagbapu दुला भाई काग दूला काग कागधाम मजादर પદ્મશ્રી દુલા ભાયા કાગ કાગબાપુ કાગવાણી"]


# ---------- v178: मूल कागवाणी, भाग 3 और 4 (tools/kagvani_lao.py से) ----------
CHTR = {"kagvani-3": ("dula-kag-2", 400, 500), "kagvani-4": ("kagvani-4-mukh", 300, 477)}; PATA = "/samaj/tasveer/dula-kag/"
def chitr(i, cls="kgp1", bol=""):
    f, w, h = CHTR.get(i, (i, 400, 500)); return f'<a class="{cls}" href="{PATA}" aria-label="{e(bol or "तस्वीर बड़ी देखिए")}"><img src="/img/purani/{f}-s.webp" alt="{e(bol)}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
def chhota_abhar(): return f'<p class="kgla"><b>आभार:</b> कवि श्री दुला काग मेमोरियल ट्रस्ट · <a href="{D["लिंक"]}" target="_blank" rel="noopener">kagsahitya.org</a></p>'
def sir(r, m):
    """रचना के नाम के नीचे: पुस्तक में छपा गुजराती नाम, राग, पन्ना, आभार"""
    from gujarati import nagari
    L = [f'<b>{e(nagari(m["g"]))}</b>', f'{e(m["विधा"])}'] + ([f'राग: <span lang="gu">{e(m["राग"])}</span> ({e(nagari(m["राग"]))})'] if m.get("राग") else []) + [f'{e(r["शीर्षक"])}' + (f', छपा पन्ना {e(m["पन्ना"])}' if m.get("पन्ना") else "")]
    return '<p class="kgsr">' + "<br>".join(L) + "</p>" + (f'<p class="kgad"><b>अधूरी:</b> {e(m["अधूरी"])}</p>' if m.get("अधूरी") else "") + chhota_abhar()
def niche(r, m, suno, kosh, K):
    """रचना के नीचे: इसी को सुनिए, ज्ञान-कोश में यही रचना, छपाई की बात"""
    Y = "".join(suno.card(x, True, False) for v in m.get("yt", []) for x in suno.R if x[0] == v); L = [x for i in m.get("lekh", []) for x in K if x["id"] == i]
    return (f'<h2 class="sec" id="sunie">इसी को सुनिए</h2><div class="hs gvs">{Y}</div>' if Y else "") + (kosh.hissa(L, "ज्ञान-कोश में इसी का पाठ", 6) if L else "") + (f'<p class="gsrc kgn">नोट: {e(m["नोट"])}</p>' if m.get("नोट") else "")
def bhav_pehla(i):
    """v179: हर रचना का पहला भावार्थ (भूमिका हो तो वही बताती है कि रचना किस पर है)"""
    o, n = {}, 0
    for l in (Path(__file__).resolve().parent.parent / f"data/sangrah/bhav/dula-kag/{i}.txt").read_text(encoding="utf-8").splitlines():
        if l.startswith("@"): n = int(l[1:])
        elif l.startswith("#") and "|" in l and n not in o and len(l.split("|")[1]) > 12: o[n] = l.split("|")[1].strip()
    return o
def chhota(t, n=150):
    if len(t) <= n: return t
    k = max(t.rfind(z, 40, n) for z in "।?;"); return t[:k + 1].rstrip(";") if k > 40 else t[:n].rsplit(" ", 1)[0] + "…"
def jhanki(b, i, m, BH):
    """सूची का कार्ड: कवि का दिया मूल नाम, भीतर क्या है, और उसी की एक मूल पंक्ति; लिपि ऊपर के एक बटन से"""
    from gujarati import nagari
    do = lambda g, tag, c: f'<{tag} class="gu {c}" lang="gu">{e(g)}</{tag}><{tag} class="dvn {c}">{e(nagari(g))}</{tag}>'
    saaf = lambda t: re.sub(r"[\W\d_]", "", t)
    git = [x for x in m["p"] if "l" in x and not (x.get("n") or "").startswith(("भाव", "भूमिका", "टिप्पणी"))] if not m.get("गद्य") else []
    q = next((l.strip() for x in git for l in x["l"] if 14 < len(l.strip()) < 90 and "{" not in l), "")
    h = "" if saaf(m["h"]) == saaf(nagari(m["g"])) or saaf(m["h"]) == saaf(m["t"]) and not saaf(m["t"]) else m["h"]; u = " · ".join(x for x in (m.get("विधा", ""), m.get("कवि", "")) if x)
    return (f'<a class="kjk" href="{b}k/{i}/"><i>{i}</i><span>{do(m["g"], "b", "")}' + (f'<em>{e(h)}</em>' if h else "") + (f'<span class="kjb">{e(chhota(BH[i]))}</span>' if BH.get(i) else "")
            + (do(q, "q", "") if q else "") + f'<small>{e(u)}</small></span></a>')
def pothi(put, b, r, k, M, x):
    """पुस्तक का मुख्य पेज: मुखपृष्ठ, खंडवार सूची (गीत पहले, लेख आख़िर में)"""
    G, BH = {}, bhav_pehla(r["id"])
    for i, m in enumerate(M, 1): G.setdefault(m["व"], []).append((i, m))
    G = list(G.items()); a = 5 if r["id"] == "kagvani-3" else 4  # पढ़ना पहली कविता से शुरू हो
    li = lambda i, m: jhanki(b, i, m, BH)
    khand = "".join(f'<h2 class="sec" id="v{n}">{e(v)} <small class="cnt">{len(L)}</small></h2><div class="kjg">{"".join(li(*z) for z in L)}</div>' for n, (v, L) in enumerate(G))
    put(b, f'{x["st0"]} | मूल गुजराती, देवनागरी और हिंदी अर्थ', x["desc"], x["crm"] + x["sir"] + '<div class="kgmk">' + chitr(r["id"], bol=f'{r["शीर्षक"]}: ' + ("पुस्तक का मुखपृष्ठ, 1956" if r["id"] == "kagvani-4" else "पुस्तक में छपी काग बापू की तस्वीर, 1950"))
        + f'<div><p>मूल गुजराती पुस्तक, हर रचना देवनागरी में और हिंदी अर्थ के साथ।</p><p>{{?}} = छपाई में अक्षर पढ़ा नहीं गया, {{...}} = स्कैन में यह टुकड़ा नहीं है।</p>{chhota_abhar()}<a class="btn go" href="{b}k/{a}/">{ui.ic("book")} पढ़ना शुरू करें</a></div></div>'
        + ('' if len(G) < 2 else '<nav class="hub" aria-label="इस पुस्तक में">' + "".join(f'<a href="#v{n}">{e(v.split(",")[0])} <small>{len(L)}</small></a>' for n, (v, L) in enumerate(G)) + '</nav>') + f'<div data-lp="d">{khand}</div>' + x["vh"] + x["parichay"] + x["niche"], x["back"], r["शीर्षक"], k["छोटा"], x["ld"])
def mool_pustak(S):
    """काग बापू के पेज पर सबसे ऊपर: मुखपृष्ठ, दो तस्वीरें, दोनों पुस्तकें"""
    R = [S.RC["dula-kag", i] for i in ("kagvani-3", "kagvani-4") if ("dula-kag", i) in S.RC]
    if not R: return ""
    n = sum(len(r["खंड"]) for r in R); c = "".join(f'<a class="kgbk" href="{S.base(r)}"><b>{e(r["शीर्षक"])}</b><span>{e(r["उपशीर्षक"])}</span><small>{len(r["खंड"])} रचनाएँ · {r["पुस्तक"]["साल"]}</small></a>' for r in R)
    return (f'<h2 class="sec" id="mool">मूल कागवाणी <small class="cnt">{n} रचनाएँ</small></h2><p class="intro">काग बापू की छपी पुस्तक का पूरा पाठ: वही शब्द, हर छंद का अर्थ, और छपी प्रति की तस्वीरें पुस्तक के अंदर।</p>'
            f'{chhota_abhar()}<div class="kgbs">{c}</div>')


def tile(S, k):
    """/sahitya/ पर संतों के साथ"""
    return S.KR.kard(B, S.chehra(k, "sp"), k["नाम"], "dula-kag", "कागवाणी, मूल आवाज़ और रचनाएँ", [("कागवाणी, भाग 3", B + "kagvani-3/"), ("कागवाणी, भाग 4", B + "kagvani-4/")])


def jaanch(OUT):
    g = []
    for u in (B,):
        t = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8")
        g += [f"{u} पर नहीं: {x}" for x in ("https://kagsahitya.org/", "आभार:", "कवि श्री दुला काग मेमोरियल ट्रस्ट", "9509553600") if x not in t]
        if u == B: g += [f"काग के जीवन की पंक्ति छूटी: {p[:50]}" for _, P in D["जीवन"] for p in P if e(p).replace("झवेरचंद मेघाणी", MEGH) not in t and e(p) not in t]
        g += [f"काग की रिकॉर्डिंग छूटी: {x[0]}" for L in D["A"].values() for x in L if e(x[0]) not in t]
    for b in (3, 4):  # v178: हर रचना के पेज पर आभार
        P = [*(OUT / f"sahitya/dula-kag/kagvani-{b}").rglob("index.html")]; n = {3: 97, 4: 126}[b]
        if len(P) != n + 1: g.append(f"कागवाणी भाग {b}: {len(P) - 1} पेज, चाहिए {n}")
        g += [f"आभार नहीं: {p.parent}" for p in P if "<b>आभार:</b> कवि श्री दुला काग मेमोरियल ट्रस्ट" not in p.read_text(encoding="utf-8")]
    return g
