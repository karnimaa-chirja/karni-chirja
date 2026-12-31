"""Perplexity से आई CSV फ़ाइलों को data/bhajan.json में जोड़ता है।
उपयोग: python3 tools/bhajan_import.py भाग1.csv भाग2.csv ...
- गलत/टूटे लिंक, Shorts, डुप्लिकेट अपने-आप हटते हैं।
- "शायद" मिलान वाले अलग फ़ाइल docs/bhajan-jaanch.md में — विक्रम जी देखकर हाँ कहें तो चिरजा से जुड़ें।
- पुरानी पंक्तियाँ कभी नहीं हटतीं; सिर्फ़ नई जुड़ती हैं, views/likes ताज़ा होते हैं।"""
import csv, json, re, sys, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data/bhajan.json"
B = json.load(open(P, encoding="utf-8"))
K, L = B["कलाकार"], B["भजन"]
def ytid(x):
    m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", x or "")
    return m and m.group(1)
def num(x):
    x = re.sub(r"[^\d.kKmMलाखहज़ार]", "", str(x or ""))
    try:
        if x[-1:] in "kK": return int(float(x[:-1]) * 1e3)
        if x[-1:] in "mM": return int(float(x[:-1]) * 1e6)
        return int(float(x)) if x else 0
    except ValueError:
        return 0
def slug(en, hi):
    s = re.sub(r"[^a-z0-9]+", "", (en or "").lower())
    if not s:
        s = "k" + str(abs(hash(hi)) % 100000)
    base, i = s, 2
    while s in K and K[s]["नाम"] != hi:
        s = f"{base}{i}"; i += 1
    return s
CHARAN = re.compile(r"दान|चारण|रतनू|रत्नू|कविया|देथा|बारहठ|बीठू|सांदू|देपावत|आसिया|गढ़वी|गढवी|मीसण|मिसण|लालस|सिंढायच|रोहडिया|महेडु|खडिया|खिड़िया|खिड़ीया|किनिया|किनियाँ|किशनावत|सौदा|गाडण|बिठू|रतनु|आढ़ा|महियारिया|सुरु|वैतालिक|सिढ़ायच|सिढायच|देवल|मिश्रण|पालावत|पलावत|बारठ|लाखावत|आशिया|सांगड़|झांफली")
CHARAN_EN = re.compile(r"\b(\w+dan|charan|kaviya|kavia|ratnu|ratanu|barhath|barahat|gadhvi|gadhavi|bithu|sandu|depawat|asiya|rohadiya|mishan|lalas)\b", re.I)
ALIAS = {"रतनदान बारहठ": "ratandan", "रतन दान बारहठ": "ratandan", "रतनदान बारहठ (धारवी)": "ratandan", "गोविंद दान देपावत": "govinddan", "नारायण दान हरलाया": "narayandan", "गोविंददान देपावत": "govinddan", "नारायणदान": "narayandan", "नारायणदान रतनू": "narayandan", "नारायण दान रतनू": "narayandan", "शंकर दान सांदू": "shankardansandubasani", "कवि करण राही": "kavikaranrahi", "शंकर दान जी व रतन दान": "shankardanratandan", "प्रकाश अमरावत": "prakashamrawat", "शंकर दान बिठू": "shankardanbithu", "शंकरदान बिठू": "shankardanbithu", "गणपत दान सांगड़": "ganpatdansangad", "एस. एस. रतनू": "ssratnu", "रतन दान बारहट": "ratandan", "रतनदान बारहट": "ratandan", "मनीष शर्मा खोर": "manishsharmakhora", "आवड़ दान जुडिया": "aavaddanjudiya", "Vishal Singh Ji Kaviya": "vishalsinghkaviya", "shankar dan ji bithu": "shankardanbithu", "गणपत दान सांगड‌": "ganpatdansangad", "उदयदान": "udaydan2", "चंपा-मेथी": "champamethi2", "Amrit Rajasthani": "amritrajasthani", "Manish Sharma Khora": "manishsharmakhora", "आवड़दानजी": "avaddan", "दीप दान": "deepdan", "Nisha Bhura": "nishabhura", "Madhubala Rao": "madhubalarao", "Bhagwat Suthar": "bhagwatsuthar", "Tejbharti Goswami": "k51171", "स्वरूप राणा ( सुवाप": "k18030", "रतन दान": "ratandan", "रतनदांन बारहठ": "ratandan", "शंकर दान बीठू": "shankardanbithu", "रामप्रताप सिंह गाडन": "rampatapsinghgadancharanvasi", "शंकरदान सांदू": "shankardansandubasani", "संकर दान सांदू / बासन": "shankardansandubasani", "संकर दान चारण सांदू": "shankardansandubasani", "शंकर सांदू": "shankardansandubasani", "संकर दान बासणि": "shankardanbithu", "शंकर दान बासनी": "shankardanbithu", "कालू दर्जी (देशनोक)": "kalujidarji", "विशाल दान कविया": "vishaldan2", "खेतदांन बारहठ": "khetdanbarhathbhadresh", "लीला रतनु हरलाया": "leelaratnuharlaya2", "बीजूदान बिठू": "bijudanbithu2", "बलवंतदान देथा": "balwantdandetha", "बलवंत दान देथा (बूठ)": "balwantdandetha", "ऊरमिला कंवर रतनू": "urmilakanwarratnu2", "खमाणदान देथा (नेड़ान)": "khamaandandetha", "हुक्मदान विठू": "hukamdan", "सुमन देपावत": "sumandepawat", "कवि कर्ण राही": "kavikaranrahi", "कर्ण राही": "kavikaranrahi", "करन राही": "kavikaranrahi", "जयसिंह किनियाँ": "jaisinghkinya", "तेजभारती गोस्वामी": "k51171", "रघुवीरदान रतनु": "raghuveerdanratnu", "आवड़दांन बारहठ": "awdan", "शान्तनु सिंह किशनावत": "shantanusinghkishanawatkeriyakhurd", "हाकम दान देथा (बूठ)": "hakamdandetha", "ओमदांन रतनु भियाड़": "omdanratnubhiad", "आवड़दांन संढायच कलाऊ": "awaddansandhayachkalau", "नारायणदांन ऊजवल": "narayandanujwal", "ईस्वरदांन बारहठ भीखोड़ाई": "ishwardanbarhathbhikhodai", "हरेश दान गढ़वी": "hareshdangadhvi", "महादान सिंह बारहठ (भादरेश)": "k85582", "महादान भादरेश": "k85582"}
def tsec(note):
    m = re.search(r"(\d{1,2}(?::\d{2}){1,2})\s*(?:पर|~)", note or "")
    if not m: return 0
    p_ = [int(x) for x in m.group(1).split(":")]
    return p_[0] * 3600 + p_[1] * 60 + p_[2] if len(p_) == 3 else p_[0] * 60 + p_[1]
byname = {v["नाम"].replace(" जी", "").strip(): k for k, v in K.items()}
byname.update({a: k for a, k in ALIAS.items() if k in K})  # मिलाए जा चुके (हटे) खाते छोड़ो
byname.update({n: b for b, x in json.loads((ROOT / "data/khate-jodo.json").read_text(encoding="utf-8"))["जोड़"].items() if b in K for n in x.get("पुराने_नाम", [])})  # v190: जोड़े गए खातों के पुराने नाम
byname.update({"चैनल:" + v["नाम"]: k for k, v in K.items() if v.get("समूह") == "चैनल"})
for x in L:  # पुराना रूप बदलें
    if x.get("शायद_चिरजा"): x["चिरजा"] = x.pop("शायद_चिरजा"); x["शायद"] = True
seen = {(ytid(x["यूट्यूब"]), x.get("चिरजा") or x.get("ग्रंथ") or ""): x for x in L}
new = upd = skip = 0; maybe = []
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        v = ytid(r.get("youtube_link", ""))
        dur = r.get("अवधि", "")
        if not v or re.fullmatch(r"0?:?[0-5]?\d", dur.strip() or "9:99"):
            skip += 1; continue
        hi = (r.get("कलाकार") or "").strip()
        # कचरा नाम (विवरण का टुकड़ा, मात्रा से शुरू, बहुत लंबा) → खाली, चैनल से पहचान
        if hi and (unicodedata.category(hi[0]).startswith("M") or len(hi) > 45 or re.search(r"चिरजाओं|पहुंचा|subscribe", hi, re.I)): hi = ""
        if not hi:  # गायक का नाम नहीं — चैनल के नाम से
            ch = (r.get("चैनल") or "अज्ञात चैनल").strip()
            key = byname.get("चैनल:" + ch)
            if not key:
                key = slug(ch, "चैनल:" + ch)
                K[key] = {"नाम": ch, "उपाधि": "चैनल (गायक का नाम नहीं लिखा)", "प्राथमिकता": 5, "समूह": "चैनल"}
                byname["चैनल:" + ch] = key
        else:
            key = byname.get(hi.replace(" जी", "").strip())
            if not key and " व " in hi:  # जुगलबंदी: पहले कलाकार के खाते में (वह पहले से हो तो)
                key = byname.get(hi.split(" व ")[0].replace(" जी", "").strip())
        if not key:
            key = slug(r.get("artist_english"), hi)
            ch_ = bool(CHARAN.search(hi) or CHARAN_EN.search(r.get("artist_english") or hi))
            K[key] = {"नाम": hi if hi.endswith("जी") else hi + " जी", "उपाधि": "", "प्राथमिकता": 3 if ch_ else 9, "समूह": "चारण" if ch_ else "अन्य"}
            byname[hi.replace(" जी", "").strip()] = key
        row = {"यूट्यूब": f"https://youtu.be/{v}", "कलाकार": key, "शीर्षक": r.get("वीडियो_शीर्षक", "").strip(),
               "प्रकार": r.get("प्रकार", "").strip(), "चैनल": r.get("चैनल", "").strip(), "views": num(r.get("views")), "likes": num(r.get("likes")),
               "तारीख": r.get("अपलोड_तारीख", "").strip(), "अवधि": dur.strip()}
        if tsec(r.get("नोट")): row["शुरू"] = tsec(r.get("नोट"))
        # v19: माँ-वार भजन — देवी, रचना का नाम, रचनाकार, बोल का लिंक (पाठ नहीं, सिर्फ़ लिंक)
        dv = [x.strip() for x in re.split(r"[,/;|]", r.get("देवी") or "") if x.strip()]
        if dv: row["देवी"] = dv
        for c_, k_ in (("रचना", "रचना"), ("रचनाकार", "रचनाकार"), ("बोल_लिंक", "बोल")):
            if (r.get(c_) or "").strip(): row[k_] = r[c_].strip()
        if "youtube.com" in row.get("बोल", "") or "youtu.be" in row.get("बोल", ""): row.pop("बोल")  # बोल विवरण में हैं, अलग पेज नहीं
        if (r.get("मिलान") or "").strip().startswith("शायद"): row["शायद"] = True
        cn = re.sub(r"\D", "", r.get("चिरजा_नंबर", "") or "")
        if r.get("ग्रंथ", "").strip(): row["ग्रंथ"] = r["ग्रंथ"].strip()
        if cn:
            if (r.get("मिलान") or "").strip() == "पक्का": row["चिरजा"] = int(cn)
            else: row["चिरजा"] = int(cn); row["शायद"] = True; maybe.append((cn, row))  # साइट पर "अन्य/शायद" में सबसे नीचे
        sk = (v, row.get("चिरजा") or row.get("ग्रंथ") or "")
        if sk not in seen and not (row.get("चिरजा") or row.get("ग्रंथ")):
            same = [x for (vv, _), x in seen.items() if vv == v]
            if same:  # यही वीडियो पहले से किसी चिरजा/ग्रंथ के साथ है — उसी में देवी/रचना जोड़ें, दोबारा कार्ड नहीं
                for x in same:
                    for k2 in ("देवी", "रचना", "रचनाकार", "बोल"):
                        if row.get(k2) and not x.get(k2): x[k2] = row[k2]
                upd += 1; continue
        if sk in seen:
            old = seen[sk]
            for k2 in ("views", "likes", "शुरू", "देवी", "रचना", "रचनाकार", "बोल"):
                if row.get(k2): old[k2] = row[k2]
            upd += 1
        else:
            L.append(row); seen[sk] = row; new += 1
json.dump(B, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if maybe:
    (ROOT / "docs/bhajan-jaanch.md").write_text("# जाँच के लिए — 'शायद' मिलान\n\n" + "\n".join(f"- चिरजा {c}: {r['शीर्षक']} — {K[r['कलाकार']]['नाम']} — {r['यूट्यूब']}" for c, r in maybe) + "\n", encoding="utf-8")
print(f"नए {new}, ताज़ा {upd}, छोड़े {skip}, 'शायद' {len(maybe)}; कुल भजन {len(L)}, कलाकार {len(K)}")
