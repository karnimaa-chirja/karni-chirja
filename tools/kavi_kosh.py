"""v79 — चारण कवि कोश: /samaj/kavi/ और हर शाखा का पेज /samaj/kavi/<शाखा>/. sangrah.py बुलाता है.

डेटा data/kavi-kosh/kavi.json (ढाँचा और नियम: data/kavi-kosh/README.md). जिस कवि का पेज साइट पर है, उसका नाम वहीं खुलता है और ब्योरा वहीं का रहता है.
जोड़: शाखा ⇄ गाँव ⇄ कवि का पेज ⇄ खोज (/kvk/, app.js KVK)."""
import html, json, re, unicodedata
from collections import Counter, defaultdict
import khoj, kosh, purani, ui

e = html.escape
B = "/samaj/kavi/"
DAUR = [(1, "1800 से पहले"), (2, "1800 से 1850"), (3, "1850 से 1950"), (4, "1950 के बाद"), (0, "समय नहीं लिखा")]
SHID = {"रोहड़िया": "barhath", "रतनू": "ratnu", "खिड़िया": "khidiya", "देथा": "detha", "सिंहढायच": "sindhayach", "कविया": "kaviya", "बीठू": "bithu", "मेहडू": "mehdu", "देवल": "dewal", "आसिया": "asiya", "मीसण": "mishran", "गाडण": "gadan", "आढ़ा": "adha", "पाल्हावत": "palhawat",
        "सांदू": "sandu", "लालस": "lalas", "सौदा": "saudaa", "सामोर": "samaur", "महियारिया": "mahiyariya", "बोगसा": "bogsa", "वणसूर": "vansur", "दधवाड़िया": "dadhwadiya"}  # साइट की शाखा का पहला शब्द → यहाँ का पेज
# ज्ञान-कोश के वे रचनाकार, जो इन किताबों में नहीं हैं: शाखा उनके नाम में ही लिखी है
AUR = {"kaviya": "कविया", "ratnu": "रतनूं?", "asiya": "आसिया|आशिया", "bithu": "बीठू|वीठू", "mishran": "मीसण|मिश्रण", "detha": "देथा|दैथा", "lalas": "लाळस|लालस", "khidiya": "खिडिया|खिड़िया|खिडीया", "mehdu": "मेहडू|महडू", "sindhayach": "सिंढायच|सिढायच", "ujjwal": "उज्जवल|उज्ज्वल",
       "barhath": "बारहठ|बारहट|बारठ|बारट|रोहडिया|रोहड़िया", "sandu": "सांदू|सान्दू", "adha": "आढ़ा", "dewal": "देवल$", "vansur": "वणसूर"}
AURID = {"शहीद प्रताप सिंह बारहट": "saudaa", "ठाकुर जोरावर सिंह बारहट": "saudaa"}
S, L, SN, SR, SL, GK, PN, AL = None, [], {}, {}, defaultdict(list), defaultdict(list), {}, defaultdict(list)
GUJ, DWAR = set(), []  # v82: tools/gujarat.py भरता है
_nk = lambda s: unicodedata.normalize("NFC", s or "")
_ek = lambda w: next(iter(khoj.shabd(w)), "")
AAM = set("फुटकर स्फुट कविता कविताएँ रचना रचनाएँ गीत छंद काव्य दोहे दोहा कवित्त अप्रकाशित प्रकाशित नहीं मिलता मिलती मिलते संपादन और का की के को पर से में रा री रो या अब यह वह कई अनेक कुछ थोड़ी सब एक दो आदि भाग राज्य परगना तहसील जिला पास".split())


def load(ROOT, s):
    """s = sangrah. हर कवि में: u = साइट पर उनका पेज, gi = गाँव-निर्देशिका की पंक्ति"""
    global S
    if L: return
    S = s; J = json.loads((ROOT / "data/kavi-kosh/kavi.json").read_text(encoding="utf-8")); SN.update(J["शाखाएँ"]); SR.update(J["स्रोत"])
    NK = {i: n for n, i in json.loads((ROOT / "data/kosh/kavi-id.json").read_text(encoding="utf-8"))["नंबर"].items()}
    gi = {}
    for i, g in enumerate(S.GN["गाँव"]): gi.setdefault(tuple(g[:3]), i)
    K = kosh.load(ROOT)["rows"]; C = Counter(r["p"] for r in K if r["v"] != "जीवनी"); BN = {r.get("b") for r in K}; lage = set()
    for o in J["कवि"]:
        o = dict(o); t, _, v = o.get("पता", "").partition(":"); o["u"] = o["काल"] = ""
        o["gi"] = gi[tuple("" if x == "—" else x for x in o["सूची"])] if o.get("सूची") else None
        if t == "S":
            k = S.KV[v]; w = (k.get("शाखा") or "").split(); o.update(u=S.kbase(v), नाम=k["नाम"], काल=S.kal(k), ginti=len(S.KRC[v]), गाँव=k.get("गाँव", ""), राज=k.get("जिला", ""), पास="", शक=0, परिचय="", रचना="", किताब="", लिखा="", gi=(S.GKI.get(v) or [None])[0]); lage.add(k["नाम"])
            if w: o["शाखा"] = SHID.get(w[0], "aur"); o["लिखा"] = "" if o["शाखा"] != "aur" else w[0]
        elif t == "K": n = NK[int(v)]; o.update(u=kosh.LINK[n], ginti=C[n], knaam=n); lage.add(n)
        elif t == "U": o.update(u=v, ginti=0)
        else: o["काल"] = kaal(o.get("जन्म", ""), o.get("देहांत", ""))
        o["शाखा"] = o.get("शाखा") or "aur"; L.append(o); SL[o["शाखा"]].append(o)
        if o["gi"] is not None: GK[o["gi"]].append(o)
        if o["u"]: PN[o["u"]] = o
    for n, u in kosh.LINK.items():
        if n in lage or u in PN or u.startswith("/sahitya/") or ", " in n or not (C[n] or n in BN): continue
        x = AURID.get(_nk(n)) or next((i for i, rx in AUR.items() if re.search(_nk(rx), _nk(n))), "")
        if x: AL[x].append((n, u, C[n]))
    purani.load(ROOT); __import__("gujarat").load(ROOT); __import__("shodh").load(ROOT)
    for k in GK: GK[k].sort(key=lambda o: (kram(o), o["n"]))


def kram(o): return 0 if o["u"] == "/sahitya/isardas-ji/" else 1 if o["u"].startswith("/sahitya/") else 2 if o["u"] else 3
def kaal(j, d):
    f = lambda x: re.sub(r"\s*ई\.", "", x).strip()
    if j and d: return f"{j}–{d[6:].strip()}" if j.startswith("वि.सं.") and d.startswith("वि.सं.") else f"{f(j)}–{f(d)}"
    return "जन्म " + f(j) if j else "" if not d else f(d) if "जीवित" in d else "देहांत " + f(d)
def spata(o): return o["u"] or f'{B}{o["शाखा"]}/#k{o["n"]}'
def gbase(i): return re.sub(r"\s(?:चारणान्?|कवियान|भीमावत)$", "", re.split(r"\s*[/(,]|\s-\s|\sव\s", S.GN["गाँव"][i][0])[0].strip())  # "पारलू / पाडलाऊ" → "पारलू", "भांडियावास भीमावत" → "भांडियावास"
def stri(o): return o["u"] == "/sahitya/saman-bai/" or o["नाम"] in ("नगेन्द्र बाला बारहठ", "योगेन्द्र बाला बारहठ") or bool(re.match("(?:चारण )?कवयित्री", o.get("परिचय", "")))  # जिनकी पत्नी कवयित्री थीं, वे नहीं


def jagah(o):
    """गाँव · राज्य · आज का जिला. गाँव का नाम गाँव-खोज में खुलता है"""
    g, r, out = o.get("गाँव", ""), o.get("राज", ""), []; z = S.GN["गाँव"][o["gi"]] if o["gi"] is not None else None
    if g: out.append((f'<a href="/samaj/gaon/?q={e(gbase(o["gi"]))}+{e(z[1] or z[2])}">{e(g)}</a>' if z else e(g)) + (f' ({e(o["पास"])})' if o.get("पास") else "") + (" (गाँव की वर्तनी पक्की नहीं)" if o.get("शक") and not z else ""))
    if r and _ek(r.split()[0]) != _ek((g or " ").split()[0] if g else ""): out.append(e(r))
    if z and _ek(z[2].split()[0]) not in {_ek(x.split()[0]) for x in (r, g) if x}: out.append("आज पाकिस्तान में" if z[2] == "पाकिस्तान" else f"आज जिला {e(z[2])}")
    return " · ".join(out)


def panna(o):
    """कोश की एक प्रविष्टि"""
    nm, u, n = e(o["नाम"]), o["u"], o.get("ginti", 0); s = o.get("किताब", ""); p = purani.kavi_link(o.get("सुनो", ""))
    x = ([e(o["लिखा"])] if o.get("लिखा") and o["शाखा"] != "aur" else []) + [y for y in [jagah(o)] if y]
    return (f'<div class="kvk" id="k{o["n"]}"><h3>' + (f'<a href="{u}">{nm}</a>' if u else nm) + (f' <small>{e(o["काल"])}</small>' if o["काल"] else "") + "</h3>"
            + (f'<p class="kvp">{" · ".join(x)}</p>' if x else "") + (f'<p>{e(o["परिचय"])}</p>' if o.get("परिचय") else "")
            + (f'<p><b>रचनाएँ:</b> {e(o["रचना"].replace("; ", ", "))}</p>' if o.get("रचना") else "") + (f'<p class="kvp">स्रोत: {e(SR[s][0])}</p>' if s not in ("", "ji") else "")
            + (f'<a class="kvl" href="{u}">{f"{n} रचनाएँ यहीं पढ़ें" if n > 1 else "रचना यहीं पढ़ें" if n else "इनका पेज खोलें"} ›</a>' if u else "") + "".join(f'<a class="kvl" href="{x}">{e(y)} ›</a>' for x, y in o.get("देखो", [])) + p + "".join(f'<a class="kvl" href="{S.geet_u(g)}">{e(S.GEET[g][1])} ›</a>' for g in o.get("गीत", [])) + "".join(f'<a class="kvl" href="{x}">{e(y)} ›</a>' for x, y in S.kn_rachna(o["n"])) + __import__("shodh").kosh_link(o) + "</div>")


def khane(M): return "".join(panna(o) for o in sorted(M, key=lambda o: (kram(o), o["n"])))
def bhul(nm, kya): return f'<a class="btn go" target="_blank" rel="noopener" href="https://wa.me/919509553600?text={__import__("urllib.parse").parse.quote("जय माताजी री सा, कवि कोश में " + kya + ": ")}">{ui.ic("chat")} {nm}</a>'


def build(put, crumbs, bc):
    n = len(L); X = [(i, SL[i]) for i in sorted(SL, key=lambda i: (i == "aur", -len(SL[i])))]
    srot = "".join(f"<p><b>{e(b)}</b><br>{e(c)}</p>" for _, b, c in SR.values())
    def khaana(i, M):
        g = Counter(gbase(o["gi"]) for o in M if o["gi"] is not None).most_common(3)
        return f'<a class="card kkc" href="{B}{i}/"><b>{e(SN[i])}</b><small>{len(M)} कवि</small><em>{e(", ".join(x for x, _ in g) if i != "aur" else "झूला, झीबा, किनिया, भादा और दूसरी")}</em></a>'
    gaon = sorted(((i, M) for i, M in GK.items() if len(M) > 4), key=lambda x: -len(x[1])); nari = [o for o in L if stri(o)]
    put(B, f"चारण कवि कोश — {n} कवि, शाखा और गाँव से", f"राजस्थान, गुजरात और सिंध के {n} चारण कवि: नाम, गाँव, शाखा, समय और रचनाएँ। अपने गाँव या शाखा का नाम लिखकर देखिए कि वहाँ कौन-कौन कवि हुए।",
        crumbs(("/samaj/", "चारण समाज"), (None, "कवि कोश")) + f'<p class="intro">पुरानी छपी किताबों से एक-एक नाम मिलाकर बनी सूची: {n} कवि। अपने गाँव, शाखा या कवि का नाम लिखिए।</p>'
        '<input class="kf" id="kvq" type="search" enterkeyhint="search" autocomplete="off" placeholder="गाँव, कवि या रचना का नाम…" aria-label="कवि खोजें"><div id="kvr" aria-live="polite"></div>'
        f'<h2 class="sec" id="shakha">अपनी शाखा से</h2><div class="kkg">{"".join(khaana(i, M) for i, M in X)}</div>'
        + "".join(DWAR) + f'<h2 class="sec" id="gaon">जिन गाँवों ने सबसे ज़्यादा कवि दिए</h2><div class="chips wrapc">{"".join(f"""<a class="chip" href="{B}?q={e(gbase(i))}">{e(gbase(i))} <small>{len(M)}</small></a>""" for i, M in gaon)}</div>'
        f'<h2 class="sec" id="stri">कवयित्रियाँ <small class="cnt">{len(nari)}</small></h2><div class="chips wrapc">{"".join(f"""<a class="chip" href="{spata(o)}">{e(o["नाम"])}</a>""" for o in nari)}</div>'
        f'<h2 class="sec">जिनकी वाणी यहीं पढ़ सकते हैं</h2><a class="card srow" href="/sahitya/#kavi"><span class="n">{ui.ic("book")}</span><span class="ax"><b>पुराने कवि और उनके ग्रंथ</b><small>{len(S.log())} कवि, पूरा मूल पाठ</small></span><i class="cv">›</i></a>'
        f'<a class="card srow" href="/kosh/kavi/"><span class="n">{ui.ic("books")}</span><span class="ax"><b>ज्ञान-कोश के रचनाकार</b><small>आज के कवि और लेखक भी</small></span><i class="cv">›</i></a>'
        f'<h2 class="sec">यह सूची कहाँ से आई</h2><div class="box kprc">{srot}<p>गाँव और साल जैसे इन किताबों में छपे हैं। जिनकी पहचान पक्की नहीं थी, वे नाम रोककर रखे हैं।</p></div>'
        f'<p class="intro">आपके गाँव या परिवार के कोई कवि छूट गए हों तो नाम, गाँव और रचना लिख भेजिए।</p><p>{bhul("छूटा हुआ नाम भेजिए", "यह नाम छूट गया है")}</p>', "/samaj/", "कवि कोश", f"{n} चारण कवि", ld=[bc(("चारण समाज", "/samaj/"), ("कवि कोश", B))])
    S.ENT.append(["page", B, "चारण कवि कोश", f"{n} कवि, शाखा और गाँव से", "kavi kosh charan poets कवियों की सूची"])
    for i, M in X:
        nm = SN[i]; h1 = f"{nm} शाखा के कवि" if i != "aur" else "दूसरी शाखाओं के कवि"; ex = AL.get(i, [])
        if i == "aur":
            Z = defaultdict(list)
            for o in M: Z[o.get("लिखा") or "शाखा नहीं लिखी"].append(o)
            zz = sorted(Z.items(), key=lambda x: (x[0] == "शाखा नहीं लिखी", -len(x[1]), x[0])); zid = lambda z: S.sid({"नाम": z})
            hub = f'<div class="chips wrapc">{"".join(f"""<a class="chip" href="#{zid(z)}">{e(z)} <small>{len(Q)}</small></a>""" for z, Q in zz)}</div>'
            body = "".join(f'<h2 class="sec" id="{zid(z)}">{e(z)} <small class="cnt">{len(Q)}</small></h2><div class="box kkb">{khane(Q)}</div>' for z, Q in zz)
        else:
            zz = [(d, t, [o for o in M if o["दौर"] == d]) for d, t in DAUR]; zz = [z for z in zz if z[2]]
            hub = '<nav class="hub" aria-label="इस पेज पर">' + "".join(f'<a href="#d{d}">{t} <small>{len(Q)}</small></a>' for d, t, Q in zz) + "</nav>" if len(zz) > 1 else ""
            body = "".join(f'<h2 class="sec" id="d{d}">{t} <small class="cnt">{len(Q)}</small></h2><div class="box kkb">{khane(Q)}</div>' for d, t, Q in zz)
        sh = next((s for s in S.SH if SHID.get(s["नाम"].split()[0]) == i), None)
        put(f"{B}{i}/", f"{h1} — चारण कवि कोश", f'{h1}: {", ".join(o["नाम"] for o in sorted(M, key=lambda o: (kram(o), o["n"]))[:5])} और दूसरे, कुल {len(M)}। गाँव, समय और रचनाओं के साथ।', crumbs(("/samaj/", "चारण समाज"), (B, "कवि कोश"), (None, nm)) + hub + body
            + (f'<h2 class="sec">साइट पर इस शाखा के और रचनाकार <small class="cnt">{len(ex)}</small></h2><div class="chips wrapc">{"".join(f"""<a class="chip" href="{u}">{e(a)}</a>""" for a, u, _ in sorted(ex, key=lambda x: -x[2]))}</div>' if ex else "")
            + (f'<a class="card srow" href="/samaj/shakha/#{S.sid(sh)}"><span class="n">{ui.ic("group")}</span><span class="ax"><b>{e(sh["नाम"])} शाखा</b><small>{sh["गाँव"]} गाँवों में बसी</small></span><i class="cv">›</i></a>' if sh else "")
            + f'<p class="gsrc">जहाँ अलग न लिखा हो, स्रोत: {e(SR["ji"][1])} ({e(SR["ji"][2])}). सब किताबें <a href="{B}">कवि कोश</a> के पेज पर।</p><p>{bhul("छूटा नाम या भूल बताइए", nm + " शाखा में")}</p>', B, h1, f"{len(M)} कवि", ld=[bc(("चारण समाज", "/samaj/"), ("कवि कोश", B), (nm, f"{B}{i}/"))])
        S.ENT.append(["page", f"{B}{i}/", h1, f"{len(M)} कवि · कवि कोश", "kavi " + " ".join(sorted({o.get("लिखा", "") for o in M}))])


# ---------- जोड़ ----------
def tile(): return f"{len(L)} कवि, गाँव और शाखा से"
def shakha_chips(w):
    """/samaj/shakha/ के डिब्बे में"""
    if w == "सिंहढायच": I = ["sindhayach", "ujjwal"]
    elif w in SHID: I = [SHID[w]]
    else:
        m = sum(o.get("लिखा") == w for o in SL["aur"]); return f'<a class="chip" href="{B}aur/#{S.sid({"नाम": w})}">{e(w)} शाखा के {m} कवि ›</a>' if m else ""
    return "".join(f'<a class="chip" href="{B}{i}/">{e(SN[i].split(" (")[0])} शाखा के {len(SL[i])} कवि ›</a>' for i in I)
def door(): return f'<a class="card srow" href="{B}"><span class="n">{ui.ic("books")}</span><span class="ax"><b>चारण कवि कोश</b><small>{len(L)} कवि: अपने गाँव या शाखा से खोजें</small></span><i class="cv">›</i></a>'
def saathi(u):
    """कवि के अपने पेज पर: उसी शाखा और उसी गाँव के कवि"""
    o = PN.get(u)
    if not o: return ""
    i = o["शाखा"]; g = len(GK.get(o["gi"], [])) if o["gi"] is not None else 0
    c = (f'<a class="chip" href="{B}{i}/">{e(SN[i].split(" (")[0])} शाखा के {len(SL[i])} कवि ›</a>' if i != "aur" else f'<a class="chip" href="{B}aur/">{e(o.get("लिखा") or "दूसरी")} और दूसरी शाखाओं के कवि ›</a>') + (f'<a class="chip" href="{B}?q={e(gbase(o["gi"]))}">{e(gbase(o["gi"]))} गाँव के {g} कवि ›</a>' if g > 1 else "") + (f'<a class="chip" href="{B}gujarat/">गुजरात और कच्छ के {len(GUJ)} कवि ›</a>' if o["n"] in GUJ else "")
    return f'<h2 class="sec">कवि कोश में</h2><div class="chips wrapc">{c}</div>'
def gaon_k(gk):
    """gaon.json के "k" में: पुराने कवियों के बाद ज्ञान-कोश वाले, फिर कोश के बाकी. [नंबर, नाम, शाखा] या [पता, नाम]"""
    for i, M in GK.items():
        for o in M:
            if not o["u"].startswith("/sahitya/") or o.get("पता", "").startswith("U"): gk[i].append([o["u"], o["नाम"]] if o["u"] else [o["n"], o["नाम"], o["शाखा"]])
    return gk
def jile(): return {S.GN["गाँव"][i][2] for i in GK}
def khoj_likho(OUT):
    """/kvk/: हर कवि की एक पंक्ति [पता, नाम, नीचे की पंक्ति, 1 = अपना पेज है]; खोज नाम, गाँव, शाखा और रचना में"""
    M = sorted(L, key=lambda o: (kram(o), o["n"])); rows, P = [], []
    for o in M:
        z = S.GN["गाँव"][o["gi"]] if o["gi"] is not None else ["", "", ""]; sh = o.get("लिखा") or (SN[o["शाखा"]].split(" (")[0] if o["शाखा"] != "aur" else "")
        rows.append([spata(o), o["नाम"], " · ".join(x for x in (sh, o.get("गाँव", ""), z[2] or o.get("राज", ""), o["काल"]) if x)] + ([1] if o["u"] else []))
        P.append(" ".join(["कवि", o["नाम"], sh, SN[o["शाखा"]] if o["शाखा"] != "aur" else "", "कवयित्री" if stri(o) else ""] + [w for w in re.split(r"[\s;,()“”\"‘’/.–-]+", " ".join([o.get("और", ""), o.get("गाँव", ""), o.get("पास", ""), o.get("राज", ""), *z[:3], o.get("रचना", "")])) if w and w not in AAM]))
    khoj.pothi(OUT, "kvk", rows, P)
def jaanch(OUT):
    """हर कवि अपनी शाखा के पेज पर ठीक एक बार; हर लिंक का पेज मौजूद; फ़ोन नंबर कहीं नहीं"""
    bad = []
    for i, M in SL.items():
        t = (OUT / f"samaj/kavi/{i}/index.html").read_text(encoding="utf-8")
        for o in M:
            if t.count(f'id="k{o["n"]}"') != 1 or e(o["नाम"]) not in t: bad.append(f'कवि कोश: {o["n"]} {o["नाम"]} अपनी शाखा के पेज पर नहीं')
            if o["u"] and not (OUT / o["u"].strip("/") / "index.html").exists(): bad.append(f'कवि कोश: {o["नाम"]} का पेज नहीं {o["u"]}')
        if re.search(r"(?<!\d)[6-9]\d{9}(?!\d)", re.sub(r"9195\d+|9509553600", "", re.sub(r"<script.*?</script>", "", t, flags=re.S))): bad.append(f"कवि कोश: फ़ोन नंबर {i}")
    P = lambda u: (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8")  # v88: जोड़ दोनों ओर से
    for r in S.RC.values():
        for m, u in ((m, S.murl(r, i)) for i, m in enumerate(r["खंड"], 1) if m.get("kn")):
            o = next(o for o in L if o["n"] == m["kn"])
            if f'href="{spata(o)}"' not in P(u): bad.append(f"जोड़: {u} से कवि कोश नहीं")
            if not m.get("गीत") and f'href="{u}"' not in P(f'{B}{o["शाखा"]}/'): bad.append(f"जोड़: कवि कोश से {u} नहीं")
        for p in r.get("लेख", []):
            f = [x.read_text(encoding="utf-8") for x in (OUT / f"kosh/r/{p}").rglob("index.html")]
            if f and not any(f'href="{S.base(r)}"' in t for t in f): bad.append(f"जोड़: लेख {p} से {S.base(r)} नहीं")
    if len({o["n"] for o in L}) != len(L): bad.append("कवि कोश: एक नंबर दो बार")
    return bad
