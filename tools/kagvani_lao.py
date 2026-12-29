#!/usr/bin/env python3
"""v178 — कागवाणी (काग बापू की मूल गुजराती पुस्तक) लगाने का औज़ार.
चलाना: python3 -I tools/kagvani_lao.py <नतीजे का फ़ोल्डर>   (json/kagvani-N.json वहीं से; ZIP और PDF repo में नहीं आते)
        python3 tools/kagvani_lao.py milan <फ़ोल्डर>          मूल से अक्षरशः मिलान, कुछ लिखे बिना
बनाता है: data/sangrah/rachna/dula-kag/kagvani-N.json (मूल), bhav/…txt (भावार्थ, शब्द, प्रसंग), arth/…json (पुस्तक की टीका, छपाई का नोट). ये फ़ाइलें हाथ से नहीं बदलनी; फ़ैसले नीचे JOD, NAAM और CHHODE में लिखो.
देवनागरी रूप कहीं सहेजा नहीं जाता: build मूल गुजराती से वही शब्द देवनागरी अक्षरों में ख़ुद लिखता है (tools/gujarati.py), इसलिए दोनों कभी अलग नहीं होंगे."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
from gujarati import nagari
S = ROOT / "data/sangrah"
PUSTAK = {3: dict(kram=98.3, saal="1950", sk="भूमिका 1949, प्रकाशन 1950", bv="नीति और रामायण के दोहे, जीवन के गीत, आज़ादी और बँटवारे के दिनों के राष्ट्रगीत", vishay=["gujarati", "niti", "ram", "jeevan", "desh-dasha"],
                 parichay=["काग बापू की कागवाणी का तीसरा भाग। इसमें नीति, स्वभाव और रामायण पर तीन सौ से ज़्यादा दोहे हैं, जीवन की सच्चाई पर गीत हैं, और आज़ादी, बँटवारे और गांधी जी के दिनों के राष्ट्रगीत हैं।", "मित्र झवेरचंद मेघाणी के जाने पर काग बापू ने जो गद्य और मरसिये लिखे, वे भी इसी भाग में हैं।"],
                 pn="PDF के कुछ पन्नों की छपाई टूटी है। जो अनुस्वार, मात्रा या शब्द नहीं दिखता, वह जोड़ा नहीं गया: वहाँ {?} है। छपे पन्ने 274 और बीच के कुछ पन्ने इस प्रति में नहीं हैं।"),
          4: dict(kram=98.4, saal="1956", sk="भूमिका 21 मार्च 1956", bv="रामायण और महाभारत के प्रसंग, जीवन के रूपक, और विनोबा जी के भूदान के गीत", vishay=["gujarati", "ram", "krishna", "mahabharat", "kisan-gaon"],
                 parichay=["काग बापू की कागवाणी का चौथा भाग, जो उन्होंने ख़ुद मजादर से छपवाया। इसमें राम, सीता, हनुमान, रावण और कृष्ण के प्रसंग हैं, और दीया, बैल, बादल जैसी चीज़ों के बहाने जीवन की सीख।", "कई गीतों से पहले काग बापू ने ‘भाव’ नाम से ख़ुद गद्य में समझाया है कि गीत किस बात पर है। वह भी पूरा यहाँ है। आख़िर में विनोबा भावे और रविशंकर महाराज के भूदान पर गीत हैं।"],
                 pn="छपे पन्ने 3 से 6 और 79-80 इस प्रति में नहीं हैं, इसलिए ‘दुहाई रामनी लोपी’ का शुरू का हिस्सा अधूरा है। जो नहीं दिखता, वहाँ {?} है।")}
CHHODE = {}  # (भाग, नंबर): कारण. विक्रम जी, 30-12-2026, 04:27: पूरी 223 रचनाएँ, कुछ नहीं छोड़ना
KAVI = {(4, 2): "उ. न. ढेबर (संदेश)", (3, 2): "शामळदास लक्ष्मीदास गांधी (गद्य)", (3, 3): "गोकुलदास द्वारकादास रायचुरा (गद्य)", (4, 126): "झवेरचंद मेघाणी (गद्य)"}
NAAM = {(3, 59): "जिनका मेल नहीं बैठता", (3, 61): "राजा नंद का धन"}  # पुस्तक में शीर्षक सिर्फ़ "ભજન" छपा है
# जोड़: रचना → वीडियो और ज्ञान-कोश की वही रचना (पहली पंक्ति मिलाकर)
JOD = {(3, 53): dict(yt=["vU3PHa8xETs"]), (3, 64): dict(yt=["Eir8LrvOjvU"]), (3, 74): dict(yt=["1LS6qK0AojI", "vvT790Adjvc"]), (3, 77): dict(yt=["bW1ii7hnjgI"]), (4, 25): dict(lekh=[4305]), (4, 30): dict(yt=["XhYd_Q4eZyQ"], lekh=[2417, 11394]),
       (4, 53): dict(lekh=[2512, 10577, 6169]), (4, 102): dict(lekh=[1956]), (4, 107): dict(lekh=[7187])}
ANK = [("ભૂમિકા", "भूमिका"), ("ભાવ", "भाव"), ("ટેક", "टेक"), ("ગીત", "गीत"), ("દોહો", "दोहा"), ("દુહો", "दोहा"), ("છંદ", "छंद"), ("સોરઠો", "सोरठा"), ("ચરણ", "चरण"), ("છપ્પય", "छप्पय"), ("ચોપાઈ", "चौपाई"), ("ઉક્તિ", "उक्ति"), ("પંક્તિ", "पंक्ति"), ("ટિપ્પણી", "टिप्पणी")]
def ank(t):
    """"ભાવ-૧૦" → "भाव 10"; पहचान नहीं, सिर्फ़ दिखाने का नाम"""
    for g, h in ANK: t = t.replace(g, h)
    return re.sub(r"[-–]", " ", nagari(t)).translate(str.maketrans("०१२३४५६७८९", "0123456789")).strip()
saf = lambda t: re.sub(r"\s+", " ", t).strip()
def naam(t): return saf(re.sub(r"[‘’“”\"]", "", t)).strip(" .")
def shabd(t):
    """"ગુજ=अर्थ; …" → वही, गुजराती शब्द के साथ (देवनागरी रूप build बनाता है); जिस टुकड़े में "=" नहीं, वह पिछले अर्थ का हिस्सा"""
    W = []
    for w in t.split(";"):
        if "=" in w: W.append(w.strip())
        elif w.strip() and W: W[-1] += ", " + w.strip()
    return "; ".join(w.split("=", 1)[0].strip() + "=" + w.split("=", 1)[1].strip() for w in W)
def samuh(b, i): return "भाग 4 की रचनाएँ" if b == 4 else "गद्य और प्रार्थना" if i < 6 else "दूहा विभाग" if i < 28 else "भजन विभाग" if i < 69 else "राष्ट्रगीत विभाग"  # पुस्तक के अपने विभाग
def padho(P, b): return json.loads((Path(P) / f"json/kagvani-{b}.json").read_text(encoding="utf-8"))["रचनाएँ"]
def suchi(P): d = json.loads((Path(P) / "suchi.json").read_text(encoding="utf-8")); return d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
def banao(P, b):
    SU = {x["id"]: x for x in suchi(P)}
    B = PUSTAK[b]; M, H, A = [], [f"# अपने-आप बनी: tools/kagvani_lao.py. हाथ से न बदलें"], []; np = nl = 0
    for i, r in enumerate(padho(P, b), 1):
        if (b, i) in CHHODE: continue
        z = len(M); H.append(f"@{z + 1}"); p = []; c = 0; dohe = i in range(6, 23) and b == 3; gd = r["विधा"].startswith("गद्य")
        for k in r["खंड"]:
            p.append({"n": ank(k["अंक"]), "l": k["मूल"]}); c += 1; nl += len(k["मूल"]); j = len(p) - 1
            H.append(f'#{c}|{saf(k["हिंदी"])}|{shabd(k.get("शब्द", ""))}||{saf(k.get("प्रसंग", ""))}')
            if k.get("टीका"): A.append([z, j, {"sr": "t", "x": "पुस्तक की टीका: " + saf(k["टीका"])}])
            if k.get("नोट"): A.append([z, j, {"sr": "n", "x": "नोट: " + saf(k["नोट"])}])
        np += c; m = {"t": NAAM.get((b, i)) or (r["हिंदी_शीर्षक"] if dohe else naam(nagari(r["शीर्षक"]))), "g": r["शीर्षक"], "h": r["हिंदी_शीर्षक"], "व": samuh(b, i), "विधा": r["विधा"], "pid": f"kagvani-{b}-{i:03d}"}
        if SU[m["pid"]].get("अधूरी"): m["अधूरी"] = SU[m["pid"]]["अधूरी"]
        if KAVI.get((b, i)): m["कवि"] = KAVI[b, i]
        if gd: m["गद्य"] = True
        if saf(r["राग"]): m["राग"] = r["राग"]
        m["पन्ना"] = r["छपा_पन्ना"] or ""; m["नोट"] = r["नोट"]
        m |= JOD.get((b, i), {}); m["p"] = p; M.append(m)
    ab = "भगत बापू दुला भाया काग, काग परिवार और कवि श्री दुला काग मेमोरियल ट्रस्ट (kagsahitya.org)। "
    R = {"_": "अपने-आप बनी: tools/kagvani_lao.py", "id": f"kagvani-{b}", "क्रम": B["kram"], "कवि": "dula-kag", "शीर्षक": f"कागवाणी, भाग {b}", "उपशीर्षक": B["bv"], "विधा": "दोहे और गीत" if b == 3 else "गीत और छंद", "लिपि": "gu", "माँ": [], "विषय": B["vishay"], "पंक्तियाँ": nl, "छंद": np, "स्रोत": [],
         "पुस्तक": {"नाम": f"कागवाणी, भाग {'तीसरा' if b == 3 else 'चौथा'} (કાગવાણી, ભાગ {'ત્રીજો' if b == 3 else 'ચોથો'})", "प्रकाशक": "कवि दुला भाया काग, मजादर" if b == 4 else "", "साल": B["saal"], "नोट": f"{B['sk']}। मूल गुजराती पुस्तक के हर पन्ने से पढ़ा। {B['pn']} देवनागरी में वही गुजराती शब्द हैं, सिर्फ़ अक्षर बदले हैं; अनुवाद नीचे भावार्थ में है।"},
         "परिचय": B["parichay"], "आभार": ab + "यह पाठ सिर्फ़ ज्ञान संवर्धन के लिए, निःशुल्क है।", "मूल_विचार": True, "लेख": sorted({x for (q, _), y in JOD.items() if q == b for x in y.get("lekh", [])}), "खंड": M}
    if not R["पुस्तक"]["प्रकाशक"]: del R["पुस्तक"]["प्रकाशक"]
    return R, "\n".join(H) + "\n", {"p": A}
def milan(P):
    """सहेजी फ़ाइल की हर पंक्ति मूल नतीजे से; हर खंड में भावार्थ; देवनागरी भी वही"""
    bad = n = 0
    for b in PUSTAK:
        R = json.loads((S / f"rachna/dula-kag/kagvani-{b}.json").read_text(encoding="utf-8")); X = [r for i, r in enumerate(padho(P, b), 1) if (b, i) not in CHHODE]; assert len(X) == len(R["खंड"])
        for r, m in zip(X, R["खंड"]):
            a = [(l, d) for k in r["खंड"] for l, d in zip(k["मूल"], k["देवनागरी"])]; q = [(l, nagari(l)) for x in m["p"] for l in x.get("l", [])]; n += len(a); bad += a != q
            if a != q: print("✗", b, m["t"], next(((x, y) for x, y in zip(a, q) if x != y), "गिनती"))
        print(f"✓ भाग {b}: {len(X)} रचनाएँ")
    print("पंक्तियाँ", n, "| फ़र्क़ वाली रचनाएँ", bad); return not bad
if __name__ == "__main__":
    P = sys.argv[-1]
    if sys.argv[1] != "milan":
        for b in PUSTAK:
            R, H, A = banao(P, b); jl = lambda d: json.dumps(d, ensure_ascii=False, indent=0) + "\n"
            for q, t in ((f"rachna/dula-kag/kagvani-{b}.json", jl(R)), (f"bhav/dula-kag/kagvani-{b}.txt", H), (f"arth/dula-kag/kagvani-{b}.json", jl(A))): (S / q).write_text(t, encoding="utf-8")
            print(R["शीर्षक"], len(R["खंड"]), "रचनाएँ,", R["छंद"], "छंद,", R["पंक्तियाँ"], "पंक्तियाँ; टीका और नोट", len(A["p"]))
    sys.exit(not milan(P))
