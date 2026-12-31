"""v197 — गाँव का अपना पेज /samaj/gaon/<नाम>/: वहाँ के कवि और उनकी रचनाएँ, गायक, इतिहास और लेख. sangrah.py और build.py बुलाते हैं.

सिर्फ़ अपने डेटा से (गाँव-निर्देशिका, कवि कोश, गायकों के नाम, ज्ञान-कोश); जो न हो उसका खाना ही नहीं, अंदाज़ा कभी नहीं.
जिस गाँव के पास नाम, तहसील, जिला और शाखा के सिवा कुछ नहीं, उसका अलग पतला पेज नहीं बनता: खोज से /samaj/gaon/?g=<पंक्ति> खुलता है (app.js gaon()).
पता data/gaon-pata.json में पक्का है: नया गाँव जुड़े तो build ख़ुद जोड़ता है, पुराना कभी न बदले.
गायक का गाँव: नाम के कोष्ठक में गाँव लिखा हो, उस नाम का गाँव निर्देशिका में एक ही हो, और (गायक की शाखा उस गाँव की शाखाओं में हो, या PAKKE में हो). नहीं तो नहीं जोड़ते."""
import html, json, re, unicodedata
from collections import defaultdict
import kosh, ui
e = html.escape; N = lambda s: unicodedata.normalize("NFC", s or "")
PAKKE = {"भादरेस", "झणकली", "देशनोक", "आरंग", "माड़वा", "नेड़ांण", "बालेवा", "दासोड़ी", "सींथल", "धारवी"}  # ऐसे नाम, जिनका दूसरा कोई गाँव नहीं और गायक वहीं के जाने जाते हैं
LEKH = {"शोभावास|देसूरी|पाली": [12787], "मिरगेसर|बाली|पाली": [12706], "सींथल||बीकानेर": [10827, 805], "देशनोक||बीकानेर": [8665], "दासोड़ी|श्रीकोलायत जी|बीकानेर": [5533]}  # गाँव पर लिखे लेख, शीर्षक पढ़कर; बाकी निर्देशिका के अपने लिंक से
SHR = [("बीठू", "बीठू|बिठू|वीठू|विठू|देपावत"), ("बारहट", "बारहठ|बारहट|बारठ|बारेठ|रोहड़िया"), ("कविया", "कविया"), ("रतनू", "रतनू|रतनु"), ("देथा", "देथा"), ("आसिया", "आसिया|आशिया"), ("आढ़ा", "आढ़ा"), ("सांदू", "सांदू"), ("सिंढायच", "सिंढायच|सिंहढायच|सिढ़ायच"), ("मीसण", "मीसण|मिश्रण"), ("पाल्हावत", "पाल्हावत|पालावत|पलावत"), ("लालस", "लालस|लाळस"), ("खिड़िया", "खिड़िया"), ("बोगसा", "बोगसा"), ("गाडण", "गाडण"), ("वणसूर", "वणसूर"), ("किशनावत", "किशनावत"), ("मेहडू", "मेहडू|मेहडु"), ("भादा", "भादा")]
G, PATA, KH, DN, GY, S, KALN = [], {}, {}, {}, defaultdict(list), None, {}


def rup(t):
    t = unicodedata.normalize("NFD", t); t = re.sub("[\u093c\u0901-\u0903\u200c\u200d]", "", t)
    for a, b in (("ी", "ि"), ("ू", "ु"), ("श", "स"), ("ष", "स"), ("ण", "न"), ("ळ", "ल")): t = t.replace(a, b)
    return re.sub("[^\u0900-\u097f]", "", re.sub("([\u0915-\u0939])\u094d\\1", r"\1", t))
HATH = {"इटदड़ा चारणान": "itdada", "झणकली": "jhankali"}  # जहाँ नियम से पता ठीक नहीं बनता
_A = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसह", "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l l v sh sh s h".split()))
_S = {"अ": "a", "आ": "aa", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o", "ऋ": "ri", "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ृ": "ri", "ॉ": "o"}
def roman(t):
    """"भादरेश" → bhadresh, "देशनोक" → deshnok"""
    o = []; t = re.sub("[ंँ](?=[नण])", "", re.split(r"\sव\s", t)[0]); t = re.sub("[ंँ](?=[पबमफभ])", "म्", t).replace("म्म", "म")
    for w in re.findall("[\u0900-\u097f]+", unicodedata.normalize("NFD", t).replace("\u093c", "").replace("\u200d", "")):
        L = []  # [व्यंजन, स्वर]
        for c in w:
            if c in _A: L.append([_A[c], "a"])
            elif c == "्": L[-1][1] = ""
            elif c in "ंँ": L.append(["n", ""])
            elif c in _S:
                if "\u093e" <= c <= "\u094c" and L: L[-1][1] = _S[c] + "!"
                else: L.append(["", ("a" if c == "आ" else _S[c]) + "!"])
        if len(L) > 1 and L[-1][1] == "a": L[-1][1] = ""
        for i in range(len(L) - 2, 0, -1):  # बीच का अनबोला "अ" हटे: द[अ]रे, श[अ]नो
            if L[i][1] == "a" and L[i - 1][1] and L[i + 1][1] and L[i][0] and L[i + 1][0]: L[i][1] = ""
        o.append("".join(a + b.strip("!") for a, b in L))
    return "-".join(o)
def kunji(g): return "|".join(g[:3])
def pej(i): return i is not None and kunji(G[i]) in PATA and i in KH
def pata(i): return f"/samaj/gaon/{PATA[kunji(G[i])]}/" if pej(i) else f"/samaj/gaon/?g={i}"
def naam(i): return DN.get(i) or G[i][0]


def load(ROOT, s, KAL):
    """KAL = [(id, नाम, वीडियो की गिनती, थंबनेल)], सुने जाने के क्रम से"""
    global S
    if G: return
    S = s; J = json.loads((ROOT / "data/gaon-jode.json").read_text(encoding="utf-8")); G.extend(S.GN["गाँव"] + [[*map(N, x), ""] for x in J["नए"]]); nm = defaultdict(set)
    for i, g in enumerate(G):
        for p in re.split(r"\s*[/(]", g[0]):
            if p.strip(" )"): nm[rup(p)].add(i)
    for x in J["दूसरे_नाम"]:
        i = next(i for i, g in enumerate(G) if [g[0], g[2]] == [N(y) for y in x[1:3]]); nm[rup(x[0])].add(i)
        if x[3:]: DN[i] = N(x[0])
    jil = {rup(j[0]) for j in S.GN["जिले"]}
    for k, n, c, v in KAL:
        KALN[k] = n; m = re.search(r"\(([^)]*)\)", N(n)); t = rup(m[1].split(",")[0]) if m else ""; I = nm.get(t, set())
        if len(I) != 1 or t in jil: continue
        i = next(iter(I)); g = G[i]; sh = rup(g[3])
        if g[0] in PAKKE or any(re.search(rup_rx(rx), rup(n)) and rup(a) in sh for a, rx in SHR): GY[i].append((k, re.sub(r"\s*\([^)]*\)", "", N(n)), c, v))
    f = ROOT / "data/gaon-pata.json"; D = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"_": "v197: गाँव के पेज का पक्का पता (tools/gaon_pej.py). चाबी = नाम|तहसील|जिला. लिखा हुआ पता कभी न बदले; नया गाँव build ख़ुद जोड़ता है.", "पते": {}}; P = D["पते"]; naye = 0
    for i, g in enumerate(G):
        l = LEKH.get(kunji(g), []) + ([int(g[5][2:])] if len(g) > 5 and g[5][:2] == "k:" else []); ps = S.kavi_kosh.GK.get(i, []); jan = g[4] if len(g) > 4 else ""; ch = g[5][2:] if len(g) > 5 and g[5][:2] == "i:" else ""
        if ps or GY.get(i) or l or ch or len(jan) > 90: KH[i] = dict(कवि=ps, गायक=GY.get(i, []), लेख=list(dict.fromkeys(l)), जानकारी=jan if jan not in ("इतिहास", "ताम्रपत्र") else "", चित्र=ch)
    for i in KH:
        k = kunji(G[i])
        if k in P: continue
        a = HATH.get(G[i][0]) or roman(gb(naam(i))); b = roman(G[i][2]); c = roman(G[i][1]); lage = set(P.values())
        P[k] = next(x for x in (a, f"{a}-{b}", f"{a}-{c}-{b}", *(f"{a}-{b}-{n}" for n in range(2, 9))) if x and x not in lage); naye += 1
    PATA.update(P)
    if naye: f.write_text(json.dumps(D, ensure_ascii=False, indent=0) + "\n", encoding="utf-8"); print(f"  🏡 गाँव के नए पते: {naye}")
def rup_rx(rx): return "|".join(rup(x) for x in rx.split("|"))
def gb(n): return re.sub(r"\s(?:चारणान्?|भीमावत)$", "", re.split(r"\s*[/(,]|\s-\s", n)[0].strip())


def suchi(OUT):
    """खोज की हल्की सूची: सिर्फ़ नाम, तहसील, जिला और पेज का पता (33 KB वाली gaon.json खोज में नहीं उतरती)"""
    T, Z = [], []; ix = lambda L, x: L.index(x) if x in L else (L.append(x), len(L) - 1)[1]; U = defaultdict(list)
    for x in json.loads((ROOTP / "data/gaon-jode.json").read_text(encoding="utf-8"))["दूसरे_नाम"]:
        i = next(i for i, g in enumerate(G) if [g[0], g[2]] == [N(y) for y in x[1:3]]); U[i].insert(0 if x[3:] else len(U[i]), N(x[0]))
    o = []
    for i, g in enumerate(G):
        r = [g[0], ix(T, g[1]), ix(Z, g[2])]; p = PATA[kunji(g)] if pej(i) else 0
        if U.get(i): r += [p, U[i]] + ([1] if i in DN else [])
        elif p: r.append(p)
        o.append(r)
    (OUT / "gaon-khoj.json").write_text(json.dumps({"t": T, "z": Z, "j": [[j[0], j[3], j[2]] for j in S.GN["जिले"]], "g": o}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
ROOTP = __import__("pathlib").Path(__file__).resolve().parent.parent


def zila(d): return d if d == "पाकिस्तान" else f"जिला {d}"
def shlink(sh):
    """"बारहट / देथा" → शाखा के पेज के लिंक, जो शाखा साइट पर पहचानी हुई हो"""
    def ek(x):
        w = re.split(r"[\s(]", x.strip())[0]; w = {"सिंढायच": "सिंहढायच", "बारहट": "बारहठ", "रोहड़िया": "बारहठ"}.get(w, w); s = next((s for s in S.SH if any(rup(w) == rup(y) for y in re.split(r"[\s(),/]+", s["नाम"]) if y)), None)
        return f'<a href="/samaj/shakha/#{S.sid(s)}">{e(x.strip())}</a>' if s else e(x.strip())
    return ", ".join(ek(x) for x in sh.split("/") if x.strip())
def kavi_li(o):
    KK = S.kavi_kosh; u = KK.spata(o)
    L = S.KRC.get(u.strip("/").split("/")[-1], []) if u.startswith("/sahitya/") else []; L = sorted(L, key=lambda r: -(r.get("छंद") or 0))
    b = [(b_.d["शीर्षक"], b_.base) for s_ in __import__("sahitya").load(ROOTP) if f"/sahitya/{s_.id}/" == u for b_ in s_.books]; b += [(r["शीर्षक"], S.base(r)) for r in L]; gn = max(len(b), o.get("ginti", 0)); w = [o["काल"], (o.get("लिखा") or (KK.SN[o["शाखा"]].split(" (")[0] if o["शाखा"] != "aur" else "")), f"{gn} रचनाएँ" if gn > 1 else "1 रचना" if gn else ""]
    p = o.get("परिचय", "") if not o["u"] else ""
    return (f'<a class="card srow" href="{u}"><span class="n">{ui.ic("pen")}</span><span class="ax"><b>{e(o["नाम"])}</b><small>{e(" · ".join(x for x in w if x))}</small></span><i class="cv">›</i></a>'
            + (f'<p class="ush2">{e(p)}</p>' if p else "") + (f'<div class="chips wrapc" style="margin-bottom:12px">{"".join(f"""<a class="chip" href="{y}">{e(x)}</a>""" for x, y in b[:8])}{f"""<a class="chip" href="{u}">सब {len(b)} रचनाएँ ›</a>""" if len(b) > 8 else ""}</div>' if b else ""))
def lekh_li(p):
    r = S.kpaath.ROW[p]; u = S.kpaath.link(f'<a href="k:{p}">x</a>').split('"')[1]; return f'<a class="card srow" href="{u}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>{e(r["t"])}</b><small>{e(r["p"] or "गाँव का इतिहास")}</small></span><i class="cv">›</i></a>'


def build(put, crumbs, bc):
    pas = defaultdict(list)
    for i in KH: pas[G[i][2]].append(i)
    for i, k in KH.items():
        g = G[i]; n = naam(i); u = pata(i); ps, gy, lk = k["कवि"], k["गायक"], k["लेख"]; jg = ", ".join(x for x in (f"तहसील {g[1]}" if g[1] and g[1] != g[2] else "", zila(g[2])) if x); hs = " · ".join(x for x in (f"{len(ps)} कवि" if ps else "", f"{len(gy)} गायक" if gy else "", f"{len(lk)} लेख" if lk else "") if x)
        T = [("जिला", f'<a href="/samaj/gaon/#j{next(j[3] for j in S.GN["जिले"] if j[0] == g[2])}">{e(g[2])}</a>'), ("तहसील", e(g[1]) if g[1] else ""), ("शाखा", shlink(g[3]) if g[3] else ""), ("दूसरा नाम", e(g[0]) if n != g[0] else "")]
        d = f'{n}, {jg}: ' + "; ".join(x for x in (f'यहाँ के कवि {", ".join(o["नाम"] for o in ps[:4])}' if ps else "", f'गायक {", ".join(x[1].replace(" जी", "") for x in gy[:4])}' if gy else "", f'शाखा {g[3]}' if g[3] else "") if x) + "।"
        sath = [x for x in sorted(pas[g[2]], key=lambda x: (G[x][1] != g[1], -len(KH[x]["कवि"]) - len(KH[x]["गायक"]))) if x != i][:16]
        put(u, f'{n} गाँव ({g[2]}): कवि, गायक और इतिहास', d[:180], crumbs(("/samaj/", "चारण समाज"), ("/samaj/gaon/", "गाँव"), (None, n))
            + f'<div class="santhero vhr">{S.ring("gaon", "bd")}<div><h2>{e(n)}</h2><p>{e(jg)}</p></div></div><div class="box kprc"><dl>' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in T if b) + "</dl></div>"
            + (f'<h2 class="sec">गाँव की बात</h2><div class="box"><p>{e(k["जानकारी"])}</p></div>' if k["जानकारी"] else "")
            + (f'<a class="gbd" href="/img/kosh/{k["चित्र"]}.webp" data-bada="{e(n)} का ताम्रपत्र"><img src="/img/kosh/{k["चित्र"]}.webp" alt="{e(n)} का ताम्रपत्र" loading="lazy"></a>' if k["चित्र"] else "")
            + (f'<h2 class="sec">यहाँ के कवि और उनकी रचनाएँ <small class="cnt">{len(ps)}</small></h2>' + "".join(map(kavi_li, ps)) if ps else "")
            + (f'<h2 class="sec">यहाँ के गायक <small class="cnt">{len(gy)}</small></h2>' + "".join(f'<a class="card srow" href="/kalakar/{x[0]}/">' + (f'<img class="kav sm" src="https://i.ytimg.com/vi/{x[3]}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180">' if x[3] else f'<span class="n">{ui.ic("mic")}</span>') + f'<span class="ax"><b>{e(x[1])}</b><small>{x[2]} वीडियो</small></span><i class="cv">›</i></a>' for x in gy) if gy else "")
            + (f'<h2 class="sec">इस गाँव पर लेख</h2>' + "".join(map(lekh_li, lk)) if lk else "")
            + (f'<h2 class="sec">{e(g[2])} के और गाँव</h2><div class="chips wrapc">' + "".join(f'<a class="chip" href="{pata(x)}">{e(naam(x))}</a>' for x in sath) + f'<a class="chip" href="/samaj/gaon/#j{next(j[3] for j in S.GN["जिले"] if j[0] == g[2])}">सब गाँव ›</a></div>' if sath else "")
            + '<p class="gsrc">स्रोत: गाँव, तहसील और शाखा गाँव-निर्देशिका से (charans.org), कवि हमारे कवि कोश से, गायक अपने वीडियो में लिखे गाँव से। कोई सुधार हो तो नीचे के नंबर पर बताएँ।</p>', "/samaj/gaon/", n, hs or jg, ld=[bc(("चारण समाज", "/samaj/"), ("गाँव", "/samaj/gaon/"), (n, u))])
    print(f"  🏡 गाँव के पेज: {len(KH)} (कवि {sum(bool(k['कवि']) for k in KH.values())}, गायक {sum(bool(k['गायक']) for k in KH.values())}, लेख {sum(bool(k['लेख']) for k in KH.values())})")


def jaanch(OUT):
    """हर गाँव-पेज मौजूद, उसके कवि और गायक दोनों ओर से जुड़े, खोज की सूची पूरी"""
    b = []; d = json.loads((OUT / "gaon-khoj.json").read_text(encoding="utf-8"))["g"]
    if len(d) != len(json.loads((OUT / "gaon.json").read_text(encoding="utf-8"))["g"]): b.append("gaon-khoj.json में गाँव कम")
    for x in d:
        if len(x) > 3 and x[3]:
            f = OUT / f"samaj/gaon/{x[3]}/index.html"
            if not f.exists(): b.append(f"गाँव का पेज नहीं: {x[0]} {x[3]}"); continue
            h = f.read_text(encoding="utf-8")
            for k in re.findall(r'class="card srow" href="(/kalakar/[^"]+)"', h):
                if f'href="/samaj/gaon/{x[3]}/"' not in (OUT / k.strip("/") / "index.html").read_text(encoding="utf-8"): b.append(f"जोड़: {k} से गाँव {x[0]} नहीं")
            for l in set(re.findall(r'href="(/(?:sahitya|kosh|samaj|kalakar)/[^"#?]*)', h)):
                if not (OUT / l.strip("/") / "index.html").exists(): b.append(f"गाँव {x[0]}: टूटा लिंक {l}")
    return b
