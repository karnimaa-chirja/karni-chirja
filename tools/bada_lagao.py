#!/usr/bin/env python3
"""बड़ी गठरी का नतीजा साइट तक (v221): bada.py से आए natija को पाठ, अर्थ और हर छोटी जानकारी समेत लगाना.
विक्रम जी (03-01-2027, 00:01): "जो भी अतिरिक्त जानकारी दी गई है सारी की सारी ऐप में दर्ज करनी है, कुछ भी पीछे नहीं रहना चाहिए… जिस तरीके से कवि ने लिखी है उसी तरीके से रहनी चाहिए।"
  python3 tools/bada_lagao.py sudh <गठरी>       → आई फ़ाइलों की बोली साइट लायक: "मेरा पाठ", "ZIP", "सूची में" जैसी अंदर की बातें हटाकर; क्या बचा जो हाथ से देखना है
  python3 tools/bada_lagao.py naya <गठरी> <फ़ाइल> [id,…]   → नई रचना (रूप क): pari.py की ही जाँच, फिर वही lagao. {?} हो तो चलता है, पर उसी छंद के नीचे नोट के साथ
  python3 tools/bada_lagao.py purana <गठरी> <फ़ाइल>        → साइट वाली रचना (रूप ख): पुस्तक का पाठ मुख्य, पहले का हर अलग शब्द, टीका और शब्दार्थ छंद के नीचे; पुस्तक में न हो वह छंद भी रहे
  python3 tools/bada_lagao.py jankari <गठरी>    → JANKARI.csv की हर पंक्ति: data/sangrah/jankari/<कवि>__<रचना>.json (अपने पेज पर) और _<काम>.json (जिसका पेज अभी नहीं; /sahitya/jankari/ पर). एक भी न छूटे, गिनती मिलती है
  python3 tools/bada_lagao.py ginti              → कितनी जानकारी कहाँ
फ़ाइल → रचना का मेल और हाथ की सुधार NAAM में. कच्ची फ़ाइलें docs/dingal-granth/pari/<गठरी छोटे में>/ में ज्यों की त्यों; वे कभी नहीं बदलतीं."""
import csv, difflib, io, json, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import chhapa, pari
S = R / "data/sangrah"; J = lambda p: json.loads(p.read_text(encoding="utf-8")); PD = R / "docs/dingal-granth/pari"; JD = S / "jankari"
kachcha = lambda g: PD / g.lower(); saf = lambda g: PD / (g.lower() + "-saf")
# काम → साइट की रचना(एँ). "*" = इस काम की हर जानकारी; नहीं तो फ़ाइल के भीतर के शीर्षक से
GHAR = {"VIRUD-1": "dursa-adha/virud-chhihattari", "DRAUPADI-1": "ramnath-kaviya/draupadi-vinay", "GOGADE-1": "pahadkhan-adha/gogade-rupak", "KESARI-1": "kesari-singh-ji/chetavani-ra-chungatya", "NAGDAMAN-1": "sanyaji-jhula/nagdaman"}
TEEKA = {"VIRUD-1": "टीका (ठाकुर भूरसिंह शेखावत, महाराणा यशप्रकाश)", "DRAUPADI-1": "संपादक कन्हैयालाल सहल की बात (इस साइट के शब्दों में)", "GOGADE-1": "पुस्तक की टिप्पणी"}
KITAB = {"VIRUD-1": {"नाम": "महाराणा यशप्रकाश", "संपादक": "ठाकुर भूरसिंह शेखावत, मलसीसर (संग्रह और टीका)", "प्रकाशक": "पता नहीं", "साल": "1926 (इसी नाम की पुस्तक के मुखपृष्ठ से)", "पन्ना": "98-118"},
         "DRAUPADI-1": {"नाम": "द्रौपदी-विनय अथवा करुण-बहत्तरी", "संपादक": "कन्हैयालाल सहल", "प्रकाशक": "बंगाल-हिंदी-मंडल, पिलानी शाखा", "साल": "संवत् 2010 (लगभग 1953)", "पन्ना": "17-43"},
         "GOGADE-1": {"नाम": "वीरवांण (राजस्थान पुरातन ग्रंथमाला 33), परिशिष्ट 1", "संपादक": "रानी लक्ष्मीकुमारी चूंडावत", "प्रकाशक": "राजस्थान प्राच्यविद्या प्रतिष्ठान, जोधपुर", "साल": "1960", "पन्ना": "1-32"}}
LEKH = {}
def lekh_naam(n):
    if not LEKH: LEKH.update({str(r["id"]): r["t"] for r in J(R / "data/kosh/charans-org.json")["rows"]} if (R / "data/kosh/charans-org.json").exists() else {})
    return LEKH.get(n, "")
BOLI = [(r"छंदों (का अर्थ|के अर्थ) मेरा|; ?छंदों का अर्थ मेरा", ""), (r"मेरा पाठ \([^)]*साफ़ नहीं\): ?", "अर्थ और तुक से यह लगता है (पन्ने पर साफ़ नहीं): "), (r"; मैंने जोड़े नहीं", "; यहाँ जोड़े नहीं गए"), (r"; मैंने उन्हें शब्दार्थ में नहीं लिया", "; इसलिए वे शब्दार्थ में नहीं लिए गए"), (r"कुछ मैंने (.{3,40}?) से चुने हैं", r"कुछ \1 से चुने गए हैं"), (r"कुछ मैंने (.{3,40}?) से भरी थीं", r"कुछ \1 से भरी गई थीं"), (r"नीचे “मेरा पाठ”", "नीचे शायद वाला पाठ"), (r"मेरा पाठ: ?", "यहाँ शायद: "), (r"(नंबर|हिस्से और नंबर|हिस्से) मेरे हैं", r"\1 इस साइट के दिए हैं"),
        (r"बिंदु के बाद का अंक मेरा है", "बिंदु के बाद का अंक इस साइट का दिया है"), (r"मुझे पक्का नहीं", "पक्का नहीं"), (r"नाम सूची में पुस्तक की अनुक्रमणिका से आया है", "नाम पुस्तक की अनुक्रमणिका से है"), (r"सूची में यही पंक्ति", "पुस्तक की अनुक्रमणिका में यही पंक्ति"),
        (r"मिलाना बाकी: ", "दूसरी प्रति से मिलाना बाकी: "), (r"सूची से बाहर( नया)?: ?", ""), (r"टीका मेरे शब्दों में", "टीका इस साइट के शब्दों में"), (r"(?<![ऀ-ॿ])मेरे शब्दों में", "इस साइट के शब्दों में"), (r"\*\*", ""), (r"साइट का पाठ", "ज्ञान-कोश का पाठ"), (r"साइट (?:पर|में)(?= |:|,)", "ज्ञान-कोश में"), (r"इस ज्ञान-कोश", "ज्ञान-कोश"), (r"साइट(?=:| “)", "ज्ञान-कोश"), (r"(पुस्तकालय|अनुक्रमणिका)", r"\1"), (r"काम की सूची में [^;।]{2,60} (?:लिखा|लिखी) (?:था|थी); ?", ""), (r"; ?(?:काम की )?सूची में (?:यह )?(?:बिना नाम का|नहीं) (?:था|थे)", ""), (r"^(?:काम की )?सूची में नहीं था[,;] ?", ""), (r"कवि का नाम काम की सूची से, ?", ""), (r"नक्शाघर में नहीं है; ?", ""), (r"(?:काम की )?सूची में जन्म का[^;]*; ?", ""), (r"उतारा नहीं", "पूरा गीत यहाँ अभी नहीं दिया"), (r"मिला, पूरा पढ़ना बाकी", "पूरा पढ़ना बाकी")]
def saaf(t, L=None):
    for a, b in HAATH: t = t.replace(a.lstrip("@%"), b.lstrip("@%")) if a[0] not in "@%" else t
    for a, b in BOLI: t = re.sub(a, b, t)
    def lk(m):
        N = re.findall(r"\d{3,5}", m[2])
        if L is not None: L.extend(int(x) for x in N)
        return m[1] + "ज्ञान-कोश के लेख " + " और ".join(f"“{lekh_naam(x) or x}”" for x in N)
    t = re.sub(r"(इसी |आपकी )?साइट (?:के|का) (?:लेख|पन्ने) ((?:\d{3,5})(?:(?:, | और )\d{3,5})*)", lambda m: lk({1: "इसी साइट के ", 2: m[2]}), t)
    return t.replace("साइट के उसी लेख में", "ज्ञान-कोश के उसी लेख में").strip()
KARNI = """@id karni-geet-manjari
@कवि anek-kavi
@शीर्षक माँ करणी के दो पुराने गीत
@उपशीर्षक बारठ दौलतसिंघ का मंगळ-गीत, और महाराजा करणसिंह की अपनी पुकार
@विधा गीत
@माँ karni
@विषय shakti-stuti
@पुस्तक गीत-मंजरी (श्री सादूळ प्राच्य ग्रंथमाळा)
@संपादक भूमिका सी. कुन्हन राजा, प्रस्तावना नरोत्तमदास स्वामी
@प्रकाशक अनूप संस्कृत लाइब्रेरी, बीकानेर
@साल 1944
@पन्ना 3-4, 54-55
@परिचय अनूप संस्कृत लाइब्रेरी की गीत-मंजरी बीकानेर के राजाओं के गीतों की पुस्तक है, पर वह राजा से नहीं, माँ करणी से शुरू होती है। पहला गीत वही मंगळ-गीत है, बारठ दौलतसिंघ का कहा हुआ।
@परिचय दूसरा गीत पुस्तक का छब्बीसवाँ है। उसके नीचे कवि का नाम छपा है: महाराजा करणसिंह। बादशाह की फ़ौज सामने थी और राजा ने माँ को पुकारा। पुस्तक के अनुसार यह गीत देशनोक के रातीजगे में गाया जाता रहा है।
@झलक बादशाह की फ़ौज सामने है और राजा कहता है: आई, करण तुम्हारी ओट में है। बीकानेर देशनोक की पीठ पीछे बैठा है, फिर कोट क्यों पलटे?|2.1.1
"""
HAATH = [(" कारण: पुस्तक संवत् 2010 (1953 के आसपास) की है, उनकी टीका पर अभी अधिकार हो सकता है।", ""), ("%टी०:", "%टीका:"), ("काम की सूची में कवि “वीरमदे” लिखा था; पन्ने पर हर जगह “वीरधवळ” है।", "कवि का नाम पन्ने पर हर जगह “वीरधवळ” छपा है।"), (" काम की सूची में जगह का नाम “पलाळद” लिखा था; पन्ने पर “पखाळद” है।", " जगह का नाम पन्ने पर “पखाळद” है।"), ("मेरा पाठ (अर्थ से): ", "अर्थ से यहाँ शायद: "), ("मेरा पाठ (तुक से): ", "तुक से यहाँ शायद: "),
         ("जो मैंने पाठ में नहीं रखा, यहाँ लिख दिया", "जो पाठ में नहीं रखा, यहाँ लिख दिया है"), ("; वे सूची में नहीं थे।", "।"), ("पूरे नाराच में अर्थ मेरा है; पुस्तक में टीका नहीं।", "पूरे नाराच का अर्थ इस साइट के लिए तैयार किया गया है; पुस्तक में टीका नहीं।"), ("हिंदी अर्थ मेरा", "हिंदी अर्थ इस साइट का"),
         ("यह पन्ना सूची में नहीं था; गीत की टीका यहाँ पूरी होती है, इसलिए पढ़ा। ", "गीत की टीका इस पन्ने पर पूरी होती है। "),
         ("@झलक बादशाह की चढ़ाई सामने थी और महाराजा ने सिर्फ़ इतना कहा: माँ, बीकानेर देशनोक की पीठ पीछे बैठा है, फिर कोट पलटे कैसे?|5.1.3", "@झलक अटक के किनारे कुल्हाड़ियों से बादशाह के जहाज़ काट दिए गए। तलवार तौलकर करणसिंह ने बस इतना कहा: जब तक मैं खड़ा हूँ, कोई जोखिम नहीं।|4.3.3"),
         ("@शीर्षक गीत-मंजरी: गीत 22 से 42", "@शीर्षक गीत-मंजरी: गीत 22 से 42"), ("उसके ठीक बाद महाराजा करणसिंहजी की अपनी बनाई माँ करणी से पुकार है, जो पुस्तक के अनुसार देशनोक में रातीजगे की रात गाई जाती रही है।", "उसके ठीक बाद पुस्तक में महाराजा करणसिंहजी की अपनी बनाई माँ करणी से पुकार (गीत 26) है; वह यहाँ “माँ करणी के दो पुराने गीत” में अलग दी है।"), ("@कवि anek-kavi\n@शीर्षक सूर्यमल्ल", "@कवि suryamal-mishran\n@शीर्षक सूर्यमल्ल")]
SHAK = re.compile(r"ZIP|(?<![ऀ-ॿ])(मैंने|मुझे|मेरा पाठ|मेरे शब्द|आपकी)(?![ऀ-ॿ])|(?<!अनु)सूची (में|से)|kaam|जाँच में|JANKARI|REPORT|\bAI\b|Claude|Duet|Perplexity")
def karni(o):
    """गीत-मंजरी के माँ करणी वाले दो गीत (1 और 26) अपनी रचना में, ताकि माँ के पेज पर मिलें; बाकी 40 राजाओं वाले संग्रह में"""
    K = []
    for f, n, h in (("GEETMANJARI-1", 0, "राव बीकोजी से महाराजा दळपतसिंहजी तक बीकानेर के राजाओं के डिंगल गीत"), ("GEETMANJARI-2", 4, "")):
        p = o / (f + ".txt"); a, *Z = re.split(r"^(?==)", p.read_text(encoding="utf-8"), flags=re.M); K.append(Z.pop(n))
        b = re.search(r"^@झलक .*\|(\d+)\.", a, re.M); z = int(b[1])
        if f == "GEETMANJARI-1":
            a = a.replace(f"|{z}.", f"|{z - 1}."); a = re.sub(r"^@शीर्षक .*", "@शीर्षक गीत-मंजरी: गीत 2 से 21", a, flags=re.M); a = re.sub(r"^@उपशीर्षक .*", "@उपशीर्षक " + h, a, flags=re.M); a = re.sub(r"^@पन्ना .*", "@पन्ना 5-44", a, flags=re.M)
            a = re.sub(r"^@परिचय पहला गीत .*", "@परिचय पुस्तक का पहला गीत राजा का नहीं, माँ करणी का है; वह “माँ करणी के दो पुराने गीत” में अलग दिया है। यहाँ राव बीकोजी, राव लूणकरणजी, राव जैतसीजी, राव कल्याणसिंहजी, महाराजा रायसिंहजी, पृथ्वीराजजी और महाराजा दळपतसिंहजी के गीत हैं।", a, flags=re.M)
        p.write_text(a + "".join(Z), encoding="utf-8"); S2 = a
    (o / "KARNI-GEET.txt").write_text(KARNI + "".join(K), encoding="utf-8")
def sudh(g):
    o = saf(g); o.mkdir(exist_ok=True); n = 0
    for f in sorted(kachcha(g).glob("*.txt")):
        if f.stem.endswith("-saar"): continue
        L, T = [], []
        for l in f.read_text(encoding="utf-8").splitlines():
            if l and l[0] in "~>^%@" and not l.startswith("@साइट"): l = l[0] + saaf(l[1:], L)
            T.append(l)
            if l and l[0] in "~>^@" and not l.startswith("@साइट") and SHAK.search(l): print(f"  देखो {f.stem}: {l[:200]}"); n += 1
        if L: T.insert(1, "@लेख " + " ".join(map(str, dict.fromkeys(L))))
        t = "\n".join(T) + "\n"
        for a, b in HAATH: t = t.replace(a, b)
        (o / f.name).write_text(t, encoding="utf-8")
    if (o / "GEETMANJARI-1.txt").exists(): karni(o)
    print(f"✓ साफ़ प्रतियाँ: {o.relative_to(R)} | हाथ से देखने लायक {n}")
ADH = "पुस्तक के पन्ने पर यह अक्षर साफ़ नहीं छपा; जहाँ {?} है, वहाँ अंदाज़े से नहीं भरा।"
def naya(g, f, I=""):
    """pari.dosh की हर जाँच वही; सिर्फ़ {?} की रोक नोट से खुलती है"""
    p = saf(g) / (f + ".txt"); T = []; cur = None
    L = p.read_text(encoding="utf-8").splitlines(); i = 0
    while i < len(L):  # {?} वाले छंद के नीचे नोट हो, न हो तो जोड़ो
        T.append(L[i])
        if re.match(r"\d+\|", L[i]) and "{?}" in L[i]:
            j = i + 1; B = []
            while j < len(L) and not re.match(r"\d+\||=", L[j]): B.append(L[j]); j += 1
            T += [x for x in B if x] + ([] if any("{?}" in x and x[0] == "~" for x in B) else ["~" + ADH]); i = j; continue
        i += 1
    p.write_text("\n".join(T) + "\n", encoding="utf-8"); pd = pari.dosh
    def naram(x): M, Z, o = pd(x); return M, Z, [y for y in o if "{?}" not in y]
    pari.dosh = naram
    try: pari.lagao(str(p), I)
    finally: pari.dosh = pd
def padho_kh(p):
    """रूप ख की फ़ाइल → [{"s"} या {"k": अंक, "l", "~", "&", "s0": साइट का छंद}], ऊपर की बातें"""
    X, U, khand = [], [], 0
    for l in p.read_text(encoding="utf-8").splitlines():
        if not l or re.match(r"\[n\d+", l) or l.startswith("@लेख"): continue
        if l[0] == "=": khand += 1; continue
        if khand > 1: continue
        if l[0] == ":": X.append({"s": l[1:].strip()})
        elif m := re.match(r"(\d+(?:\.\d+)?)\|(.*)", l): X.append({"k": m[1], "l": m[2].split("|"), "~": [], "s0": None})
        elif not any("l" in x for x in X):
            if l[0] in "~^": U.append(l[1:].strip())
        else:
            c = next(x for x in reversed(X) if "l" in x)
            if l.startswith("@साइट"): c["s0"] = int(m[1]) if (m := re.match(r"@साइट (\d+)", l)) else 0
            elif l[0] == "&": c["&"] = l[1:]
            elif l[0] in "~^%":
                t = l[1:].strip()
                if not t.startswith("साइट से फ़र्क़") and not re.match(r"साइट “", t) and "पन्ना ख़ाली है" not in t: c["~"].append((l[0], t))
    return X, U
NAYE = json.loads((PD / "bada-naye-arth.json").read_text(encoding="utf-8")) if (PD / "bada-naye-arth.json").exists() else {}  # पुस्तक के पाठ से अर्थ बदल गया, वहाँ हाथ से लिखा {काम: {छंद: "भावार्थ|शब्द|विचार|प्रसंग"}}
def nk(t):
    """वर्तनी के फ़र्क़ से परे: अलख/अलष, विसद/बिसद, मैं/मे"""
    t = re.sub("[ंँः़्]", "", t.replace("ष", "ख").replace("श", "स").replace("ब", "व").replace("ण", "न").replace("ळ", "ल").replace("ऊ", "उ").replace("ई", "इ")); return t.replace("ी", "ि").replace("ू", "ु").replace("ै", "े").replace("ौ", "ो")
def shabd_bitha(w, L):
    """पुराने पाठ का कठिन शब्द पुस्तक की वर्तनी में; छंद में हो ही नहीं तो None"""
    T = chhapa.shabd(L); k = w.split(); N = [" ".join(T[i:i + len(k)]) for i in range(len(T) - len(k) + 1)]
    m = difflib.get_close_matches(nk(w), [nk(x) for x in N], 1, .78); return next(x for x in N if nk(x) == m[0]) if m else None
def purana(g, f):
    X, U = padho_kh(saf(g) / (f + ".txt")); q = GHAR[f]; d = J(S / f"rachna/{q}.json"); ar = S / f"arth/{q}.json"; A = J(ar) if ar.exists() else {"पोस्ट": [], "p": []}; bh = S / f"bhav/{q}.txt"; assert len(d["खंड"]) == 1
    if "पुस्तक" in d: sys.exit("यह रचना पहले पुस्तक से मिल चुकी है")
    N = []  # जिस जोड़ी का अलग अर्थ नहीं, वह अपने पहले वाली के साथ (लंबे छंद में अर्थ 4-6 जोड़ियों पर साथ है)
    for x in X:
        if "l" in x and "&" not in x and not x["s0"] and N and "l" in N[-1] and not N[-1]["s0"]: N[-1]["l"] += x["l"]; N[-1]["~"] += x["~"]; continue
        N.append(dict(x))
    N = [x for i, x in enumerate(N) if "l" in x or (i + 1 < len(N) and "l" in N[i + 1] and x["s"] != next((y["s"] for y in reversed(N[:i]) if "s" in y), None))]
    P = [(i, x) for i, x in enumerate(d["खंड"][0]["p"]) if "l" in x]; kahan = {x["s0"]: x for x in N if x.get("s0")}; chhoote = [n for n in range(1, len(P) + 1) if n not in kahan]
    if chhoote: N.append({"s": "पहले साइट पर था, इस पुस्तक में नहीं"})
    for n in chhoote: c = {"k": "", "l": P[n - 1][1]["l"], "~": [("~", "यह छंद ज्ञान-कोश के पाठ में है; इस छपी पुस्तक में नहीं मिला।")], "s0": n, "जैसा": 1}; N.append(c); kahan[n] = c
    jag = {id(x): i for i, x in enumerate(N)}; naksha = {P[n - 1][0]: jag[id(x)] for n, x in kahan.items()}; B = {}; dhyan = []
    for l in bh.read_text(encoding="utf-8").splitlines() if bh.exists() else []:
        if m := re.match(r"#?(\d+)\|(.*)", l): B[int(m[1])] = m[2]
    A["p"] = [[z, naksha.get(j, -1 if j < 0 else len(N) - 1), b] for z, j, b in A["p"]]; O = []; V = 0; tk = TEEKA.get(f, "पुस्तक की टिप्पणी")
    for i, x in enumerate(N):
        if "l" not in x: continue
        V += 1; a = x.get("&") or NAYE.get(f, {}).get(x["k"]) or B.get(x["s0"] or 0, "")
        a = re.sub(r"^\(जोड़ी [^)]*\) ?", "", a); w = (a.split("|") + ["", "", ""])[:4]; ml = pari.vyanjan(" ".join(x["l"])); W = [y.strip() for y in w[1].split(";") if "=" in y]; ok = [y if pari.vyanjan(y.split("=")[0]) in ml else (z + "=" + y.split("=", 1)[1]) if (z := shabd_bitha(y.split("=")[0].strip(), x["l"])) else None for y in W]; ga = [y for y, z in zip(W, ok) if not z]; w[1] = "; ".join(z for z in ok if z); dhyan += [(V, y) for y in ga]
        if w[0].strip() or w[1]: O.append(f"#{V}|" + "|".join(w).rstrip("|"))
        elif not any(y[1] == i and y[2].get("c") for y in A["p"]): sys.exit(f"छंद {x['k']} का अर्थ नहीं")
        if x["s0"] and not x.get("जैसा") and (o := chhapa.alag(P[x["s0"] - 1][1]["l"], x["l"])): A["p"].append([0, i, {"x": "पहले साइट पर (ज्ञान-कोश से) यह पाठ था: " + "; ".join(f"“{s}”" + (f" की जगह पुस्तक में “{c}”" if c else " पुस्तक में नहीं") if s else f"पुस्तक में “{c}” ज़्यादा" for s, c in o) + "।"}])
        if ga: A["p"].append([0, i, {"x": "पहले के पाठ के शब्द: " + " · ".join(y.replace("=", " = ", 1) for y in ga)}])
        for k, t in x["~"]:
            m = re.match(r"(टीका|टी०|शब्दार्थ|टिप्पणी): ?(.*)", t); t = (("पुस्तक का शब्दार्थ: " if m[1] == "शब्दार्थ" else tk + (" · टिप्पणी" if m[1] == "टिप्पणी" else "") + ": ") + m[2]) if m else tk + ": " + t if k == "%" else t
            A["p"].append([0, i, {"x": t}])
    A["p"] = [[0, -1, {"x": u}] for u in U] + A["p"]; K = KITAB[f]
    d["खंड"][0]["p"] = [{"s": x["s"]} if "s" in x else {"l": x["l"]} for x in N]; d["छपा_भावार्थ"] = True; d["छंद"] = V; d["पंक्तियाँ"] = sum(len(x.get("l", [])) for x in N); d["पुस्तक"] = {**K, "नोट": f"छपा पन्ना {K['पन्ना']}। मूल पाठ पुस्तक जैसा है; ज्ञान-कोश वाले पहले के पाठ में जहाँ शब्द अलग थे, वे उसी छंद के नीचे लिखे हैं।"}
    (S / f"rachna/{q}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); ar.parent.mkdir(exist_ok=True); ar.write_text(json.dumps(A, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"); bh.write_text(f"# {d['शीर्षक']}\n!विचार\n" + "\n".join(O) + "\n", encoding="utf-8")
    jh = S / "jhalak.txt"; T = []
    for l in jh.read_text(encoding="utf-8").rstrip("\n").split("\n"):  # झलक की पंक्ति नई जगह पर
        if l.startswith(q + "|") and (m := re.search(r"\|0\.(\d+)((?:\.\d+)?)$", l)): l = l[:m.start()] + f"|0.{naksha[int(m[1])]}{m[2] if f != 'GOGADE-1' else ''}"
        T.append(l)
    jh.write_text("\n".join(T) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(R / "tools/mohar.py"), "badla", "s/" + q, f"छपी पुस्तक से मिलाया: {K['नाम']}, पन्ना {K['पन्ना']}"], check=True)
    print(f"✓ {q}: पहले {len(P)}, अब {V} छंद; पुस्तक में न मिले {len(chhoote)}; नोट {len(A['p'])}; छंद में न मिलने से हटे शब्द {len(dhyan)}", dhyan[:4])
AAM = {"RUKHMANI-2": "RUKHMANI-1", "KESARI-3": "KESARI-2"}  # एक ही किताब की दो किस्त
KISM = [("किस्से और मौके", r"किस्सा|प्रसंग|युद्ध|रिश्ता|उल्लेख"), ("माँ और देवी", r"देवी|माँ"), ("कवि और सम्मान", r"कवि$|कवि |सम्मान|राजा"), ("तारीख और जगह", r"तारीख|संवत्|जगह|समय|गाँव"), ("दूसरी रचनाएँ और पोथियाँ", r"रचना|पोथी|पुस्तक|संग्रह"), ("पाठ-भेद", r"पाठ-भेद|फ़र्क़"), ("मूल पंक्ति और उसका अर्थ", r"मूल \+|टीका|अनुवाद|विचार"), ("छपाई और पाठ की बात", r"छपाई|पाठ|टिप्पणी|स्कैन"), ("कठिन शब्द", r"शब्द")]
kism = lambda k: next((i for i, (_, r) in enumerate(KISM) if re.search(r, k)), 0)
def kisne(t):
    if t.startswith("मेरा"): return ""
    return saaf(re.sub(r",? ?(शब्द|अर्थ) मेरे?$", " (इस साइट के शब्दों में)", re.sub(r"; अर्थ मेरा$", "", t))).replace(", अर्थ मेरा", " (अर्थ इस साइट का)")
def milan():
    """फ़ाइल के भीतर का शीर्षक → साइट का पाठ"""
    M = {}
    for f in (S / "rachna").glob("*/*.json"):
        d = J(f)
        for i, z in enumerate(d["खंड"], 1):
            if z.get("t"): M.setdefault(z["t"], (f"{f.parent.name}/{f.stem}", i))
    return M
def jankari(g):
    A = list(csv.DictReader(io.StringIO((kachcha(g) / "JANKARI.csv").read_text(encoding="utf-8-sig")))); M = milan(); G = defaultdict(list); hai = {f"{f.parent.name}/{f.stem}" for f in (S / "rachna").glob("*/*.json")}; KF = {}
    SH = defaultdict(list)
    for f in kachcha(g).glob("*.txt"):
        if q := re.match(r"[A-Z]+-\d+", f.stem): SH[q[0]] += [l[1:].split("|")[0] for l in f.read_text(encoding="utf-8").splitlines() if l[:1] == "="]
    for f in saf(g).glob("*.txt"):  # एक काम की एक ही रचना लगी हो तो बाकी पंक्तियाँ भी उसी पर
        t = f.read_text(encoding="utf-8"); i, k = re.search(r"^@id (\S+)", t, re.M), re.search(r"^@कवि (\S+)", t, re.M)
        if i and k and (q := re.match(r"[A-Z]+-\d+", f.stem)) and f"{k[1]}/{i[1]}" in hai: KF[q[0]] = "" if q[0] in KF else f"{k[1]}/{i[1]}"  # दो फ़ाइलें हों तो अंदाज़ा नहीं
    KF = {k: v for k, v in KF.items() if v}
    for r in A:
        k, v = M.get(r["किसके बारे में"], ("", 0)); k, v = (k, v) if r["काम"] not in GHAR else ("", 0); s = r["किसके बारे में"].strip()
        if not k and r["काम"] not in GHAR and len(s) > 7 and len(c := [x for x in SH.get(r["काम"], []) if s in x or x in s]) == 1: k, v = M.get(c[0], ("", 0))
        if not k: k = GHAR.get(r["काम"]) or KF.get(r["काम"], "_" + AAM.get(r["काम"], r["काम"]))
        x = [kism(r["किस्म"]), v, saaf(r["मूल जैसा छपा"]), saaf(r["अर्थ या अनुवाद"]), kisne(r["किसने लिखा"]), "" if v else saaf(r["किसके बारे में"]), r["छपा पन्ना"], "; ".join(y for y in re.split(r"; ?", saaf(r["नोट"])) if y and not re.match(r"(काम की )?सूची (में|से)|नक्शाघर|दूसरी प्रति से मिलाना बाकी: स्कैन में", y)), r["किस्म"], r["काम"]]; G[k].append(x)
    JD.mkdir(exist_ok=True)
    for k, L in G.items():
        p = JD / (k.replace("/", "__") + ".json"); O = J(p) if p.exists() else []; O = [x for x in O if x[9] not in {y[9] for y in L}] + L; p.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in O) + "\n]\n", encoding="utf-8")
    assert sum(map(len, G.values())) == len(A); print(f"✓ {len(A)} पंक्तियाँ, एक भी नहीं छूटी:", {k: len(v) for k, v in G.items()})
    for x in [y for L in G.values() for y in L]:
        if SHAK.search(" ".join(map(str, x[2:8]))): print("  देखो", [str(y)[:160] for y in x])
def ginti():
    for f in sorted(JD.glob("*.json")): L = J(f); print(f"{f.stem:55} {len(L):5}", dict(Counter(KISM[x[0]][0] for x in L)))
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("sudh", "naya", "purana", "jankari", "ginti"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
