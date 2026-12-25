"""v75 — साहित्य, आवाज़ में: data/sahitya-video.json (tools/sahitya_milan.py बनाता है) →
  kaam(काम)   : एक रचना या ज्ञान-कोश की पोस्ट के पेज पर "सुनिए" पट्टी
  kavi(पता)   : कवि के पेज पर · vishay(id): विषय के पेज पर · dwar(): /sahitya/ का दरवाज़ा
  build()     : /sahitya/suno/ और उसके अंदर हर तरह (बातां, छंद, गीत…) और हर बड़ी आवाज़ का पेज
ये वीडियो चिरजाओं की गिनती, कलाकार-पेज या माँ के पेज में नहीं जाते; वे data/bhajan.json से ही चलते हैं.
किसकी आवाज़ है, यह शीर्षक में लिखे नाम या चैनल के मालिक से ही लिखा है, अंदाज़े से नहीं."""
import html, json, re, unicodedata
from collections import defaultdict
import chitra, kosh, ui

e = html.escape
B = "/sahitya/suno/"
R, KAAM, KAVI, VISHAY, SWAR, PRAK = [], defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
C = {}  # build.py से: yt = ytcard, purana = साइट पर पहले से मौजूद वीडियो का कार्ड, gin = vfmt, more = gal
TARAH = [("batan", "बात", "बातां और कथाएँ", "chat", "मारवाड़ की रात वाली बैठक: राजा, वीर, प्रेम और हँसी की बातां"), ("chhand", "छंद", "छंद और स्तुति", "mala", "डिंगल का असली नाद: रेणकी, त्रिभंगी, नाराच, भुजंगी"),
         ("geet", "गीत", "गीत और हरजस", "note", "त्रिकुटबंध, सुपंखरो, वीरों के गीत और हरजस"), ("duha", "दूहा", "दूहा और नीति", "pen", "राजिया, चकरिया और सीख के सोरठे"),
         ("kavita", "कविता", "कविता और काव्यपाठ", "flower", "मंच से राजस्थानी और हिंदी कविता"), ("gujarati", "गुजराती", "गुजराती चारणी साहित्य", "books", "कागवाणी, चारण-कन्या और डायरो"),
         ("seekho", "चर्चा", "सीखिए और समझिए", "book", "छंद-पाठ की कार्यशाला, अलंकार, अर्थ और कवियों पर व्याख्यान")]
# बड़ी आवाज़ें: (पता, नाम, चेहरा: chitra.kata वाला चुना हिस्सा या None, कोश के कवि का नाम). चेहरा वही, जिस थंबनेल पर या वीडियो के नाम में उनका नाम लिखा है
AAWAZ = [("dula-kag", "दुला भाया “काग” (मूल आवाज़)", None, "दुला भाया “काग”"), ("shaktidan-kaviya", "डॉ. शक्तिदान जी कविया", ("hHWXSbIZZPg", 92, 168, 150), "शक्तिदान कविया"),
         ("vishandan-bhadresh", "विशनदान जी बारहठ (भादरेश)", None, ""), ("revantdan-koda", "रेवंतदान जी रतनू कोडा", ("iObMS-azoFo", 155, 146, 156), ""),
         ("girdhardan-dasodi", "गिरधरदान जी रतनू दासोड़ी", ("q6ECZvnLFfg", 248, 132, 124), "गिरधरदान रतनू “दासोड़ी”"), ("ridmaldan-bhiyad", "रिड़मलदान जी बारहठ (भियाड़)", ("F9dGT0b6eiE", 300, 160, 200), ""),
         ("vishandan-bor", "विशनदान जी खिड़िया (बोर चारणान)", ("x5hqcaSBheI", 200, 132, 160), ""), ("gajadan-charan", "डॉ. गजादान चारण “शक्तिसुत”", ("0_Gdewjdd6Q", 246, 166, 176), "डॉ. गजादान चारण “शक्तिसुत”"),
         ("chandidan-lalas", "चण्डीदान जी लाळस “भंवर”", ("86vHZpF5Dw4", 280, 142, 138), ""), ("satyendra-jhorda", "सत्येंद्रसिंह चारण झोरड़ा", ("AeYMQ9NspkI", 426, 134, 84), ""),
         ("hardayaldan-ratnu", "हरदयाल दान रतनू", None, ""), ("deshaldan-koda", "देशलदान जी कोडा", None, ""), ("kailashdan-jhampli", "कैलाशदान जी झांपली", None, ""), ("ambadan-sumalyai", "अंबादान जी घूवड़ (सूमलयाई)", None, ""), ("narhardan-gadhvi", "नरहरदान गढवी", None, ""), ("prakash-amrawat", "डॉ. प्रकाश अमरावत", None, ""),
         ("dingal-rasawal", "डिंगल रसावल", None, ""), ("deepsingh-bhati", "दीपसिंह जी भाटी", ("KJ4lKUJ-XYY", 396, 112, 140), "")]
SADA = lambda n: re.sub(r"^(?:डॉ\.|पद्मश्री|महाकवि)\s+", "", n)


def load(ROOT, OUT, **kw):
    global GN
    C.update(kw); C["out"] = OUT
    if R: return
    R.extend(json.loads((ROOT / "data/sahitya-video.json").read_text(encoding="utf-8")))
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
    GN = sum(bool(r[1]) for r in R)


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


def patti(h, L, key="", n=12, sab="", ids="", **k):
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


def kavi(k, key):
    s = next((s for s in AAWAZ if k == "k:" + s[3] and len(SWAR[s[1]]) >= 20), None)  # जिनकी अपनी आवाज़ का पेज है, बाकी वीडियो वहीं
    return patti("सुनिए: इनकी और इन पर", KAVI.get(k, []), "k-" + key, 10, sab=f"{B}{s[0]}/" if s else "")
def vishay(v): return patti("सुनिए", VISHAY.get(v, []), "v-" + v, 10, ids=' id="suno"')


def chehra(s, cls="sp"):
    u, n, x, k = s
    if x: return chitra.kata(x, cls)
    if k: return C["chehra"](k, cls)
    return f'<span class="{cls} pf">{e(re.sub("^(?:डॉ. |डिंगल )", "", n)[0])}</span>'
def chhota(n): return re.sub(r"\s*\(.*\)$|\s*[“\"].*$", "", n) if n != "दुला भाया “काग” (मूल आवाज़)" else "दुला भाया काग"
def gol(s): return f'<a class="kvg" href="{B}{s[0]}/">{chehra(s)}<b>{e(chhota(s[1]))}</b><small>{"मूल आवाज़ · " if "मूल" in s[1] else ""}{len(SWAR[s[1]])} वीडियो</small></a>'
def aawazen(): return [s for s in AAWAZ if len(SWAR[s[1]]) >= (2 if "मूल" in s[1] else 4)]


def tarah_tile(t): return f'<a class="kt" href="{B}{t[0]}/"><span class="ki">{ui.ic(t[3])}</span><b>{t[2]}</b><small>{len(PRAK[t[1]]):,} वीडियो</small></a>'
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
        f'<h2 class="sec" id="aawaz">किसकी आवाज़ में?</h2><div class="kvs k4">{"".join(map(gol, A))}</div>'
        f'<h2 class="sec" id="paath">सुनो भी, पढ़ो भी <small class="cnt">{len(ekc)}</small></h2><p class="intro">जिन रचनाओं का पूरा पाठ साइट पर है, उनकी आवाज़।</p>{C["more"](ekc, "suno-paath", 12)}'
        + patti("सबसे ज़्यादा सुनी गई", [r for r in R if r[1]][:10]).replace(' <small class="cnt">10</small>', "", 1)
        + "".join(patti(t[2], PRAK[t[1]], sab=B + t[0] + "/", n=10, ids=f' id="{t[0]}"') for t in V)
        + f'<h2 class="sec" id="vishay">विषय से सुनिए</h2><div class="chips wrapc">{"".join(f"""<a class="chip" href="/vishay/{v}/#suno">{e(C["vishay"](v))} <small>{len(L)}</small></a>""" for v, L in vs)}</div>',
        "/sahitya/", "साहित्य सुनिए", f"{GN:,} वीडियो")
    for t in V:
        L = PRAK[t[1]]; ax = [s for s in A if sum(r[5] == t[1] for r in SWAR[s[1]]) >= 4][:10]
        put(f"{B}{t[0]}/", f"{t[2]} — साहित्य सुनिए", f"{t[2]}: {t[4]}। {len(L):,} वीडियो।", crumbs((B, "सुनिए"), (None, t[2])) + f'<p class="intro">{t[4]}।</p>'
            + (f'<div class="hs kvs">{"".join(map(gol, ax))}</div>' if len(ax) > 1 else "") + C["more"]([card(r) for r in L], f"suno-{t[0]}", 24)
            + f'<h2 class="sec">और सुनिए</h2><div class="ktiles">{"".join(tarah_tile(x) for x in V if x is not t)}</div>', B, t[2], f"{len(L):,} वीडियो")
    for s in A:
        L = SWAR[s[1]]; ku = kosh.LINK.get(s[3], "") if s[3] else ""; P = defaultdict(list)
        for r in L: P[r[5]].append(r)
        bada = [t for t in TARAH if len(P[t[1]]) >= 6]
        hiss = "".join(patti(t[2], P[t[1]], f"{s[0]}-{t[0]}", 10) for t in bada) if len(bada) > 1 else ""
        chh = [r for r in L if not hiss or r[5] not in {t[1] for t in bada}]
        put(f"{B}{s[0]}/", f"{s[1]} — छंद, गीत और बातां सुनिए", f"{s[1]} की आवाज़ में चारण साहित्य: {len(L)} वीडियो।", crumbs((B, "सुनिए"), (None, chhota(s[1])))
            + f'<div class="santhero">{chehra(s, "sp big")}<div><h2>{e(s[1])}</h2><small>{len(L)} वीडियो</small></div></div>'
            + (f'<a class="card srow" href="{ku}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>इनकी रचनाएँ पढ़िए</b><small>पूरा पाठ, परिचय और लेख</small></span><i class="cv">›</i></a>' if ku else "")
            + hiss + ((f'<h2 class="sec">और भी</h2>' if hiss else "") + C["more"]([card(r) for r in chh], f"suno-{s[0]}", 24) if chh else "")
            + (patti("इनकी रचनाएँ और इन पर, दूसरों की आवाज़ में", [r for r in KAVI.get("k:" + s[3], []) if r[2] != s[1]], s[0] + "-aur", 10) if s[3] else "")
            + f'<h2 class="sec">दूसरी आवाज़ें</h2><div class="hs kvs">{"".join(gol(x) for x in A if x is not s)}</div>', B, chhota(s[1]), f"{len(L)} वीडियो")
    return urls


def khoj_rows():
    """साइट की खोज में हर वीडियो का नाम: [id, नाम, "", 0, "", ""] जैसा build.py का _sb"""
    return [[r[0], f"{r[1]} · {r[2]}"[:110], "", 0, "", ""] for r in R if r[1]]
def ent():
    return [["page", B, "साहित्य सुनिए", f"{GN:,} वीडियो: छंद, गीत, बातां", "डिंगल सुनिए बातपोश audio video suno dingal batposh कहानी"]] + [["page", f"{B}{t[0]}/", t[2], f"{len(PRAK[t[1]]):,} वीडियो", t[4]] for t in TARAH if PRAK[t[1]]] \
        + [["page", f"{B}{s[0]}/", s[1], f"{len(SWAR[s[1]])} वीडियो · साहित्य सुनिए", "बातपोश कवि आवाज़"] for s in aawazen()]
