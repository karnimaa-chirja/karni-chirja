"""साहित्य के वीडियो छाँटना और जोड़ना (v75): YouTube API से आई कच्ची सूचियाँ → data/sahitya-video.json, और माँ की कथाएँ (v76) → data/maa-katha.json
  python3 tools/sahitya_milan.py            बनाता है और गिनती दिखाता है
  python3 tools/sahitya_milan.py dekho X    किसी रचना/कवि/विषय/प्रकार X में क्या-क्या आया (जाँचने के लिए)
कच्ची सूचियाँ: data/gherav/api/, gali*/all.csv, geet/, sahitya/ (tools/yt_api.py, yt_sahitya.py). नियम और हाथ से किए फ़ैसले: data/gherav/sahitya-niyam.json
जोड़ के दर्जे: "पाठ" = वीडियो के शीर्षक/विवरण में उसी रचना की पंक्तियाँ (लगातार 3 शब्द, khoj.shabd की चाबी से); "नाम" = रचना का नाम (नियम-फ़ाइल); कवि और विषय = शीर्षक से.
माँ के पेजों पर ये नहीं जाते (वहाँ सिर्फ़ कथाओं का दरवाज़ा); चिरजाओं वाले वीडियो data/bhajan.json में ही रहते हैं.
हर पंक्ति: [वीडियो, शीर्षक, सुनाने वाला, अवधि, views, प्रकार, [रचनाएँ], [कवि], [विषय], किस माँ की (सिर्फ़ "माँ" प्रकार में), 1 (जो कथा चिरजाओं के वीडियो data/bhajan.json में पहले से है)]. कथाओं के हाथ से किए फ़ैसले: data/gherav/maa-katha.json"""
import collections, csv, glob, html, json, math, re, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
import band, khoj, maa
csv.field_size_limit(10 ** 9)
nz = lambda s: re.sub("[\u200b-\u200f\ufe0f]", "", unicodedata.normalize("NFD", s or "")).replace("ऴ", "ळ").replace("ऽ", "")
J = lambda p: json.load(open(ROOT / p, encoding="utf-8")); RX = lambda s: re.compile(nz(s), re.I)
sec = lambda d: sum(int(x) * 60 ** i for i, x in enumerate(reversed((d or "0").split(":"))))
N = J("data/gherav/sahitya-niyam.json"); MK = J("data/gherav/maa-katha.json")
CHA = {nz(k).strip(): v for k, v in N["चैनल"].items()}; CHP = {nz(k).strip(): v for k, v in N["चैनल_प्रकार"].items()}  # चैनल → सुनाने वाले का नाम, आम प्रकार
CHK = {"गिरधरदान रतनू दासोड़ी": "k:गिरधरदान रतनू “दासोड़ी”", "Dr. Gajadan Charan SHAKTISUT": "k:डॉ. गजादान चारण “शक्तिसुत”"}; CHK = {nz(k): v for k, v in CHK.items()}  # जिस चैनल का मालिक खुद कवि है
HATA, PARAI, NAHI = RX(N["हटाओ_शब्द"]), RX(N["पराए_में_नहीं"]), set(N["हटाओ"]); CHN = {nz(k).strip(): v for k, v in N["चैनल_नाम_और"].items() if v}
GAYAK = [(RX(a), b) for a, b in N["सुनाने_वाले"]]; PRAKAR = [(a, RX(b)) for a, b in N["प्रकार"]]; PRAKAR2 = [(a, RX(b)) for a, b in N["प्रकार_और"]]; VIVP = {nz(c).strip() for c in N["विवरण_से_प्रकार"]}
VISHAY = [(a, RX(b)) for a, b in N["विषय"].items()]; KAVI = [(a, RX(b)) for a, b in N["कवि"]]; NAAM = [(a, RX(b)) for a, b in N["रचना_नाम"]]
W = re.compile(r"[^\u0900-\u0963\u0970-\u097f\u0a80-\u0aff a-z0-9]+"); _M = {}
def keys(s):
    o = []
    for w in W.sub(" ", (s or "").lower()).split():
        if w not in _M: _M[w] = next(iter(khoj.shabd(w)), "")
        if len(_M[w]) > 1: o.append(_M[w])
    return o
def kachchi():
    V = {}; JC = band.jaanch()  # tools/yt_jaanch.py: जो साइट पर नहीं चलते, वे बाहर; views ताज़ा
    for f in [*sorted(glob.glob(str(ROOT / "data/gherav/sahitya/*.csv"))), *sorted(glob.glob(str(ROOT / "data/gherav/geet/*.csv"))), *sorted(glob.glob(str(ROOT / "data/gherav/api/*.csv"))), *sorted(glob.glob(str(ROOT / "data/gherav/gali*/all.csv")))]:
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            m = re.search(r"(?:v=|youtu\.be/|^)([\w-]{11})(?:$|[&?])", r.get("youtube_link") or r.get("id") or "")
            if m and m[1] not in V and r.get("embed", "") not in ("False", "false") and JC.get(m[1], {}).get("चलेगा") != "0":
                V[m[1]] = ((r.get("वीडियो_शीर्षक") or r.get("शीर्षक") or "").strip(), nz(r.get("चैनल")).strip(), int(re.sub(r"\D", "", JC.get(m[1], r).get("views") or r.get("views") or "") or 0), r.get("अवधि") or "", r.get("अपलोड_तारीख") or r.get("तारीख") or "", r.get("विवरण") or "")
    return V
def rachnayen():
    """हर रचना की पंक्तियाँ: "कवि/रचना" (data/sangrah) और "k/पोस्ट" (ज्ञान-कोश)"""
    R = {}
    for f in sorted((ROOT / "data/sangrah/rachna").glob("*/*.json")): R[f"{f.parent.name}/{f.stem}"] = [l for k in J(f)["खंड"] for x in k["p"] for l in x.get("l", [])]
    for f in sorted((ROOT / "data/kosh/paath").glob("*.json")): R["k/" + f.stem] = [html.unescape(re.sub(r"<[^>]+>", "", x)) for b in J(f)["p"] for h in b.get("l", []) for x in h.split("<br>")]
    return R
def paath_milan(V, R):
    """पाठ से जोड़: वीडियो के शीर्षक या विवरण में उसी रचना की पंक्तियाँ. शीर्षक में लगातार 5 शब्द, या विवरण में लगातार 9 शब्द और (विवरण का 30% उसी पाठ का, या 4 पंक्तियाँ)"""
    K = {i: [(k, a) for a, l in enumerate(L) for k in keys(l)] for i, L in R.items()}; SH = collections.defaultdict(list)
    for i, F in K.items():
        for a in range(len(F) - 3):
            if sum(len(x) for x, _ in F[a:a + 4]) >= 11: SH[tuple(x for x, _ in F[a:a + 4])].append((i, a))
    O = {}
    for v, t in V.items():
        B = collections.defaultdict(lambda: [0, 0, set(), set()])  # रचना → [शीर्षक में सबसे लंबी कड़ी, विवरण में, पंक्तियाँ, विवरण के शब्द]
        for src, k in ((0, keys(t[0])), (1, keys(t[5]))):
            for a in range(len(k) - 3):
                P = SH.get(tuple(k[a:a + 4]), ())
                if len({i for i, _ in P}) > 6: continue
                for i, x in P:
                    F = K[i]; n = 4
                    if a and x and k[a - 1] == F[x - 1][0]: continue  # कड़ी पहले से चल रही है
                    while a + n < len(k) and x + n < len(F) and k[a + n] == F[x + n][0]: n += 1
                    q = B[i]; q[src] = max(q[src], n); q[2] |= {F[x + z][1] for z in range(n)}
                    if src: q[3] |= set(range(a, a + n))
        kd = max(1, len(keys(t[5])))
        L = [(max(q[0] * 2, q[1]), i) for i, q in B.items() if q[0] >= 5 or (q[1] >= 9 and (len(q[3]) / kd >= .3 or len(q[2]) >= 4))]
        if L: O[v] = [i for w, i in sorted(L, reverse=True)[:4]]
    return O
def ter_milan(V, R):
    """पहली पंक्ति, टेक या शीर्षक से जोड़: रचना की पहली तीन पंक्तियों, हर छंद के अंत में लौटने वाली टेक, या उसके नाम के शब्द वीडियो के शीर्षक में ज्यों-के-त्यों, और वे शब्द आम न हों"""
    KT = {v: keys(t[0]) for v, t in V.items()}; DF = collections.Counter(x for k in KT.values() for x in set(k)); I = lambda k: math.log(len(KT) / (1 + DF[k])); PH = collections.defaultdict(list)
    NK = {tuple(k[a:a + 2]) for x in N["नाम_न_मानें"] for k in [keys(x)] for a in range(len(k) - 1)}
    T = {r["id"]: r["t"] for r in J("data/kosh/charans-org.json")["rows"]}
    for i, L in R.items():
        for x in [re.split(r"\s[–—-]+\s|\|", T.get(int(i[2:]), "") if i[1] == "/" else J(f"data/sangrah/rachna/{i}.json")["शीर्षक"])[0]] + L[:3]:
            k = keys(x)
            if len(k) > 2 and not NK & {tuple(k[a:a + 2]) for a in range(len(k) - 1)}: PH[tuple(k[:3])].append((i, k[:7]))
    for i, L in R.items():  # टेक: कम से कम 3 पंक्तियों के अंत में वही तीन शब्द
        for t, n in collections.Counter(tuple(k[-3:]) for k in map(keys, L) if len(k) > 3).items():
            if n >= 3 and len(set(t)) > 1 and not NK & {t[:2], t[1:]}: PH[t].append((i, list(t)))
    O = collections.defaultdict(list)
    for v, k in KT.items():
        for a in range(len(k) - 2):
            for i, p in PH.get(tuple(k[a:a + 3]), ()):
                n = 3
                while n < len(p) and a + n < len(k) and k[a + n] == p[n]: n += 1
                w = sum(map(I, p[:n]))
                if ((n >= 4 and w >= 16) or (n >= 3 and w >= 20) or (n == len(p) and w >= 15)) and i not in O[v]: O[v].append(i)
    return O
AAM = set(keys("श्री री रा रो कवि कृत जी महाकवि माँ मां माता माताजी गीत छंद स्तुति रचना वीर राजस्थानी चारण डिंगल कविता चिरजा भाग स्वर और अर का की के है"))
def naam_milan(V, TK):
    """रचना का नाम + कवि: नाम के ख़ास शब्द वीडियो के शीर्षक में हों और कवि भी वही (शीर्षक में लिखा हो या चैनल उसी का)"""
    KN = {k["नाम"]: k["id"] for k in J("data/sangrah/kavi.json")["कवि"]}; KN.update({x: k["id"] for k in J("data/sangrah/kavi.json")["कवि"] for x in k.get("कोश", [])})
    L, DF = [], collections.Counter()
    for f in sorted((ROOT / "data/sangrah/rachna").glob("*/*.json")): L.append((f"{f.parent.name}/{f.stem}", set(keys(J(f)["शीर्षक"])), f.parent.name))
    for r in J("data/kosh/charans-org.json")["rows"]:
        if (ROOT / f"data/kosh/paath/{r['id']}.json").exists(): L.append((f"k/{r['id']}", set(keys(re.split(r"\s[–—-]+\s", r["t"])[0])), KN.get(r["p"], "k:" + r["p"])))
    for _, k, _ in L: DF.update(k)
    I = lambda k: 0 if k in AAM else math.log(len(L) / DF[k]); O = collections.defaultdict(list)
    for v, kv in TK.items():
        T = set(keys(V[v][0]))
        for i, k, p in L:
            a = sum(I(x) for x in k & T); b = sum(map(I, k))
            if b and a >= 8 and a / b >= .72 and (p in kv or p == "k:"): O[v].append((round(a, 1), i))
    return {v: [i for a, i in sorted(x, reverse=True)[:2]] for v, x in O.items()}
JODO = N["जोड़ो"]; RAKHO, SIRFP = set(N["रखो"]), {nz(c).strip() for c in N["सिर्फ़_पहचाने"]}
EKM, SK = {v: g for g, L in MK["एक"].items() for v in L}, MK["साइट_से"]; KTR = {v for k in MK["कतार"] for v in k["v"]}; MALA = {v for s in MK["माला"] for _, v in s["दिन"]}; AUR, JAMAR, INDRA = RX(MK["और_देवी"]), RX(MK["जमर"]), RX("बाई|कंवर|खुड़द|इंद्रेश")
def samuh(v, t, pr):
    """किस माँ की कथा: हाथ का फ़ैसला → चुनी हुई सूची → शीर्षक में आया पहला नाम (tools/maa.py) → जमर → दूसरी देवियाँ. बात और चर्चा ही कथा बनते हैं; छंद-गीत अपनी जगह"""
    if v in MK["समूह"]: return MK["समूह"][v]
    if v in EKM: return EKM[v]
    if pr not in ("बात", "चर्चा"): return ""
    t = TAG.sub(" ", t); p = maa.prim_of(t)
    if p and p[1] == "indra-baisa" and not INDRA.search(nz(t)): p = None  # "देवराज इन्द्र", "इंद्रवा रा सोरठा"
    return p[1] if p else "jamar" if JAMAR.search(nz(t)) else "aur" if AUR.search(nz(t)) else ""
TAG = re.compile(r"#(?=\s|$)|#\S+|@\S+|[\U0001F000-\U0001FFFF\u2600-\u27bf\u2b00-\u2bff❤]+|\*+"); SEP = re.compile(r"\s*(?:\|+|।।+|॥|•|:-|::)\s*")
IND = "\u0904-\u0939\u0958-\u0961\u0a85-\u0ab9"
def saaf(t):
    """शीर्षक से हैशटैग, चैनल का नाम, "शेयर करें" और अंग्रेज़ी दोहराव हटाकर छोटा; बचे हुए शब्द नहीं बदलते"""
    for a, b in N["बदलो"]: t = t.replace(a, b)
    t = re.sub(r"\s*[/:]*\s*(?:ड[ाॅॉ]+[. ]*|dr\.* ?)*प्रकाश\s+अमरावत.*$", "", t) or t
    t = TAG.sub(" ", t).replace("{", "(").replace("}", ")").replace("\u200c", ""); t = re.sub(r"\s(?:l|II)\s|\s(?:l|II)$", " | ", t)
    if re.search("[\u0a80-\u0aff]{3}|^[^\u0900-\u097f]*$", t): t = re.sub(r"\s*!!+\s*", " | ", t)
    t = re.sub(r"\s*(?:©|(?:आगे )?(?:शे+यर|लाइक) (?:जरूर|ज़रूर|जरुर|करे|अवश्य)|जरूर (?:सुने|देखे)|आगे भेजता|(?:please )?like,? ?(?:and )?share|देखें और शेयर).*$", "", re.sub(r"^\s*(?:जरूर देखें\s*!*|डिंगल रसावल द्वारा प्रस्तुत(?=\s+\S)|\d+~)\s*", "", t), flags=re.I) or t
    P = [re.sub(r"\s+", " ", p.strip(" -–—_,.!।~")) for p in SEP.split(t)]; P = [p for p in P if len(p) > 1]
    D = [p for p in P if re.search("[\u0900-\u0963\u0a80-\u0aff]", p) and not re.fullmatch(nz(r"(?:ऐतिहासिक |राजस्थानी |मार्मिक |चमत्कारी |रोचक )*(?:बातपोश|कथा|कहानी|कहावतें|साहित्य|इतिहास|प्रसंग|डिंगल|काव्य)(?:\s*\([^)]*\))?|डिंगल रसावल|दीप ?सिंह भाटी.*|स्वर.*"), nz(p))] or P or [t]
    o = D[0]
    for p in D[1:]:
        if len(o) < 26 and len(o) + len(p) < 74: o += " · " + p
    o = unicodedata.normalize("NFC", o); k = SVAR.split(o)[0].strip(" -–—_,.:|;"); o = k if len(k) >= 14 else o  # "- स्वर - …" वाला हिस्सा नाम की जगह दिखता है
    k = re.sub(rf"(?<=[{IND}\u093e-\u094d\u0902\u0903\u0abe-\u0acd\u0a82.)।!?0-9])[\s\-–:,।]*[A-Za-z][A-Za-z0-9 .,'’&()/\-–…!?]*$", "", o)  # हिंदी के बाद वही बात अंग्रेज़ी में
    if len(re.findall(f"[{IND}]", k)) >= 9 and len(re.findall("[A-Za-z]{2,}", o[len(k):])) > 1: o = k
    k = re.sub(rf"^[A-Za-z][A-Za-z0-9 .,'’&()/\-–!?]*[।:\-–, ]+(?=[{IND}])", "", o)
    if len(re.findall(f"[{IND}]", k)) >= 9 and len(re.findall("[A-Za-z]{2,}", o[:len(o) - len(k)])) > 1 and not re.match(r"(?:की|का|के|को|द्वारा|री|रा|रो|रै|से|में|और|व)\s", k): o = k
    o = re.sub(r"\s*,(?:\s*,)+", ",", re.sub(r"!{2,}", "!", re.sub(r"\s+([,।!?)])", r"\1", o))); o = re.sub(r"([,।!?])(?=[^\s\d,।!?.)\"”’'])", r"\1 ", o); o = re.sub(r"\(\s+", "(", o)
    if o.count("(") > o.count(")"): o = o[:o.rindex("(")] if len(o) - o.rindex("(") < 24 else o + ")"
    if o.count(")") > o.count("("): o = re.sub(r"^([^()]{1,24})\)", r"(\1)", o)
    o = re.sub(r"[\s,;।–-]+(?:(?:रचयिता|रचना|लेखक|रचियता)\s*)?(?:(?:व|एवं|एवम|by|और|स्वर)\s*)?$", "", o).strip(" -–—_,;:|") or o
    return o if len(o) <= 96 else o[:93].rsplit(" ", 1)[0] + "…"
SVAR = re.compile(r"\s*[-–—,:/|.]*\s*(?:[Bb]y\s+दीप|(?:प्रस्तुति|गायन|वाचक)?\s*(?:कहानीकार|वार्ताकार|स्वर|गायक|प्रस्तुति)\s*[-–:]+\s*|(?:-\s*)?दीप\s?सिंह (?:जी )?(?:भाटी )?पनराजपुरा|रसावल$|बातपोश\s*[-–]\s*$)")
PAD = nz(r"^(?:सुप्रसिद्ध|प्रख्यात|विख्यात|युवा|बाल|वरिष्ठ|प्रखर|महान|डिंगल|कवि(?:राज)?|श्रीमान|श्री|बातपोश|लोक|संगीतकार|व|एवं|कलाकार|स्व\.?|हमारे|आपका|अपना|इनका|रचना|रचयिता)[\s.]+")
BOL = re.compile(nz(r"स्वर(?![\u0900-\u094f])\s*[-–:]*\s*(.+)$|(?:कहानीकार|वार्ताकार|पाठक|वाचक|गायक|प्रस्तुति|प्रपाठ)\s*[-–:]+\s*(.+)$|गायक\s+(?!क[ीेा]\s|कलाकार|मंडली)(.+)$"))
def kaun(v, t, c, d=""):
    """सुनाने वाला: पहले शीर्षक (या विवरण की पहली पंक्ति, जहाँ पूरा शीर्षक दोहराया होता है) में लिखा "स्वर - …", फिर चैनल का मालिक (जो खुद सुनाते हैं), फिर शीर्षक में आया नाम, नहीं तो चैनल का नाम. अंदाज़े से किसी की आवाज़ नहीं लिखते"""
    if v in N["आवाज़"]: return N["आवाज़"][v]
    T = nz(TAG.sub(" ", t)); D = nz(TAG.sub(" ", (d or "").strip().split("\n")[0][:320])); k = T.strip(" *।.,")[:24]
    m = BOL.search(T) or (k and k in D and BOL.search(D))
    if m:
        z = m[1] or m[2] or m[3]; h = next((b for a, b in GAYAK if a.search(z[:110])), "")
        if h: return h
        x = re.split(nz(r"[,|।(/)]|\s[-–]\s|\sव\s|द्वारा|की आवाज"), z)[0].strip(" .-–*:")
        while re.match(PAD, x): x = re.sub(PAD, "", x, count=1)
        x = " ".join(re.sub(r"[#@!\"“”)(*]+|\b[A-Za-z].*$", " ", x).split()[:4])
        if len(x.split()) > 1 and re.search("[\u0905-\u0939]", x): return unicodedata.normalize("NFC", x)
    return MALIK.get(c) or next((b for a, b in GAYAK if b not in N["सिर्फ़_स्वर_में"] and a.search(T)), "") or CHA.get(c, "") or CHN.get(c) or c
MALIK = {nz(k).strip(): v for k, v in N["मालिक"].items()}

KAAT = re.compile(r"follow|subscribe|also watch|हम इस चैनल|कृपया|purchase|to buy|to order|➤|https?:|\*{5,}|सब्सक्राइब", re.I)
def GUJ(i, M={}):
    """गुजराती रचना है?"""
    if not M: M.update({f"k/{r['id']}": r["t"] for r in J("data/kosh/charans-org.json")["rows"]})
    return bool(re.search("[\u0a80-\u0aff]{4}", M.get(i, ""))) or i.split("/")[0] in ("meghani-zaverchand", "brahmanand-swami", "pingalshi-narela") or i in ("k/1285", "k/2431", "k/6050")
def banao():
    global V_
    V = V_ = kachchi(); R = rachnayen(); site = {re.search(r"([\w-]{11})$", b["यूट्यूब"])[1] for b in J("data/bhajan.json")["भजन"]}
    kavi = lambda T, c: list(dict.fromkeys([a for a, x in KAVI if x.search(T)] + ([CHK[c]] if c in CHK else [])))
    PM, TM = paath_milan(V, R), ter_milan(V, R); NM = naam_milan(V, {v: k for v, t in V.items() if (k := kavi(nz(t[0]), t[1])) and sec(t[3]) >= 40})
    HK, NJ, BY = N["हाथ_से"], {tuple(x) for x in N["यह_जोड़_नहीं"]}, set(N["रचना_नहीं"]); HV = collections.defaultdict(list); O = []
    for i, L in HK.items():
        for v in L: HV[v].append(i)
    SIRF = {i: nz(c).strip() for i, c in N["सिर्फ़_चैनल"].items()}  # जैसे सुरेन्द्र सिंह रत्नू वाली पोस्ट में सिर्फ़ उन्हीं के वीडियो
    BH = J("data/bhajan.json"); BV = {b["यूट्यूब"][-11:]: b for b in BH["भजन"]}
    for v, (t, c, n, d, tr, vv) in V.items():
        T, s, h = nz(t), sec(d), v in HV or v in JODO or v in EKM or v in KTR; apna = c in CHA
        L = HV[v] + PM.get(v, []) + ([i for i, x in NAAM if x.search(T)] + TM.get(v, []) + NM.get(v, []) if s >= 45 else [])
        kaam = [i for i in dict.fromkeys(L) if i in HV[v] or ((i, v) not in NJ and i not in BY and SIRF.get(i, c) == c)]
        if v in NAHI or v in MALA or (not h and v not in RAKHO and HATA.search(T)) or s < 40 and not h: continue
        if v in SK: continue  # नीचे
        if v in site:
            kaam = [i for i in kaam if i[:2] != "g/"]  # हरिरस और देवियांण के ये वीडियो bhajan.json से ही वहाँ लगते हैं
            if kaam: O.append([v, "", "", d, n, "", kaam, [], []])  # साइट पर पहले से: सिर्फ़ रचना से जोड़, बाकी सब bhajan.json से
            continue
        if not (kaam and (h or apna or not PARAI.search(T + " | " + c)) or apna and 75 <= s <= 14400 or v in JODO or v in EKM or v in KTR): continue
        Q = nz(TAG.sub(" ", t)); pk = [a for a, x in PRAKAR if x.search(Q)] or [a for a, x in PRAKAR2 if x.search(Q)] or [a for a, x in PRAKAR if x.search(T)] or [a for a, x in PRAKAR2 if x.search(T)]
        if not pk and c in VIVP:  # विवरण का वह हिस्सा जो इसी वीडियो का है (आगे चैनल का प्रचार होता है)
            y = nz(KAAT.split(TAG.sub(" ", vv))[0]); pk = [a for a, x in (("बात", "बातपो|कहानी|कथा|कहाणी"), ("गीत", "गायक|भजन"), ("छंद", "छंद|छन्द|स्तुति"), ("कविता", "रचयिता|रचना|कविता|कवीता")) if re.search(nz(x), y)]
        pk = [N["किस्म"][v]] if v in N["किस्म"] else pk; gu = bool(re.search("[\u0a80-\u0aff]{4}", t)) or not apna and any(GUJ(i) for i in kaam); pr = "गुजराती" if gu and not apna else pk[0] if pk else "गुजराती" if gu else CHP.get(c, "गीत"); kv, vs = list(dict.fromkeys(([JODO[v]] if isinstance(JODO.get(v), str) and JODO[v] else JODO.get(v) or []) + [k for k in kavi(T, c) if N["यह_कवि_नहीं"].get(v) != k]))[:3], list(dict.fromkeys([a for a, L in N["विषय_हाथ"].items() if v in L] + [a for a, x in VISHAY if x.search(nz(TAG.sub(" ", t))) and N["यह_विषय_नहीं"].get(v) != a]))[:3]; g = samuh(v, t, pr)
        if v in N["सिर्फ़_यह_कवि"]: kv = [N["सिर्फ़_यह_कवि"][v]]
        if not kaam and v not in RAKHO and not h:
            if n < (50 if g or any(k[:2] != "k:" for k in kv) else N["कम_से_कम_सुना"]) or c in SIRFP and not (g or pk or vs or len(kv) > (c in CHK)): continue  # जिन चैनलों पर और बातें भी होती हैं, वहाँ से सिर्फ़ पहचाने हुए
        who = kaun(v, t, c, vv); nm = N["साफ़_शीर्षक"].get(v) or saaf(t)
        if "#" in nm or len(re.findall("[\u0904-\u0939\u0a85-\u0ab9A-Za-z]", nm)) < 5: continue  # सिर्फ़ हैशटैग वाला शीर्षक
        O.append([v, nm, who, d, n, "माँ" if g else pr, kaam, kv, vs] + ([g] if g else []))
    for v, g in SK.items():  # माँ की वे कथाएँ जो चिरजाओं के वीडियो में पहले से हैं: कथा के पेज पर भी, गिनती और खोज में दोबारा नहीं
        if v in band.BAND: continue
        b = BV[v]; t, c, n, d, _, vv = V.get(v) or (b["शीर्षक"], nz(b.get("चैनल")), int(b.get("views") or 0), b.get("अवधि", ""), "", ""); T = nz(t)
        kaam = [i for i in dict.fromkeys(HV[v] + PM.get(v, []) + [i for i, x in NAAM if x.search(T)] + TM.get(v, []) + NM.get(v, [])) if i in HV[v] or (i, v) not in NJ and i not in BY and i[:2] != "g/"]
        O.append([v, N["साफ़_शीर्षक"].get(v) or saaf(t), kaun(v, t, c, vv), d, n, "माँ", kaam, [], [a for a, L in N["विषय_हाथ"].items() if v in L] or [a for a, x in VISHAY if x.search(T)][:2], g, 1])
    G = collections.Counter(); O.sort(key=lambda r: -r[4])
    for r in O:  # एक रचना पर ज़्यादा से ज़्यादा इतने (सबसे सुने हुए); बाकी "सुनिए" पेज पर रहते हैं
        r[6] = [i for i in r[6] if G[i] < N["एक_रचना_पर"] or r[0] in HK.get(i, ())]; G.update(r[6])
    return [r for r in O if r[6] or len(r) > 10 or r[1] and (V[r[0]][1] in CHA or r[0] in JODO or r[0] in EKM or r[0] in KTR)]
def katha(V, O):
    """data/maa-katha.json: माला = [माँ, जगह, कब, कथावाचक, [[दिन, वीडियो, अवधि]…], views] (जो दिन साइट पर नहीं चलता वह नहीं; दो से कम बचें तो माला नहीं), कतार = [माँ, नाम, बात, [वीडियो…]]"""
    ID = {r[0]: r[4] for r in O if r[1]}; M = []
    for s in MK["माला"]:
        D = [[d, v, V[v][3]] for d, v in s["दिन"] if v in V]
        if len(D) > 1: M.append([s["माँ"], s["जगह"], s["कब"], s["वक्ता"], D, sum(V[v][2] for _, v, _ in D)])
    return {"माला": sorted(M, key=lambda x: -x[5]), "कतार": [[k["माँ"], k["नाम"], k["बात"], sorted((v for v in k["v"] if v in ID), key=lambda v: -ID[v] if k.get("सुनी") else 0)] for k in MK["कतार"]]}
if __name__ == "__main__":
    O = banao(); (ROOT / "data/sahitya-video.json").write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in O) + "\n]\n", encoding="utf-8"); MO = katha(V_, O)
    (ROOT / "data/maa-katha.json").write_text('{"माला":[\n' + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in MO["माला"]) + '\n],\n"कतार":[\n' + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in MO["कतार"]) + "\n]}\n", encoding="utf-8")
    if len(sys.argv) > 2:
        x = sys.argv[2]; L = [r for r in O if x in (r[5], r[2]) or x in r[6] + r[7] + r[8] + r[9:]]; print(x, len(L))
        for r in L[:int(sys.argv[3]) if len(sys.argv) > 3 else 60]: print(r[0], r[3], r[4], "|", r[1][:96], "|", r[2][:24], "|", ",".join(r[6] + r[7] + r[8]))
    else:
        nay = [r for r in O if r[1]]; print("माँ", dict(collections.Counter(r[9] for r in O if len(r) > 9)), "| माला", len(MO["माला"]), sum(len(x[4]) for x in MO["माला"])); print("कुल", len(O), "नए", len(nay), "| प्रकार", dict(collections.Counter(r[5] for r in nay)))
        print("रचनाएँ", len({i for r in O for i in r[6] if not i.startswith("k/")}), "कोश", len({i for r in O for i in r[6] if i.startswith("k/")}), "| कवि", dict(collections.Counter(k for r in O for k in r[7]))); print("विषय", dict(collections.Counter(k for r in O for k in r[8])))
        print("सुनाने वाले", collections.Counter(r[2] for r in nay).most_common(45))
