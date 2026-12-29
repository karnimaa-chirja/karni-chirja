"""v144: ज्ञान-कोश की हर पोस्ट की झलक: एक ठोस बात और (कविता हो तो) उसी की सबसे असरदार पंक्ति.
Action "कोश की झलक" (`jhalak` branch पर push; मुफ़्त key सिर्फ़ GitHub Secret में) → data/kosh/jhalak-kacha.json → fetch → chhano → data/kosh/jhalak.json
python3 tools/kosh_jhalak.py suchi          → कितनी बाकी (बिना key)
python3 tools/kosh_jhalak.py bharo          → लिखवाना, फिर दूसरे मॉडल से जाँच
python3 tools/kosh_jhalak.py behtar          → फीकी बातें फिर से
python3 tools/kosh_jhalak.py pakka           → लगी हुई बातों की आख़िरी जाँच (किसने, किसके साथ, क्या)
python3 tools/kosh_jhalak.py chhano         → कसौटी: पंक्ति और सबूत अक्षरशः पाठ में, नाप, खाली विशेषण नहीं, दूसरी जाँच पास
हाथ का फ़ैसला सबसे ऊपर: data/kosh/jhalak-hath.txt में "पोस्ट|बात|पंक्ति का नंबर या -" (बात खाली = झलक नहीं)."""
import json, os, re, subprocess as sp, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent; P = ROOT / "data/kosh/paath"; KACHA, OUT, HATH = (ROOT / f"data/kosh/{x}" for x in ("jhalak-kacha.json", "jhalak.json", "jhalak-hath.txt"))
J = lambda p, z=None: json.loads(p.read_text(encoding="utf-8")) if p.exists() else z
sada = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x or "")).strip()
PADYA = ("चिरजा", "गीत", "छंद", "दोहे", "कवित्त-सवैया", "काव्य", "कविता", "ग़ज़ल")
KHALI = re.compile("सुंदर वर्णन|सुन्दर वर्णन|वर्णन है|वर्णन किया|वर्णन मिलता|चित्रण है|चित्रण किया|सीख दी|सीख देते|सीख देती|प्रेरणा दे|प्रमाण है|प्रतीक है|महत्व बताया|महत्त्व बताया|प्रकाश डाला|जानकारी दी|गुणगान किया|यशोगान किया|बखान किया|स्तुति की है|वंदना की है|इस रचना में|इस कविता में|इस लेख में|इस गीत में|इन दोहों में|इस छंद में|अद्भुत|अनुपम|अद्वितीय|बेमिसाल|अतुलनीय|शानदार|अविस्मरणीय|मार्मिक चित्रण|सुंदर चित्रण|संग्रह है|वर्णन किया गया|वर्णन है|दर्शाया गया|इस (रचना|कविता|लेख|काव्य) में|प्रस्तुत (रचना|कविता)")
def rows():
    import kosh
    return {r["id"]: r for r in kosh.load(ROOT)["rows"] if (P / f"{r['id']}.json").exists()}
def panktiyan(i):
    """कविता की पंक्तियाँ, नंबर के साथ (नंबर = पाठ में क्रम)"""
    return [sada(l) for b in J(P / f"{i}.json")["p"] for l in b.get("l", [])]
def paath(i, had=3600):
    """Gemini के पढ़ने का पाठ: पद्य की पंक्ति पर [नंबर], गद्य सादा"""
    o, n, k = [], 0, 0
    for b in J(P / f"{i}.json")["p"]:
        if "l" in b:
            for l in b["l"]:
                if k < had: o.append(f"[{n}] {sada(l)}"); k += len(l)
                n += 1
        elif b.get("x") and k < had: x = sada(b["x"])[:900]; o.append(x); k += len(x)
    f = ROOT / f"data/kosh/bhav/{i}.txt"
    if f.exists(): o.append("(अर्थ की मदद: " + " ".join(l.split("|")[1] for l in f.read_text(encoding="utf-8").splitlines() if l.count("|") > 1 and l[0] != "=")[:900] + ")")
    return "\n".join(o)
PROMPT = """तुम डिंगळ, राजस्थानी और गुजराती लोक साहित्य के जानकार और अच्छे संपादक हो। नीचे कई रचनाएँ और लेख हैं, हर एक "=== नंबर" से शुरू।
हर एक के लिए वह बात लिखो जो पढ़ने वाले को पहली नज़र में रोक ले और बताए कि अंदर क्या है।
"b" = एक या दो वाक्य, सरल हिंदी (देवनागरी), 60 से 150 अक्षर। ठोस बात: कौन, किससे, किस घड़ी, कौन-सी अनोखी कल्पना, कौन-सी घटना या सीख। जैसा दादा जी चौपाल पर एक पंक्ति में बता दें।
"l" = कविता हो तो उसकी सबसे असरदार पंक्ति का नंबर (जो [ ] में लिखा है; सिर्फ़ संख्या; ऐसी पंक्ति जो अपने-आप में पूरी लगे, और जिससे आगे वाली पंक्ति जुड़कर दोहा या जोड़ी बने)। गद्य हो तो -1।
"s" = सबूत: पाठ के 3 से 8 शब्द ज्यों के त्यों (बिना कुछ बदले, एक साथ लिखे हुए), जिनसे तुम्हारी बात सच साबित हो।
नियम:
- सिर्फ़ वही जो नीचे के पाठ में है। बाहर का इतिहास, साल, रिश्ता या दावा नहीं। समझ न आए तो {"id":…,"b":""} लिखो, गढ़ो मत।
- "अद्भुत, अनुपम, शानदार, मार्मिक चित्रण, सुंदर वर्णन, इस कविता में, इस लेख में, वर्णन किया गया है" जैसी खाली भाषा मना।
- कवि या किसी जीवित व्यक्ति की चापलूसी नहीं; किसी जाति को दूसरी से ऊँचा या नीचा नहीं; चिता पर सती होने की बड़ाई नहीं; "भजन" शब्द की जगह "चिरजा" या "गीत"।
- हर बार अलग ढंग का वाक्य; हर बात "कवि कहते हैं" से शुरू न हो।
अच्छे नमूने (दूसरी रचनाओं के):
"रण छोड़कर भागे पति से पत्नी पूछती है, पाघ कहाँ गई? नई पाघ तो बजाज दे देगा, इज़्ज़त कहाँ से लाओगे?"
"दरिद्रता भगवान के पास जाकर रोई: पाताल में बलि, स्वर्ग में कर्ण, धरती पर रायसिंह; अब मैं कहाँ रहूँ?"
"मोती ने बीमार कवि की सेवा की, और कवि ने हर सोरठे के अंत में मोती का नाम रखकर उसे अमर कर दिया।"
"सपने की सौ मोहर से एक कौड़ी का काम नहीं होता: राम कहने से नहीं, रहने से रीझता है।"
सिर्फ़ JSON array दो: [{"id":123,"b":"…","l":4,"s":"…"},…]

"""
JAANCH = """नीचे हर "=== नंबर" पर एक पाठ और उसके बारे में लिखी एक बात है। सख़्त परीक्षक बनो: बात का हर तथ्य (नाम, रिश्ता, घटना, संख्या, किसने किससे कहा) पाठ से साबित होता है या नहीं?
"r" = 1 से 5: बात पढ़कर रचना खोलने का मन कितना बनता है (5 = ठोस प्रसंग, सवाल, अनोखी उपमा या नाम-घटना; 1 = "कवि ने माँ की स्तुति की है" जैसी बात, जो सौ रचनाओं पर लग जाए)।
"ok": true सिर्फ़ तब, जब सब कुछ पाठ में हो और अर्थ उलटा या बढ़ा-चढ़ाकर न हो। नहीं तो "ok": false और "k": 3-8 शब्द में क्या ग़लत।
सिर्फ़ JSON array दो: [{"id":123,"ok":true,"r":4},…]

"""
def sahej(m):
    if os.environ.get("GITHUB_ACTIONS"): sp.run(f'''git config user.name "Gemini जाँच बॉट"; git config user.email noreply@github.com; git add -A data/kosh/jhalak-kacha.json data/kosh/jhalak-behtar.json data/kosh/jhalak-pakki.json 2>/dev/null || git add -A data/kosh
git diff --cached --quiet || git commit -qm "कोश की झलक: {m} [skip ci]"; git push -q origin HEAD:${{GITHUB_REF_NAME:-jhalak}}''', shell=True)
FEEKI = re.compile("(भक्त|सेवक)[^ ]* के[^।]{0,14}(संकट|कष्ट|दुख|दुःख|भय|काज|क्लेश)|संकट मोचक|संकटमोचक|की महिमा|(स्तुति|वंदना|आह्वान|प्रार्थना|नमन|स्मरण) (कर|की|है|में)|आशीर्वाद|पुकार पर|समर्पित|परिचय द|जानकारी|विवेचन|विवरण|अपरंपार|संगम है|बताया है|किया है।$")
BEHTAR = ROOT / "data/kosh/jhalak-behtar.json"
def bharo(feeki=False):
    """feeki: जो बात सच है पर सौ रचनाओं पर लग जाए, उसे फिर से लिखवाना (नई पास न हो तो पुरानी ही रहती है)"""
    global KACHA, PROMPT
    import threading; from concurrent.futures import ThreadPoolExecutor
    import gemini_jaanch as GJ
    R = rows()
    if feeki:
        K0 = J(KACHA, {}); R = {i: r for i, r in R.items() if str(i) not in K0 or khot(i, K0[str(i)]) or FEEKI.search(K0[str(i)]["b"])}; KACHA = BEHTAR
        PROMPT = PROMPT.replace("सिर्फ़ JSON array", """बहुत ज़रूरी: पिछली बार इन पर ऐसी बात लिखी गई थी जो सौ रचनाओं पर लग जाए ("भक्तों के संकट हरती हैं", "कवि प्रार्थना करता है", "महिमा अपरंपार है")। वह नहीं चाहिए। इस पाठ में से वह एक चीज़ उठाओ जो सिर्फ़ इसी में है: कोई उपमा, कोई दृश्य, कोई नाम-घटना, कोई उलाहना, कोई गिनती, कोई गहना-हथियार-जगह, और उसी को सीधे कह दो। जैसे "कंबल जैसे-जैसे भीगता है, भारी होता जाता है: माँ, अब देर मत करो।" या "सात बहनें चलीं तो सिंधु का पानी एक चुल्लू में सूख गया।"\nसिर्फ़ JSON array""", 1)
    K = J(KACHA, {}); AL = GJ.models(); print("मॉडल:", AL, flush=True); T = threading.Lock(); t0 = time.time()
    def khand(L, had):  # 12-12 के, या 34,000 अक्षर तक
        o, z, k = [], [], 0
        for i in L:
            n = len(paath(i, had))
            if z and (len(z) == 12 or k + n > 34000): o.append(z); z, k = [], 0
            z.append(i); k += n
        return o + ([z] if z else [])
    def daur(naam, L, had, bana, rakho, M):
        KH = khand(L, had); print(naam, len(L), "पोस्ट,", len(KH), "पुकार", flush=True)
        def ek(z):
            if time.time() - t0 > 150 * 60 or not M: return
            try: a, m = GJ.ask(M, bana(z))
            except GJ.Khatam as x: print(naam, x, flush=True); return
            with T:
                for x in a:
                    try: rakho(x, m)
                    except Exception as e: print("  जवाब छोड़ा:", str(e)[:80], flush=True)
                KACHA.write_text(json.dumps(K, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8"); ek.n += 1
                if ek.n % 12 == 0: print(naam, ek.n, "/", len(KH), m, flush=True); sahej(naam)
        ek.n = 0
        with ThreadPoolExecutor(3) as E: list(E.map(ek, KH))
        sahej(naam)
    ank = lambda i: f"{R[i]['t']} · {R[i]['v']}"
    def likho(x, m):
        i = str(int(x["id"])); assert int(i) in R; K[i] = {"b": x.get("b", "").strip(), "l": int(x.get("l", -1) if x.get("l") is not None else -1), "s": (x.get("s") or "").strip(), "m": m}
    def parkho(x, m):
        i = str(int(x["id"])); K[i].update(ok=bool(x.get("ok")), r=int(x.get("r") or 3), k=x.get("k", ""), jm=m)
    for phera in range(3):  # दूसरा फेरा: जो पहली बार कसौटी पर न उतरे
        baki = [i for i in R if str(i) not in K or (K[str(i)]["b"] and khot(i, K[str(i)]))]
        daur(f"लिखना {phera + 1}", baki, 3600, lambda z: PROMPT + "\n".join(f"=== {i} · {ank(i)}\n{paath(i)}" for i in z), likho, sorted(AL, key=lambda m: "lite" in m) if phera or feeki else list(AL))
        jaan = [i for i in R if K.get(str(i), {}).get("b") and "ok" not in K[str(i)] and not khot(i, K[str(i)], False)]
        daur(f"जाँच {phera + 1}", jaan, 3600, lambda z: JAANCH + "\n".join(f"=== {i} · {ank(i)}\nबात: {K[str(i)]['b']}\nपाठ:\n{paath(i)}" for i in z), parkho, [m for m in reversed(AL)] if phera else AL[1:] + AL[:1])
PAKKI = ROOT / "data/kosh/jhalak-pakki.json"
def pakka():
    """आख़िरी जाँच: लगी हुई हर बात बड़े मॉडल से, लंबे पाठ पर: किसने, किसके साथ, क्या किया. गड़बड़ → jhalak-pakki.json; chhano उसे तब तक नहीं लगाता, जब तक हाथ से फ़ैसला न हो"""
    import gemini_jaanch as GJ; from concurrent.futures import ThreadPoolExecutor
    R = rows(); O = J(OUT); P = J(PAKKI, {}); AL = sorted(GJ.models(), key=lambda m: "lite" not in m);  # v162: हल्के मॉडल पहले, बड़ों की सीमा वीडियो छाँटने को
    t0 = time.time(); L = [i for i in O if P.get(i, {}).get("b") != O[i][0]]; KH, z, k = [], [], 0
    for i in L:
        n = len(paath(int(i), 9000))
        if z and (len(z) == 8 or k + n > 40000): KH.append(z); z, k = [], 0
        z.append(i); k += n
    KH += [z] if z else []; print(len(L), "बातें,", len(KH), "पुकार", flush=True)
    def ek(z):
        if time.time() - t0 > 150 * 60 or not AL: return
        q = """नीचे हर "=== नंबर" पर एक पाठ और उस पर लिखी एक बात है। हर बात के लिए पहले पाठ में ढूँढो कि किसने, किसके साथ, कब और क्यों किया, फिर बात से मिलाओ। सबसे आम गलतियाँ: एक आदमी का काम दूसरे के नाम, पिता-पुत्र-पूर्वज की अदला-बदली, अलग-अलग प्रसंग जोड़ देना, डिंगळ या गुजराती पंक्ति का उलटा अर्थ, पाठ से ज़्यादा दावा।
"ok": true जब हर तथ्य पाठ से मिले; नहीं तो false, "k": गलती 15 शब्द में, और "n": सही की हुई बात (60 से 150 अक्षर, उतनी ही रोचक, सिर्फ़ पाठ से)।
सिर्फ़ JSON array दो: [{"id":123,"ok":true},{"id":124,"ok":false,"k":"…","n":"…"}]

""" + "\n".join(f"=== {i} · {R[int(i)]['t']}\nबात: {O[i][0]}\nपाठ:\n{paath(int(i), 9000)}" for i in z)
        try: a, m = GJ.ask(AL, q)
        except GJ.Khatam as x: print(x, flush=True); return
        for x in a:
            i = str(x.get("id"))
            if i in O: P[i] = {"b": O[i][0], "ok": bool(x.get("ok")), "k": x.get("k", ""), "n": x.get("n", ""), "m": m}
        PAKKI.write_text(json.dumps(P, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8"); ek.n += 1
        if ek.n % 12 == 0: print(ek.n, "/", len(KH), m, flush=True); sahej("पक्की जाँच")
    ek.n = 0
    with ThreadPoolExecutor(3) as E: list(E.map(ek, KH))
    sahej("पक्की जाँच")
_n = lambda x: re.sub(r"[\W_]+", "", x)
def khot(i, x, jaanch=True):
    """क्यों नहीं लगेगी (खाली = ठीक)"""
    b = x["b"]; T = paath(i, 9e9); L = panktiyan(i)
    if not 45 <= len(b) <= 185: return f"नाप {len(b)}"
    if KHALI.search(b): return "खाली भाषा: " + KHALI.search(b)[0]
    if "भजन" in b and "भजन" not in T: return "भजन"
    if re.search(r"[A-Za-z]{4}|[\u0a80-\u0aff]", b): return "दूसरी लिपि"
    if len(_n(x["s"])) < 8 or _n(x["s"]) not in _n(T): return "सबूत पाठ में नहीं"
    if x["l"] >= len(L): return "पंक्ति का नंबर"
    if jaanch and x.get("r", 3) < 3: return "फीकी"
    if jaanch and x.get("ok") is False: return "जाँच: " + x.get("k", "")
    return ""
def chhano():
    R = rows(); K = J(KACHA, {}); K.update({i: x for i, x in J(BEHTAR, {}).items() if x["b"] and x.get("ok") and not khot(int(i), x) and (not FEEKI.search(x["b"]) or i not in K or khot(int(i), K[i]))}); o, chhuti = {}, []; H = {}; PK = J(PAKKI, {})
    if HATH.exists():
        for l in HATH.read_text(encoding="utf-8").splitlines():
            if l.strip() and l[0] != "#": i, b, n = l.split("|"); H[int(i)] = (b.strip(), -1 if n.strip() in ("", "-") else int(n))
    for i in sorted(R):
        if i in H: b, l = H[i]
        elif str(i) in K:
            x = K[str(i)]; w = "समझ नहीं आई" if not x["b"] else khot(i, x) or ("" if x.get("ok") else "दूसरी जाँच बाकी")
            if w: chhuti.append((i, w)); continue
            b, l = x["b"], x["l"]; y = PK.get(str(i), {})
            if y.get("b") == b and not y["ok"]: chhuti.append((i, "पक्की जाँच: " + y["k"])); continue
        else: chhuti.append((i, "लिखी नहीं")); continue
        if not b: continue
        L = panktiyan(i); jodi = []
        if l >= 0 and R[i]["v"] in PADYA + ("अन्य",):
            jodi = [y for y in L[l:l + 2] if len(_n(y)) > 6]
            if any(len(y) > 120 for y in jodi): jodi = [y for y in jodi[:1] if len(y) <= 120]
        o[str(i)] = [b, jodi]
    OUT.write_text(json.dumps(o, ensure_ascii=False, indent=0), encoding="utf-8"); import collections
    print("झलक:", len(o), "/", len(R), "; छूटी:", len(chhuti), collections.Counter(re.sub(r"[\d:].*", "", w) for _, w in chhuti).most_common(8)); return chhuti
if __name__ == "__main__":
    c = (sys.argv[1:] or ["suchi"])[0]
    if c == "bharo": bharo()
    elif c == "pakka": pakka()
    elif c == "behtar": bharo(True)
    elif c == "chhano": [print(*x) for x in chhano()[:int((sys.argv[2:] or [0])[0])]]
    else: R = rows(); K = J(KACHA, {}); print(len(R), "पोस्ट; लिखी", len(K), "; कसौटी पार", sum(not khot(i, K[str(i)]) for i in R if str(i) in K))
