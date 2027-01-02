#!/usr/bin/env python3
"""नक्शाघर (v206): कौन-सी रचना किस स्कैन के किस पन्ने पर है. Perplexity की सारी पारियों से एक ही स्थायी नक्शा, हमारे कवि कोश और साइट के पाठ से जुड़ा हुआ.
  python3 tools/nakshaghar.py bana              → पारियों की CSV से data/gherav/nakshaghar.json और docs/NAKSHAGHAR.md (हर नई पारी के बाद; pari.py lo ख़ुद चलाता है)
  python3 tools/nakshaghar.py haal              → कितने ग्रंथ, पन्ने, गीत; क्या पढ़ने को तैयार
  python3 tools/nakshaghar.py jaanch            → हिसाब की जाँच: चित्र-नंबर और छपा नंबर, बीच के छेद, छंद का क्रम, लिंक
  python3 tools/nakshaghar.py kram              → पहले क्या पढ़ें (साइट पर नहीं, पूरा खुला, छोटा, अधिकार साफ़: पहले)
  python3 tools/nakshaghar.py kavi <नाम>        → उस कवि का जो कुछ मिला: ग्रंथ, गीत, पन्ना, साइट पर है या नहीं
  python3 tools/nakshaghar.py kist <ग्रंथ की चाबी> [पन्ने=20] → पढ़ने की अगली किस्त का पूरा संदेश (docs/dingal-granth/pari/kist/); पाठ पहले, अर्थ बाद में
  python3 tools/nakshaghar.py diya <किस्त> "<किस खाते को>" · aayi <किस्त> "<क्या मिला>"
  python3 tools/nakshaghar.py excel <फ़ाइल.xlsx> → वही नक्शा Excel में (पोथीघर और विक्रम जी के लिए)
हाथ का फ़ैसला, सुधार और किस्तों की बही: data/gherav/nakshaghar-hath.json. nakshaghar.json हाथ से नहीं."""
import difflib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import pari
F = R / "data/gherav/nakshaghar.json"; H = R / "data/gherav/nakshaghar-hath.json"; MD = R / "docs/NAKSHAGHAR.md"; KD = R / "docs/dingal-granth/pari/kist"
PEHLI = 12  # नक्शे वाली पारियाँ यहीं से
SH = {"मीसण": "mishran", "मिश्रण": "mishran", "महड़ू": "mehdu", "महडू": "mehdu", "मेहड़ू": "mehdu", "मेहडू": "mehdu", "आशिया": "asiya", "आसिया": "asiya", "खड़िया": "khidiya", "खिड़िया": "khidiya", "खिडिया": "khidiya", "संढायच": "sindhayach", "सिंढायच": "sindhayach", "दधिवाड़िया": "dadhwadiya", "दधवाड़िया": "dadhwadiya", "आढा": "adha", "आढ़ा": "adha", "बीठू": "bithu", "वीठू": "bithu", "लाळस": "lalas", "लालस": "lalas", "रत्नू": "ratnu", "रतनू": "ratnu", "सांदू": "sandu", "गाडण": "gadan", "बारहठ": "barhath", "कविया": "kaviya", "महियारिया": "mahiyariya", "बोगसा": "bogsa", "वणसूर": "vansur", "देथा": "detha", "सौदा": "saudaa", "सामौर": "samaur", "पाल्हावत": "palhawat", "देवल": "dewal"}
vy = pari.vyanjan
def hath(): return json.loads(H.read_text(encoding="utf-8")) if H.exists() else {"_": "हाथ के फ़ैसले: सुधार {id: {खाना: मान, 'क्यों'}}, नहीं_मिलान {id: [साइट का पाठ]}, पन्ना_देखा {स्कैन: [[चित्र, बात]]}, किस्त {नाम: …}", "सुधार": {}, "नहीं_मिलान": {}, "पन्ना_देखा": {}, "किस्त": {}}
def hath_rakho(D): H.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
def panne(t):
    """'n45-n46 = छपे 6-7' → (45, 46, 6, 7); छपा नंबर न हो तो None"""
    t = re.sub(r"^k\d+ ", "", t or "")
    N = lambda m: (lambda a, b, c, d: (a, max(a, b or a), c, d or c))(*(int(x) if x else None for x in m.groups()))
    if m := re.match(r"\s*(?:चित्र )?n(\d+)(?:\s*[-–]\s*n?(\d+))? ?(?:[;,]\s*छप[ेा] (?:पृ\. ?)?|\(छप[ेा] (?:पृ\. ?)?)([0-9]+)(?:\s*[-–]\s*([0-9]+))?(?!/)", t):  # v215: "n71 (छपा 59) से n72", "चित्र n17; छपा पृ. 17-18"
        a, b, c, d = N(m); e = re.match(r"[^;]*?\) से n(\d+)", t); return a, int(e[1]) if e else b, c, d
    if m := re.match(r"[^;]*?(?:; )?[^;]*?छप[ेा] पृ\. ?(\d+)(?:\s*[-–]\s*(\d+))?\s*=\s*चित्र n(\d+)(?:\s*[-–]\s*n?(\d+))?", t): a, b, c, d = N(m); return c, d or c, a, b if m[2] else a  # "मूल पाठ छपा पृ. 17-44 = चित्र n14-n41"
    if m := re.search(r"चित्र n(\d+)(?:\s*[-–]\s*n?(\d+))?(?:\s*=\s*छप[ेा] (?:पृ\. ?)?(\d+)(?:\s*[-–]\s*(\d+))?)?", t) if re.match(r"\s*(?:भाषा:|मूल[ +]|मूलपाठ|प्रथम प्रकरण|चित्र n)", t) else None: return N(m)  # "भाषा: …; मूल+टीका चित्र n141 से"
    if m := re.match(r"\s*पत्र (\d+)(?:\s*[-–]\s*(\d+))?(?:.*?छपा पन्ना (\d+)(?:\s*[-–]\s*(\d+))?)?", t): a, b, c, d = (int(x) if x else None for x in m.groups()); return a, b or a, c, d or c  # v214: "पत्र 43, छपा पन्ना 21"
    if m := re.match(r"\s*(?:छप[ेा] )?(?:पृ\.?|पन्ना|छप[ेा]) ?(\d+)(?:\s*[-–]\s*(\d+))?\s*=\s*(?:चित्र )?n(\d+)(?:\s*[-–]\s*n?(\d+))?", t): c, d, a, b = (int(x) if x else None for x in m.groups()); return a, b or a, c, d or c  # "पृ. 1 = n37"
    if m := re.match(r"\s*छप[ेा] पृ\. ?(\d+)(?:\s*[-–]\s*(\d+))?\s*[,;]\s*चित्र n(\d+)(?:\s*[-–]\s*n?(\d+))?", t): c, d, a, b = (int(x) if x else None for x in m.groups()); return a, b or a, c, d or c  # "छपा पृ. 389, चित्र n449"
    t = re.sub(r"^\s*(\d{6}): ", "", t); t = re.sub(r"^(\s*n\d+) से \(छपा (\d+)\)", r"\1 से = छपे \2", t)
    t = re.sub(r"=\s*खंड \d+,?\s*(?=छप)", "= ", t)  # "n53 = खंड 1 छपे 31"
    m = re.match(r"\s*n(\d+)(?:\s*[-–]\s*n?(\d+))?(?: से)?\s*(?:=\s*(?:छप[ेा]\s*)?[~\[]*(\d+)\]?(?:\s*[-–]\s*[~\[]*(\d+))?)?", t)
    if not m: return None
    a, b, c, d = (int(x) if x else None for x in m.groups()); return a, b or a, c, d or c
def kism(r):
    k, g = r["किस्म"], r["रचना_या_ग्रंथ"]
    if r["पक्का_या_शायद"].startswith("नहीं मिल") or not r["सीधा_लिंक"].startswith("http"): return "नहीं"
    if "गीत संग्रह भाग" in g or "राजस्थानी गीत भाग" in g: return "गीत"
    if re.search("भूमिका|अध्ययन|^लेख", k): return "भूमिका"
    if "सूची" in k: return "सूची"
    if "परिशिष्ट" in k: return "परिशिष्ट"
    if re.search("दूसरी प्रति|हस्तप्रति|पोथी", k) or "मेटाडेटा" in r["पन्ने"]: return "प्रति"
    return "मूल"
def adhikar(t):
    """जो लिखा है उसी से, बिना अंदाज़े: टीका शब्दशः ली जा सकती है या नहीं यह यहाँ तय नहीं होता, सिर्फ़ इशारा"""
    if re.search("अधिकार में|संपादक देवल जीवित", t): return "अधिकार में"
    if re.search("1956 \\(1899|सं. 1954|वि.सं. 1954|1906", t): return "बहुत पुरानी छपाई"
    return "मूल पुराना; संपादक की टीका अपने शब्दों में"


def jati(r):
    """v216: शाखा के खाने में जो लिखा है उसी से, अंदाज़ा नहीं"""
    t = r.get("शाखा") or ""
    return "शायद नहीं" if "शायद चारण नहीं" in t else "नहीं" if "चारण नहीं" in t else "पता नहीं" if re.match("पता नहीं|नहीं मिल|—|$", t.strip()) else "शायद" if "शायद" in t + r["पक्का_या_शायद"] else "हाँ"


# ---------- साइट और कवि कोश से मिलान ----------
def panktiyan():
    """साइट की हर पंक्ति के व्यंजन: [(व्यंजन, पाठ का पता)]"""
    O = []
    def chalo(x, u):
        if isinstance(x, str):
            for l in re.split(r"<br ?/?>|\n|[,|॥।]", re.sub(r"</?[bi]>", "", x)):
                if len(k := vy(l)) >= 9: O.append((k, u))
        elif isinstance(x, list): [chalo(y, u) for y in x]
        elif isinstance(x, dict): [chalo(y, u) for k, y in x.items() if k not in ("पुस्तक", "परिचय", "घेराव")]
    for g in ("data/sangrah/rachna/*/*.json", "data/kosh/paath/*.json"):
        for f in R.glob(g): chalo(json.loads(f.read_text(encoding="utf-8")), str(f.relative_to(R / "data"))[:-5])
    return O
class Milan:
    """पहली पंक्ति से मिलान, वर्तनी के फ़र्क़ के साथ: तीन-तीन व्यंजन की चाबी, फिर पूरा मिलान (80% से ऊपर)"""
    def __init__(s, L):
        s.L = L; s.I = defaultdict(set)
        for i, (k, _) in enumerate(L):
            for j in range(len(k) - 3): s.I[k[j:j + 4]].add(i)
    def dhoondo(s, pankti):
        k = max((vy(x) for x in re.split(r"[,|;]|\{[^}]*\}", pankti or "")), key=len, default="")
        if len(k) < 9: return {}
        C = Counter(i for j in range(len(k) - 3) for i in s.I.get(k[j:j + 4], ())); o = {}
        for i, n in C.most_common(40):
            if n < 2: break
            a, u = s.L[i]; q = max(difflib.SequenceMatcher(None, k, a, False).ratio(), difflib.SequenceMatcher(None, k, a[:len(k)], False).ratio() if len(a) > len(k) else 0)
            if q >= (.8 if len(k) >= 12 else .9): o[u] = max(o.get(u, 0), round(q, 2))
        return o
def kavi_suchi(): return json.loads((R / "data/kavi-kosh/kavi.json").read_text(encoding="utf-8"))["कवि"]
def kavi_jodo(naam, KV):
    """(नंबर, पक्का): नाम और शाखा दोनों मिलें और ऐसा एक ही कवि हो. एक से ज़्यादा हों तो सब नंबर, फ़ैसला हाथ से"""
    n = re.sub(r"\(.*?\)|कविराजा?|ठाकुर|ठा० ?|कवि |स्वामी|महाकवि|जी\b", " ", naam or ""); s = {v for k, v in SH.items() if k in n}
    ek = re.sub("|".join(SH), " ", n).split(",")[0].split(); k = vy(ek[0]) if ek else ""
    if len(k) < 2 or not s: return []
    kat = lambda t: re.sub("(द?ान|दस|ज)$", "", t)
    M = [x["n"] for x in KV if (x.get("शाखा") in s or x.get("शाखा") == "saudaa" and "barhath" in s) and (vy(x["नाम"].split()[0]) == k or len(k) > 2 and kat(vy(x["नाम"].split()[0])) == kat(k))]; return M


# ---------- बनाना ----------
def bana():
    D = hath(); A = {i: {**r, **{k: v for k, v in D["सुधार"].get(i, {}).items() if k != "क्यों"}} for i, r in pari.sab().items() if int(i.split(".")[0]) >= PEHLI}; A = dict(sorted(A.items(), key=lambda x: [int(y) for y in x[0].split(".")])); KV = kavi_suchi(); M = Milan(panktiyan()); G, GT, NA, DS, PK = {}, [], [], [], defaultdict(list); PH, SM = [], []
    for i, r in A.items():
        if i in D.get("बदला", {}): continue  # v215: बाद की पारी ने यही चीज़ बेहतर दी
        if r["काम_नंबर"] in pari.PEHCHAN:  # v216: कवि की पहचान उसी के गीत से जुड़ती है, संपादक का जीवन-काल अलग सूची में
            (PH if r["काम_नंबर"] == "37.7" else SM).append((i, r)); continue
        if re.search("पहले मिल चुके अंक|^साइट-स्थिति", r["रचना_या_ग्रंथ"]): continue  # v217
        if r["काम_नंबर"] in pari.POTHI + ("35.46", "35.48"): continue  # v214: सूचीपत्र, रिकॉर्डिंग और संस्थाएँ पारी की बही में; यहाँ सिर्फ़ छपे पन्ने
        k = "नहीं" if int(i.split(".")[0]) >= 31 and "उल्लेख" in r["पक्का_या_शायद"] + r["कितना_खुलता_है"][:7] else kism(r); s, _ = pari.pata(r["सीधा_लिंक"]); p = panne(r["पन्ने"]); nm = [x.strip() for x in re.split(r" › | — ", r["रचना_या_ग्रंथ"])]
        if len(nm) > 1 and re.search(r"वीर-गीत भाग 1$|^डिंगल गीत$|^કાગવાણી ભાગ \d$|^ऊमर-काव्य$|^उद्धरण \(", nm[-1]): nm = [nm[-1], *nm[:-1]]  # v214: नाम उलटे क्रम में लिखा हो (गीत — संग्रह)
        if s is None and k != "नहीं" and int(i.split(".")[0]) >= 31:  # v215: archive.org से बाहर की प्रति (jainqq, अंजस …): नक्शे में नहीं, अलग सूची में; साइट पर इनका लिंक नहीं जाता
            DS.append({"id": i, "नाम": r["रचना_या_ग्रंथ"][:140], "कवि": r["कवि_या_लेखक"], "कहाँ": r["सीधा_लिंक"], "पन्ने": r["पन्ने"], "नोट": r["नोट"]}); continue
        if len(nm) > 1 and nm[1].startswith("पुस्तक: "): nm = nm[:1]  # v215: "रचना — पुस्तक: …"
        t = r["पहली_पंक्ति_जैसी_छपी"].strip(" —"); t = "" if t.startswith("(खंड") else t
        if k == "नहीं": NA.append({"id": i, "नाम": r["रचना_या_ग्रंथ"][:120], "कवि": r["कवि_या_लेखक"], "देखा": r["कैसे_जाँचा"], "नोट": r["नोट"]}); continue
        m = {u: q for u, q in M.dhoondo(t).items() if u not in D["नहीं_मिलान"].get(i, [])} if t else {}
        x = {"id": i, "नाम": " › ".join(nm[1:]) or nm[0], "किस्म": k, **({"n": p[:2], "छपा": p[2:]} if p else {}), **({"पंक्ति": t} if t else {}), **({"नोट": r["नोट"]} if r["नोट"] and k != "गीत" else {}), **({"शायद": 1} if "शायद" in r["पक्का_या_शायद"] else {}), **({"साइट": m} if m else {})}
        hg = D.get("ग्रंथ", {}).get(s, {})  # v212: नाम, कवि और "गीत" (संग्रह है, हर टुकड़ा एक गीत) हाथ से
        if (hg.get("गीत") or r["काम_नंबर"] == "39.17") and k == "मूल" and t and p and not re.match("कई|—|पता नहीं", r["कवि_या_लेखक"]): k = "गीत"
        g = G.setdefault(s, {"ग्रंथ": hg.get("नाम", nm[0]), "कवि": hg["कवि"] if "कवि" in hg else r["कवि_या_लेखक"] if k != "गीत" else "अनेक कवि", "छापा": r["संपादक_प्रकाशक_साल"], "अधिकार": adhikar(r["अधिकार"] + r["संपादक_प्रकाशक_साल"]), "अधिकार_लिखा": r["अधिकार"], "टुकड़े": []})
        if k == "गीत" and int(i.split(".")[0]) >= 41:
            x["नाम"] = re.sub(rf"^{re.escape(g['ग्रंथ'])}[:, ]*", "", r["रचना_या_ग्रंथ"])
            if p and t:  # v215: एक ही पन्ने की वही पहली पंक्ति पिछली पारी में आ चुकी हो तो दोबारा नहीं जुड़ती
                q = vy(t.split(",")[0])[:14]; h = next((y for n in (p[0] - 1, p[0], p[0] + 1) for y in PK[s, n] if len(q) >= 6 and difflib.SequenceMatcher(None, q, vy(y.get("पंक्ति", "").split(",")[0])[:14], False).ratio() > .8), None)
                if h: h.setdefault("फिर", []).append(i); continue
        if k == "गीत":
            x.setdefault("छपा", [None, None]); x["कवि"] = r["कवि_या_लेखक"]; x["चारण"] = jati(r); x["नायक"] = (re.search("नायक: (.*)", r["किस्म"]) or [0, ""])[1]; kn = kavi_jodo(r["कवि_या_लेखक"], KV); x["kn"] = kn
            if not kn: x.pop("kn")
            x["स्कैन"] = s; GT.append(x); PK[s, p[0] if p else None].append(x); g["टुकड़े"].append(i)
        else:
            if r["कवि_या_लेखक"] != g["कवि"]: x["कवि"] = r["कवि_या_लेखक"]
            g["टुकड़े"].append(x)
    for i, r in PH:  # "गीत कहाँ: …/details/<स्कैन>/page/n<चित्र>"
        if r["पक्का_या_शायद"].startswith("नहीं मिल"): continue
        s, n = pari.pata(r["नोट"].split("गीत कहाँ:")[-1]); k = vy(r["कवि_या_लेखक"])[:6]
        for x in GT:
            if x["स्कैन"] == s and x.get("n") and x["n"][0] <= (n or -1) <= x["n"][1] and vy(x["कवि"])[:3] == k[:3]: x["चारण"] = jati(r); x["पहचान"] = [i, r["शाखा"], r["कैसे_जाँचा"][:160]]
    # एक ही गीत दो किताबों में: पाठ-भेद का मौक़ा
    L = [(vy(x.get("पंक्ति", "").split(",")[0]), x) for x in GT]
    for a, (k, x) in enumerate(L):
        for q, y in L[a + 1:]:
            if min(len(k), len(q)) >= 9 and difflib.SequenceMatcher(None, k, q, False).quick_ratio() > .84 and difflib.SequenceMatcher(None, k, q, False).ratio() > .84: x.setdefault("जोड़ीदार", []).append(y["id"]); y.setdefault("जोड़ीदार", []).append(x["id"])
    for s, g in G.items():
        T = sorted((x for x in g["टुकड़े"] if isinstance(x, dict) and x.get("n")), key=lambda x: x["n"])
        for a, b in zip(T, T[1:]):  # "n665 से": अंत नहीं लिखा, अगला टुकड़ा जहाँ शुरू वहीं तक
            if re.search(r"^n\d+ से|^छप[ेा] पृ\. ?\d+[,;] चित्र n\d+", A[a["id"]]["पन्ने"]) and b["n"][0] >= a["n"][1]: a["n"] = [a["n"][0], b["n"][0]]
        mo = [x for x in g["टुकड़े"] if isinstance(x, dict) and x["किस्म"] == "मूल" and "n" in x]; g["मूल_पन्ने"] = len({n for x in mo for n in range(x["n"][0], x["n"][1] + 1)})
        if kn := kavi_jodo(g["कवि"], KV): g["kn"] = kn
    O = {"_": "tools/nakshaghar.py bana से बनता है; हाथ से नहीं. n = archive.org का चित्र-नंबर, छपा = किताब पर छपा पन्ना", "ग्रंथ": G, "गीत": GT, "नहीं_मिले": NA, "दूसरी_साइट": DS, "संपादक": [{"id": i, "नाम": r["कवि_या_लेखक"], "काल": r["काल"], "पक्का": r["पक्का_या_शायद"], "कहाँ": r["सीधा_लिंक"], "नोट": r["नोट"]} for i, r in SM], "पहचान_बाकी": [{"id": i, "कवि": r["कवि_या_लेखक"], "गीत": r["रचना_या_ग्रंथ"], "देखा": r["नोट"]} for i, r in PH if r["पक्का_या_शायद"].startswith("नहीं मिल")]}
    F.write_text(json.dumps(O, ensure_ascii=False, separators=(",", ":")).replace('{"id"', '\n{"id"').replace('"टुकड़े":[', '"टुकड़े":[\n') + "\n", encoding="utf-8"); md(O); print(f"✓ {len(G)} स्कैन, {len(GT)} गीत, {sum(g['मूल_पन्ने'] for g in G.values())} पन्ने मूल पाठ के"); return O
def lo_(): return json.loads(F.read_text(encoding="utf-8"))


# ---------- जाँच ----------
def chhand(t):
    m = re.match(r"(?:.*?\b)?छंद (\d+)(?: (?:का|के) (?:अंश|शेष) से)?(?: ?(?:-|से) ?(\d+))?", t or ""); return (int(m[1]), int(m[2]) if m[2] else None) if m else None
def dosh(O):
    E = []; A = pari.sab(); MAANA = "ग़ायब|फ़र्क|ऑफ़सेट|खिसक|उलट|दोहरा|विषम|उछल|छपे नंबर|ख़ाली"
    for s, g in O["ग्रंथ"].items():
        T = [x if isinstance(x, dict) else next(y for y in O["गीत"] if y["id"] == x) for x in g["टुकड़े"]]; P = [x for x in T if x.get("n") and x["छपा"][0] is not None]
        for x in T:
            r = A[x["id"]]; nt = r["नोट"] + r["कैसे_जाँचा"] + r["पन्ने"]; _, ln = pari.pata(r["सीधा_लिंक"])
            if x.get("n") and ln is not None and not x["n"][0] <= ln <= x["n"][1]: E.append((x["id"], f"लिंक n{ln}, पन्ने n{x['n'][0]}-{x['n'][1]}"))
            if x in P:
                f = (x["n"][1] - x["n"][0]) - (x["छपा"][1] - x["छपा"][0])
                if f and x["छपा"][0] != x["छपा"][1] and not re.search(MAANA, nt): E.append((x["id"], f"चित्र {x['n'][1] - x['n'][0] + 1}, छपे पन्ने {x['छपा'][1] - x['छपा'][0] + 1}, कारण नहीं लिखा"))
        pr = lambda x: x["id"].split(".")[0]  # v212: दो पारियों के नक्शे एक-दूसरे पर चढ़ते हैं, यह दोष नहीं; छेद और टक्कर एक ही पारी के भीतर देखो
        for x, y in zip(Q := sorted((x for x in P if x["किस्म"] in ("मूल", "गीत")), key=lambda x: (pr(x), x["n"])), Q[1:]):
            if pr(x) != pr(y): continue
            d, f = x["n"][0] - x["छपा"][0], y["n"][0] - y["छपा"][0]
            if d != f and not re.search(MAANA, "".join(A[z["id"]][k] for z in (x, y) for k in ("नोट", "कैसे_जाँचा", "पन्ने"))): E.append((y["id"], f"फ़र्क़ {d} से {f} हुआ ({x['id']} के बाद), कारण नहीं लिखा"))
        mo = sorted((x for x in T if x["किस्म"] != "गीत" and x["किस्म"] != "प्रति" and x.get("n") and x["n"][1] >= x["n"][0]), key=lambda x: (pr(x), x["n"]))
        for a, b in zip(mo, mo[1:]):
            if pr(a) != pr(b) or any(isinstance(y, str) for y in g["टुकड़े"]): continue
            if b["n"][0] > a["n"][1] + 1: E.append((b["id"], f"बीच में छेद: n{a['n'][1] + 1}-n{b['n'][0] - 1} किसी टुकड़े में नहीं ({a['id']} के बाद)"))
            if b["n"][0] < a["n"][1]: E.append((b["id"], f"{a['id']} से टकराता है: n{b['n'][0]}-n{a['n'][1]}"))
            p, q = chhand(a.get("नोट")), chhand(b.get("नोट"))
            if p and q and p[1] and q[0] not in (1, p[1], p[1] + 1) and a["नाम"].split(" भाग")[0].split(" (")[0] == b["नाम"].split(" भाग")[0].split(" (")[0]: E.append((b["id"], f"छंद का क्रम: {a['id']} {p[1]} पर ख़त्म, यह {q[0]} से शुरू"))
    return E
def jaanch():
    O = lo_(); E = dosh(O); D = hath(); S = D.get("जाँच_ठीक", {}); print("\n".join(f"  ? {i} {t}" for i, t in E if i not in S) or "✓ हिसाब ठीक"); print(f"{len(E)} बातें, {sum(i in S for i, _ in E)} देखी हुई"); return E


# ---------- दिखाना ----------
def hai(g): M = [x for x in g["टुकड़े"] if isinstance(x, dict) and x["किस्म"] == "मूल"]; return sum(any(u.startswith("sangrah") for u in x.get("साइट", {})) for x in M), len(M)
def kram_():
    O = lo_(); D = hath(); L = []
    for s, g in O["ग्रंथ"].items():
        f = D.get("ग्रंथ", {}).get(s, {})
        if g["मूल_पन्ने"] and not f.get("छोड़ो"): L.append((f.get("क्रम", 50), g["मूल_पन्ने"], s, g, f))
    return sorted(L, key=lambda x: x[:2])
def kram():
    for k, n, s, g, f in kram_(): print(f"{k:3} {n:5} पन्ने  {g['ग्रंथ'][:46]} · {g['कवि'][:24]} [{s[:34]}] {f.get('बात', '')}")
    O = lo_(); C = defaultdict(Counter)
    for x in O["गीत"]: C[O["ग्रंथ"][x["स्कैन"]]["ग्रंथ"]]["साइट पर" if x.get("साइट") else "नए"] += 1
    print("\nगीत:"); [print(f"  {b}: {dict(c)}") for b, c in C.items()]
def haal():
    O = lo_(); G = O["गीत"]; kv = {x["कवि"] for x in G}; D = hath()
    print(f"ग्रंथों की स्कैन {len(O['ग्रंथ'])} · मूल पाठ के {sum(g['मूल_पन्ने'] for g in O['ग्रंथ'].values())} पन्ने (कुछ ग्रंथ दो प्रतियों में)\nगीत {len(G)}, कवियों के {len(kv)} नाम; साइट पर पहले से {sum(bool(x.get('साइट')) for x in G)}; दो किताबों में {sum(bool(x.get('जोड़ीदार')) for x in G)}; कवि कोश से जुड़े {sum(len(x.get('kn', [])) == 1 for x in G)}; कवि चारण पक्का नहीं {sum(bool(x.get('शायद')) for x in G)}\nखोजा, नहीं मिला {len(O['नहीं_मिले'])}\nकिस्तें: " + (", ".join(f"{k} {v['हालत']}" for k, v in D["किस्त"].items()) or "अभी कोई नहीं दी"))
def kavi(q):
    O = lo_(); k = vy(q)
    for s, g in O["ग्रंथ"].items():
        if k in vy(g["कवि"]): print(f"ग्रंथ: {g['ग्रंथ']} · {g['कवि']} · {g['मूल_पन्ने']} पन्ने · {s}")
    for x in O["गीत"]:
        if k in vy(x["कवि"]): print(f"गीत {x['id']}: {O['ग्रंथ'][x['स्कैन']]['ग्रंथ']}, {x['नाम'][:70]} · {x['कवि']} · पृ. {x['छपा'][0]} · {'साइट पर: ' + ', '.join(x['साइट']) if x.get('साइट') else 'नया'}{' · जोड़ी ' + ','.join(x['जोड़ीदार']) if x.get('जोड़ीदार') else ''}")
def md(O):
    o = ["# नक्शाघर: कौन-सा ग्रंथ किस स्कैन के किस पन्ने पर", "", "`tools/nakshaghar.py` से बनता है; हाथ से नहीं। पूरा ब्योरा `data/gherav/nakshaghar.json`, हाथ के सुधार और किस्तों की बही `data/gherav/nakshaghar-hath.json`।", "", "## ग्रंथ (पढ़ने के क्रम से)", "", "| ग्रंथ | कवि | मूल के पन्ने | चित्र कहाँ से कहाँ | स्कैन | बात |", "|---|---|---|---|---|---|"]
    D = hath().get("ग्रंथ", {})
    for s, g in sorted(O["ग्रंथ"].items(), key=lambda z: (D.get(z[0], {}).get("क्रम", 50), z[1]["मूल_पन्ने"])):
        M = [x["n"] for x in g["टुकड़े"] if isinstance(x, dict) and x["किस्म"] == "मूल" and x.get("n")]
        if M: o.append(f"| {g['ग्रंथ']} | {g['कवि'][:40]} | {g['मूल_पन्ने']} | n{min(a for a, _ in M)}-n{max(b for _, b in M)} | {s} | {D.get(s, {}).get('बात', '')} |")
    o += ["", "## गीत-संग्रह", "", "| संग्रह | चारण गीत | साइट पर पहले से | स्कैन |", "|---|---|---|---|"]
    for s, g in O["ग्रंथ"].items():
        L = [x for x in O["गीत"] if x["स्कैन"] == s]
        if L: o.append(f"| {g['ग्रंथ']} | {len(L)} | {sum(bool(x.get('साइट')) for x in L)} | {s} |")
    o += ["", f"## archive.org से बाहर खुलने वाली प्रतियाँ ({len(O['दूसरी_साइट'])})", "", "हमारी स्कैन का पन्ना धुंधला या ग़ायब हो तो यहाँ देखो। साइट पर इनका लिंक नहीं जाता।", ""] + [f"- **{x['नाम']}** ({x['कवि']}): {x['कहाँ']}" for x in O["दूसरी_साइट"]]
    o += ["", f"## खोजा, खुली प्रति नहीं मिली ({len(O['नहीं_मिले'])})", ""] + [f"- **{x['नाम']}** ({x['कवि']}): {x['देखा'][:200]}" for x in O["नहीं_मिले"]]; MD.write_text("\n".join(o) + "\n", encoding="utf-8")


# ---------- पढ़ने की किस्त ----------
KS = """जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।
यह नया काम है, नाम "{nm}"। शुरू करने की मेरी पूरी हाँ है। इस बातचीत का कोई पुराना काम मत उठाना।

काम: "{gr}" ({kv}) का मूल पाठ छपे पन्नों से पढ़कर लिखना। **सिर्फ़ मूल पाठ, अर्थ अभी नहीं।**
पुस्तक: {ch}
पन्ने: चित्र n{a} से n{b} ({g} पन्ने){cp}
चित्र, cloud browser में: https://archive.org/download/{s}/page/n{a}_w1600.jpg (n का नंबर एक-एक बढ़ाते जाओ)

इन पन्नों में क्या है:
{tk}
{kh}
पढ़ने के नियम:
1. हर पन्ना बड़ा करके देखो। OCR से या ऊपर लिखी पंक्ति से अक्षर मत लो; वह सिर्फ़ जगह पहचानने के लिए है और उसमें भूल मिली है।
2. जैसा छपा है वैसा ही लिखो। छपाई की भूल भी मत सुधारो, नीचे "~" में लिखो। सिर्फ़ ल़ → ळ और अै → ऐ।
3. इन पर धोखा होता है, हर बार बड़ा करके देखो: प/ष/य, ब/व, घ/ध, भ/म, म/स, त्र/व, झ/भ, ी/ो, ल/ळ, अनुस्वार।
4. अक्षर पक्का न हो तो {{?}}। अंदाज़ा कभी नहीं।
5. हर 5 पन्ने पर वे ही पन्ने फिर खोलकर पंक्ति-पंक्ति मिलाओ। यह दूसरी पढ़ाई ज़रूरी है।
6. पन्ने के नीचे का पाठ-भेद "^" पंक्ति में, शब्दार्थ या टीका "%" पंक्ति में, उसी छंद के नीचे। ये हमारी जाँच के लिए हैं।
7. पन्ने पर जितने छंद, फ़ाइल में उतने। छंद का नंबर जो छपा है वही।

फ़ाइल {nm}.txt का रूप:
[n{a} = {c}]                 (हर नए पन्ने पर एक बार: चित्र और छपा नंबर)
=प्रकरण का नाम, जैसा छपा
:छंद का नाम (दूहा, कवित्त, …)
1|पहली पंक्ति|दूसरी पंक्ति|…
~छपाई की भूल या कोई बात
^पाठ-भेद
%छपा शब्दार्थ या टीका

एक समय में एक पन्ना, सहायक नहीं, दो काम साथ नहीं। हर 5 पन्ने पर अब तक की फ़ाइल दे दो ताकि कुछ खोए नहीं, फिर बिना पूछे आगे चलो।
पूरा होने पर {nm}.txt और 5 पंक्ति की रिपोर्ट दो (कितने पन्ने, कितने छंद, कहाँ {{?}}, क्या छूटा), और रुक जाओ।
GitHub, वेबसाइट या मेरे किसी ऐप को मत छूना।
"""
def kist(chabi, kitne=20):
    O = lo_(); D = hath(); kitne = int(kitne); S = [s for s in O["ग्रंथ"] if chabi in (s, D.get("ग्रंथ", {}).get(s, {}).get("चाबी"))]; assert len(S) == 1, f"चाबी साफ़ नहीं: {S or 'कोई नहीं'}; kram से देखो"
    s = S[0]; g = O["ग्रंथ"][s]; f = D.get("ग्रंथ", {}).get(s, {}); M = sorted((x for x in g["टुकड़े"] if isinstance(x, dict) and x["किस्म"] == "मूल" and x.get("n")), key=lambda x: x["n"]); P = sorted({n for x in M for n in range(x["n"][0], x["n"][1] + 1)})
    ho = {n for k in D["किस्त"].values() if k["स्कैन"] == s for n in range(k["n"][0], k["n"][1] + 1)}; P = [n for n in P if n not in ho]
    if not P: sys.exit("इस ग्रंथ की सब किस्तें बन चुकीं")
    Q = [P[0]]
    for n in P[1:kitne]:
        if n != Q[-1] + 1: break
        Q.append(n)
    a, b = Q[0], Q[-1]; T = [x for x in M if x["n"][0] <= b and x["n"][1] >= a]; T = [x for x in T if x["n"][1] - x["n"][0] < 45 or not any(y is not x and y["id"].split(".")[0] != x["id"].split(".")[0] and x["n"][0] <= y["n"][0] and y["n"][1] <= x["n"][1] for y in T)]; x = T[0]; off = x["n"][0] - x["छपा"][0] if x["छपा"][0] is not None else None; y = T[-1]; of2 = y["n"][0] - y["छपा"][0] if y["छपा"][0] is not None else None
    N = sum(k["स्कैन"] == s for k in D["किस्त"].values()) + 1; nm = f"{f.get('चाबी', s[:20])}-{N:02d}"
    t = KS.format(nm=nm, gr=g["ग्रंथ"], kv=g["कवि"], ch=g["छापा"], a=a, b=b, g=len(Q), s=s, cp=f", छपे {a - off} से {b - of2}" if off is not None and of2 is not None else "", c=a - off if off is not None else "छपा नंबर", tk="\n".join(f"- n{x['n'][0]}-n{x['n'][1]}: {x['नाम']}" + (f"; पहली पंक्ति कुछ ऐसी: \"{x['पंक्ति']}\"" if x.get("पंक्ति") else "") + (f"; {x['नोट']}" if x.get("नोट") else "") for x in T), kh=("\nइस किताब की ख़ास बात: " + f["बात"] + "\n") if f.get("बात") else "")
    KD.mkdir(parents=True, exist_ok=True); p = KD / f"{nm}.txt"; p.write_text(t, encoding="utf-8"); D["किस्त"][nm] = {"स्कैन": s, "n": [a, b], "हालत": "बनी"}; hath_rakho(D); print(t); print("→", p.relative_to(R), file=sys.stderr)
def diya(k, kisko): D = hath(); D["किस्त"][k].update({"हालत": "दी", "किसे": kisko, "कब": pari.ab()}); hath_rakho(D); print("✓", k)
def aayi(k, kya): D = hath(); D["किस्त"][k].update({"हालत": "आई", "क्या": kya, "आई": pari.ab()}); hath_rakho(D); print("✓", k)


def excel(f):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    O = lo_(); D = hath().get("ग्रंथ", {}); u = lambda s, n: f"https://archive.org/details/{s}/page/n{n}/mode/1up"; wb = Workbook(); wb.remove(wb.active)
    SA = lambda x: "साइट पर है" if any(a.startswith("sangrah") for a in x.get("साइट", {})) else "ज्ञान-कोश के लेख में" if x.get("साइट") else "नया"
    S = [("ग्रंथ", ["ग्रंथ", "कवि", "मूल के पन्ने", "संपादक, प्रकाशक, साल", "ख़ास बात"], [38, 28, 12, 60, 70], [(g["ग्रंथ"], g["कवि"], g["मूल_पन्ने"], g["छापा"], D.get(s, {}).get("बात", "")) for _, _, s, g, _ in kram_()]),
         ("ग्रंथ का नक्शा", ["id", "ग्रंथ", "हिस्सा", "किस्म", "चित्र से", "चित्र तक", "छपा से", "छपा तक", "पहली पंक्ति", "नोट", "लिंक"], [8, 30, 42, 11, 9, 9, 9, 9, 40, 60, 50], [(x["id"], g["ग्रंथ"], x["नाम"], x["किस्म"], *(x.get("n") or ("", "")), *(y if y is not None else "" for y in x.get("छपा", ("", ""))), x.get("पंक्ति", ""), x.get("नोट", ""), u(s, x["n"][0]) if x.get("n") else "") for s, g in O["ग्रंथ"].items() for x in g["टुकड़े"] if isinstance(x, dict)]),
         ("गीत", ["id", "कवि", "गीत", "संग्रह", "छपा पन्ना", "पहली पंक्ति", "साइट पर?", "दूसरी किताब में भी", "कवि चारण?", "लिंक"], [8, 28, 55, 32, 11, 45, 20, 18, 12, 50], [(x["id"], x["कवि"], x["नाम"], O["ग्रंथ"][x["स्कैन"]]["ग्रंथ"], "-".join(str(y) for y in dict.fromkeys(z for z in x.get("छपा", ()) if z is not None)), x.get("पंक्ति", ""), SA(x), ", ".join(x.get("जोड़ीदार", [])), x.get("चारण", "शायद" if x.get("शायद") else "हाँ"), u(x["स्कैन"], x["n"][0]) if x.get("n") else "") for x in sorted(O["गीत"], key=lambda x: x["कवि"])]),
         ("नहीं मिले", ["ग्रंथ", "कवि", "कहाँ देखा", "नोट"], [50, 28, 70, 70], [(x["नाम"], x["कवि"], x["देखा"], x["नोट"]) for x in O["नहीं_मिले"]]),
         ("कवि की पहचान बाकी", ["id", "कवि", "गीत", "कहाँ देखा जा चुका"], [8, 28, 60, 90], [(x["id"], x["कवि"], x["गीत"], x["देखा"]) for x in O["पहचान_बाकी"]]),
         ("संपादक", ["नाम", "जीवन-काल", "कितना पक्का", "कहाँ से", "नोट"], [26, 50, 18, 50, 70], [(x["नाम"], x["काल"], x["पक्का"], x["कहाँ"], x["नोट"]) for x in O["संपादक"]])]
    for nm, h, W, V in S:
        ws = wb.create_sheet(nm); ws.append(h); [ws.append(list(v)) for v in V]; ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
        for c, w in zip(ws[1], W): c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="7A1420"); ws.column_dimensions[c.column_letter].width = w
        for r in ws.iter_rows(min_row=2):
            for c in r: c.font = Font(name="Arial", size=10); c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(f); print("✓", f, {n: len(v) for n, _, _, v in S})


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("bana", "haal", "jaanch", "kram", "kavi", "kist", "diya", "aayi", "excel"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
