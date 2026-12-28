"""ज्ञान-कोश: data/kosh/charans-org.json से /kosh/ की सूचियाँ बनाता है (कवि, ग्रंथ, विधा, भाग, माँ, वीडियो)।
v73: हर पंक्ति साइट के अपने पेज पर खुलती है — पूरा पाठ tools/paath.py (/kosh/r/<पोस्ट>/) या sangrah.py (/sahitya/…) से; बाहर का लिंक नहीं."""
import band, ui
import html, json, re, unicodedata
from collections import Counter, defaultdict

e = html.escape
SRC = "https://charans.org"
DEVIS = [("करणी माँ", "करणी|करनी|करन्नल|करनल|करनेल|करनला|करनादेय|देशाण|देसाण|देशनोक|किनियाण|मेहाई|बीसहथ|सुवाप|मथाणिया"),
         ("आवड़ माँ", "आवड|तेमड|तैमड|तनोट|नेस |हाकरा"),
         ("हिंगलाज माँ", "हिंगलाज|हिंगळाज"),
         ("मोगल · खोडियार · सोनल", "मोगल|खोडियार|सोनल"),
         ("इन्द्रबाई · देवल · अन्य शक्तियाँ", "इन्द्र|इंन्द्र|देवल|राजल|सैणी|चायण|सायर|चंदू|मामड|डूंगरराय|चाळराय|चालराय|दुगाय|आशापुरा|अंबा|अम्बि|चामुंडा|उमिया|मालण|केसर|पुनसरी|जानबाई|भवानी|जगदंबा|सतियाँ")]
VORDER = ["चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल", "बात", "लेख", "जीवनी", "वीडियो", "ग्रंथ-सूची", "अन्य"]
VICON = {"चिरजा": "🪔", "गीत": "🎶", "छंद": "📿", "दोहे": "✒️", "कवित्त-सवैया": "📜", "काव्य": "🌼", "कविता": "🖋️", "ग़ज़ल": "🎼", "बात": "🗣️",
         "लेख": "📰", "जीवनी": "👤", "वीडियो": "▶️", "ग्रंथ-सूची": "📚", "अन्य": "📄"}
BHAG = ["चारण परिचय", "चारण कीर्ति स्तम्भ", "साहित्य", "चारणा री बातां", "गीत संगीत", "तीर्थस्थल", "काव्य जगत", "राजस्थानी सबदकोश", "अन्य"]


RELATED = lambda rx, title: ""


BAN = ""  # ऊपर की सजावटी फ़ोटो (build.py भरता है)
def maa_vids_all(V):
    return [v for v in V if re.search(r"चिरजा|माता|माँ|मां|भवानी|रातीजगा|देवी", v["t"] + v["on"])]


TILES = VISHAY = ""  # VISHAY: विषय की पट्टी (sangrah.py से)
KAVI = []  # [(नाम, पता, रचनाओं की संख्या)] — सर्व-खोज के लिए
LOC = {}   # v70: charans.org का पता → हमारा अपना पेज, जहाँ पूरा पाठ है (sangrah.py भरता है)
LINK = {}  # v70: कवि का नाम → उनका पेज (/sahitya/<id>/ या /kosh/kavi/N/)
VT, _D = {}, {}
HATE, HATE_ID = {}, {}  # v73: सूची में न आने वाले पेज (paath-niyam.json, hatao.json): पता → हमारी अपनी सूची या None · पोस्ट → पता


def load(ROOT):
    """सूची एक बार पढ़ना"""
    if not _D:
        _D.update(json.loads((ROOT / "data/kosh/charans-org.json").read_text(encoding="utf-8")))
        _D["videos"] = [v for v in _D["videos"] if v["v"] not in band.BAND]; VT.update({v["v"]: v for v in _D["videos"]})  # v76: जो साइट पर नहीं चलते, वे नहीं
        for v in _D["videos"]: v["t"], v["on"] = (unicodedata.normalize("NFC", v[a]) for a in ("t", "on"))  # "ड़" हर जगह एक ही तरह, ताकि माँ और विषय का मिलान न छूटे
        N = json.loads((ROOT / "data/kosh/paath-niyam.json").read_text(encoding="utf-8")); H = json.loads((ROOT / "data/kosh/hatao.json").read_text(encoding="utf-8"))
        def rakho(r):
            i = str(r["id"]); chh = i in N["छोड़ी_पोस्ट"] or i in N["और_पेज"] or i in H["पोस्ट"] or r["p"] in H["लेखक"]
            if chh: u = r["u"].replace(SRC, ""); HATE[u] = N["और_पेज"].get(i); HATE_ID[r["id"]] = u
            return not chh
        _D["rows"] = [r for r in _D["rows"] if rakho(r)]
        for r in _D["rows"]: r["yt"] = [v for v in r["yt"] if v not in band.BAND]
        for r in _D["rows"]: r["t"] = " ".join(re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\ufe0f]+", " ", unicodedata.normalize("NFC", r["t"])).split())  # शीर्षक के सजावटी 🌹 सूची में नहीं
    return _D


def ytbtn(vid):
    v = VT.get(vid, {"t": ""})
    return (f'<button class="yt bj" data-v="{vid}" data-n="" data-k="" data-a="{e(v["t"] or "वीडियो")}" data-t="{e(v["t"])}" type="button" aria-label="वीडियो चलाएँ: {e(v["t"])}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span>'
            + (f'<b>{e(v["t"])}</b>' if v["t"] else "") + '</button>')


def row(r, show_poet=True):
    """एक पंक्ति. पसंद का ♡ app.js (dil) खुद लगाता है और नाम-पता पास वाले लिंक से लेता है, इसलिए पेज आधा हल्का"""
    meta = [r["v"]] + ([r["p"]] if show_poet and r["p"] else []) + (["वीडियो"] if r["yt"] and r["v"] != "वीडियो" else []) + (["अर्थ सहित"] if r["id"] in ARTH else [])
    return (f'<li class="kr"><a href="{LOC[r["u"].replace(SRC, "")]}"><span class="n">{VICON.get(r["v"], "📄")}</span><span><span class="t">{e(r["t"])}</span><span class="tags">{e(" · ".join(meta))}</span>'
            '</span><i class="cv">›</i></a></li>')


def jh_patti(R):
    """v144: ज्ञान-कोश के ऊपर तीस झलकियाँ: हर कवि की एक, जिनमें अपनी पंक्ति और अर्थ भी हो"""
    import jhalak, paath; from pathlib import Path; D = Path(__file__).resolve().parent.parent / "data/kosh/bhav"; K, dk = [], set()
    for r in sorted(R, key=lambda r: (not (D / f"{r['id']}.txt").exists(), (r["id"] * 7919) % 1009)):
        if r["p"] and r["p"] not in dk and all(jhalak.ab(f"k/{r['id']}")): dk.add(r["p"]); K.append((f"k/{r['id']}", r["t"], paath.pata(r["id"]), r["p"]))
    return jhalak.patte(K[:30], "पढ़िए, मज़ा आएगा")
def rlist(rs, show_poet=True, first=0):
    li = [row(r, show_poet) for r in rs]
    if first and len(li) > first + 3:  # कुछ सामने, बाकी एक टैप पर
        return f'<ul class="list klist">{"".join(li[:first])}</ul><details class="kdx"><summary>बाकी {len(li) - first} देखें</summary><ul class="list klist">{"".join(li[first:])}</ul></details>'
    return f'<ul class="list klist{" lng" if len(li) > 150 else ""}">{"".join(li)}</ul>'


def hissa(rs, title, first=6, show_poet=True):
    """एक शीर्षक और उसके नीचे की पंक्तियाँ; कुछ न हो तो खाली"""
    return f'<h2 class="sec">{title} <small class="cnt">{len(rs)}</small></h2><div class="box kbx">{rlist(rs, show_poet, first)}</div>' if rs else ""


# देवी → उनके नाम के रूप (शीर्षक में)
NAMES = r"करणीदान|करणी दान|देवीदान|देवी दान|हिंगलाज ?दान|हिंगऴाज ?दान|हिंगळाज ?दान|करणी ई |न करणी"
DRX = {"करणी": r"करणी|करनी|करणीजी|करन्नल|करनल|करनेल|करनला|करनादे|देशाण|देसाण|देशनोक|किनियाण|किनियांण|मेहाई|बीसहथ|सुवाप|मथाणियाराय|डाढाळी",
       "आवड़": r"आवड|तेमड|तैमड|तनोट|हाकरा|स्वांगिया|सांगिया|नेस आवड",
       "हिंगलाज": r"हिंगलाज|हिंगळाज|हिंगऴाज",
       "राजल": r"राजल",
       "देवल": r"देवलजी|देवल माता|देवल मा|देवल रो|देवल महिमा|श्रीदेवल|छँद देवल|महादेवी देवल|शक्ति देवल|देवल वंदना",
       "बायण": r"बायण|बायांण"}
DSL = {"करणी": "karni", "आवड़": "aavad", "हिंगलाज": "hinglaj", "राजल": "rajal", "देवल": "deval", "बायण": "bayan"}
def sir(t): return re.sub(NAMES, "", t.split(" – ")[0].split(" - ")[0])
DRX2 = {"khodiyar": r"खोडियार|खोडल", "chandu": r"चंदू", "saini": r"सैणी", "sonal": r"सोनल", "mogal": r"मोगल", "chalkanechi": r"चा[लळ]कनेची|चा[लळ]कराय", "indra-baisa": r"इ(?:ंद्र|न्द्र) ?(?:बाई|कंवर)"}  # v127: जिन माँ का पेज साइट पर है, पर यहाँ जोड़ नहीं था
ARTH = set()  # v127: जिन पोस्ट के नीचे अर्थ है (sangrah.py भरता है)
def maa_of(r): t = sir(r["t"]); return [DSL[d] for d, rx in DRX.items() if re.search(rx, t)] + [sl for sl, rx in DRX2.items() if re.search(rx, t)]


def by_vidha(rs, show_poet=True, first=0):
    g = defaultdict(list)
    for r in rs:
        g[r["v"]].append(r)
    out, chips = [], []
    for v in sorted(g, key=lambda x: VORDER.index(x) if x in VORDER else 99):
        k = "v" + str(VORDER.index(v) if v in VORDER else 99)
        chips.append(f'<a class="chip" href="#{k}">{VICON.get(v, "")} {e(v)} <small>{len(g[v])}</small></a>')
        out.append(f'<h2 class="sec" id="{k}">{VICON.get(v, "")} {e(v)} <small class="cnt">{len(g[v])}</small></h2><div class="box kbx">{rlist(g[v], show_poet, first)}</div>')
    return (f'<div class="chips">{"".join(chips)}</div>' if len(chips) > 1 else "") + "".join(out)


def pate(ROOT):
    """कवि → पक्का नंबर (data/kosh/kavi-id.json). नया कवि आए तो अगला नंबर अपने-आप, पुराना कभी नहीं बदलता"""
    p = ROOT / "data/kosh/kavi-id.json"; J = json.loads(p.read_text(encoding="utf-8")); N = J["नंबर"]; naye = []
    for n, _ in Counter(r["p"] for r in load(ROOT)["rows"] if r["p"]).most_common():
        if n not in N: N[n] = max([*N.values(), *map(int, J["मुड़े"])]) + 1; naye.append(n)
    if naye: p.write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8"); print("  + कोश में नए कवि:", ", ".join(naye))
    LINK.update({n: f"/sahitya/{J['साहित्य'][n]}/" if n in J["साहित्य"] else f"/kosh/kavi/{i}/" for n, i in N.items()})
    # पुराने पते → नए (firebase.json में 301)
    mod = {f"/kosh/kavi/{N[n]}/": f"/sahitya/{s}/" for n, s in J["साहित्य"].items() if n in N}
    ulta = {i: n for n, i in N.items()}
    for o, i in J["मुड़े"].items(): mod[f"/kosh/kavi/{o}/"] = LINK[ulta[i]] if i in ulta else "/kosh/kavi/"
    return N, J["साहित्य"], mod


MOD = {}
import sys, kavi_rup as KR
CHEHRA = lambda n: ""  # कवि का चेहरा या चिह्न (sangrah.py देता है)
KAVI_X = lambda n, rs: ("", "")  # कवि-पेज के ऊपर: इनके विषय (sangrah.py देता है)


def build(ROOT, OUT, page, JAI, FOOT):
    if not (ROOT / "data/kosh/charans-org.json").exists():
        return []
    D = load(ROOT)
    R, V = D["rows"], D["videos"]
    urls = []
    HZ = '<div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button><button class="md hmd" type="button" aria-label="रंग-मोड बदलें">🌙</button></div>'

    def put(path, title, h1, inner, back="/kosh/", sub="", desc=""):
        body = (f'<header class="top"><a class="back" href="{back}" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>{e(h1)}</h1>'
                + (f'<div class="hsub">{e(sub)}</div>' if sub else "") + f'</div>{HZ}</header>'
                f'<div class="wrap" data-sahitya data-kosh>{inner}{FOOT}</div>')
        page(path, f"{title} | ज्ञान-कोश", desc or f"{title} — चारण साहित्य का ज्ञान-कोश, पूरे पाठ के साथ", body)
        urls.append(path)

    pid, SAHT, mod = pate(ROOT); MOD.clear(); MOD.update(mod)

    # ---------- माँ का गुणगान ----------
    maa = [r for r in R if r["maa"]]
    used, parts, chips = set(), [], []
    for i, (dname, rx) in enumerate(DEVIS):
        rs = [r for r in maa if r["u"] not in used and re.search(rx, r["t"])]
        used |= {r["u"] for r in rs}
        if rs:
            rs.sort(key=lambda r: (VORDER.index(r["v"]) if r["v"] in VORDER else 99, r["t"]))
            chips.append(f'<a class="chip" href="#d{i}">{e(dname)} <small>{len(rs)}</small></a>')
            parts.append(f'<h2 class="sec" id="d{i}">{ui.ic("temple")} {e(dname)} <small class="cnt">{len(rs)}</small></h2><div class="box kbx">{rlist(rs)}</div>')
    # देवी-वार (हमारी चिरजाओं के tag के हिसाब से): पूरे कोश में जहाँ भी उस देवी का नाम आया — public/kosh-rel.json
    PRI = ["चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल", "बात", "लेख", "जीवनी", "वीडियो", "ग्रंथ-सूची", "अन्य"]
    def hal(r):  # [शीर्षक, कवि, विधा, 0, वीडियो?, हमारा पेज]; charans.org वाले पुराने पते अलग (kosh-pata.json), वे सिर्फ़ पुरानी "पसंद" जोड़ने में लगते हैं
        return [r["t"], r["p"], r["v"], 0, 1 if r["yt"] else 0, LOC[r["u"].replace(SRC, "")]]
    REL, taken = {}, set()
    def pack(rs, vs, n):
        rs.sort(key=lambda r: (PRI.index(r["v"]) if r["v"] in PRI else 99, -len(r["yt"])))
        vids = list(dict.fromkeys(vs + [y for r in rs for y in r["yt"]]))
        return {"n": n, "c": len(rs), "r": [hal(r) for r in rs],
                "v": [[y, VT.get(y, {}).get("t", "")] for y in vids[:12]]}
    for tag, rx in DRX.items():
        rs = [r for r in R if re.search(rx, sir(r["t"]))]
        taken |= {r["u"] for r in rs}
        vs = [v["v"] for v in V if re.search(rx, re.sub(NAMES, "", v["t"] + " " + v["on"]))]
        REL[tag] = pack(rs, vs, tag)
    REL["माताजी"] = pack([r for r in maa if r["u"] not in taken], [v["v"] for v in maa_vids_all(V)], "माताजी")
    (OUT / "kosh-rel.json").write_text(json.dumps(REL, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    rest = [r for r in maa if r["u"] not in used]
    if rest:
        rest.sort(key=lambda r: (VORDER.index(r["v"]) if r["v"] in VORDER else 99, r["t"]))
        chips.append(f'<a class="chip" href="#dx">अन्य <small>{len(rest)}</small></a>')
        parts.append(f'<h2 class="sec" id="dx">अन्य स्तुतियाँ व चिरजाएँ <small class="cnt">{len(rest)}</small></h2><div class="box kbx">{rlist(rest)}</div>')
    maa_vids = [v for v in V if re.search(r"चिरजा|माता|माँ|मां|करणी|करनी|आवड|देवी|भवानी|रातीजगा", v["t"] + v["on"])]
    put("/kosh/maa/", "माँ का गुणगान — अन्य चिरजाएँ, स्तुतियाँ, छंद", "माँ का गुणगान",
        f'<p class="intro">करणी माँ, आवड़ माँ, हिंगलाज माँ और सभी शक्तियों की <b>{len(maa)}</b> चिरजाएँ, गीत, छंद, दोहे और लेख — '
        f'देवी के अनुसार, फिर विधा के क्रम में। नंबर वाली <a href="/chirja/">मुख्य चिरजाएँ</a> अलग हैं।</p>'
        + f'<div class="chips">{"".join(chips)}</div>' + "".join(parts)
        + (f'<h2 class="sec">🎵 माँ के चिरजा-वीडियो <small class="cnt">{len(maa_vids)}</small></h2><div class="ytg">{"".join(ytbtn(v["v"]) for v in maa_vids)}</div>' if maa_vids else ""),
        sub=f"{len(maa)} रचनाएँ")

    # ---------- कवि ----------
    pc = Counter(r["p"] for r in R if r["p"]); BM = defaultdict(list)  # BM: किसके बारे में लेख हैं
    for r in R:
        if r.get("b"): BM[r["b"]].append(r)
    KAVI[:] = [(n, LINK[n], c) for n, c in pc.most_common() if n not in SAHT]
    def kli(n, c):
        tg = "परिचय" if n in SAHT else " · ".join(v for v, _ in Counter(r["v"] for r in R if r["p"] == n).most_common(3))
        kaam = "" if n in SAHT else next((KR.saaf(x["t"], n) for x in KR.pramukh([r for r in R if r["p"] == n], 1)), tg)
        return "<li>" + KR.patt(LINK[n], CHEHRA(n), n, "", "", [f"{c} रचनाएँ" if c > 1 else kaam or tg], cls="kh").replace("<b>", '<b class="t">') + "</li>"
    PL = sorted((x for x in BM if x not in pc and x in pid and x not in SAHT), key=lambda x: -len(BM[x])); KL = pc.most_common(); SL = sorted((x for x in KL if x[0] in SAHT), key=lambda x: 0 if "ईसरदास" in x[0] else 1 if "बरदाई" in x[0] else 2); BL = [x for x in KL if x[0] not in SAHT]
    put("/kosh/kavi/", "कवि और लेखक", "कवि और लेखक",
        f'<p class="intro">{len(pc)} कवि और लेखक। नाम लिखें, सूची छँट जाएगी।</p>'
        '<input class="kf" type="search" placeholder="कवि का नाम…" aria-label="कवि खोजें">'
        f'<h2 class="sec">पुराने कवि</h2><ul class="kfl kpl do">{"".join(kli(*x) for x in SL)}</ul>'
        f'<h2 class="sec">आज के कवि और लेखक</h2><ul class="kfl kpl do">{"".join(kli(*x) for x in BL)}</ul>'
        + (f'<h2 class="sec">जिन पर लेख हैं <small class="cnt">{len(PL)}</small></h2><ul class="kfl kpl do">' + "".join("<li>" + KR.patt(LINK[n], CHEHRA(n), n, "", "", ["जीवनी और लेख"], cls="kh").replace("<b>", '<b class="t">') + "</li>" for n in PL) + '</ul>' if PL else ""),
        sub=f"{len(pc)} कवि")
    for n in [*pc, *PL]:
        if n in SAHT: continue  # इनका पेज साहित्य में है
        rs = sorted([r for r in R if r["p"] == n], key=lambda r: (r["g"] or "~", r["d"])); ab = BM.get(n, [])
        jv = next((r for r in rs + ab if r["v"] == "जीवनी" and n.split("“")[0].split()[-1] in r["t"]), None)  # कवि का अपना परिचय सबसे ऊपर
        jv = f'<a class="card srow" href="{LOC[jv["u"].replace(SRC, "")]}"><span class="n">{VICON["जीवनी"]}</span><span class="ax"><b>पूरा परिचय</b><small>जीवन, काम, सम्मान और तस्वीरें</small></span><i class="cv">›</i></a>' if jv else ""
        anya, vid = KAVI_X(n, rs)  # v142: कवि और रचना पहले, वीडियो नीचे, विषय "अन्य जानकारी" में
        put(f"/kosh/kavi/{pid[n]}/", n, n, KR.patta(n, CHEHRA(n), n, "", f"{len(rs)} रचनाएँ" if len(rs) > 1 else "", pata=f"/kosh/kavi/{pid[n]}/", kaam=[KR.saaf(r["t"], n) for r in KR.pramukh(rs, 4)][:4]) + jv + KR.kosh_rachna(rs, sys.modules[__name__])
            + KR.panne([r for r in ab if r["v"] in KR.PADYA], "इनके सम्मान में लिखा काव्य", sys.modules[__name__], 4, True) + KR.lekhan([r for r in ab if r["v"] not in KR.PADYA], "इन पर लेख", sys.modules[__name__], 6, True)
            + vid + KR.dibba("अन्य जानकारी: विषय और साथी कवि", anya), back="/kosh/kavi/", sub=f"{len(rs)} रचनाएँ" if rs else f"इन पर {len(ab)} लेख")

    # ---------- ग्रंथ ----------
    G = defaultdict(list)
    for r in R:
        if r["g"]:
            G[r["g"]].append(r)
    gl = []
    for gi, (gname, rs) in enumerate(sorted(G.items(), key=lambda x: -len(x[1]))):
        rs.sort(key=lambda r: (r["v"] != "ग्रंथ-सूची", r["d"], r["id"]))  # अध्याय अपने क्रम में (paath.kram जैसा)
        gl.append(f'<details class="box kg"><summary><b>📚 {e(gname)}</b> <small class="cnt">{len(rs)} भाग</small></summary>{rlist(rs, False)}</details>')
    put("/kosh/granth/", "ग्रंथ, खंड-काव्य और संदर्भ", "ग्रंथ",
        f'<p class="intro">{len(G)} ग्रंथ और उनके अध्याय। ग्रंथ पर टैप करें — अध्याय खुल जाएँगे।</p>' + "".join(gl), sub=f"{len(G)} ग्रंथ")

    # ---------- विधा ----------
    vc = Counter(r["v"] for r in R)
    for v in vc:
        rs = sorted([r for r in R if r["v"] == v], key=lambda r: (r["p"] or "~", r["t"]))
        put(f"/kosh/vidha/{VORDER.index(v) if v in VORDER else 99}/", f"{v} — सभी", f"{VICON.get(v, '')} {v}",
            f'<p class="intro">{len(rs)} {e(v)}, कवि के क्रम में।</p>' + f'<div class="box kbx">{rlist(rs, first=40)}</div>', sub=f"{len(rs)}")

    # ---------- संग्रह के भाग ----------
    bc = Counter(r["s"] for r in R)
    for b in bc:
        rs = [r for r in R if r["s"] == b]
        subs = defaultdict(list)
        for r in rs:
            subs[r["sub"] or b].append(r)
        bi = BHAG.index(b) if b in BHAG else 99
        inner, big = "", []
        for si, (s, x) in enumerate(sorted(subs.items(), key=lambda kv: -len(kv[1]))):
            x = sorted(x, key=lambda r: r["d"])
            if len(x) > 40:  # भारी हिस्सा अपने अलग पेज पर, ताकि सस्ता फ़ोन न अटके
                put(f"/kosh/bhag/{bi}/{si}/", f"{s} — {b}", s, f'<p class="intro">{e(b)} › {e(s)} — {len(x)} रचनाएँ, विधा के अनुसार।</p>' + by_vidha(x, first=12),
                    back=f"/kosh/bhag/{bi}/", sub=f"{len(x)} रचनाएँ")
                big.append(f'<li><a href="/kosh/bhag/{bi}/{si}/"><span class="n">{len(x)}</span><span><span class="t">{e(s)}</span><span class="tags">पूरी सूची खोलें</span></span><i class="cv">›</i></a></li>')
            else:
                inner += f'<h2 class="sec" id="{e(s.split()[0])}">{e(s)} <small class="cnt">{len(x)}</small></h2><div class="box kbx">{rlist(x)}</div>'
        top = f'<div class="box kbx"><ul class="list">{"".join(big)}</ul></div>' if big else ""
        put(f"/kosh/bhag/{bi}/", b, b, f'<p class="intro">संग्रह का "{e(b)}" भाग, {len(rs)} रचनाएँ और लेख।</p>' + top + inner, sub=f"{len(rs)} रचनाएँ")

    # ---------- वीडियो ----------
    byp = defaultdict(list)
    for v in V:
        byp[v["on"] or "अन्य"].append(v)
    vh = "".join(f'<details class="box kg" open><summary><b>▶ {e(k)}</b> <small class="cnt">{len(x)}</small></summary><div class="ytg">{"".join(ytbtn(v["v"]) for v in x)}</div></details>'
                 for i, (k, x) in enumerate(sorted(byp.items(), key=lambda kv: -len(kv[1]))))
    put("/kosh/video/", "वीडियो — चिरजाएँ, स्तुतियाँ, कार्यक्रम", "वीडियो",
        f'<p class="intro">{len(V)} YouTube वीडियो, विषय के अनुसार। फ़ोटो पर टैप करें, तभी वीडियो चलेगा — फ़ोन धीमा नहीं होगा।</p>' + vh,
        sub=f"{len(V)} वीडियो")

    # ---------- मुख्य /kosh/ ----------
    def tile(href, ic, t, s):
        return f'<a class="kt" href="{href}"><span class="ki">{ic}</span><b>{t}</b><small>{s}</small></a>'
    tiles = (tile("/kosh/maa/", ui.ic("temple"), "माँ का गुणगान", f"{len(maa)} चिरजाएँ, स्तुतियाँ") + tile("/kosh/video/", "🎵", "वीडियो", f"{len(V)} चिरजाएँ व कार्यक्रम")
             + tile(f"/kosh/bhag/{BHAG.index('साहित्य')}/", "📜", "साहित्य व ग्रंथ", f"{bc.get('साहित्य', 0)} ग्रंथ-भाग · {len(G)} ग्रंथ")
             + tile(f"/kosh/bhag/{BHAG.index('काव्य जगत')}/", "🌼", "काव्य जगत", f"{bc.get('काव्य जगत', 0)} कविताएँ, गीत, दोहे")
             + tile("/kosh/kavi/", "✍️", "कवि", f"{len(pc)} कवि-लेखक") + tile("/kosh/granth/", "📚", "ग्रंथ-सूची", f"{len(G)} ग्रंथ, अध्याय-वार")
             + tile("/kosh/bhag/3/", "🗣️", "चारणां री बातां", f"{bc.get('चारणा री बातां', 0)} ऐतिहासिक बातें") + tile("/pasand/", "❤️", "मेरी पसंद", "जो पसंद आए, एक जगह"))
    vchips = "".join(f'<a class="chip" href="/kosh/vidha/{VORDER.index(v) if v in VORDER else 99}/">{VICON.get(v, "")} {e(v)} <small>{c}</small></a>'
                     for v, c in sorted(vc.items(), key=lambda x: VORDER.index(x[0]) if x[0] in VORDER else 99))
    bl = "".join(f'<li><a href="/kosh/bhag/{BHAG.index(b) if b in BHAG else 99}/"><span class="n">{c}</span><span><span class="t">{e(b)}</span></span><i class="cv">›</i></a></li>'
                 for b, c in sorted(bc.items(), key=lambda x: BHAG.index(x[0]) if x[0] in BHAG else 99))
    global TILES
    TILES = f'<div class="ktiles">{tiles}</div>'
    put("/kosh/", "ज्ञान-कोश — चारण साहित्य, पूरे पाठ के साथ", "ज्ञान-कोश",
        BAN + '<form class="srch kq" role="search" onsubmit="return false"><input id="kq" type="search" placeholder="रचना, कवि या विषय खोजें…" aria-label="ज्ञान-कोश में खोजें" autocomplete="off"></form>'
        '<div id="kres"></div>'
        f'<div class="ktiles">{tiles}</div>'
        + jh_patti(R) + (f'<h2 class="sec">विषय के अनुसार</h2>{VISHAY}' if VISHAY else "") +
        f'<h2 class="sec">विधा के अनुसार</h2><div class="chips wrapc">{vchips}</div>'
        f'<h2 class="sec">संग्रह के भाग</h2><div class="box kbx"><ul class="list">{bl}</ul></div>'
        f'<p class="intro" style="margin-top:14px">कुल {len(R)} रचनाएँ और लेख, {len(pc)} कवि, {len(V)} वीडियो। सबका पूरा पाठ यहीं है।</p>',
        back="/", sub=f"{len(R)} रचनाएँ · {len(pc)} कवि · {len(V)} वीडियो",
        desc="चारण साहित्य का ज्ञान-कोश: माँ करणी, आवड़ की चिरजाएँ-स्तुतियाँ, कवि, ग्रंथ, विधा और चिरजा-वीडियो — सबका पूरा पाठ एक जगह।")

    # दूसरे हिस्सों से जोड़ने के लिए: किसी विषय की रचनाएँ + वीडियो
    def related(rx, title, suchi=True):
        rs = [r for r in R if re.search(rx, r["t"]) or re.search(rx, r["p"])] if suchi else []
        vs = [v for v in V if re.search(rx, v["t"] + " " + v["on"])]
        if not rs and not vs:
            return ""
        return (f'<h2 class="sec">📚 {e(title)} <small class="cnt">ज्ञान-कोश से</small></h2>'
                + (f'<div class="box kbx">{rlist(rs, first=6)}</div>' if rs else "")
                + (f'<details class="box kg" open><summary><b>▶ वीडियो</b> <small class="cnt">{len(vs)}</small></summary><div class="ytg">{"".join(ytbtn(v["v"]) for v in vs)}</div></details>' if vs else ""))
    global RELATED
    RELATED = related

    # खोज के लिए हल्की सूची
    (OUT / "kosh.json").write_text(json.dumps([hal(r) for r in R], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (OUT / "kosh-pata.json").write_text(json.dumps({r["u"].replace(SRC, ""): LOC[r["u"].replace(SRC, "")] for r in R}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return urls
