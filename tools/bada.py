#!/usr/bin/env python3
"""बड़ा थैला (v219): एक खाते के लिए रात भर का काम, कई छोटे थैले एक ही ZIP में, क्रम से. नियम एक बार, हर काम का अपना फ़ोल्डर, और Duet के लिए अपना जाँच-औज़ार भीतर.
  python3 tools/bada.py bana <नाम> <काम,काम,…> [फ़ोल्डर]   → <नाम>-Duet-ko.zip (काम data/gherav/thaila.json की कतार के नाम)
  python3 tools/bada.py diya <नाम> "<किसे>"               → उस ZIP के सब काम "दी"
  python3 tools/bada.py aayi <नाम> <natija.zip>            → क्या-क्या लौटा, उसी जाँच से; पूरे कामों पर "आई"
सूची data/gherav/bada.json. नतीजा लगाने का रास्ता वही: docs/HAWALA-CLAUDE2.md हिस्सा 5, pari.py, chhapa.py."""
import contextlib, inspect, io, json, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import nakshaghar as ng, pari, thaila as th
F = R / "data/gherav/bada.json"; J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
JAY = "जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।"
SD = JAY + """
यह नया और बड़ा काम है, नाम "{nm}"। इसमें {g} काम हैं, सब इसी ZIP में। शुरू करने की, और एक के बाद एक सब करने की, मेरी पूरी हाँ है। बीच में मुझसे कुछ मत पूछना। इस बातचीत का कोई पुराना काम मत उठाना।

**मैं क्या कर रहा हूँ:** पुराने चारण और डिंगल साहित्य को एक जगह, सबके लिए निःशुल्क जमा कर रहा हूँ। कौन-सी रचना किस किताब के किस पन्ने पर है, यह महीनों की खोज से मिल चुका है। अब वे पन्ने web browser में खोलकर पढ़ने और लिखने हैं।

## शुरू कैसे करना है
1. ZIP खोलो। `NIYAM.md` पूरा पढ़ो, एक ही बार।
2. नीचे की सूची में ऊपर से पहला काम लो। सिर्फ़ उसी का फ़ोल्डर खोलो, उसका `kaam.md` पढ़ो, काम करो, नतीजा `natija/` में लिखो।
3. `python3 jaanch.py dekho <काम का नाम>` चलाओ। जो ग़लती बताए, ठीक करो।
4. बिना पूछे अगला काम। क्रम मत बदलो: सबसे ज़रूरी ऊपर है, ताकि जहाँ भी रुकना पड़े, सबसे अच्छा काम हो चुका हो।

## काम, इसी क्रम से
{suchi}

## खर्च: सलीके से, पूरी ताक़त से नहीं
जल्दी नहीं है, आराम से चलना है। लिमिट पन्ने पढ़ने और लिखने में लगे, और किसी चीज़ में नहीं।
- **एक समय में एक काम, एक पन्ना।** सहायक (subagent) नहीं, दो काम साथ नहीं, कई टैब नहीं।
- पन्ने का चित्र सीधे पते से खोलो (`…/page/nNN_w1000.jpg`)। अक्षर साफ़ न हों तभी `_w1600`; तब भी न खुलें तो सिर्फ़ उस हिस्से का बड़ा चित्र। किताब का पूरा पेज, उसका मेन्यू या OCR मत खोलो।
- **एक पन्ना दो बार:** एक बार पढ़कर लिखने को, एक बार मिलाने को। तीसरी बार सिर्फ़ उस पंक्ति के लिए जहाँ {{?}} है।
- पढ़ा हुआ पाठ सीधे फ़ाइल में लिखो। बातचीत में मत दोहराओ, लंबी रिपोर्ट मत दो। हर काम के बाद एक पंक्ति: नाम, कितने पन्ने, कितने {{?}}।
- अगले कामों की फ़ाइलें पहले से मत पढ़ो। `nakshaghar.xlsx` सिर्फ़ खोज वाले काम में, और वह भी script से छाँटकर, पूरी कभी नहीं।
- पन्ना न खुले: एक मिनट बाद एक बार और; फिर भी नहीं तो `natija/REPORT.md` में लिखो और आगे बढ़ो। किसी एक पन्ने या अक्षर पर अटके मत रहो।

## सँभालकर रखना
- हर 5 पन्ने पर फ़ाइल सहेजो।
- **हर {har}काम के बाद, और रोज़ की लिमिट ख़त्म होने से पहले भी,** `python3 jaanch.py zip` चलाओ और `{nm}-natija.zip` मुझे दे दो (नाम हर बार यही)। लिमिट अचानक ख़त्म हो तो भी मेरे पास सब रहे।
- रुकना पड़े और मैं बाद में सिर्फ़ "आगे चलो" लिखूँ: `python3 jaanch.py haal` बताएगा कि कहाँ से उठाना है।

## आख़िर में
सब हो जाए, या लिमिट ख़त्म होने लगे: `python3 jaanch.py zip`, फिर `{nm}-natija.zip` दो, और 6-8 पंक्ति में बताओ: कौन-से काम पूरे, कौन-सा आधा और किस पन्ने पर, सबसे अच्छी चीज़ क्या मिली, कहाँ {{?}} बचे। फिर रुक जाओ।

GitHub, मेरी वेबसाइट, Google Drive या मेरे किसी ऐप को मत छूना। किसी साइट पर खाता मत बनाना, कुछ मत ख़रीदना।
"""
def prompt_hisse():
    t = (R / "docs/PARI-PROMPT.md").read_text(encoding="utf-8").split("<!-- पढ़ने का प्रॉम्प्ट -->")[1].split("<!-- /पढ़ने का प्रॉम्प्ट -->")[0]
    kh = t[t.index("## ख."):t.index("## ग.")].strip(); ga = t[t.index("## ग."):t.index("## घ.")].strip(); return kh, ga
def niyam(nm):
    kh, ga = prompt_hisse(); g = (R / "docs/arth-gahrai.md").read_text(encoding="utf-8"); nam = g[g.index("## नमूने"):g.index("**वही रचना, दोहा 8")].strip(); ban = g[g.index("## बनावटी"):g.index("- अर्थ किसी कवि")].strip()
    vi = J(R / "data/sangrah/vishay.json"); vi = vi if isinstance(vi, list) else vi["विषय"]
    return f"""# {nm}: नियम (एक बार पूरा पढ़ो; हर काम पर यही)

हर `kaam.md` में ऊपर "रूप" लिखा है: **रूप क**, **रूप ख**, **रूप ग** (नमूना साथ में) या **खोज**।

## 1. पन्ना पढ़ना (रूप क और ख, दोनों)
1. जैसा छपा है वैसा: वर्तनी, अनुस्वार, चंद्रबिंदु, सब। सिर्फ़ ल़ → ळ और अै → ऐ। छपाई की भूल मत सुधारो, नीचे `~` में लिखो। गुजराती लिपि का पाठ गुजराती में ही।
2. धोखा देने वाले अक्षर: प/ष/य, ब/व, घ/ध, भ/म, म/स, त्र/व, झ/भ, ी/ो, ल/ळ, अनुस्वार। इन्हें बड़ा करके देखो।
3. पक्का न हो तो `{{?}}`। अंदाज़ा कभी नहीं। `{{?}}` छोड़ना ग़लती नहीं है, ग़लत अक्षर लिखना ग़लती है।
4. `kaam.md` में लिखी "पहली पंक्ति" और OCR सिर्फ़ जगह पहचानने के लिए हैं, उनमें भूलें मिली हैं। अक्षर पन्ने से ही।
5. एक रचना पूरी लिख लेने पर उसके पन्ने एक बार फिर खोलकर पंक्ति-पंक्ति मिलाओ।
6. सूची में रचना का पहला पन्ना लिखा हो सकता है। **रचना जहाँ सचमुच ख़त्म हो वहाँ तक पढ़ो**, अगले पन्ने पर हो तो वह भी। बताए पन्ने पर वह चीज़ न मिले तो एक पन्ना आगे और एक पीछे देखो; तब भी नहीं तो REPORT.md में।
7. पद्य से पहले-बाद का छपा गद्य, टीका, शब्दार्थ और पाद-टिप्पणी ज़रूर पढ़ो।

## 2. रूप क: मूल पाठ और अर्थ, दोनों
फ़ाइल `natija/<काम का नाम>.txt`। चीज़ें अलग-अलग पुस्तकों की हों, या `kaam.md` कहे, तो हर पुस्तक की अलग फ़ाइल: `<काम>-2.txt`, `<काम>-3.txt` …

{ga.replace("## ग. यही ढाँचा लौटाओ (एक .txt)", "ढाँचा:").replace("(data/sangrah/vishay.json से)", "(नीचे की सूची से)")}

`@विषय` में इनमें से ही (अंग्रेज़ी वाला शब्द, एक या दो): {"; ".join(f"{x['id']} = {x.get('नाम', '')}" for x in vi)}
`@कवि` पता न हो तो `anek-kavi`। कवि का नाम न छपा हो तो `=` पंक्ति में "अज्ञात"। कवि कोश का नंबर पता न हो तो ख़ाली।
पुस्तक के संपादक की टीका पूरी पढ़ो, पर उसके वाक्य मत उतारो; बात अपने शब्दों में। `>` पंक्ति सिर्फ़ तब, जब `kaam.md` में "ज्यों की त्यों" लिखा हो।

## 3. अर्थ कैसा हो
{kh.split(chr(10), 1)[1].strip()}

{nam}

{ban}

## 4. रूप ख: सिर्फ़ पाठ, पन्ने-पन्ने
फ़ाइल `natija/<काम का नाम>.txt` (हिस्से हों तो भी एक ही फ़ाइल, क्रम से):
```
[n60 = 52]                 हर नए पन्ने पर एक बार: चित्र = छपा नंबर (न छपा हो तो -)
=प्रकरण का नाम, जैसा छपा   (हो तभी)
:छंद का नाम                (दूहा, कवित्त, …)
1|पहली पंक्ति|दूसरी पंक्ति|…    नंबर वही जो छपा है
%छपी टीका, अर्थ या शब्दार्थ, ज्यों की त्यों
^पाठ-भेद या पाद-टिप्पणी
~छपाई की भूल या कोई बात
@साइट 12                   (site-….txt साथ हो तभी) साइट का कौन-सा छंद; न हो तो "@साइट नहीं"; बड़ा फ़र्क़ एक पंक्ति में
&भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग    (सिर्फ़ "@साइट नहीं" वाले छंद पर, हिस्सा 3 के मापदंड से)
```
ख़ाली, चित्र वाला या गद्य वाला पन्ना भी `[nNN = …]` और `~` में एक पंक्ति से दर्ज हो, ताकि पन्नों की गिनती पूरी रहे। `site-….txt` पन्ना पढ़ और लिख लेने के **बाद** ही खोलो; उससे अक्षर मत लो।

## 5. खोज
1. पहले `nakshaghar.xlsx` में script से देखो कि वह चीज़ पहले से है या नहीं। जो है उसे दोबारा मत खोजो।
2. हर दावे के साथ स्रोत: पुस्तक, संपादक, साल, पन्ना, सीधा लिंक। तीन ही दर्जे: **पक्का** (पन्ना ख़ुद देखा), **शायद** (कारण), **नहीं मिला** (कहाँ-कहाँ देखा)।
3. दो स्रोत अलग कहें तो दोनों लिखो। एक नाम के दो कवि अलग रखो।
4. किसी का फ़ोन, ईमेल या पता नहीं। जीवित लोगों का सिर्फ़ साहित्य का काम। कविता का पूरा पाठ नहीं, पहली पंक्ति के 8-10 शब्द।
5. एक सवाल पर 15 से ज़्यादा पेज मत खोलो; जितना मिला लिखो और अगले सवाल पर जाओ।
फ़ाइल `natija/<काम>.csv`, खाने: सवाल, किसके बारे में, क्या मिला, दर्जा, पुस्तक और संपादक, साल, पन्ना, लिंक, कैसे जाँचा, नोट.

## 6. JANKARI.csv: हर छोटी जानकारी
पढ़ते हुए पन्ने पर जो भी काम का दिखे (शब्दार्थ, अनुवाद, पाठ-भेद, तारीख, गाँव, रिश्ता, किस्सा, दूसरी रचना या पोथी का ज़िक्र), `natija/JANKARI.csv` में एक पंक्ति: काम, चित्र, छपा पन्ना, किस्म, किसके बारे में, मूल जैसा छपा, अर्थ या अनुवाद, किसने लिखा, नोट. इसके लिए पन्ना अलग से मत खोलो.

## 7. REPORT.md
`natija/REPORT.md` में हर काम पर 3-5 पंक्ति: कितने पन्ने, कहाँ `{{?}}`, क्या नहीं मिला, और **सूची से बाहर क्या नया दिखा** (पन्ना और पहली पंक्ति के साथ)।
"""
def saaf(t):
    """अंदर के छोटे संदेश से सिर्फ़ काम की बात; नियम, अभिवादन और 'रुक जाओ' NIYAM.md और SANDESH.txt में हैं"""
    t = t[t.index("काम: "):t.index("पढ़ने के नियम:")]; return re.sub(r"साथ की फ़ाइल site-ka-path\.txt में वह पाठ है जो आज साइट पर है \(\d+ छंद\).*?मत लो।\n?", "", t.replace("_w1600.jpg", "_w1000.jpg")).strip()
def ek(x):
    """एक काम → ({फ़ाइल: मान}, रूप, पन्ने, चीज़ें)"""
    nm = x["नाम"]; H = ng.hath(); sr = f"# {nm}\n\n"
    if x["किस्म"] == "पद्य":
        with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()): pari.prompt(",".join(x["पंक्ति"]))
        (pari.D / f"prompt/{'_'.join(x['पंक्ति'])}.md").rename(pari.D / f"prompt/{nm}.md"); t = o.getvalue(); t = t[t.index("### "):t.index("## क.")].strip()
        t = "\n".join(l for l in t.split("\n") if not re.match(r"- (कहाँ रखा है|कितना खुलता है|पक्का या शायद|सीधा लिंक|कैसे जाँचा|हमारी बात|शक):", l)).replace("Perplexity की पढ़ी", "पहले की पढ़ी").replace("_w1600.jpg", "_w1000.jpg").replace(". **सिर्फ़ जगह पहचानने के लिए; अक्षर इससे मत लो.**", ""); A = pari.sab(); P = set()
        for i in x["पंक्ति"]:
            r = {**A[i], **H["सुधार"].get(i, {})}; p = ng.panne(r["पन्ने"])
            if p: P |= {(pari.pata(r["सीधा_लिंक"])[0], n) for n in range(p[0], p[1] + 1)}
            if p: t = re.sub(rf"(### {re.escape(i)}:(?:(?!\n### ).)*?/page/)n\d+_w", rf"\g<1>n{p[0]}_w", t, count=1, flags=re.S)  # चित्र रचना के पहले पन्ने से
        C = [c.split("\n") for c in re.split(r"\n\n(?=### )", t)]; sab = [l for l in C[0][1:] if len(C) > 2 and all(l in c for c in C)]  # जो बात हर चीज़ में एक ही है वह ऊपर एक बार
        t = ("सब चीज़ों में एक जैसा:\n" + "\n".join(sab) + "\n\n" if sab else "") + "\n\n".join("\n".join(l for l in c if l not in sab and l.strip()) for c in C)
        D = {"kaam.md": sr + f"**रूप क** (मूल पाठ और अर्थ) · {len(x['पंक्ति'])} चीज़ें\n\nकाम: {x['क्या']}\n" + (f"\nख़ास बात: {x['बात']}\n" if x.get("बात") else "") + "\n" + t + "\n"}
        for q in x.get("साइट", []): D[f"site-{q.split('/')[-1]}.txt"] = th.site_path(q)[2]
        if x.get("साइट"): D["kaam.md"] += "\n`site-….txt` = वह पाठ जो आज साइट पर है। पन्ना लिख लेने के बाद मिलाओ; हर फ़र्क़ `~` पंक्ति में।\n"
        return D, "क", len(P), x.get("गिनती", len(x["पंक्ति"]))
    if x["किस्म"] == "अपना":  # काम का पूरा संदेश कतार में ही लिखा है; साथ की फ़ाइल repo से, या "थैला.zip!फ़ाइल"
        def la(p):
            if "!" in p:
                with zipfile.ZipFile(R / p.split("!")[0]) as z: return z.read(p.split("!")[1]).decode("utf-8")
            return (R / p).read_text(encoding="utf-8")
        return {"kaam.md": sr + {"क": "**रूप क** (मूल पाठ और अर्थ)", "ख": "**रूप ख**", "ग": "**रूप ग** (ढाँचा NAMUNA.txt वाला)"}[x["रूप"]] + f"\n\nकाम: {x['क्या']}\n\n{x['बात']}\n", **{a: la(b) for a, b in x.get("साथ", {}).items()}}, x["रूप"], x.get("पन्ने_गिने", 0), x.get("गिनती", 0)
    if x["किस्म"] == "खोज": return {"kaam.md": sr + f"**खोज**\n\nकाम: {x['क्या']}\n\n{x.get('बात', '')}\n\nसवाल, इसी क्रम से:\n" + "\n".join(f"{i}. {y}" for i, y in enumerate(x["सवाल"], 1)) + "\n"}, "खोज", 0, len(x["सवाल"])
    with contextlib.redirect_stdout(io.StringIO()): th.bana(nm, tempfile.gettempdir())
    with zipfile.ZipFile(Path(tempfile.gettempdir()) / f"{nm}-Duet-ko.zip") as z: A = {n: z.read(n).decode("utf-8") for n in z.namelist()}
    if x["किस्म"] == "मिलान": return {"kaam.md": sr + "**रूप ख**, साथ में साइट से मिलान\n\n" + saaf(A["SANDESH.txt"]) + "\n\n`site-ka-path.txt` = वह पाठ जो आज साइट पर है; पन्ना लिख लेने के बाद ही खोलो।\n", "site-ka-path.txt": A["site-ka-path.txt"]}, "ख", x["n"][1] - x["n"][0] + 1, 0
    L = [x for x in sorted(A) if x.startswith("hissa")] or ["SANDESH.txt"]; n = sum(H["किस्त"][k]["n"][1] - H["किस्त"][k]["n"][0] + 1 for k in x["किस्त"])
    return {"kaam.md": sr + "**रूप ख** (सिर्फ़ पाठ, अर्थ नहीं)\n\n" + "\n\n".join((f"## हिस्सा {i}\n" if len(L) > 1 else "") + saaf(A[l]) for i, l in enumerate(L, 1)) + "\n"}, "ख", n, 0
JAANCH = '''#!/usr/bin/env python3
"""python3 jaanch.py haal          → कौन-सा काम कितना हुआ, अगला कौन-सा
python3 jaanch.py dekho <काम>   → उस काम की ग़लतियाँ
python3 jaanch.py zip           → अब तक का सब नतीजा एक ZIP में"""
import csv, io, json, re, sys, unicodedata, zipfile
from collections import defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; R = S = H / "samaan"; N = H / "natija"; N.mkdir(exist_ok=True); K = json.loads((R / "kaam.json").read_text(encoding="utf-8"))
ZAROORI = %s
%s
def files(k): return sorted([f for f in N.glob(k["नाम"] + "*") if re.fullmatch(re.escape(k["नाम"]) + r"(-\\d)?\\.(txt|csv)", f.name) and not any(f.stem == q["नाम"] and q is not k for q in K["काम"])])
def ek(k):
    """(कितना हुआ, कुल, {?}, ग़लतियाँ)"""
    F = files(k); E = []; h = q = 0
    for f in F:
        t = f.read_text(encoding="utf-8-sig"); q += t.count("{?}")
        if k["रूप"] == "क":
            try: M, Z, o = dosh(f); h += len(Z); E += [f"{f.name}: {x}" for x in o if "अक्षर पक्का नहीं" not in x]
            except SystemExit as e: E.append(str(e))
            except Exception as e: E.append(f"{f.name}: ढाँचा टूटा ({type(e).__name__}: {e})")
        elif k["रूप"] == "ग": P = {int(x) for x in re.findall(r"^@n(\\d+)", t, re.M)}; h += len(P); E += [f"{f.name}: बीच के पन्ने छूटे: {g}"] if P and (g := sorted(set(range(min(P), max(P) + 1)) - P)) else []
        elif k["रूप"] == "ख":
            P = [int(x) for x in re.findall(r"^\\[n(\\d+)", t, re.M)]; h += len(set(P))
            if P != sorted(set(P)): E.append(f"{f.name}: पन्ने क्रम में नहीं या दो बार")
            if P and (g := sorted(set(range(P[0], P[-1] + 1)) - set(P))): E.append(f"{f.name}: बीच के पन्ने छूटे: {g}")
            for i, l in enumerate(t.splitlines(), 1):
                if l.strip() and not re.match(r"\\[n\\d+|[=:%%^~@&#]|[\\d\\u0966-\\u096f\\u0ae6-\\u0aef]+(\\.\\d+)?\\||-\\|", l.strip()): E.append(f"{f.name} पंक्ति {i} समझ नहीं आई: {l[:50]}")
            if "@साइट" not in t and k.get("साइट") and P: E.append(f"{f.name}: किसी छंद पर @साइट नहीं")
        else:
            L = list(csv.DictReader(io.StringIO(t))); h += len({r.get("सवाल", "") for r in L if r.get("सवाल")}); E += [f"{f.name} पंक्ति {i}: लिंक या दर्जा नहीं" for i, r in enumerate(L, 1) if not (r.get("दर्जा") or "").strip() or (r["दर्जा"].startswith("पक्का") and "http" not in (r.get("लिंक") or ""))]
    return h, k["पन्ने"] if k["रूप"] in "खग" else k["चीज़ें"], q, E
def haal():
    ag = None
    for i, k in enumerate(K["काम"], 1):
        h, g, q, E = ek(k); s = "बाकी" if not files(k) else "पूरा" if h >= g and not E else "चल रहा"; ag = ag or (k["नाम"] if s != "पूरा" else None)
        print(f"{i:2} {k['नाम']:15} {s:8} {h}/{g} {'पन्ने' if k['रूप'] in 'खग' else 'चीज़ें'} | {{?}} {q} | ग़लती {len(E)}")
    print("आगे:", ag or "सब पूरा")
def dekho(nm):
    k = next(x for x in K["काम"] if x["नाम"] == nm); h, g, q, E = ek(k); print(f"{nm}: {h}/{g}, {{?}} {q}"); print("\\n".join("  ✗ " + x for x in E) or "✓ ढाँचा ठीक")
def zip_():
    p = H / f"{K['नाम']}-natija.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z: [z.write(f, f"natija/{f.name}") for f in sorted(N.iterdir()) if f.is_file()]
    haal(); print("→", p)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["haal"]: haal()
    elif a[:1] == ["dekho"] and len(a) == 2: dekho(a[1])
    elif a == ["zip"]: zip_()
    else: sys.exit(__doc__)
'''
def jaanch_(): return JAANCH % (repr(pari.ZAROORI), "\n".join(inspect.getsource(f) for f in (pari.vyanjan, pari.kholo, pari.jhalak_, pari.dosh)))
def bana(nm, suchi, kahan="/home/claude/kaam/dena"):
    T = {x["नाम"]: x for x in J(th.F)["कतार"]}; A, K, S = {}, [], []; L = suchi.split(",")
    if n := [x for x in L if x not in T or T[x]["हालत"] != "तैयार"]: sys.exit(f"ये तैयार नहीं (पहले thaila.py bana, या पहले ही दिए): {n}")
    for i, k in enumerate(L, 1):
        D, r, p, c = ek(T[k]); f = f"kaam/{i:02d}-{k}"; A |= {f"{f}/{a}": b for a, b in D.items()}; K.append({"नाम": k, "रूप": r, "पन्ने": p, "चीज़ें": c, **({"साइट": 1} if "site-ka-path.txt" in D and r == "ख" else {})})
        S.append(f"{i}. **{k}** ({f'करीब {p} पन्ने' if p else f'{c} सवाल'}): {T[k]['क्या']}")
    KV = [{"n": x["n"], "नाम": x["नाम"]} for x in ng.kavi_suchi()]; A |= {"SANDESH.txt": SD.format(har="3 " if len(K) > 8 else "", nm=nm, g=len(L), suchi="\n".join(S)), "NIYAM.md": niyam(nm), "jaanch.py": jaanch_(), "natija/REPORT.md": f"# {nm}: रिपोर्ट\n", "samaan/kaam.json": json.dumps({"नाम": nm, "काम": K}, ensure_ascii=False, indent=1), "samaan/vishay.json": (R / "data/sangrah/vishay.json").read_text(encoding="utf-8"), "samaan/data/kavi-kosh/kavi.json": json.dumps({"कवि": KV}, ensure_ascii=False)}
    if any(k["रूप"] == "खोज" for k in K):
        q = Path(tempfile.gettempdir()) / "nakshaghar.xlsx"
        with contextlib.redirect_stdout(io.StringIO()): ng.excel(q)
        A["nakshaghar.xlsx"] = q.read_bytes()
    p = Path(kahan) / f"{nm}-Duet-ko.zip"; p.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z: [z.writestr(a, b) for a, b in sorted(A.items())]
    B = J(F) if F.exists() else {}; B[nm] = {"काम": K, "हालत": "तैयार", "बना": pari.ab()}; F.write_text(json.dumps(B, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(f"→ {p}: {len(L)} काम, {sum(k['पन्ने'] for k in K)} पन्ने, {p.stat().st_size:,} बाइट")
def diya(nm, t):
    B = J(F); [th.diya(k["नाम"], f"{t} ({nm})") for k in B[nm]["काम"]]; B[nm].update({"हालत": "दी", "किसे": t, "दिया": pari.ab()}); F.write_text(json.dumps(B, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
def aayi(nm, z):
    """नतीजा ZIP का अपना कोड नहीं चलता; जाँच यहीं की, सिर्फ़ .txt/.csv/.md पढ़े जाते हैं"""
    B = J(F); d = Path(tempfile.mkdtemp()); (d / "natija").mkdir(); (d / "samaan/data/kavi-kosh").mkdir(parents=True); (d / "samaan/kaam.json").write_text(json.dumps({"नाम": nm, "काम": B[nm]["काम"]}, ensure_ascii=False), encoding="utf-8"); (d / "samaan/vishay.json").write_text((R / "data/sangrah/vishay.json").read_text(encoding="utf-8"), encoding="utf-8"); (d / "samaan/data/kavi-kosh/kavi.json").write_text((R / "data/kavi-kosh/kavi.json").read_text(encoding="utf-8"), encoding="utf-8"); (d / "jaanch.py").write_text(jaanch_(), encoding="utf-8")
    with zipfile.ZipFile(z) as y: [(d / "natija" / Path(m.filename).name).write_bytes(y.read(m)) for m in y.infolist() if not m.is_dir() and re.fullmatch(r"[\w.-]+\.(txt|csv|md)", Path(m.filename).name)]
    o = subprocess.run([sys.executable, "-I", str(d / "jaanch.py"), "haal"], capture_output=True, text=True); print(o.stdout, o.stderr[-800:], "\nनतीजा:", d / "natija")
    for l in o.stdout.splitlines():
        if m := re.match(r"\s*\d+ (\S+)\s+पूरा", l): th.aayi(m[1], f"{nm} में पूरा, {pari.ab()}")
    hue = len(re.findall(r"^\s*\d+ \S+\s+पूरा", o.stdout, re.M)); kul = len(B[nm]["काम"]); B[nm].update({"हालत": "आई" if hue == kul else f"आधी आई ({hue}/{kul})", "आया": pari.ab()}); F.write_text(json.dumps(B, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("bana", "diya", "aayi"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
