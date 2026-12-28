"""v75 — साहित्य, आवाज़ में: data/sahitya-video.json (tools/sahitya_milan.py बनाता है) →
  kaam(काम)   : एक रचना या ज्ञान-कोश की पोस्ट के पेज पर "सुनिए" पट्टी
  kavi(पता)   : कवि के पेज पर · vishay(id): विषय के पेज पर · dwar(): /sahitya/ का दरवाज़ा
  build()     : /sahitya/suno/ और उसके अंदर हर तरह (बातां, छंद, गीत…) और हर बड़ी आवाज़ का पेज
v76 — माँ की कथाएँ और परचे: /sahitya/suno/maa/ और हर माँ का अपना कथा-पेज /sahitya/suno/maa-<माँ>/. कई दिन की कथा (data/maa-katha.json की "माला") एक कार्ड में, दिन के क्रम से
  maa_row(माँ): माँ के पेज पर सिर्फ़ एक पंक्ति का दरवाज़ा
ये वीडियो चिरजाओं की गिनती, कलाकार-पेज या माँ के पेज में नहीं जाते; वे data/bhajan.json से ही चलते हैं.
किसकी आवाज़ है, यह शीर्षक में लिखे नाम या चैनल के मालिक से ही लिखा है, अंदाज़े से नहीं."""
import html, json, re, unicodedata
from collections import defaultdict
import band, chitra, kosh, purani, ui

e = html.escape
B = "/sahitya/suno/"
R, KAAM, KAVI, VISHAY, SWAR, PRAK = [], defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
C = {}  # build.py से: yt = ytcard, purana = साइट पर पहले से मौजूद वीडियो का कार्ड, gin = vfmt, more = gal
TARAH = [("maa", "माँ", "माँ की कथाएँ और परचे", "diya", "जन्म, परचे, धाम और इतिहास, कथावाचकों और बातपोशों की ज़ुबानी"), ("batan", "बात", "बातां और कथाएँ", "chat", "मारवाड़ की रात वाली बैठक: राजा, वीर, प्रेम और हँसी की बातां"), ("chhand", "छंद", "छंद और स्तुति", "mala", "डिंगल का असली नाद: रेणकी, त्रिभंगी, नाराच, भुजंगी"),
         ("geet", "गीत", "गीत और हरजस", "note", "त्रिकुटबंध, सुपंखरो, वीरों के गीत और हरजस"), ("duha", "दूहा", "दूहा और नीति", "pen", "राजिया, चकरिया और सीख के सोरठे"),
         ("kavita", "कविता", "कविता और काव्यपाठ", "flower", "मंच से राजस्थानी और हिंदी कविता"), ("gujarati", "गुजराती", "गुजराती चारणी साहित्य", "books", "कागवाणी, चारण-कन्या और डायरो"),
         ("seekho", "चर्चा", "सीखिए और समझिए", "book", "छंद-पाठ की कार्यशाला, अलंकार, अर्थ और कवियों पर व्याख्यान")]
# बड़ी आवाज़ें: (पता, नाम, चेहरा: chitra.kata वाला चुना हिस्सा या None, कोश के कवि का नाम). चेहरा वही, जिस थंबनेल पर या वीडियो के नाम में उनका नाम लिखा है
AAWAZ = [("dula-kag", "दुला भाया “काग” (मूल आवाज़)", ("ItK8jf8d35M", 405, 114, 134), "दुला भाया “काग”"), ("shaktidan-kaviya", "डॉ. शक्तिदान जी कविया", ("hHWXSbIZZPg", 92, 168, 150), "शक्तिदान कविया"),
         ("vishandan-bhadresh", "विशनदान जी बारहठ (भादरेश)", ("B2m22htJmsQ", 365, 146, 126), ""), ("revantdan-koda", "रेवंतदान जी रतनू कोडा", ("iObMS-azoFo", 155, 146, 156), ""),
         ("girdhardan-dasodi", "गिरधरदान जी रतनू दासोड़ी", ("q6ECZvnLFfg", 248, 132, 124), "गिरधरदान रतनू “दासोड़ी”"), ("ridmaldan-bhiyad", "रिड़मलदान जी बारहठ (भियाड़)", ("F9dGT0b6eiE", 300, 160, 200), ""),
         ("vishandan-bor", "विशनदान जी खिड़िया (बोर चारणान)", ("x5hqcaSBheI", 200, 132, 160), ""), ("gajadan-charan", "डॉ. गजादान चारण “शक्तिसुत”", ("0_Gdewjdd6Q", 246, 166, 176), "डॉ. गजादान चारण “शक्तिसुत”"),
         ("chandidan-lalas", "चण्डीदान जी लाळस “भंवर”", ("86vHZpF5Dw4", 280, 142, 138), ""), ("satyendra-jhorda", "सत्येंद्रसिंह चारण झोरड़ा", ("AeYMQ9NspkI", 426, 134, 84), ""),
         ("hardayaldan-ratnu", "हरदयाल दान रतनू", None, ""), ("deshaldan-koda", "देशलदान जी कोडा", None, ""), ("kailashdan-jhampli", "कैलाशदान जी झांपली", None, ""), ("ambadan-sumalyai", "अंबादान जी घूवड़ (सूमलयाई)", None, ""), ("narhardan-gadhvi", "नरहरदान गढवी", None, ""), ("prakash-amrawat", "डॉ. प्रकाश अमरावत", None, ""),
         ("dingal-rasawal", "डिंगल रसावल", None, ""), ("deepsingh-bhati", "दीपसिंह जी भाटी", ("KJ4lKUJ-XYY", 396, 112, 140), "")]
MALA, KATAR, MAAG = [], [], {}  # कथा-मालाएँ · कड़ियाँ · माँ → [मालाएँ, अकेले वीडियो]
MAA = [("karni", "करणी"), ("aavad", "आवड़"), ("hinglaj", "हिंगलाज"), ("indra-baisa", "इंद्र बाईसा"), ("deval", "देवल"), ("rajal", "राजल"), ("chandu", "चंदू"), ("sonal", "सोनल"), ("mogal", "मोगल"), ("khodiyar", "खोडियार"), ("aur", "दूसरी देवियाँ"), ("jamar", "जमर के प्रसंग")]
SADA = lambda n: re.sub(r"^(?:डॉ\.|पद्मश्री|महाकवि)\s+", "", n)


def load(ROOT, OUT, **kw):
    global GN
    C.update(kw); C["out"] = OUT
    if R: return
    R.extend(r for r in json.loads((ROOT / "data/sahitya-video.json").read_text(encoding="utf-8")) if r[0] not in band.BAND); maa_load(ROOT)
    # क्रम (विक्रम जी): चारण कवि और बातपोश → चैनल → दूसरे; हर समूह में ज़्यादा सुना हुआ पहले. "सबसे ज़्यादा सुनी गई" पट्टी अलग है
    chl = {"डिंगल रसावल", "charans.org", "झणकली रा झाड़"}; darja = lambda n: 1 if n in chl or n.endswith("चैनल") else 0 if re.search(r"दान(?: |$)|गढवी|चारण|बारहठ|रतनू|अमरावत|कविया|दुला भाया", n) else 2
    kram = lambda L: sorted(L, key=lambda r: (darja(r[2]), -r[4]))
    for r in R:
        for i in r[6]: KAAM[i].append(r)
        if not r[1]: continue
        for k in r[7]: KAVI[k].append(r)
        for v in r[8]: VISHAY[v].append(r)
        SWAR[r[2]].append(r); PRAK[r[5]].append(r)
    VISHAY["gujarati"] = PRAK["गुजराती"]
    for D in (KAAM, KAVI, VISHAY, PRAK): D.update({k: kram(L) for k, L in D.items()})
    for k in KAAM: KAAM[k].sort(key=lambda r: r[5] in ("चर्चा", "बात"))  # पाठ के पेज पर पहले गायन और पाठ, फिर उस पर बात
    GN = sum(bool(r[1]) for r in R) + sum(len(x[4]) for x in MALA)


def maa_load(ROOT):
    """माँ के पेज build में पहले बनते हैं, इसलिए यह अलग"""
    if MAAG: return MAAG
    M = json.loads((ROOT / "data/maa-katha.json").read_text(encoding="utf-8")); RW = [r for r in json.loads((ROOT / "data/sahitya-video.json").read_text(encoding="utf-8")) if len(r) > 9 and r[0] not in band.BAND]
    for x in M["माला"]:
        x[4] = [d for d in x[4] if d[1] not in band.BAND]
        if len(x[4]) > 1: MALA.append(x)
    KATAR.extend(M["कतार"])
    for sl, _ in MAA: MAAG[sl] = [[x for x in MALA if x[0] == sl], [r for r in RW if r[9] == sl]]
    return MAAG
def maa_n(sl): return sum(len(x[4]) for x in MAAG[sl][0]) + len(MAAG[sl][1])
def maa_row(ROOT, sl, nm):
    """/mata/<माँ>/ पर एक पंक्ति: इनकी कथाएँ और परचे सुनने का दरवाज़ा"""
    maa_load(ROOT)
    if sl not in MAAG or not maa_n(sl): return ""
    return f'<a class="card srow adcard" href="{B}maa-{sl}/"><span class="n">{ui.ic("chat")}</span><span class="ax"><b>{nm} की कथाएँ और परचे सुनिए</b><small>{maa_n(sl)} वीडियो · कथावाचक और बातपोश</small></span><i class="cv">›</i></a>'


# v142 (विक्रम जी): छंद का वीडियो अपनी माँ के पेज पर भी. शीर्षक में जिस माँ का नाम पहले आए, उसी के पेज पर; व्यक्ति के नाम (करणीदान, चाळकदान, हिंगलाजदान) से नहीं
MAARX = {"karni": r"कर[णन]ी(?! ?(?:दान|प्रताप))|करनल|मेहाई", "aavad": r"आवड़?(?! ?दान)|तनोट", "hinglaj": r"हिंगला[जय](?! ?दान)", "chalkanechi": r"चा[लळ]़?क ?नेच|चा[लळ]़?कराय", "chandu": r"चंदू", "sonal": r"सोनल", "mogal": r"मोगल", "khodiyar": r"खोडियार|खोडल", "deval": r"देवल ?(?:जी|माता|मा)", "rajal": r"राजल", "saini": r"सैण(?:ल|ी)", "bayan": r"बाणे?श्व|बाण माता|बायण", "indra-baisa": r"इं?न?्?द्र ?(?:बाई|कंवर)"}
def maa_chhand_suchi(rows, sl):
    L = []
    for r in rows:
        if sl not in MAARX or not r[1] or r[5] not in ("छंद", "गीत", "दूहा", "कविता"): continue
        P = sorted((m.start(), s) for s, x in MAARX.items() for m in [re.search(x, re.sub(r"\(.*?\)|(?:रचयिता|कवि|स्वर)[^·|]*", "", r[1]))] if m)
        if P and P[0][1] == sl: L.append(r)
    return sorted(L, key=lambda r: -r[4])
def maa_chhand(ROOT, sl):
    """/mata/<माँ>/ पर: डिंगल छंद, गीत और दोहे, कवियों की आवाज़ में"""
    return patti("माँ के छंद, कवियों की आवाज़ में", maa_chhand_suchi(R, sl), "", 30).replace(' class="sec"', ' class="sec" id="chhand"', 1)
# किसी वीर या राजा पर कही रचना: उन्हीं पर लिखी पोथी के नीचे भी ("इन्हीं पर एक और रचना", पाठ एक हो यह ज़रूरी नहीं)
INHI_PAR = {"bankidas-asiya/mansingh-ra-geet": ["JtfD6rw6VWU"]}
def inhi_par(i):
    L = [r for v in INHI_PAR.get(i, []) for r in R if r[0] == v]; return patti("इन्हीं पर और सुनिए", L) if L else ""


def bar(n): return f"{C['gin'](n)} बार" if n >= 1000 else ""
def card(r, naam=False, link=True):
    """एक वीडियो. naam=True: उसी पाठ की पट्टी में, जहाँ रचना पता है और बड़ा सवाल है "किसकी आवाज़" """
    if not r[1]: return C["purana"](r[0])
    neeche = " · ".join(x for x in ((r[1] if naam else r[2]), r[3]) if x)
    k = C["yt"](r[0], "", r[2], neeche, r[1], "", r[2] if naam else r[1])
    p = next((x for x in map(pata, r[6]) if x), "") if link else ""
    return f'<div class="kc">{k}' + (f'<a class="kread" href="{p}">पाठ पढ़ें\u00a0›</a>' if p else "") + '</div>'


def pata(i):
    """काम → पढ़ने का पता"""
    if i.startswith("k/"):
        u = C["kosh_pata"](int(i[2:])); return u or ""
    return {"g/hariras": "/sahitya/isardas-ji/hariras/", "g/deviyaan": "/sahitya/isardas-ji/deviyaan/", "g/gaon": "/samaj/gaon/"}.get(i) or f"/sahitya/{i}/"


def patti(h, L, key="", n=32, sab="", ids="", **k):
    """आड़ी पट्टी: n कार्ड सामने; बाकी दबाने पर उसी पट्टी में (/more/…), या sab = पूरे पेज का पता"""
    if not L: return ""
    cards = [card(r, **k) for r in L]; aur = ""
    if len(L) > n + 3:
        if sab: aur = f'<p class="sbk"><a class="btn go" href="{sab}">सब {len(L):,} सुनिए</a></p>'
        elif key:
            (C["out"] / "more").mkdir(exist_ok=True); rest = [ui.emo(x) for x in cards[n:]]; P = 24
            for i in range(0, len(rest), P): (C["out"] / "more" / f"suno-{key}-p{i // P}.json").write_text(json.dumps(rest[i:i + P], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            aur = f'<button class="more" type="button" data-more="/more/suno-{key}-p" data-np="{(len(rest) + P - 1) // P}" data-left="{len(rest)}">▼ और {len(rest)} वीडियो दिखाएँ</button>'
        cards = cards[:n]
    return f'<h2 class="sec"{ids}>{h} <small class="cnt">{len(L)}</small></h2><div class="hs gvs">{"".join(cards)}</div>{aur}'


def kaam(i, pehle=()):
    """इसी रचना की आवाज़ें; pehle = जो वीडियो पेज पर पहले से हैं"""
    L = [r for r in KAAM.get(i, []) if r[0] not in pehle]
    return "".join(card(r, True, False) for r in L)
def kaam_patti(i, pehle=(), h="सुनिए"):
    x = kaam(i, pehle); return f'<h2 class="sec">{h}</h2><div class="hs gvs">{x}</div>' if x else ""


def kkey(s): u = kosh.LINK.get(s[3], ""); return u.split("/")[2] if u.startswith("/sahitya/") else "k:" + s[3]
def kavi(k, key):
    if k == "dula-kag": return ""  # v80: उनके पेज पर सब वीडियो अपनी-अपनी पट्टी में (tools/kag.py)
    s = next((s for s in AAWAZ if k == kkey(s) and len(SWAR[s[1]]) >= 20), None)  # जिनकी अपनी आवाज़ का पेज है, बाकी वीडियो वहीं
    return patti("सुनिए: इनकी और इन पर", KAVI.get(k, []), "k-" + key, 10, sab=f"{B}{s[0]}/" if s else "")
def vishay(v): return patti("सुनिए", VISHAY.get(v, []), "v-" + v, 10, ids=' id="suno"')


def chehra(s, cls="sp"):
    u, n, x, k = s
    if x: return chitra.kata(x, cls)
    if k: return C["chehra"](k, cls)
    return kosh.KR.tamga(cls=cls)
def chhota(n): return re.sub(r"\s*\(.*\)$|\s*[“\"].*$", "", n) if n != "दुला भाया “काग” (मूल आवाज़)" else "दुला भाया काग"
def spata(s): return "/sahitya/dula-kag/" if s[0] == "dula-kag" else f"{B}{s[0]}/"  # v83: काग बापू का एक ही पेज
def gol(s): return f'<a class="kvg" href="{spata(s)}">{chehra(s)}<b>{e(chhota(s[1]))}</b><small>{"मूल आवाज़ · " if "मूल" in s[1] else ""}{len(SWAR[s[1]])} वीडियो</small></a>'
def aawazen(): return [s for s in AAWAZ if len(SWAR[s[1]]) >= (2 if "मूल" in s[1] else 4)]


def tn(t): return len(PRAK[t[1]]) + (sum(len(x[4]) for x in MALA) if t[0] == "maa" else 0)
def tarah_tile(t): return f'<a class="kt" href="{B}{t[0]}/"><span class="ki">{ui.ic(t[3])}</span><b>{t[2]}</b><small>{tn(t):,} वीडियो</small></a>'
def ghante(D):
    m = sum(sum(int(x) * 60 ** i for i, x in enumerate(reversed(d[2].split(":")))) for d in D) // 60
    return f"{round(m / 60)} घंटे" if m >= 90 else f"{m} मिनट"
def mala(x, naam=False):
    """कई दिन की कथा, एक कार्ड: तस्वीर दबाओ तो पहला दिन, नीचे के अंक से वही दिन. naam=True: कथावाचक का नाम भी"""
    m, n, k, w, D, _ = x; n = n or "करणी महिमा"; l = "दिन" if k else "भाग"; g = len({d[0].split()[0] for d in D})  # "3 (आगे)" = उसी दिन का दूसरा हिस्सा
    ek = C["yt"](D[0][1], "", w, " · ".join(y for y in (w if naam else "", k, f"{g} {l}" if g > 1 else "", ghante(D)) if y), f"{n} · {l} {D[0][0]}", "", n)
    return (f'<div class="kc km">{ek}<div class="kmd">' + "".join(f'<button class="bj bjs" type="button" data-v="{v}" data-a="{e(w)}" data-t="{e(f"{n} · {l} {d}")}" aria-label="{l} {d}">{d}</button>' for d, v, _ in D) + '</div></div>')
def malayen(L, key, n=6):
    """कथावाचक के हिसाब से मालाएँ; पहली छह सामने, बाकी एक दबाने पर (एक ही टुकड़ा)"""
    W, o = defaultdict(list), ""
    for x in L: W[x[3]].append(x)
    ek = [X[0] for X in W.values() if len(X) == 1]
    for j, (w, X) in enumerate([(w, X) for w, X in W.items() if len(X) > 1] + ([("", ek)] if ek else [])):
        cards = [mala(x, not w) for x in X]; s = n if len(X) > n + 2 else len(X)
        o += f'<h3 class="sdh">{e(w or ("और कथावाचक" if o else "कथावाचक"))} <small>{len(X)} {"कथाएँ" if len(X) > 1 else "कथा"}</small></h3><div class="kgal">{"".join(cards[:s])}</div>'
        if cards[s:]:
            (C["out"] / "more").mkdir(exist_ok=True); (C["out"] / "more" / f"suno-{key}-{j}-p0.json").write_text(json.dumps([ui.emo(c) for c in cards[s:]], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            o += f'<button class="more" type="button" data-more="/more/suno-{key}-{j}-p" data-np="1" data-left="{len(X) - s}">▼ और {len(X) - s} कथाएँ दिखाएँ</button>'
    return o
def maa_naam(sl): n = dict(MAA)[sl]; return n if sl in ("aur", "jamar") else C["maa"](n)
def maa_tile(sl):
    if sl not in ("aur", "jamar"): return C["mj"](maa_naam(sl), sl, f"{maa_n(sl)} वीडियो", f"{B}maa-{sl}/")
    return f'<a class="mj" href="{"/vishay/jamar/#suno" if sl == "jamar" else B + "maa-aur/"}"><span class="ar"><span class="mph">{C["svg"]("aag" if sl == "jamar" else "mukut")}</span></span><b>{maa_naam(sl)}</b><small>{maa_n(sl)} वीडियो</small></a>'
def maa_tiles(skip=""): return "".join(maa_tile(sl) for sl, _ in MAA if maa_n(sl) and sl != skip)
def maa_hissa(t): return f'<h2 class="sec" id="maa">{t[2]} <small class="cnt">{tn(t):,}</small></h2><div class="hs">{maa_tiles()}</div><p class="sbk"><a class="btn go" href="{B}maa/">सब कथाएँ सुनिए</a></p>'
def katar(k, key):
    RI = {r[0]: r for r in R}
    return patti(k[1], [RI[v] for v in k[3] if v in RI], key, 12).replace("</h2>", f'</h2><p class="intro">{e(k[2])}</p>', 1)
def dwar():
    """/sahitya/ पर: साहित्य सुनने का दरवाज़ा"""
    if not R: return ""
    return (f'<h2 class="sec" id="suno">साहित्य सुनिए <small class="cnt">{GN:,}</small></h2><p class="intro">कवि और बातपोश खुद सुनाएँ: छंद, गीत, दूहे और रात-भर वाली बातां।</p>'
            f'<div class="hs kvs">{"".join(map(gol, aawazen()[:10]))}</div><div class="ktiles">{"".join(map(tarah_tile, TARAH[:4]))}</div><p><a class="btn go" href="{B}">{ui.ic("play")} सब सुनिए</a></p>')


def build(OUT, page, JAI, FOOT, SITE, crumbs):
    if not R: return []
    urls = []
    def put(path, title, desc, inner, back, h1, sub=""):
        body = (f'<header class="top"><a class="back" href="{back}" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>{e(h1)}</h1>' + (f'<div class="hsub">{e(sub)}</div>' if sub else "")
                + f'</div><div class="hz"></div></header><div class="wrap" data-sahitya data-kosh>{inner}{FOOT}</div>')
        page(path, title, desc, body, "", "/og/p-sahitya.jpg"); urls.append(path)
    ek, dekha = [], set()  # हर रचना का सबसे अच्छा एक वीडियो: पुराने कवि पहले, फिर ज्ञान-कोश
    for i in sorted(KAAM, key=lambda i: (i.startswith("k/"), i.startswith("g/"), -max(r[4] for r in KAAM[i]))):
        r = next((r for r in KAAM[i] if r[1] and r[0] not in dekha), None)
        if r and i != "g/gaon": ek.append((i, r)); dekha.add(r[0])
    ekc = [f'<div class="kc">{C["yt"](r[0], "", r[2], f"{r[2]} · {r[3]}", r[1], "", C["naam"](i) or r[1])}<a class="kread" href="{pata(i)}">पाठ पढ़ें\u00a0›</a></div>' for i, r in ek if pata(i)]
    A = aawazen(); V = [t for t in TARAH if PRAK[t[1]]]
    vs = sorted(((v, L) for v, L in VISHAY.items() if len(L) >= 5 and C["vishay"](v)), key=lambda x: -len(x[1]))
    put(B, "साहित्य सुनिए — डिंगल छंद, गीत, दूहे और मारवाड़ी बातां", f"चारण साहित्य {GN:,} वीडियो में: दुला भाया काग, शक्तिदान कविया, रेवंतदान कोडा, गिरधरदान रतनू और दूसरे कवि-बातपोशों की आवाज़।",
        '<p class="intro">तस्वीर दबाइए, वहीं बजने लगेगा। पढ़ते-पढ़ते भी चलता रहेगा।</p>'
        '<nav class="hub" aria-label="इस पेज पर"><a href="#aawaz">आवाज़ें</a><a href="#paath">पाठ के साथ</a>' + "".join(f'<a href="#{t[0]}">{t[2].split(":")[0].split(" और ")[0]}</a>' for t in V) + '<a href="#vishay">विषय</a></nav>'
        f'<h2 class="sec" id="aawaz">किसकी आवाज़ में?</h2><div class="kvs k4">{"".join(map(gol, A))}</div>{purani.door()}'
        f'<h2 class="sec" id="paath">सुनो भी, पढ़ो भी <small class="cnt">{len(ekc)}</small></h2><p class="intro">जिन रचनाओं का पूरा पाठ साइट पर है, उनकी आवाज़।</p>{C["more"](ekc, "suno-paath", 12)}'
        + patti("सबसे ज़्यादा सुनी गई", [r for r in R if r[1] and len(r) < 10][:10]).replace(' <small class="cnt">10</small>', "", 1)
        + "".join(maa_hissa(t) if t[0] == "maa" else patti(t[2], PRAK[t[1]], sab=B + t[0] + "/", n=10, ids=f' id="{t[0]}"') for t in V)
        + f'<h2 class="sec" id="vishay">विषय से सुनिए</h2><div class="chips wrapc">{"".join(f"""<a class="chip" href="/vishay/{v}/#suno">{e(C["vishay"](v))} <small>{len(L)}</small></a>""" for v, L in vs)}</div>',
        "/sahitya/", "साहित्य सुनिए", f"{GN:,} वीडियो")
    # v76: माँ की कथाएँ
    T0 = V[0]; GET = {v for k in KATAR if k[1] == "कथा के गीत" for v in k[3]}; upar = sorted((r for r in PRAK["माँ"] if r[0] not in GET), key=lambda r: -r[4])[:12]; W = {}
    for x in MALA: W.setdefault(x[3], x)  # हर कथावाचक की सबसे ज़्यादा सुनी एक माला
    put(f"{B}maa/", "माँ की कथाएँ और परचे — साहित्य सुनिए", f"करणी, आवड़, हिंगलाज, इंद्र बाईसा और दूसरी देवियों की कथा, इतिहास और परचे: {tn(T0):,} वीडियो, कई दिन की कथाएँ क्रम से।",
        crumbs((B, "सुनिए"), (None, T0[2])) + f'<p class="intro">{T0[4]}। जो सुनाता है, उसका नाम साथ लिखा है।</p><div class="mjg">{maa_tiles()}</div>'
        f'<h2 class="sec">पूरी कथा, दिन के क्रम से <small class="cnt">{len(MALA)}</small></h2><p class="intro">तस्वीर दबाइए तो पहला दिन, अंक दबाइए तो वही दिन। सब कथाएँ उसी माँ के पेज पर हैं।</p><div class="hs gvs">{"".join(mala(x, True) for x in list(W.values())[:10])}</div>'
        + patti("सबसे ज़्यादा सुनी गई", upar).replace(f' <small class="cnt">{len(upar)}</small>', "", 1)
        + f'<h2 class="sec">और सुनिए</h2><div class="ktiles">{"".join(tarah_tile(x) for x in V if x is not T0)}</div>', B, T0[2], f"{tn(T0):,} वीडियो")
    for sl, _ in MAA:
        if sl == "jamar" or not maa_n(sl): continue
        ML, nm = MAAG[sl][0], maa_naam(sl); KT = [k for k in KATAR if k[0] == sl]; kv = {v for k in KT for v in k[3]}; chh = [r for r in PRAK["माँ"] if r[9] == sl and r[0] not in kv]
        h1 = "दूसरी देवियों की कथाएँ" if sl == "aur" else f"{nm} की कथाएँ और परचे"
        put(f"{B}maa-{sl}/", f"{h1} — सुनिए", f"{h1}: {maa_n(sl)} वीडियो" + (f", {len(ML)} पूरी कथाएँ दिन के क्रम से" if len(ML) > 1 else "") + "।", crumbs((B, "सुनिए"), (f"{B}maa/", "माँ की कथाएँ"), (None, nm))
            + ("" if sl == "aur" else f'<a class="card srow" href="/mata/{sl}/"><span class="n">{ui.ic("diya")}</span><span class="ax"><b>{nm} की चिरजाएँ</b><small>पढ़ें, साथ गाएँ और सुनें</small></span><i class="cv">›</i></a>')
            + (f'<h2 class="sec" id="puri">पूरी कथा, दिन के क्रम से <small class="cnt">{len(ML)}</small></h2><p class="intro">तस्वीर दबाइए तो पहला दिन, अंक दबाइए तो वही दिन।</p>{malayen(ML, "maa-" + sl)}' if ML else "")
            + "".join(katar(k, f"maa-{sl}-k{i}") for i, k in enumerate(KT))
            + (f'<h2 class="sec" id="parche">परचे, प्रसंग और इतिहास <small class="cnt">{len(chh)}</small></h2>{C["more"]([card(r) for r in chh], f"suno-maa-{sl}", 24)}' if chh else "")
            + f'<h2 class="sec">और माँ की कथाएँ</h2><div class="hs">{maa_tiles(sl)}</div>', f"{B}maa/", h1.replace(" और परचे", ""), f"{maa_n(sl)} वीडियो")
    for t in V[1:]:
        L = PRAK[t[1]]; ax = [s for s in A if sum(r[5] == t[1] for r in SWAR[s[1]]) >= 4][:10]
        put(f"{B}{t[0]}/", f"{t[2]} — साहित्य सुनिए", f"{t[2]}: {t[4]}। {len(L):,} वीडियो।", crumbs((B, "सुनिए"), (None, t[2])) + f'<p class="intro">{t[4]}।</p>'
            + (f'<div class="hs kvs">{"".join(map(gol, ax))}</div>' if len(ax) > 1 else "") + (__import__("gujarat").door() if t[0] == "gujarati" else "") + C["more"]([card(r) for r in L], f"suno-{t[0]}", 24)
            + f'<h2 class="sec">और सुनिए</h2><div class="ktiles">{"".join(tarah_tile(x) for x in V if x is not t)}</div>', B, t[2], f"{len(L):,} वीडियो")
    for s in A:
        if s[0] == "dula-kag": continue  # v83
        L = SWAR[s[1]]; ku = kosh.LINK.get(s[3], "") if s[3] else ""; P = defaultdict(list)
        for r in L: P[r[5]].append(r)
        bada = [t for t in TARAH if len(P[t[1]]) >= 6]
        hiss = "".join(patti(t[2], P[t[1]], f"{s[0]}-{t[0]}", 10) for t in bada) if len(bada) > 1 else ""
        chh = [r for r in L if not hiss or r[5] not in {t[1] for t in bada}]
        put(f"{B}{s[0]}/", f"{s[1]} — छंद, गीत और बातां सुनिए", f"{s[1]} की आवाज़ में चारण साहित्य: {len(L)} वीडियो।", crumbs((B, "सुनिए"), (None, chhota(s[1])))
            + kosh.KR.patta(s[1], chehra(s, "sp big"), s[3] or s[1], "", f"{len(L)} वीडियो" + (" · अपनी मूल आवाज़ में" if "मूल" in s[1] else ""))
            + (f'<a class="card srow" href="{ku}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>इनकी रचनाएँ पढ़िए</b><small>पूरा पाठ, परिचय और लेख</small></span><i class="cv">›</i></a>' if ku else "")
            + hiss + ((f'<h2 class="sec">और भी</h2>' if hiss else "") + C["more"]([card(r) for r in chh], f"suno-{s[0]}", 24) if chh else "")
            + (patti("इनकी रचनाएँ और इन पर, दूसरों की आवाज़ में", [r for r in KAVI.get(kkey(s), []) if r[2] != s[1]], s[0] + "-aur", 10) if s[3] else "")
            + f'<h2 class="sec">दूसरी आवाज़ें</h2><div class="hs kvs">{"".join(gol(x) for x in A if x is not s)}</div>', B, chhota(s[1]), f"{len(L)} वीडियो")
    purani.build(put, crumbs)
    return urls


def khoj_rows():
    """साइट की खोज में हर वीडियो का नाम: [id, नाम, "", 0, "", ""] जैसा build.py का _sb. कई दिन की कथा की एक ही पंक्ति; जो चिरजाओं में पहले से है वह दोबारा नहीं"""
    return [[r[0], f"{r[1]} · {r[2]}"[:110], "", 0, "", ""] for r in R if r[1] and len(r) < 11] + [[x[4][0][1], f'{x[1] or "करणी महिमा"} · {"" if x[0] == "aur" else maa_naam(x[0]) + " की "}कथा · {x[3]}'[:110], "", 0, "", ""] for x in MALA]
def ent():
    return [["page", B, "साहित्य सुनिए", f"{GN:,} वीडियो: छंद, गीत, बातां", "डिंगल सुनिए बातपोश audio video suno dingal batposh कहानी"]] + [["page", f"{B}{t[0]}/", t[2], f"{tn(t):,} वीडियो", t[4]] for t in TARAH if PRAK[t[1]]] + [["page", f"{B}maa-{sl}/", f"{maa_naam(sl)} की कथाएँ और परचे", f"{maa_n(sl)} वीडियो", "कथा परचा परचे इतिहास चमत्कार वार्ता katha parcha itihas"] for sl, _ in MAA if sl not in ("aur", "jamar") and maa_n(sl)] \
        + [["page", f"{B}{s[0]}/", s[1], f"{len(SWAR[s[1]])} वीडियो · साहित्य सुनिए", "बातपोश कवि आवाज़"] for s in aawazen() if s[0] != "dula-kag"] + purani.ent()
