"""YouTube API की गली-सूची (data/gherav/api/galiN.csv) से माताजी वाले वीडियो छाँटकर खाने भरना.
उपयोग: python3 tools/api_bharo.py N   → data/gherav/galiN/all.csv (+ galiN/api-chhoda.csv, कारण सहित)
फिर गली 5 वाला क्रम: gali_prep → aarti_darshan → chirja_milan → bhajan_import.
नियम सिर्फ़ शीर्षक पर (विवरण के #hashtag भरोसे लायक नहीं); गायक शीर्षक/विवरण के "गायक/स्वर/singer" से."""
import csv, json, os, re, sys, collections, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

# (शब्द, माँ) — पहले आने वाला नाम ही मुख्य माँ
DEVI = [(r"करणी(?! ?सिंह)|करनी(?! ?सिंह)|करनल|करणला|करनादे|karni|karani|karnal(?!a|i)|मेहाई|mehai|किनियाणी|किनियाँणी|देशनोक|देशाण|deshnok", "करणी माता"),
        (r"आवड़|आवड(?!त|ा बाळ|ा बा)|(?<![a-z])aa?wad|(?<![a-z])aa?vad|तेमड़|तेमड|तेम्बड़|temda|डूंगरेच|डूंगर ?राय|भादरिया|तनोट|tanot|आईनाथ|भाखरियो|bhakhriyo|bhakariyo", "आवड़ माता"),
        (r"हिंगलाज|हिंगळाज|हिंगल|hinglaj", "हिंगलाज माता"), (r"(?<!देवराज )(?:इंद्र|इन्द्र|(?<![a-z])ind(?:ra|ar|er)(?!a?[j-n]))(?! ?(?:सिंह|सिह|कुमार|देव|जाल|जीत|राज|धनुष|[आा]? ?[ढध]ा[वँं]|a? ?dha+[vw]|singh|kumar|dev|khan|raj))|खुड़द|खुडद|khudad|khurad", "इंद्र बाईसा"),
        (r"गीगाई|गीगल|gigai|gigal", "गीगाई माता"), (r"राजल|rajal", "राजल बाईसा"), (r"देवल (माँ|मां|माता|माऊ|मा\b)|आई देवल|dewal (maa|mata)|deval (maa|mata)", "देवल माता"),
        (r"(?:सोनल|sonal)(?!बे?न| ?(?:sang|संघ|सं?ग|kanwar|कंवर))", "सोनल माता"), (r"मोगल|mogal|मोगल", "मोगल माता"), (r"खोडियार|खोड़ियार|खोडल|khodiyar|khodal", "खोडियार माता"),
        (r"चाळकनेच|चालकनेच|चाळराय|चालराय|चाल राय|chal ?rai|chalak", "चाळकनेची माता"), (r"(?:सायर|(?<![a-z])sayar)(?! ?(?:जी )?(?:खा|ख़ा|राम|सिंह|जाट|khan|kha\b|ram|singh))", "सायर बाईसा"),
        (r"सुवा बाई|सुआ|suwa ?bai", "सुवा बाईसा"), (r"चंदू|चंडू|chandu", "चंदू माँ"), (r"शीला|शीलां|सीलां|sheela|sila", "शीलां माता"),
        (r"सैणल|सैणा|सैणी(?! ?दान)|sainal", "सैणल माता"), (r"बिरवड़|बिरवड|birwad(?!.{0,4} ?(?:fort|killa))", "बिरवड़ी माता"), (r"गोमां|गौमां", "गोमां माता"),
        (r"सांपु|सांपू", "सांपु बाईसा"), (r"जोगमाया", "जोगमाया"), (r"मोहन बाई", "मोहन बाईसा"), (r"लूंग|लुंग|lung maa", "लूंग बाईसा"), (r"सोनबाई|sonbai|સોનબાઈ", "सोनबाई माँ"), (r"रवेची|रावेची|ravechi|રવેચી", "रवेची माँ"), (r"नागबाई|nagbai|નાગબાઈ", "नागबाई माँ"),
        (r"કરણી", "करणी माता"), (r"આવડ", "आवड़ माता"), (r"ખોડિયાર|ખોડલ", "खोडियार माता"), (r"મોગલ", "मोगल माता"), (r"સોનલ", "सोनल माता"), (r"હિંગળાજ", "हिंगलाज माता")]
STRONG = re.compile("|".join(r for r, _ in DEVI) + r"|चिरजा|चीरजा|चिरंजा|chirja|chirza|chirjha|देवियांण|हरिरस|deviyan|hariras", re.I)
WEAK = re.compile(r"माताजी|माता जी|mataji|mata ji|माँ|मां|मात|\bmaa\b|बाईसा|baisa|आई श्री|जगदम्ब|जगदंब|अम्बे|अंबे|ambe|amba|भगवती|bhagwati|सगत|सक्ति|मावड़ी|मढ", re.I)
SPEC = re.compile("|".join(r for r, _ in DEVI), re.I)
OTHER = re.compile(r"शिव|shiv|siv ji|गणेश|ganesh|गणपति|ganpati|गजानंद|गणराज|भैरव|भैरू|भेरू|bhairav|bheru|रामदेव|ramdev|बाबा|baba|हनुमान|hanuman|बालाजी|balaji|श्याम|shyam|कृष्ण|krishn|krishan|कान्हा|मीरा|mira bai|सत्संग|satsang|चेतावनी|chetavani|ग़ज़ल|गज़ल|gazal|ghazal|gajl|कथा|ktha|katha|कॉमेडी|comedy|funny|बन्ना|banna|विवाह|शादी|wedding|travels|safety|tabla|तबला|dance|डांस|जीण|jeen|गंगा|सुदामा|गुरु|guru|सांवरिया|पाबू|तेजाजी|गोगा|देवनारायण|यशोमती|lok ?geet|लोक ?गीत|हरजस|नाथ जी|गुरुदेव|vivah|status|स्टेटस|travels|bus\b|गाँधी|गांधी|प्रताप|jagdish|gosala|गौशाला|gomata|गौमाता|किसान|kisan|desh ?bhakti|देशभक्ति|भोमिया|दादोसा|बंजारा|रु?ू?क्मणी|काली|\\bkali\\b|कालका|kalka|kalika|कालिका|गो ?माता|गौ ?माता|गऊ|ब्रह्मचारिणी|वैष्णो|शेरावाली|दुर्गा|durga|तारा देवी|शीतला|shitala|सरस्वती|लक्ष्मी|गायत्री|संतोषी|पल्लू|सूचना|स्टंट|गाड़ि|परिचय|मंत्र|mantra|गरबा|garba|नवरात्रि गरबा|कावड़|सिकोतर|स्टील|दशा ?मा|dasha|चेहर|chehar|विहत|vihat|बायण|ब्राहणी|ब्रह्माणी|brahmani|जैकल|आमज|मेलडी|meldi|बहुचर|bahuchar|वेराई|verai|गवरी|जलाराम|jalaram|बायोसा|मोमाई|momai|love|bewafa|v/s|मुकाबला|कीर्तन|kirtan|marathi|असेल|birthday|vlog|प्रवचन|varta|वार्ता|film|फिल्म|शटिंग|sad song|लग्नगीत|wedding|dance|डांस|नृत्य", re.I)
JUNK = re.compile(r"#shorts?\b|#reel|\bshorts?\b|शॉर्ट्स|रील|dj\b|remix|रीमिक्स|status|स्टेटस|stetas|whatsh?app|travels|\bbus\b|volvo", re.I)
SING = re.compile(r"(?:गायक|गायिका|गायन|स्वर|singer|singar|singr|vocal|voice|\bby)(?![\u093e-\u094d])\s*(?:व रचना|एवं रचना)?\s*[:\-–—_~=.]*\s*([^|/#(\[,।\n:;\-–—]{3,60})", re.I)
STOPW = re.compile(r"(\b(live|tabla|dholak|dholk|organ|kdcharan|official|channel|chenal|video|bhajan|chirja|new|latest|super ?hit|presents?)\b|सुपरहिट|लाइव|तबला|ढोलक|चिरजा|भजन| ने | से | में | मे |\d).*", re.I)
AWAJ = re.compile(r"([\u0900-\u097F]+(?: [\u0900-\u097F]+){1,4}?) (?:सा |जी )?की (?:मधुर |सुरीली |शानदार )?आवाज़? ?मे[ं]?")
CH_DEFAULT = {"singerrajdeepsinghcharan": "राजदीप सिंह चारण जी", "ghanshyamsinghcharan": "घनश्याम सिंह खातोलाई जी",
              "ShreeMandhGopaliUrmilaRatnu": "उर्मिला बाईसा रतनू हरमाड़ा (जयपुर) जी"}
LATIN = [(r"mah?av(ee|i)r jajar", "महावीर जाजड़ा जी"), (r"kesh(a)?v depawat", "केशवराज देपावत जी"), (r"suman soni", "सुमन सोनी जी"), (r"priya charan", "प्रिया चारण जी"), (r"nisha bhura", "निशा भूरा जी"), (r"baldev rana", "बलदेव राणा (रासीसर) जी"), (r"tejdan gad", "तेजदान गढ़वी जी"), (r"mekarandan", "मेकरणदान गढ़वी जी"),
         (r"prem ?dan|parem ?dan", "प्रेमदान राणेरी जी"), (r"kailash ?dan", "कैलाश दान चारण जी"), (r"shreni ?dan", "श्रेणी दान देथा जी"),
         (r"karan ?rahi", "कवि करण राही जी"), (r"rajdeep", "राजदीप सिंह चारण जी"), (r"murli", "मुरली देपावत जी"), (r"ghanshyam", "घनश्याम सिंह खातोलाई जी"),
         (r"urmila", "उर्मिला बाईसा रतनू हरमाड़ा (जयपुर) जी"), (r"himanshi", "हिमांशी चारण (ढाणी चारण, झुंझुनूं) जी"),
         (r"vishal(?! ?dan)", "विशाल सिंह कविया जी"), (r"shankar ?dan.*(bithu|bithoo|beethu)", "शंकरदान बिठू (बासनी, जोधपुर) जी"),
         (r"shankar ?dan.*sandu", "शंकरदान सांदू (बीकानेर) जी"), (r"kalyan ?singh", "कल्याण सिंह पलावत जी"),
         (r"ratan ?dan.*(barhath|dharvi|karnisar)", "रतनदान बारहठ (धारवी) जी"), (r"narayan ?dan", "नारायणदान रतनू जी"),
         (r"govind ?dan", "गोविंद दान देपावत जी"), (r"ganpat ?dan", "गणपतदान सांगड़ जी"), (r"shantanu|santanu", "शांतनु सिंह किशनावत (केरिया खुर्द) जी"), (r"ramavtar", "रामावतार मारवाड़ी जी")]
HI_FIX = [(r"हिमांशी", "हिमांशी चारण (ढाणी चारण, झुंझुनूं) जी"), (r"कर्ण ?(जी )?राही|करण ?(जी )?राही", "कवि करण राही जी"), (r"श्रै?े?णी ?दान", "श्रेणी दान देथा जी"), (r"कालू दर्जी", "कालू दर्जी जी"), (r"प्रे?म ?दान", "प्रेमदान राणेरी जी"), (r"कैलाश ?दान(?! (रतनू|झी|झा))", "कैलाश दान चारण जी"), (r"श्रेणी ?दान", "श्रेणी दान देथा जी"),
          (r"उर्मिला", "उर्मिला बाईसा रतनू हरमाड़ा (जयपुर) जी"), (r"घनश्याम सिंह (बिठू |बीठू |चारण )?(खातोलाई)?", "घनश्याम सिंह खातोलाई जी")]

GEM = {}
def gm_none(v): return v not in GEM

def sec(d):
    s = 0
    for x in (d or "0").split(":"): s = s * 60 + int(x or 0)
    return s

def singer(t, desc, ch_link):
    m = AWAJ.search(t)
    if m: t = t + " | गायक " + m.group(1)
    for src in (t, desc[:400]):
        for m in SING.finditer(src):
            n = STOPW.sub("", m.group(1)).strip(" .-_*~'\"🎤🎵")
            n = re.sub(r"[^\w\s.'\u0900-\u097F]", "", n).replace("_", " ").strip()
            n = re.sub(r"\s+(एण्ड|एंड|and|पार्टी|party|camera|director|dirctor|music|मो|सम्पर्क|like|प्रसारणकर्ता|लेखक|रचयिता|योजक\S*|जागरण|मंदिर|मन्दिर|नवरात्रि|नवा|स्पेशल|पहली|एक बार|भावुक|ऐसे|इस|का|की|के|को|कि|द्वारा|और|व|रिदम|पुरानी|नाचते|प्यारो|man|सुपर|सूपर|at|आरती|ब्रह्मांड|लाईव|लाई|लाइव|जय|भाई शेर|माताजी|करणी|मां|माँ|shree|sona|उतारने|artist|writer|starcast|अपलोड|न्यू|नया|best|माजीसा|बार|हास्य|ओरण|our|श्री|मेरे|रचयीता|रचयिता)\b.*$", "", n, flags=re.I)
            n = re.sub(r"\s*(रिकॉर्डिंग|सुपरहीट|सुपरहिट|निर्मात|निर्माता|videography|chenal|जरूर|सब्सक्राइब|(?<= )ll? |गाँव हदां|भादरिया माता).*$", "", n, flags=re.I).strip()
            if re.match(r"[\u0900-\u0903\u093e-\u094d]|भावपूर्ण|है |भँवर$|Pooja Dotasara chen", n): continue
            n = re.sub(r"\s+(स्व|s|M|\.+)$", "", n).strip(" .")
            if re.match(r"(में|मे|कर रहे|लहरियों|भक्तों|नवरात्रि|उनके|करणी माता|तनोट|इंद्र माँ|mehai|karni putra|baloch|कलाकार|कलाकर|स्व$|चित|की |का |भक्त कवि$|अब तो|बहुत|बार |shree ram|आजा|डिंगल कवि$)", n, re.I) or len(n) < 4: continue
            n = re.sub(r"^(डिंगल कवि|उस्ताद|गो भक्त|डॉ\.?)\s+", "", n)
            n = re.sub(r"^(स्व\.?|स्वर्गीय|श्रीमान|गुरुदेव|भक्त कवि|ठाकुर)\s+(श्री\s+)?", "", n)
            n = re.sub(r"\s+(जी|ji|sa|सा)$", "", n, flags=re.I).strip()
            if len(n) < 3 or re.fullmatch(r"(जी|ji|maa|माँ|मां|शानदार|मधुर|सुरीली?)", n, re.I): continue
            n = re.sub(r"^(कवि ?राज|कविराज|कवि|सुप्रसिद्ध|प्रसिद्ध|कलाकार|श्री)\s+", "", n)
            n = re.sub(r"^(कवि ?राज|कविराज|कवि|सुप्रसिद्ध|प्रसिद्ध|कलाकार|श्री)\s+", "", n)
            n = re.sub(r"(बाल कलाकार|लोक कलाकार|अंतरराष्ट्रीय कलाकार|गायक कलाकार)\s*", "", n).strip()
            if re.search(r"मात |आवड|विनती|वीनती|रचना|^चारण|^और|गांव$|lyric|composition|title|डिजा?ई|डिज़ाई|आयोजक|प्रस्तुत|सहयोग|band|बैंड|बैण्ड|स्टूडियो|studio|संगीत|गीतकार|सबसे|आपको|जहाँ|पूजन|डिंगल के|प्रख्यात|माताजी|करणी माता|karni mata|उपासक|^श्री$|^कुं|^जी |^म |^व |^बद्ध|^थाने|^किया|^शेष$|^न्यू|^बोलो|^आवज्यो|^टाबरिया|मधुर आवाज", n, re.I): continue
            for rx, c in LATIN:
                if re.search(rx, n, re.I): return c
            if re.search(r"[\u0900-\u097F]", n):
                for rx, c in HI_FIX:
                    if re.search(rx, n): return c
                return " ".join(n.split()[:5]) + " जी"
            for rx, c in LATIN:
                if re.search(rx, n, re.I): return c
    for rx, c in HI_FIX:
        if re.search(rx, t): return c
    low = (t + " " + desc[:300]).lower()
    for rx, c in LATIN:
        if re.search(rx, low): return c
    for k, v in CH_DEFAULT.items():
        if k.lower() in ch_link.lower(): return v
    return ""

def tek(t):
    for seg in re.split(r"\|\||\||//|।।|॥|\s-\s|:-|–|#|\(", t):
        s = seg.strip(" .:-'\"")
        if (len(re.findall(r"[\u0900-\u097F]+", s)) >= 3 and not re.search(r"गायक|स्वर|गायिका|singer|चिरजा|भजन|लाइव|live|आरती|स्तुति|छंद|वंदना|प्रस्तुत|सुपरहिट|रचना|कवि", s, re.I)):
            return s
    return ""

if __name__ == "__main__":
    g = sys.argv[1]
    # v42: ड़/ढ़/क़ जैसे अक्षर दो रूपों में आते हैं (एक-अक्षर U+095C बनाम ड+़) — एक रूप (NFC) में, वरना नियम चूकते थे
    R = [{k: unicodedata.normalize("NFC", v or "") for k, v in r.items()} for r in csv.DictReader(open(ROOT / f"data/gherav/api/gali{g}.csv", encoding="utf-8"))]
    out = ROOT / f"data/gherav/gali{g}"; out.mkdir(parents=True, exist_ok=True)
    have = set() if os.environ.get("JANCH") else {re.search(r"([\w-]{11})$", x["यूट्यूब"]).group(1) for x in json.load(open(ROOT / "data/bhajan.json"))["भजन"]}
    gp = ROOT / f"data/gherav/gemini/gali{g}.json"
    GEM.update({v: x for v, x in (json.load(open(gp, encoding="utf-8")) if gp.exists() else {}).items() if not (x.get("rakho") and "lite" in x.get("m", ""))})
    gjp = ROOT / "data/gherav/gujarati-chainal.json"
    GUJ = {l for l, v in (json.load(open(gjp, encoding="utf-8")) if gjp.exists() else {}).items() if v["guj"] >= 0.5}
    GUJ |= {r["चैनल_लिंक"] for r in R if r["चैनल"].strip() == "SADGURU VIDEO"}
    keep, drop = [], []
    for r in R:
        t = r["वीडियो_शीर्षक"]; v = r["youtube_link"][-11:]
        t = re.sub(re.escape(r["चैनल"]), " ", t, flags=re.I) if len(r["चैनल"]) > 6 else t
        why = ("1 मिनट से छोटा" if sec(r["अवधि"]) < 60 else "Shorts/रील/DJ/स्टेटस" if JUNK.search(t) else
               "पहले से साइट पर" if v in have else None)
        strong, weak, other = STRONG.search(t), WEAK.search(t), OTHER.search(t)
        t2 = re.sub(r"#\S+", " ", t)
        t2 = re.sub(r"(गायक|गायिका|स्वर|singer|tabla|तबला|ढोलक)[^|/#]*|भैरवी|भैरव ?दान|भेरू राणा|कालू दर्जी देशनोक", " ", t2, flags=re.I)
        strong, weak, other = STRONG.search(t2), WEAK.search(t2), OTHER.search(t2)
        spec = SPEC.search(t2)
        if not why and not (strong or weak): why = "माताजी का नहीं"
        # v41.8: पक्का तभी जब माँ का नाम/चिरजा हो और दूसरे देव/गीत का शब्द न हो; बाकी शक वाले Gemini के लिए रुकें
        if re.search(r"#\S*(comedy|कॉमेडी|news|vlog)", t, re.I): t2 += " comedy"
        chir = re.search(r"चिरजा|चीरजा|चिराज|chirja|chiraj|chirza", t2, re.I)
        hard = re.search(r"करणी ?सेना|karni ?sena|scorpio|corridor|economy|explained|मत्स्येंद्र|\bfort\b|किल्ला|sanctuary|उद्घाटन|व्याख्यान|dr\.? karni pratap|karni pratap|करणी ?प्रताप|मायरा|comedy|news|न्यूज|vlog|dance|डांस|नृत्य|katha|कथा|प्रवचन|birthday|wedding|लग्न|jokes|comedy|कॉमेडी|v/s|मुकाबला|भागवत|सुंदरकांड|sunderkand|गो ?माता|गौ ?माता|भोमिया|भैरव|भेरू|bheru|bhairav|माजीसा|भटियाणी|रामदेव|बालाजी|हनुमान|सांवरिया|कृष्ण|krishn|गुरु महिमा|चेतावनी|chetawani|kirtan|कीर्तन", t2, re.I)
        ok = not re.search(r"karni ?pratap|करणी ?प्रताप|करणी ?सेना|karni ?sena|explained|scorpio|comedy", t2, re.I) and ((spec and chir and not hard) or (spec and not other and not hard) or (chir and not other))
        if not why and gm_none(v) and not ok: why = "शक — Gemini जाँच बाकी"
        if not why and not strong and re.search(r"live streaming of|लाइव स्ट्रीम", t, re.I): why = "बिना नाम का लाइव"
        if not why and re.search(r"news|न्यूज़|न्यूज|media", r["चैनल"], re.I) and not re.search(r"चिरजा|chirja|भजन|bhajan|आरती|aarti|छंद|दर्शन|darshan", t, re.I): why = "ख़बर-चैनल (गीत नहीं)"
        if why: r["कारण"] = why; drop.append(r); continue
        gm = GEM.get(v)
        if gm is None and r["चैनल_लिंक"] in GUJ:  # गुजराती चैनल: नियम भरोसे लायक नहीं — Gemini पढ़ेगा तब
            r["कारण"] = "गुजराती चैनल — Gemini जाँच बाकी"; drop.append(r); continue
        if gm is not None:  # Gemini ने पढ़ा है — उसी का फ़ैसला (नियम सिर्फ़ जहाँ Gemini नहीं चला)
            if not gm.get("rakho"): r["कारण"] = "Gemini: " + (gm.get("karan") or "माताजी का नहीं"); drop.append(r); continue
            r["कलाकार"] = (gm.get("kalakar") or "").strip() or singer(t, r["विवरण"], r["चैनल_लिंक"])
            r["artist_english"] = gm.get("artist_english") or ""
            r["पहली_पंक्ति"] = (gm.get("tek") or "").strip() or tek(t)
            r["देवी"] = gm.get("devi") or "माताजी"
            if gm.get("granth") in ("देवियांण", "हरिरस"): r["नोट"] = (r["नोट"] + "; " if r["नोट"] else "") + "ग्रंथ: " + gm["granth"]
            if gm.get("prakar") == "दर्शन": r["नोट"] = (r["नोट"] + "; " if r["नोट"] else "") + "दर्शन"
            if re.search(r"\bis live\b|लाइव है", r["वीडियो_शीर्षक"], re.I) and not gm.get("kalakar"): r["नोट"] += "; लाइव दर्शन"
            r["नोट"] += "; Gemini"
            keep.append(r); continue
        if re.search(r"\bis live\b|लाइव है|live stream", r["वीडियो_शीर्षक"], re.I): r["नोट"] = (r["नोट"] + "; " if r["नोट"] else "") + "लाइव दर्शन"
        if strong and other and not re.search(r"चिरजा|chirja", t, re.I): r["नोट"] = (r["नोट"] + "; " if r["नोट"] else "") + "पक्का नहीं (दूसरे देव का भी नाम)"
        r["कलाकार"] = singer(t, r["विवरण"], r["चैनल_लिंक"])
        r["पहली_पंक्ति"] = tek(t)
        hits = [(m.start(), d) for rx, d in DEVI if (m := re.search(rx, t, re.I))]
        r["देवी"] = min(hits)[1] if hits else "माताजी"
        if re.search(r"देवियांण|deviyan", t, re.I): r["नोट"] += "; ग्रंथ: देवियांण"
        if re.search(r"हरिरस|hariras", t, re.I): r["नोट"] += "; ग्रंथ: हरिरस"
        if re.search(r"live|लाइव", t, re.I) and re.search(r"दर्शन|darshan|आरती|aarti", t, re.I) and not r["कलाकार"]: r["नोट"] += "; दर्शन"
        keep.append(r)
    cols = ["वीडियो_शीर्षक", "youtube_link", "चैनल", "कलाकार", "artist_english", "views", "likes", "अपलोड_तारीख", "अवधि", "पहली_पंक्ति", "देवी", "नोट", "रचनाकार"]
    with open(out / "all.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(keep)
    with open(out / "api-chhoda.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["कारण"], extrasaction="ignore"); w.writeheader(); w.writerows(drop)
    print(f"गली {g}: कुल {len(R)} → रखे {len(keep)}, छोड़े {len(drop)}", collections.Counter(r["कारण"] for r in drop))
    print(collections.Counter(r["कलाकार"] for r in keep).most_common(40))
