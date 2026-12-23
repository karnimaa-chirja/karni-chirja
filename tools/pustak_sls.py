"""शक्ति लीला सागर (सोहनदान जी सिंहढायच, देशनोक) — विक्रम जी की Word फ़ाइल से साइट का डेटा.
python3 tools/pustak_sls.py <फ़ाइल.docx>             → सूची, पुराने कवियों की रचनाएँ, 65 में से मिलती चिरजाओं का पुस्तक वाला पाठ
python3 tools/pustak_sls.py <फ़ाइल.docx> --anumati   → साथ में पूरी पुस्तक data/sahitya/sohandan-ji/ में (कवि/परिवार की अनुमति के बाद ही!)
पाठ का एक भी अक्षर नहीं बदलता: हर पंक्ति सीधे Word से। पहचान (माँ, कवि) नीचे हाथ से, पढ़कर लिखी है।"""
import json, re, sys
from pathlib import Path
from docx import Document
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools"))
# Word में टूटे शब्द — सिर्फ़ विक्रम जी की पुष्टि से (23-12-2026)
SUDHAR = {"बीस ह थी सेवगरी बाहर मांकरणी मे हाई": "बीस हथी सेवग री बाहर मां करणी मेहाई", "कर नल तेरो काज तूं ही सार दी जिये": "करनल तेरो काज तूं ही सार दीजिये"}
def sudh(t):
    for a, b in SUDHAR.items(): t = t.replace(a, b)
    return t
P = [(p.style.name, sudh(p.text)) for p in Document(sys.argv[1]).paragraphs]; FULL = "--anumati" in sys.argv
def blk(a, b):
    """[(शैली, [पंक्तियाँ])] — खाली पंक्ति पर नया अंतरा"""
    out, cur = [], []
    def fl():
        if cur: out.append(("K", cur[:])); cur.clear()
    for s, t in P[a:b]:
        t = t.strip()
        if s == "Kavita":
            if t: cur.extend(x.strip() for x in t.split("\n") if x.strip())
            else: fl()
        else:
            fl()
            if t: out.append(({"Heading 1": "H1", "Heading 2": "H2", "Kavi": "V", "Gadya": "G"}.get(s, "N"), [t]))
    fl(); return out
H1 = [i for i, (s, t) in enumerate(P) if s == "Heading 1"]
def sec(i): return i, next((j for j in H1 if j > i), len(P))
CH = {}
for i in H1:
    m = re.match(r"(?:चिरजा|आरती)\s*-?\s*(\d+)", P[i][1].strip())
    if m: CH[int(m[1])] = sec(i)
assert sorted(CH) == list(range(1, 108)), sorted(set(range(1, 108)) - set(CH))
MAA = {"माताजी": "2 3 4 15 20 25 30 31 55 75 89 90 91 102", "आवड़": "7 8 9 19 23 33 60 65 71 99", "चाळकनेची": "46", "बिरवड़": "36", "इंद्र बाईसा": "39 40", "दुर्गा माँ": "49",
       "भैरवनाथ": "58 59 62 85", "राजल": "69", "सुवा": "87", "समंद माँ": "92", "सैणी": "95", "चंदू": "106"}
KAVI = {"अम्बादान जी": "5 66", "उदयदान जी सरवड़ी": "28 38", "मुकनदान जी किनिया": "35 64", "चेलदान जी": "63", "गोवरधन जी सोनी": "67", "सूरजमल जी रतनू, घोड़ारण": "68", "हिंगलाजदान जी": "69",
        "प्रभावती जी": "70", "मूलजी मोतीसर": "71", "आईदान जी": "72", "मुकनदान जी खिड़िया, भंवाल": "73", "मुरारदान जी": "74", "रामसिंह जी": "75 76 77 98", "किशोर जी भादा": "78",
        "ओम कंवर, पुत्री सोहनदान जी": "87 99 104 105", "रामलो जाचक": "96", "केसरीसिंह जी बारहठ": "97", "राजा मान": "103"}
VISHAY = {7: "तनोटराय", 8: "डूंगरराय", 9: "गिरवरराय", 10: "झगड़ू शाह की नाव", 11: "राव शेखा की कैद छुड़ाई", 13: "बाल-लीला", 14: "पिता को भात", 19: "गिरवरराय", 26: "कलेवा", 32: "झूला", 41: "ब्याव में बुलावा", 42: "करणी माँ का ब्याव",
          43: "सीख (विदाई)", 44: "साठीका में बधावा", 45: "पीहर लौटना", 46: "चालराय", 47: "मिलने के सुगन", 50: "जन्म समय", 51: "आँगन में रमना", 52: "जन्मभूमि", 53: "जन्मभूमि सुवाप", 56: "दशरथ मेघवाल", 57: "दशरथ मेघवाल", 58: "गोरा भैरव", 59: "काला भैरव",
          62: "दोनों भैरव", 65: "सांगियाजी", 66: "भोग", 71: "तेमड़ाराय", 76: "आरती", 82: "ओरण की बोरड़ियाँ", 85: "कोडाणे वाला भैरव", 86: "ब्याव में बुलावा", 93: "खेत रुखाली", 94: "मही बिलोना", 99: "डूंगरराय", 100: "आरती", 107: "चार जुग की आरती"}
inv = lambda d: {int(n): k for k, v in d.items() for n in v.split()}
MAA_, KAVI_ = inv(MAA), inv(KAVI)
khula = {97, 103}  # कवि का स्वर्गवास 60 साल से पहले: केसरीसिंह जी (1941); राजा मान (रियासत काल)
clean = lambda t: re.sub(r"\s+", " ", re.sub(r"[॥।|]+\s*(टेर|टरे)?\s*\.?\s*[॥।|]*|^“|”$|[.…]{2,}|[;,]\s*$", " ", t)).strip(" .,;-")
def tek(n):
    k = [x for s, x in blk(*CH[n]) if s == "K"]
    g = next((x for x in k if any(re.search("टेर|टरे", l) for l in x)), k[0]); t = clean(g[0])
    if len(t) < 14 and len(g) > 1: t = clean(g[0] + " " + g[1])
    return t
TEK = {n: tek(n) for n in CH}
TEK.update({11: "धवली हुय धाई, शेखो ले आई माँ मुलतान सूं", 31: "हम चारणों की ओर माँ, जगदम्ब तेरा ध्यान है", 105: "करनादे थाने आणो पड़सीजी", 80: "मुरधर धरती मायने अम्बा आय धर्‌यो अवतारजी", 30: "हे मैया तेरी महिमा अपरम्पार", 2: "अम्बेजी रो वेद विमल जस गावे", 38: "जी ओ करनल मां झगड़ू कूके भारी", 44: "श्री करनल मां ने कोड सूं बीठू साठीक बधावे",
            45: "रिधू सासरिये सूं आई, मेहा घर बंटे बधाई", 57: "करनल कद आवे, दशरथ दुःख पावे दरशण कारणे", 99: "आज म्हारी लाज राख डूंगर राय", 103: "बीस हथी सेवग री बाहर मां करणी मेहाई", 104: "करनल तेरो काज तूं ही सार दीजिये", 76: "श्री जगदम्ब की व्है आरती देशाण धाम में", 70: "अम्बे म्हारे करनादे कद आसी", 72: "करनल मेरी बेर क्यों अबेर हो रही"})
def stz(n):
    """चिरजा का पाठ साइट के ढाँचे में (टेर/दोहा/अंतरा)"""
    hd = re.sub(r"^(?:चिरजा|आरती)\s*-?\s*\d+\s*", "", P[CH[n][0]][1].strip()).strip(); out, h = [], [hd] if hd else []
    for s, x in blk(*CH[n])[1:]:
        if s == "K":
            out.append({"k": "अंतरा", **({"h": h} if h else {}), "l": x}); h = []
        elif x[0] != "० ० ०": h.append(x[0])
    assert not h, n
    # टेर: "॥ टेर ॥" निशान वाला पहला भाग (बीच में "टेर सुणी" जैसा शब्द नहीं); निशान न हो तो बिना अंक वाला पहला भाग
    MK, NU = re.compile(r"[॥।|]\s*\.?\s*(?:टेर|टरे)|(?:टेर|टरे)\s*[॥।|.]"), re.compile(r"[॥।|]\s*[०-९\d]+\s*[॥।|]")
    t = next((s for s in out if any(MK.search(l) for l in s["l"])), None)
    if not t and n not in (38, 96):  # 38, 96: गीत, टेर नहीं
        t = out[0]
        if any(NU.search(l) for l in t["l"]): out.insert(1, {"k": "अंतरा", "l": t["l"][1:]}); t["l"] = t["l"][:1]
    if t: t["k"] = "टेर"
    return out
# 65 में से वही चिरजा: साइट-नंबर → पुस्तक-नंबर (पढ़कर मिलाया)
ROOP = {6: 72, 8: 8, 9: 6, 40: 98, 44: 9, 47: 51, 49: 48}
O = R / "data/pustak"; O.mkdir(exist_ok=True)
json.dump({"टिप्पणी": "विक्रम जी (23-12-2026): पुस्तक वाला पाठ मुख्य, पहले वाला पाठ दूसरे रूप में। data/chirja.json वैसी ही है।", "जुड़वाँ": {"56": 44, "44": 56},
           "पाठ": {str(a): {"पुस्तक": b, "कवि": KAVI_.get(b, "सोहनदान जी सिंहढायच"), "s": stz(b)} for a, b in ROOP.items()}}, open(O / "roop.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# v53: बाकी चिरजाएँ 66 से आगे, नंबर स्थायी (एक बार मिला नंबर दोबारा चलाने पर वही)
NAAM = "शक्ति लीला सागर"; CF = R / "data/chirja.json"; DD = json.load(open(CF, encoding="utf-8"))
NO = {c["पुस्तक"][1]: c["n"] for c in DD if (c.get("पुस्तक") or [0])[0] == NAAM}; DD = [c for c in DD if c["n"] not in NO.values()]
nx = max([c["n"] for c in DD] + list(NO.values())) + 1
for k in sorted(CH):
    if k in ROOP.values(): continue
    if k not in NO: NO[k] = nx; nx += 1
    DD.append({"n": NO[k], "t": TEK[k], "tags": [MAA_.get(k, "करणी")], "s": stz(k), "पुस्तक": [NAAM, k], "कवि": KAVI_.get(k, "सोहनदान जी सिंहढायच")})
DD.sort(key=lambda c: c["n"]); assert [c["n"] for c in DD] == list(range(1, len(DD) + 1))
SITE_N = {**{b: a for a, b in ROOP.items()}, **NO}
# वीडियो: साइट के वीडियो में से जिनके शीर्षक में यही टेर हो
from chirja_milan import norm, STOP
BJ = json.load(open(R / "data/bhajan.json", encoding="utf-8")); BH = BJ["भजन"]
YID = lambda u: re.search(r"([\w-]{11})(?:[?&#]|$)", u)[1]
W = {n: [x for x in dict.fromkeys(norm(TEK[n])) if x not in STOP] for n in CH}
VID = {}; NAYA = []
NAHI = lambda n, t: n == 100 or (n == 17 and "ऊडिके" in t) or (n == 12 and "इच्छा करणी" in t)  # पढ़कर हटाए: दूसरी रचनाएँ
for b in BH:
    if b.get("चिरजा") in NO.values():
        VID.setdefault(next(k for k, v in NO.items() if v == b["चिरजा"]), []).append(YID(b["यूट्यूब"])); continue
    if b.get("चिरजा") and not b.get("शायद"): 
        for a, k in ROOP.items():
            if b["चिरजा"] == a: VID.setdefault(k, []).append(YID(b["यूट्यूब"]))
        continue
    ws = set(norm((b.get("शीर्षक") or "") + " " + (b.get("रचना") or ""))); best = (0, 0, 0)
    for n, w in W.items():
        h = sum(x in ws for x in w)
        if h >= 3 and h / len(w) >= .8 and (h, h / len(w)) > best[:2]: best = (h, h / len(w), n)
    if best[2] and not NAHI(best[2], b.get("शीर्षक") or ""): VID.setdefault(best[2], []).append(YID(b["यूट्यूब"])); NAYA.append((b, best[2]))
json.dump([{"n": n, "टेर": TEK[n], "माँ": MAA_.get(n, "करणी"), "कवि": KAVI_.get(n, "सोहनदान जी सिंहढायच"), **({"विषय": VISHAY[n]} if n in VISHAY else {}),
            "साइट": SITE_N[n], "वीडियो": VID.get(n, [])} for n in sorted(CH)],
          open(O / "shakti-leela-sagar.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
# साहित्य-ग्रंथ (पुराने साहित्य वाले ढाँचे में)
run = lambda l: [{"sup": False, "t": l}]
def chh(kind, no, L, **x): return {"प्रकार": kind, "संख्या": no, "मूल_पाठ": [run(l) for l in L], **x}
def granth(path, d, khand):
    f = R / "data/sahitya" / path; f.mkdir(parents=True, exist_ok=True)
    json.dump({"id": f.name, **d, "खंड": khand}, open(f / f"{f.name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def sant(i, **d):
    f = R / "data/sahitya" / i; f.mkdir(parents=True, exist_ok=True); json.dump(d, open(f / "sant.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def numbered(a, b, name=None):
    """H2 के नाम से छंद-प्रकार; हर अंतरा एक छंद"""
    out, kind, c, sub = [], name or "छंद", {}, None
    for s, x in blk(a, b):
        if s in ("H2",): kind = re.sub(r"[‘’'“”]", "", x[0]).strip()
        elif s == "K": c[kind] = c.get(kind, 0) + 1; out.append(chh(kind, c[kind], x))
    return out
def one(kind, no, n): return chh(kind, no, [l for s, x in blk(*CH[n]) if s == "K" for l in x])
find = lambda t: sec(next(i for i in H1 if t in P[i][1]))
SRC = "‘शक्ति लीला सागर’ पुस्तक (देशनोक) के पाठ से"
granth("chand-bardai/bhagwati-stuti", {"शीर्षक": "नमस्ते भवानी", "उपशीर्षक": "ज्वालामुखी स्तुति · भगवती स्तुति (नमश्चण्डिकायै) · " + SRC, "रचयिता": "महाकवि चंद बरदाई", "विषय_संत": ["चंद बरदाई"], "भाषा": ["डिंगल-पिंगल"], "छंद": "दोहा, भुजंगप्रयात"},
       [{"प्रकार": "मूल ग्रंथ", "शीर्षक": "भगवती स्तुति", "सामग्री": numbered(*find("नमश्चण्डिकायै"))}])
sant("chand-bardai", **{"नाम": "महाकवि चंद बरदाई", "परिचय": "महाराजा पृथ्वीराज चौहान के राजकवि और माँ भगवती के भक्त। यहाँ उनकी भगवती-स्तुति “नमस्ते भवानी” है।", "क्रम": ["bhagwati-stuti"]})
granth("kesari-singh-ji/jai-bhawani-ambike", {"शीर्षक": "जय जय भवानी अम्बिके", "उपशीर्षक": SRC, "रचयिता": "ठाकुर केसरीसिंह जी बारहठ", "विषय_संत": ["केसरीसिंह जी"], "भाषा": ["हिन्दी"], "रचना_प्रकार": "चिरजा"},
       [{"प्रकार": "मूल ग्रंथ", "शीर्षक": "चिरजा", "सामग्री": [one("चिरजा", 1, 97)]}])
sant("kesari-singh-ji", **{"नाम": "ठाकुर केसरीसिंह जी बारहठ", "परिचय": "शाहपुरा के चारण कवि और स्वतंत्रता सेनानी। यहाँ उनकी करणी माँ की चिरजा है।", "क्रम": ["jai-bhawani-ambike"]})
granth("raja-man/bees-hathi", {"शीर्षक": "बीस हथी सेवग री बाहर", "उपशीर्षक": SRC, "रचयिता": "राजा मान", "विषय_संत": ["राजा मान"], "भाषा": ["राजस्थानी"], "रचना_प्रकार": "चिरजा"},
       [{"प्रकार": "मूल ग्रंथ", "शीर्षक": "चिरजा", "सामग्री": [one("चिरजा", 1, 103)]}])
sant("raja-man", **{"नाम": "राजा मान", "परिचय": "पुस्तक की सूची में यह चिरजा “राजा मान रचित” लिखी है।", "क्रम": ["bees-hathi"]})
if FULL:
    import shutil
    S = "sohandan-ji"; ME = "सोहनदान जी सिंहढायच, देशनोक"; B = {"रचयिता": ME, "विषय_संत": ["सोहनदान जी"], "भाषा": ["राजस्थानी"]}
    gad = lambda L: [{"प्रकार": "गद्य" if s in "GN" else "शीर्षक", "पाठ": run(x[0])} for s, x in L if s in ("G", "N", "H2")]
    for i, t, k, a in (("aavad-chalisa", "श्री आवड़ चालीसा", "चौपाई", "श्री आवड़ चालीसा"), ("karni-chalisa", "श्री करणी चालीसा", "चौपाई", "श्री करणी चालीसा")):
        x, y = find(a); y = next((j for j in range(x, y) if P[j][0] == "Gadya"), y); granth(f"{S}/{i}", {"शीर्षक": t, **B}, [{"प्रकार": "मूल ग्रंथ", "शीर्षक": t, "सामग्री": numbered(x, y)}])
    a, b = find("संक्षिप्त चरित्र"); granth(f"{S}/karni-charitra", {"शीर्षक": "श्री करणी माता का संक्षिप्त चरित्र", "रचना_प्रकार": "जीवन-चरित्र", **B}, [{"प्रकार": "गद्य", "शीर्षक": "संक्षिप्त चरित्र", "सामग्री": gad(blk(a + 1, b - 2))}])
    p = {"जय मां सुरसती": "सरस्वती वंदना", "करणी वन्दना": "करणी वंदना", "करुणा पुकार": "करुणा पुकार", "वीनती": "वीनती", "गिरवरराय रो गीत": "गिरवरराय रो गीत", "गीत श्री गोरा भैरव रो": "गोरा भैरव रो गीत"}
    kh = [{"प्रकार": "मूल ग्रंथ", "शीर्षक": "गणेश वंदना", "सामग्री": numbered(*find("शक्ति गुणश"))}] + [{"प्रकार": "मूल ग्रंथ", "शीर्षक": v, "सामग्री": numbered(*find(k), v)} for k, v in p.items()]
    pr = [i for i in H1 if P[i][1].strip() == "प्रवाड़ा"]; do = next(i for i in H1 if P[i][1].strip() == "दोहा" and i > 4000)
    kh.insert(4, {"प्रकार": "मूल ग्रंथ", "शीर्षक": "प्रवाड़ा सोरठा", "सामग्री": numbered(*sec(pr[0]))}); kh.append({"प्रकार": "मूल ग्रंथ", "शीर्षक": "करणी शक्ति गुण शतक", "सामग्री": numbered(*sec(do), "दोहा")})
    granth(f"{S}/shakti-gun-shatak", {"शीर्षक": "शक्ति गुण शतक", "उपशीर्षक": "वंदना, प्रवाड़ा और 128 दोहे", **B}, kh)
    sant(S, **{"नाम": "सोहनदान जी सिंहढायच", "परिचय": "रातड़िया मूल के चारण कवि, सेवानिवृत्त अध्यापक, देशनोक। करणी माँ के अनन्य भक्त और ‘शक्ति लीला सागर’ के रचनाकार।", "क्रम": ["shakti-gun-shatak", "karni-chalisa", "aavad-chalisa", "karni-charitra"]})
if FULL:
    for b, k in NAYA:
        if k in NO: b["चिरजा"] = NO[k]; b.pop("शायद", None)
    CF.write_text(json.dumps(DD, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (R / "data/bhajan.json").write_text(json.dumps(BJ, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(CH), "चिरजाएँ;", sum(map(len, VID.values())), "वीडियो,", len(VID), "चिरजाओं पर")
for n in sorted(CH): print(n, TEK[n], "|", MAA_.get(n, "करणी"), "|", KAVI_.get(n, "सो"), "|", len(VID.get(n, [])))
