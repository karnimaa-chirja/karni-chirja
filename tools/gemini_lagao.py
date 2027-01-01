"""Gemini के "रखो" से साइट तक का रास्ता (v186): छाँटना प्रोग्राम का, फ़ैसला पढ़कर हमारा.
  python3 tools/gemini_lagao.py suchi [फ़ाइल]    → नए "रखो" (बड़े मॉडल के, साइट पर न हों, पहले छोड़े न हों): जो साफ़ बाहर हैं वे अपने-आप अलग, बाकी चैनल के हिसाब से पढ़ने को
  suchi … 10000 15   → सिर्फ़ वे जिनके शीर्षक में maa.py हमारी माँ पहचाने, 10,000+ बार सुने, 15 मिनट तक (पहली खेप); बाकी अगली खेप के लिए बचे रहते हैं, छोड़े हुए नहीं गिने जाते
  python3 tools/gemini_lagao.py lagao <फ़ैसला> <v186>  → data/bhajan-csv/<v>-gemini.csv और data/gherav/<v>-chhode.csv
फ़ैसले की फ़ाइल: "- 12,15,20-24 | कारण" = छोड़ो; "~ 33 | देवी=खोडियार" या "~ 33 | कलाकार=नाम;artist=Name" = सुधार; बाकी सब रखे जाते हैं.
इसके बाद: aarti_darshan.py → chirja_milan.py → bhajan_import.py → jaanch branch (docs/api-haalat.md)."""
import csv, glob, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R / "data"; G = D / "gherav"; T = R / ".kist-gemini.json"
ID = lambda u: re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", u or "")
SEK = lambda a: sum(int(x) * 60 ** i for i, x in enumerate(reversed((a or "0").split(":"))) if x.isdigit())
BAHAR = [("लाइव, डायरा या कथा", r"\blive\b|लाइव|લાઈવ|લાઇવ|dayro|dayaro|डायरो|ડાયરો|ડાયરા|santvani|संतवाणी|સંતવાણી|katha\b|कथा|કથા|pravachan|प्रवचन|પ્રવચન|speech|interview|वार्ता|વાર્તા|વાતો|itihas|इतिहास|ઇતિહાસ|ઈતિહાસ|history"),
         ("DJ या रीमिक्स", r"\bdj\b|remix|रीमिक्स|રિમિક્સ|રીમિક્સ|slowed|lofi|lo-fi|ringtone|karaoke"), ("झलक या स्टेटस", r"status|स्टेटस|સ્ટેટસ|#?shorts?\b|teaser|promo|trailer|coming soon|whatsapp"),
         ("फ़िल्म या नाटक", r"full movie|full film|natak|नाटक|નાટક|\bbts\b|making of"), ("दर्शन, आरती या यात्रा", r"darshan|दर्शन|દર્શન|\baarti\b|आरती|આરતી|\bvlog\b")]


MAHFIL = r"\bni v[a]+t\b|ની વાત|नी वात|non ?stop|નોનસ્ટોપ|jukebox|highlight|garb[ao]|ગરબ[ાો]|गरब[ाो]|\braa?s\b|રાસ|dandiya|jugalbandi|જુગલબંધી|જુગલબંદી|lagna|લગ્ન|news|mashup|parcho?\b.*(?:satya|real)|ઓડિયો જ્યુક|jatar|mel[da]i|મેલડી|મેલડ|dasha ?ma|દશામા|momai|મોમાઈ|chamunda|ચામુંડ|sikotar|સિકોતર|વિહત|vihat|ramdev|રામદેવ|krishna|shiv\b|mahadev|મહાદેવ|yad ma|comedy|jokes|sabha|સભા|sangosthi|podcast|bhuva|ભુવા|dakla|ડાકલા"


def suchi(f="/tmp/suchi.txt", kam=0, lamba=90):
    sys.path.insert(0, str(R / "tools")); import maa; kam, lamba = int(kam), int(lamba)
    hai = set(re.findall(r"[\w-]{11}", (D / "bhajan.json").read_text(encoding="utf-8")))
    for p in [*D.glob("*video*.json"), *D.glob("aarti*.json"), D / "maa-katha.json", *D.glob("bhajan-csv/*.csv"), *G.glob("v*-chhode.csv"), *G.glob("maa-katha*.json")]:
        if p.exists(): hai |= {m[1] for m in re.finditer(r"(?:v=|youtu\.be/|embed/|\")([\w-]{11})(?=[\"&\s,]|$)", p.read_text(encoding="utf-8"), re.M)}
    V = {}
    for p in glob.glob(str(G / "gali*/*.csv")):
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            if (m := ID(r.get("youtube_link"))) and (m[1] not in V or r.get("views")): V[m[1]] = r
    L, C = [], []
    for p in sorted((G / "gemini").glob("gali*.json")):
        for i, x in json.loads(p.read_text(encoding="utf-8")).items():
            if not x.get("rakho") or "lite" in x.get("m", "lite") or i in hai or i not in V: continue
            r = V[i]; t = r["वीडियो_शीर्षक"]; s = SEK(r["अवधि"])
            if kam and ((int(r.get("views") or 0) < kam) or s > lamba * 60 or not maa.prim_of(re.sub(re.escape(r["चैनल"]), " ", t, flags=re.I)) or re.search(MAHFIL, t, re.I)): continue
            k = "2 मिनट से छोटा" if s < 120 else "डेढ़ घंटे से लंबा" if s > 5400 else next((n for n, q in BAHAR if re.search(q, t, re.I)), "")
            (C if k else L).append({"i": i, "k": k, **{a: r.get(a, "") for a in ("वीडियो_शीर्षक", "चैनल", "views", "likes", "अपलोड_तारीख", "अवधि")}, "g": x})
    L.sort(key=lambda v: (v["चैनल"], v["वीडियो_शीर्षक"])); T.write_text(json.dumps({"L": L, "C": C}, ensure_ascii=False), encoding="utf-8")
    o, c = [], None
    for n, v in enumerate(L, 1):
        if v["चैनल"] != c: c = v["चैनल"]; o.append(f"## {c}")
        o.append(f"{n} {re.sub(r'[#|].{0,0}', ' ', v['वीडियो_शीर्षक'])[:105]} [{v['अवधि']}]{'' if not kam else ' ' + (maa.prim_of(re.sub(re.escape(v['चैनल']), ' ', v['वीडियो_शीर्षक'], flags=re.I)) or ('?',))[0]}")
    Path(f).write_text("\n".join(o), encoding="utf-8")
    import collections
    print(len(L), "पढ़ने हैं →", f, "| अपने-आप बाहर:", dict(collections.Counter(v["k"] for v in C)))


NAAM = {"punam": "poonam", "poonamben": "poonam", "gadhavi": "gadhvi", "ghadvi": "gadhvi", "kuldipdan": "kuldeepdan", "vishaldan": "vishaldan", "udaybhai": "uday", "bhagvati": "bhagwati", "parasbaa": "parasba", "jitudaad": "jitudad", "bhagubhai": "bhagu", "odedra": "odedara"}


def gayak(x, K):
    """गायक तभी, जब Gemini का बताया नाम शीर्षक में सचमुच हो (v137 की सीख). साइट पर पहले से हो तो वही वर्तनी."""
    e = re.split(r",|&| and |;|/", x["g"].get("artist_english") or "")[0]; e = re.sub(r"\bji\b|जी|\(.*?\)", "", e, flags=re.I).strip()
    w = [a for a in e.lower().split() if len(a) > 2]; t = x["वीडियो_शीर्षक"].lower()
    if len(w) < 2 or not all(a[:4] in t for a in w[:2]): return "", ""
    e2 = " ".join(NAAM.get(a, a) for a in w); k = K.get(e2.replace(" ", ""))
    h = re.split(r" व |,|&", x["g"].get("kalakar") or "")[0].strip().replace("गढ़वी", "गढवी")
    if k: return k["नाम"], e2.title()
    return (h if re.fullmatch(r"[\u0900-\u097f ().]+", h) else ""), e2.title()


def lagao(f, v):
    K = json.loads((D / "bhajan.json").read_text(encoding="utf-8"))["कलाकार"]; pakke = {}
    J = json.loads(T.read_text(encoding="utf-8")); L = J["L"]; C = J["C"]; S = {}
    for x in L + C: x["वीडियो_शीर्षक"] = re.sub(r"\s*(?:\+?91[\s-]?)?(?<!\d)[6-9]\d{4}[\s-]?\d{5}(?!\d)", "", x["वीडियो_शीर्षक"]).strip()  # लोगों के फ़ोन नंबर साइट पर नहीं
    for l in Path(f).read_text(encoding="utf-8").split("\n"):
        if not (m := re.match(r"([-~])\s*([\d,\s-]+)\|\s*(.+)", l)): continue
        for a in m[2].replace(" ", "").split(","):
            if a: 
                x = [int(y) for y in a.split("-")]
                for n in range(x[0], x[-1] + 1): S.setdefault(n, []).append((m[1], m[3].strip()))
    A = []
    for n, x in enumerate(L, 1):
        ch = next((b for a, b in S.get(n, []) if a == "-"), "")
        if ch: C.append({**x, "k": ch}); continue
        h, e = gayak(x, K); h = pakke.setdefault(e, h) or h if e else ""; r = {"कलाकार": h, "artist": e if h else "", "देवी": ""}
        for a, b in S.get(n, []):
            for q in b.split(";"): k, w = q.split("=", 1); r[k.strip()] = w.strip()
        A.append(["चिरजा", "", "", x["वीडियो_शीर्षक"], "https://www.youtube.com/watch?v=" + x["i"], x["चैनल"], r["कलाकार"], r["artist"], x["views"], x["likes"], x["अपलोड_तारीख"], x["अवधि"], "", "API", r["देवी"], "", "", ""])
    with open(D / f"bhajan-csv/{v}-gemini.csv", "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h); w.writerow("प्रकार,चिरजा_नंबर,ग्रंथ,वीडियो_शीर्षक,youtube_link,चैनल,कलाकार,artist_english,views,likes,अपलोड_तारीख,अवधि,मिलान,नोट,देवी,रचना,रचनाकार,बोल_लिंक".split(",")); w.writerows(A)
    with open(G / f"{v}-chhode.csv", "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h); w.writerow("youtube_link,चैनल,अवधि,शीर्षक,कारण".split(",")); w.writerows([["https://www.youtube.com/watch?v=" + x["i"], x["चैनल"], x["अवधि"], x["वीडियो_शीर्षक"], x["k"]] for x in C])
    print(len(A), "जुड़ने को,", len(C), "छोड़े (कारण के साथ)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("suchi", "lagao"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
