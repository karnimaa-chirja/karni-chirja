#!/usr/bin/env python3
"""पारी का औज़ार (v198): Perplexity की हर पारी रिपोर्ट से साइट तक, एक ही रास्ते से. पूरा प्रॉम्प्ट और क्रम docs/PARI-PROMPT.md
  python3 tools/pari.py lo <पारी> <csv> [रिपोर्ट.txt]    → सहेजो, जाँचो (दावा, लिंक, दोहराव, साइट पर पहले से), श्रेणी दो, बही में निशान
  python3 tools/pari.py zip <ZIP या फ़ोल्डर> [और ZIP …]    → एक खाते की सारी पारियाँ एक साथ (v214): pari-N.csv, -b और -c हिस्से जोड़कर, पहले सबकी जाँच, फिर एक-एक `lo`; कौन-सी पारी नहीं आई वह भी
  python3 tools/pari.py muhar [naya]                    → ख़ज़ाने की मुहर (v216): सहेजी हर CSV और रिपोर्ट का sha256; बिना "naya" के सिर्फ़ जाँच (check_site.py भी चलाता है)
  python3 tools/pari.py haal                            → हर पारी और हर श्रेणी की गिनती
  python3 tools/pari.py katar [श्रेणी]                   → क्या करना है, छोटा और पक्का पहले (paath teeka prati pothi sandarbh hai ullekh nahi)
  python3 tools/pari.py shak [पारी]                     → जिन पंक्तियों के दावे पर शक है
  python3 tools/pari.py faisla <id,…> <श्रेणी> "<बात>" [पन्ने]  → पढ़कर हाथ का फ़ैसला (औज़ार की दी श्रेणी से ऊपर)
  python3 tools/pari.py dekha <id> sahi|galat "<क्या मिला>"     → पन्ना ख़ुद खोलकर मिलाया; ग़लत निकला तो सही बात यहीं
  python3 tools/pari.py prompt <id,…>                   → उसी चीज़ को पढ़कर लगाने का पूरा प्रॉम्प्ट (docs/dingal-granth/pari/prompt/)
  python3 tools/pari.py parakh <रचना.txt>                → पढ़ा हुआ पाठ जाँचो: ढाँचा, अर्थ, शब्द, संदर्भ, {?}
  python3 tools/pari.py lagao <रचना.txt> <id,…>          → मूल पाठ, अर्थ, नोट, झलक साइट के डेटा में; अधूरा या {?} हो तो नहीं लगता
  python3 tools/pari.py ho <id,…> "<कहाँ लगा>"           → पूरा
id = पारी.पंक्ति (जैसे 5.2). सहेजी CSV data/gherav/natija-thaila/vg-pari-N.csv, फ़ैसले data/gherav/pari-katar.json."""
import csv, datetime as dt, glob, hashlib, io, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import pplx_kaam as pk
T = R / "data/gherav/natija-thaila"; F = R / "data/gherav/pari-katar.json"; D = R / "docs/dingal-granth/pari"; S = R / "data/sangrah"
SR = {"paath": "मूल रचना पढ़कर लगानी है", "naksha": "बड़े ग्रंथ का पन्ना-नक्शा", "geet": "गीत-संग्रह का एक गीत (नक्शाघर में)", "teeka": "साइट वाले ग्रंथ की दूसरी टीका या संस्करण", "prati": "टूटे या अधूरे पन्नों की दूसरी प्रति", "pothi": "हाथ की लिखी पोथी का पता", "sandarbh": "इतिहास और शोध की पुस्तक (संदर्भ)", "hai": "साइट पर पहले से है", "ullekh": "सिर्फ़ ज़िक्र मिला, पाठ नहीं", "nahi": "नहीं मिला", "awaz": "पुरानी रिकॉर्डिंग", "sanstha": "संस्था और अनुमति का रास्ता", "pehchan": "कवि की पहचान या संपादक का जीवन-काल"}
POTHI = ("35.5", "35.6", "35.7", "35.8", "35.9", "35.10", "35.1.1", "35.11.1", "39.16")  # सूचीपत्र वाले काम: हर पंक्ति किसी भंडार की हस्तप्रति का पता है, छपा पाठ नहीं
PEHCHAN = ("37.7", "37.8")
KH = ["काम_नंबर", "रचना_या_ग्रंथ", "कवि_या_लेखक", "शाखा", "काल", "किस्म", "संपादक_प्रकाशक_साल", "कहाँ_रखा_है", "हस्तप्रति_नंबर_या_अंक", "पन्ने", "कितना_खुलता_है", "सीधा_लिंक", "अधिकार", "पहली_पंक्ति_जैसी_छपी", "पक्का_या_शायद", "कैसे_जाँचा", "नोट"]
ab = lambda: dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%d-%m-%Y")
def lo_(): return json.loads(F.read_text(encoding="utf-8")) if F.exists() else {"_": "औज़ार tools/pari.py; हाथ से नहीं", "चीज़ें": {}}
def rakho(K): K["चीज़ें"] = dict(sorted(K["चीज़ें"].items(), key=lambda x: [int(y) for y in x[0].split(".")])); F.write_text("{\n\"_\": " + json.dumps(K["_"], ensure_ascii=False) + ",\n\"चीज़ें\": {\n" + ",\n".join(f"{json.dumps(i)}: {json.dumps(x, ensure_ascii=False)}" for i, x in K["चीज़ें"].items()) + "\n}\n}\n", encoding="utf-8")
def padho(n): return {f"{n}.{i}": r for i, r in enumerate(csv.DictReader(io.StringIO((T / f"vg-pari-{n}.csv").read_text(encoding="utf-8-sig"))), 1)}
def sab(): return {i: r for f in T.glob("vg-pari-*.csv") for i, r in padho(re.search(r"pari-(\d+)", f.name)[1]).items()}
def vyanjan(t): t = unicodedata.normalize("NFD", t or "").replace("ळ", "ल").replace("ण", "न").replace("श", "स").replace("ष", "स"); return re.sub("[^\u0915-\u0939]", "", t)
def pata(u): m = re.search(r"archive\.org/(?:details|download)/([^/?#]+)(?:/page/n(\d+))?", u or ""); return (m[1], int(m[2]) if m[2] else None) if m else (None, None)
def chuno(I): I = [x for x in I.split(",") if x]; A = sab(); n = [i for i in I if i not in A]; assert not n, f"ऐसी चीज़ नहीं: {n}"; return I, A


# ---------- जाँच ----------
def site():
    P = {}
    for g in ("data/sangrah/rachna/*/*.json", "data/kosh/paath/*.json", "data/sahitya/**/*.json"):
        for f in glob.glob(str(R / g), recursive=True): P[str(Path(f).relative_to(R / "data"))[:-5]] = vyanjan(Path(f).read_text(encoding="utf-8"))
    return P
def pehle(r, P):
    """पहली पंक्ति साइट के किस पाठ में है (सिर्फ़ व्यंजन मिलाकर, ताकि मात्रा की चूक से न छूटे)"""
    k = vyanjan(max(re.split(r"\{[^}]*\}", r["पहली_पंक्ति_जैसी_छपी"] or ""), key=len)); return [f for f, t in P.items() if len(k) >= 11 and k[:14] in t][:3]
def shak_(r, purani):
    o = []; j = r["कैसे_जाँचा"] or ""; pk_ = (r["पक्का_या_शायद"] or "").startswith("पक्का") and "सूची" not in r["पक्का_या_शायद"]; i, n = pata(r["सीधा_लिंक"]); m = re.search(r"\bn(\d+)", r["पन्ने"] or "")
    if pk_ and not re.search("पन्न|बड़ा कर|पढ़ा;|PDF खोल|चित्र[^;।]{0,40}(?:खोल|पढ़|देख)", re.sub("पन्ना खोज|मूल पाठ का पहला पन्ना नहीं|पन्ना नहीं", "", j)): o.append("“पक्का” लिखा, पर पन्ना ख़ुद नहीं देखा")
    if n is not None and m and abs(int(m[1]) - n) > 1 and not re.search(rf"\bn{n}\b", r["पन्ने"]): o.append(f"लिंक n{n}, पन्ने में n{m[1]}")
    if pk_ and r["किस्म"].startswith("छपा मूल") and not (r["पहली_पंक्ति_जैसी_छपी"] or "").strip(): o.append("पहली पंक्ति नहीं लिखी")
    if "{?}" in (r["पहली_पंक्ति_जैसी_छपी"] or ""): o.append("पहली पंक्ति में {?}")
    if i and (i, n) in purani: o.append("यही पन्ना पहले भी आया: " + purani[i, n])
    return o
def shreni(r, H):
    if r["काम_नंबर"] in PEHCHAN: return "nahi" if r["पक्का_या_शायद"].startswith("नहीं मिल") else "pehchan"  # v216
    k, n, x = r["किस्म"] or "", (r["पक्का_या_शायद"] or "") + (r["सीधा_लिंक"] or ""), f'{r["रचना_या_ग्रंथ"]} {r["कितना_खुलता_है"]} {r["नोट"]}'
    if re.search("पहले मिल चुके अंक|^साइट-स्थिति", r["रचना_या_ग्रंथ"]): return "ullekh"  # v217: पारी का अपना हिसाब, कोई रचना नहीं
    if r["पक्का_या_शायद"].startswith("नहीं मिल") or not k.strip("— "): return "nahi"
    if "उल्लेख" in r["पक्का_या_शायद"]: return "ullekh"
    if r["काम_नंबर"] in ("35.46", "35.48"): return "awaz" if r["काम_नंबर"] == "35.46" else "sanstha"
    if r["काम_नंबर"] in POTHI: return "pothi"
    if r["काम_नंबर"] == "35.51": return "ullekh" if "सूची" in r["पक्का_या_शायद"] or pata(r["सीधा_लिंक"])[1] is None else "sandarbh" if "इतिहास" in k else "teeka"  # v215: उसी ग्रंथ की दूसरी टीका
    if re.search("साइट-सूचना|नक्शा-नोट", k + x): return "sandarbh"
    if r["काम_नंबर"][:3] in ("36.", "37.", "38.", "39."):  # v206: बड़े ग्रंथ और गीत-संग्रह के टुकड़े नक्शाघर में जाते हैं
        import nakshaghar as ng
        if (q := ng.kism(r)) == "गीत": return "hai" if H else "geet"
        if q in ("मूल", "परिशिष्ट", "सूची") and ng.panne(r["पन्ने"]): return "naksha"
    if "नक्शा" in k: return "naksha"  # v204: बड़े ग्रंथ का पन्ना-नक्शा (tools/pplx_bade.py)
    if "उल्लेख" in k or "उल्लेख" in r["पक्का_या_शायद"] or r["कितना_खुलता_है"].startswith("उल्लेख"): return "ullekh"
    if "पोथी-सूची" in k or "हस्तप्रति" in k and "eGangotri" not in r["संपादक_प्रकाशक_साल"]: return "pothi"
    if re.search("शोध|इतिहास|आलोचना|भूमिका|छंद-शास्त्र, गुजराती", k): return "sandarbh"
    if H: return "hai"
    if re.search("दूसरी प्रति|की दूसरी", r["रचना_या_ग्रंथ"]) or "eGangotri" in r["संपादक_प्रकाशक_साल"]: return "prati"
    if re.search("टीका|भावार्थ|अर्थ प्रबोधनी", r["रचना_या_ग्रंथ"]) and re.search("हरिरस|देवियांण", r["रचना_या_ग्रंथ"]): return "teeka"
    return "paath" if re.match("पूरा|अंश|शायद पूरा", r["कितना_खुलता_है"] or "") else "ullekh"


def muhar(naya=""):
    """ख़ज़ाना जैसा आया वैसा ही रहे: नई फ़ाइल जुड़ सकती है, पुरानी बदल या मिट नहीं सकती"""
    g = T / "MUHAR.json"; P = json.loads(g.read_text(encoding="utf-8")) if g.exists() else {}; A = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(T.iterdir()) if f.is_file() and f != g}
    E = [f"ख़ज़ाने की फ़ाइल मिटी: {k}" for k in P if k not in A] + [f"ख़ज़ाने की फ़ाइल बदली: {k}" for k in P if k in A and A[k] != P[k]]
    if naya and not E: g.write_text(json.dumps(A, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    elif not naya: E += [f"मुहर नहीं लगी (pari.py muhar naya): {k}" for k in A if k not in P]
    print("\n".join(E) or f"✓ ख़ज़ाने की मुहर ठीक: {len(A)} फ़ाइलें"); return E


def lo(n, f, rp=""):
    t = Path(f).read_text(encoding="utf-8-sig"); L = list(csv.DictReader(io.StringIO(t))); g = T / f"vg-pari-{n}.csv"
    assert L and set(KH) <= set(L[0]), f"खाने नहीं मिले: {set(KH) - set(L[0] if L else [])}"
    if b := [i for i, r in enumerate(L, 1) if None in r or None in r.values()]: sys.exit(f"टेढ़ी पंक्तियाँ (अल्पविराम टूटा): {b}. विक्रम जी से फ़ाइल दोबारा माँगो, अंदाज़े से मत जोड़ो.")
    for x in (t, Path(rp).read_text(encoding="utf-8") if rp else ""):
        if re.search(r"(?<![\d./=_-])(?:\+91[ -]?)?[6-9]\d{9}(?!\d)", re.sub(r"https?://\S+", "", x)): sys.exit("फ़ोन नंबर जैसे अंक हैं; खुले repo में नहीं. पहले हटाओ.")
    if g.exists() and g.read_text(encoding="utf-8-sig") != t: sys.exit(f"{g.name} पहले से है और अलग है: मालिक से पूछो कि कौन-सी सही है")
    naya = not g.exists(); g.write_text(t, encoding="utf-8")
    if rp: (T / f"vg-pari-{n}-report.txt").write_text(Path(rp).read_text(encoding="utf-8"), encoding="utf-8")
    pu = {}
    for h in sorted(T.glob("vg-*.csv")):
        if h != g:
            for i, r in enumerate(csv.DictReader(io.StringIO(h.read_text(encoding="utf-8-sig"))), 1):
                p = pata(r.get("सीधा_लिंक"));
                if p[1] is not None: pu.setdefault(p, f"{h.stem[3:]} पंक्ति {i}")
    P = site(); K = lo_(); B = pk.lo(); W = defaultdict(list)
    for i, r in padho(n).items():
        H = pehle(r, P); x = K["चीज़ें"].setdefault(i, {}); s = shreni(r, H); x["नाम"] = f'{r["रचना_या_ग्रंथ"]} · {r["कवि_या_लेखक"]}'.strip(" ·")[:150]
        if not x.get("हाथ"): x["श्रेणी"] = s
        for a, b in (("शक", shak_(r, pu)), ("साइट", H)):
            if b: x[a] = b
            else: x.pop(a, None)
        for c in re.findall(r"3[5-9]\.\d+(?:\.\d+)?", r["काम_नंबर"]): W[c].append(x["श्रेणी"])
    if naya:  # बही: पढ़ने लायक या पता मिला = आया; सिर्फ़ ज़िक्र = शायद; कुछ नहीं = नहीं_मिला
        for c, L in W.items():
            if c in B["काम"]: pk.lagao(B, "आया" if set(L) - {"ullekh", "nahi"} else "शायद" if "ullekh" in L else "नहीं_मिला", c, f"पारी {n}: " + ", ".join(f"{SR[a].split(',')[0]} {b}" for a, b in Counter(L).most_common()))
        pk.rakho(B)
    rakho(K); print(f"✓ पारी {n} सहेजी"); haal(n); shak(n)
    if int(n) >= 12: import nakshaghar as ng; ng.bana(); muhar("naya"); print("आगे: python3 tools/nakshaghar.py jaanch, हर नई स्कैन का एक पन्ना ख़ुद खोलो और nakshaghar-hath.json के पन्ना_देखा में लिखो")


def zip(*Z):
    """खाते की ZIP से सारी पारियाँ. नाम: pari-N.csv, pari-N-b.csv, pari-N-report.txt"""
    import tempfile, zipfile
    P = defaultdict(dict); tmp = Path(tempfile.mkdtemp())
    for k, z in enumerate(Z):
        d = Path(z)
        if d.is_file():
            d = tmp / f"z{k}"; d.mkdir()
            with zipfile.ZipFile(z) as y:
                for m in y.infolist():
                    if re.fullmatch(r"pari-\d+(-[a-z\d]|-report)?\.(csv|txt)|[\w-]+-khoj(-report)?\.(csv|txt)", b := Path(m.filename).name): (d / b).write_bytes(y.read(m))
                    elif not m.is_dir(): print("  छोड़ा (पारी की फ़ाइल नहीं):", m.filename)
        for f in sorted(d.rglob("pari-*")):
            if m := re.fullmatch(r"pari-(\d+)(?:-([a-z\d]|report))?\.(csv|txt)", f.name): assert (x := m[2] or "a") not in P[int(m[1])], f"दो बार: {f.name}"; P[int(m[1])][x] = f
        for f in sorted(d.rglob("*-khoj.csv")):  # v216: पारी के बाद की अलग खोज उसी पारी में जुड़ती है जिसमें वह काम था
            c = next(csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig"))))["काम_नंबर"]; n = next(n for n, H in P.items() if "a" in H and any(r["काम_नंबर"] == c for r in csv.DictReader(io.StringIO(H["a"].read_text(encoding="utf-8-sig"))))); P[n]["z"] = f; rp = f.with_name(f.stem + "-report.txt")
            if rp.exists(): (T / f"vg-pari-{n}-khoj-report.txt").write_text(rp.read_text(encoding="utf-8"), encoding="utf-8")
            print(f"  {f.name} → पारी {n} (काम {c})")
    for n, H in sorted(P.items()):  # पहले सबकी जाँच, ताकि आधा न लगे
        assert "a" in H and "report" in H, f"पारी {n}: CSV या रिपोर्ट नहीं {list(H)}"; L = []
        for x in sorted(set(H) - {"report"}, key=lambda x: (x != "a", x)):
            r = list(csv.reader(io.StringIO(H[x].read_text(encoding="utf-8-sig")))); assert r[0] == KH, f"{H[x].name}: खाने अलग {r[0]}"
            if b := [i for i, y in enumerate(r, 1) if len(y) != 17]: sys.exit(f"{H[x].name}: टेढ़ी पंक्तियाँ {b}")
            L += r if not L else [y for y in r[1:] if y not in L]  # v215: दूसरे हिस्से में दोहराई गई पहली पंक्ति एक ही बार
        o = io.StringIO(); csv.writer(o, lineterminator="\n").writerows(L); H["जुड़ी"] = tmp / f"pari-{n}-jodi.csv"; H["जुड़ी"].write_text(o.getvalue(), encoding="utf-8"); print(f"पारी {n}: {len(L) - 1} पंक्तियाँ" + (f" ({len(H) - 2} हिस्से जोड़े)" if len(H) > 3 else ""))
    if g := sorted(set(range(min(P), max(P) + 1)) - set(P)): print("⚠ बीच में नहीं आई:", g)
    for n, H in sorted(P.items()): lo(str(n), str(H["जुड़ी"]), str(H["report"]))


def haal(n=""):
    C = defaultdict(Counter)
    for i, x in lo_()["चीज़ें"].items():
        if not n or i.split(".")[0] == str(n): C[i.split(".")[0]][x["श्रेणी"]] += 1; C["सब"][x["श्रेणी"]] += 1; C["सब"]["हो"] += bool(x.get("हुआ"))
    for p, c in C.items():
        if p != "सब" or not n: print(f"{'पारी ' + p if p != 'सब' else 'सब मिलाकर'}: {sum(v for k, v in c.items() if k != 'हो')} | " + ", ".join(f"{SR[k]} {c[k]}" for k in SR if c[k]) + (f" | पूरे {c['हो']}" if c["हो"] else ""))
def shak(n=""):
    for i, x in lo_()["चीज़ें"].items():
        if x.get("शक") and not x.get("देखा") and (not n or i.split(".")[0] == str(n)): print(f"  ? {i} {x['नाम'][:60]}: {'; '.join(x['शक'])}")
def katar(s=""):
    K = lo_()["चीज़ें"]; A = sab()
    for k in ([s] if s else ["paath", "teeka", "prati"]):
        L = [(i, x) for i, x in K.items() if x["श्रेणी"] == k and not x.get("हुआ")]; L.sort(key=lambda z: (z[1].get("रुका", "") != "", z[1].get("पन्ने", 999), bool(z[1].get("शक")))); print(f"\n== {SR[k]} ({len(L)})")
        for i, x in L: print(f"  {i:5} {x['नाम'][:88]} | {A[i]['पन्ने'][:40]}" + (f" | करीब {x['पन्ने']} पन्ने" if x.get("पन्ने") else "") + (f" | {x['बात']}" if x.get("बात") else "") + (" | ✓ पन्ना देखा" if x.get("देखा") else ""))
def faisla(I, s, baat, pn=""):
    K = lo_(); assert s in SR, list(SR)
    for i in chuno(I)[0]: K["चीज़ें"][i].update({"श्रेणी": s, "हाथ": ab(), "बात": baat, **({"पन्ने": int(pn)} if pn else {})})
    rakho(K); print("✓", I, "→", SR[s])
def dekha(i, s, baat): K = lo_(); assert s in ("sahi", "galat"); chuno(i); K["चीज़ें"][i]["देखा"] = [ab(), "सही" if s == "sahi" else "ग़लत", baat]; rakho(K); print("✓", i, baat)
def ho(I, baat): K = lo_(); [K["चीज़ें"][i].update({"हुआ": f"{ab()}: {baat}"}) for i in chuno(I)[0]]; rakho(K); print("✓ पूरा:", I)


# ---------- पढ़कर लगाने का प्रॉम्प्ट ----------
def prompt(I):
    import nakshaghar as ng
    I, A = chuno(I); K = lo_()["चीज़ें"]; A = {i: {**A[i], **{k: v for k, v in ng.hath()["सुधार"].get(i, {}).items() if k != "क्यों"}} for i in I}; AN = (R / "data/kosh/permissions.md").read_text(encoding="utf-8"); o = []
    for i in I:
        r, x = A[i], K[i]; a, n = pata(r["सीधा_लिंक"]); mukt = re.match("मुक्त|सार्वजनिक|CC0", r["अधिकार"] or ""); ed = re.sub(r"^['‘“]?.*?सं\. ?", "", r["संपादक_प्रकाशक_साल"]).split(",")[0].strip(); anu = len(ed) > 5 and ed in AN or "परम्परा" in r["संपादक_प्रकाशक_साल"]
        o += [f"### {i}: {r['रचना_या_ग्रंथ']}", *(f"- {k.replace('_', ' ')}: {r[k]}" for k in KH[2:] if (r[k] or "").strip(" —") and k != "पहली_पंक्ति_जैसी_छपी"),
              *([f"- पन्ने का चित्र: https://archive.org/download/{a}/page/n{n if n is not None else 'N'}_w1600.jpg (n का नंबर एक-एक बढ़ाते जाओ)"] if a else []),
              *([f"- पहली पंक्ति, Perplexity की पढ़ी: “{r['पहली_पंक्ति_जैसी_छपी']}”. **सिर्फ़ जगह पहचानने के लिए; अक्षर इससे मत लो.**"] if r["पहली_पंक्ति_जैसी_छपी"] else []),
              *([f"- हमारी बात: {x['बात']}"] if x.get("बात") else []), *([f"- पन्ना देखा गया: {x['देखा'][1]}. {x['देखा'][2]}"] if x.get("देखा") else []), *([f"- शक: {'; '.join(x['शक'])}"] if x.get("शक") else []), *([f"- मिलता पाठ साइट पर: {', '.join(x['साइट'])}. इससे मिलाओ, फ़र्क़ पाठ-भेद में."] if x.get("साइट") else []),
              "- पुस्तक की टीका: " + ("ज्यों की त्यों, टीकाकार के नाम से" if mukt or anu else "पढ़ो ज़रूर, पर उसकी बात अपने शब्दों में; शब्दशः नहीं (अधिकार बाकी)"), ""]
    t = (R / "docs/PARI-PROMPT.md").read_text(encoding="utf-8").split("<!-- पढ़ने का प्रॉम्प्ट -->")[1].split("<!-- /पढ़ने का प्रॉम्प्ट -->")[0].strip().replace("{चीज़ें}", "\n".join(o).strip())
    f = D / f"prompt/{'_'.join(I)}.md"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t + "\n", encoding="utf-8"); print(t); print(f"\n→ {f.relative_to(R)}", file=sys.stderr)


# ---------- पढ़ा हुआ पाठ → साइट ----------
ZAROORI = ["id", "शीर्षक", "विधा", "विषय", "पुस्तक", "संपादक", "प्रकाशक", "साल", "पन्ना", "परिचय", "झलक"]
def kholo(f):
    """@खाना मान · =शीर्षक|छंद|कवि|कवि कोश का नंबर|पन्ना · 1|पंक्ति|पंक्ति · &भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग · ~नोट या पाठ-भेद (छंद के नीचे) · >टीकाकार|टीका"""
    M, Z = defaultdict(list), []
    for no, l in enumerate(Path(f).read_text(encoding="utf-8").splitlines(), 1):
        l = l.strip()
        if not l or l[0] == "#": continue
        try:
            if l[0] == "@": k, v = l[1:].split(" ", 1); M[k].append(v.strip())
            elif l[0] == "=": a = (l[1:].split("|") + [""] * 4)[:5]; Z.append({"t": a[0], "छंद": a[1], "कवि": a[2], "kn": a[3], "पन्ना": a[4], "C": []})
            elif re.match(r"\d+\|", l): a = l.split("|"); Z[-1]["C"].append({"n": int(a[0]), "l": a[1:], "~": [], ">": []})
            elif l[0] == "&": Z[-1]["C"][-1]["&"] = (l[1:].split("|") + ["", "", ""])[:4]
            elif l[0] in "~>": Z[-1]["C"][-1][l[0]].append(l[1:].strip())
            else: raise ValueError
        except (ValueError, IndexError): sys.exit(f"{Path(f).name} पंक्ति {no} समझ नहीं आई: {l[:60]}")
    return M, Z
def jhalak_(M, Z):
    """लिखने वाला 1 से गिनता है (खंड.छंद.पंक्ति), jhalak.txt 0 से और छंद का शीर्षक भी गिनता है"""
    b, p = " ".join(M["झलक"]).split("|"); z, c, l = map(int, p.split(".")); assert Z[z - 1]["C"][c - 1]["l"][l - 1:l + 1]; return f"{b.strip()}|{z - 1}.{c - 1 + bool(Z[z - 1]['छंद'])}.{l - 1}"
def dosh(f):
    M, Z = kholo(f); o = [f"@{k} नहीं लिखा" for k in ZAROORI if not M[k]]; V = {x["id"] for x in (lambda v: v if isinstance(v, list) else v["विषय"])(json.loads((S / "vishay.json").read_text(encoding="utf-8")))}
    o += [f"विषय नहीं है: {v}" for v in " ".join(M["विषय"]).split() if v not in V]; KN = {x["n"]: x["नाम"] for x in json.loads((R / "data/kavi-kosh/kavi.json").read_text(encoding="utf-8"))["कवि"]}
    if not Z: o.append("कोई रचना नहीं")
    try: jhalak_(M, Z)
    except (ValueError, IndexError, AssertionError): o.append("@झलक ऐसे: बात|खंड.छंद.पंक्ति (1 से गिनो)")
    for z in Z:
        if not z["कवि"]: o.append(f"{z['t']}: कवि का नाम नहीं (पता न हो तो “अज्ञात”)")
        o += [f"{z['t']}: कवि कोश में {y} नहीं" for y in z["kn"].split(",") if y and int(y) not in KN]
        if [c["n"] for c in z["C"]] != list(range(1, len(z["C"]) + 1)): o.append(f"{z['t']}: छंद के अंक क्रम में नहीं {[c['n'] for c in z['C']]}")
        for c in z["C"]:
            w = f"{z['t']} छंद {c['n']}"; a = c.get("&")
            if any(re.search(r"\{[^}]*\}|\?(?!$)", x) for x in c["l"]): o.append(f"{w}: अक्षर पक्का नहीं ({{?}}); दूसरी प्रति से मिले बिना नहीं लगेगा")
            if any(re.search("ल़|अै|[A-Za-z]|<", x) for x in c["l"]): o.append(f"{w}: ल़ की जगह ळ, अै की जगह ऐ; पाठ में और कोई निशान नहीं")
            if not a or len(a[0]) < 40: o.append(f"{w}: भावार्थ नहीं या बहुत छोटा"); continue
            if not a[1].strip() or any("=" not in y for y in a[1].split(";")): o.append(f"{w}: कठिन शब्द (शब्द=अर्थ; …) नहीं")
            mool = vyanjan(" ".join(c["l"])); o += [f"{w}: शब्द “{y.split('=')[0].strip()}” छंद में नहीं" for y in a[1].split(";") if "=" in y and vyanjan(y.split("=")[0]) not in mool]
            if c["n"] == 1 and not a[3].strip(): o.append(f"{w}: पहले छंद पर प्रसंग ज़रूरी")
            if re.search(r"\bAI\b|Claude|Perplexity|भजन", " ".join(a)): o.append(f"{w}: AI, Claude, Perplexity या “भजन” शब्द")
        if Z and not any(c.get("&", [""] * 4)[2].strip() for c in z["C"]): o.append(f"{z['t']}: पूरी रचना में एक भी “विचार” नहीं")
    return M, Z, o
def parakh(f): M, Z, o = dosh(f); print(f"{len(Z)} रचना, {sum(len(z['C']) for z in Z)} छंद"); print("\n".join("  ✗ " + x for x in o) or "✓ लगाने लायक"); return o
def lagao(f, I):
    I, A = chuno(I); M, Z, o = dosh(f)
    if o: print("\n".join("  ✗ " + x for x in o)); sys.exit("अभी नहीं लगेगा")
    if n := [i for i in I if not lo_()["चीज़ें"][i].get("देखा")]: sys.exit(f"पहले पन्ना ख़ुद खोलकर मिलाओ, फिर dekha लिखो: {n}")
    m = lambda k: " ".join(M[k]); kv, i = (m("कवि") or "anek-kavi"), m("id"); jid = S / f"rachna/{kv}/{i}.json"; N = [c for z in Z for c in z["C"]]
    KR = [json.loads(x.read_text(encoding="utf-8")).get("क्रम", 0) for x in (S / f"rachna/{kv}").glob("*.json") if x != jid]
    d = {"id": i, "क्रम": float(m("क्रम") or 0) or round(max(KR + [80]) + .1, 2), "कवि": kv, "शीर्षक": m("शीर्षक"), **({"उपशीर्षक": m("उपशीर्षक")} if M["उपशीर्षक"] else {}), "विधा": m("विधा"), "माँ": m("माँ").split(), "विषय": m("विषय").split(), "पंक्तियाँ": sum(len(c["l"]) for c in N), "छंद": len(N), "स्रोत": [],
         "पुस्तक": {"नाम": m("पुस्तक"), "संपादक": m("संपादक"), "प्रकाशक": m("प्रकाशक"), "साल": m("साल"), "पन्ना": m("पन्ना"), "नोट": f"छपा पन्ना {m('पन्ना')}। " + (m("नोट") or "मूल पाठ जैसा छपा है वैसा।")}, **{k: m(k) for k in ("अर्थ_आधार", "अर्थकार") if M[k]}, "परिचय": M["परिचय"], "मूल_विचार": True, **({"लेख": [int(x) for x in m("लेख").split()]} if M["लेख"] else {}),
         "घेराव": [{"id": x, "लिंक": A[x]["सीधा_लिंक"], "कहाँ": A[x]["कहाँ_रखा_है"], "अंक": A[x]["हस्तप्रति_नंबर_या_अंक"]} for x in I],
         "खंड": [{"t": z["t"], "कवि": z["कवि"], **({"kn": int(z["kn"].split(",")[0])} if z["kn"] else {}), **({"kn_aur": [int(y) for y in z["kn"].split(",")[1:]]} if "," in z["kn"] else {}), **({"पन्ना": z["पन्ना"]} if z["पन्ना"] else {}), "p": ([{"s": z["छंद"]}] if z["छंद"] else []) + [{"l": c["l"]} for c in z["C"]]} for z in Z]}
    AR = []
    for zi, z in enumerate(Z):
        for ci, c in enumerate(z["C"]): AR += [[zi, ci + bool(z["छंद"]), {"x": x}] for x in c["~"]] + [[zi, ci + bool(z["छंद"]), {"x": f"टीका ({x.split('|')[0]}): " + x.split("|", 1)[1]}] for x in c[">"]]
    bh = [f"# {d['शीर्षक']}", "!विचार"]
    for zi, z in enumerate(Z, 1): bh += ([f"@{zi}"] if zi > 1 else []) + [f"#{c['n']}|" + "|".join(x.strip() for x in c["&"]).rstrip("|") for c in z["C"]]
    for p, t in ((jid, json.dumps(d, ensure_ascii=False, indent=1) + "\n"), (S / f"bhav/{kv}/{i}.txt", "\n".join(bh) + "\n"), *([(S / f"arth/{kv}/{i}.json", json.dumps({"पोस्ट": [], "p": AR}, ensure_ascii=False) + "\n")] if AR else [])): p.parent.mkdir(exist_ok=True); p.write_text(t, encoding="utf-8")
    J = S / "jhalak.txt"; L = [x for x in J.read_text(encoding="utf-8").rstrip("\n").split("\n") if not x.startswith(f"{kv}/{i}|")] + [f"{kv}/{i}|{jhalak_(M, Z)}"]; J.write_text("\n".join(L) + "\n", encoding="utf-8")
    if M["गुजराती_झलक"]: G = R / "data/share-gu.txt"; u = f"/sahitya/{kv}/{i}/|"; G.write_text("\n".join([x for x in G.read_text(encoding="utf-8").rstrip("\n").split("\n") if not x.startswith(u)] + [u + m("गुजराती_झलक")]) + "\n", encoding="utf-8")
    ho(",".join(I), f"/sahitya/{kv}/{i}/"); print(f"✓ लगा: {kv}/{i}, {len(Z)} रचना, {len(N)} छंद. आगे: python3 tools/mohar.py naya → python3 tools/saral.py → build → check_site → पन्ने से आख़िरी मिलान")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("lo", "zip", "muhar", "haal", "katar", "shak", "faisla", "dekha", "prompt", "parakh", "lagao", "ho"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
