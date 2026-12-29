"""v65: चिरजा के वीडियो में कौन-सी पंक्ति कब गाई गई — Gemini सार्वजनिक YouTube लिंक सुनकर बताता है (Action "चिरजा का समय").
key सिर्फ़ GitHub Secret GEMINI_API_KEY. लिखता: data/chirja-samay/kacha/<वीडियो>.json {"n","d","bar":[{"m":मॉडल,"L":[[सेकंड,"si-li"],…]}]}
python3 tools/chirja_samay.py parakh [मॉडल]   → देवियांण के जाने हुए समय से Gemini की परख
python3 tools/chirja_samay.py bharo [कितने]    → चिरजाओं के वीडियो (हर एक दो बार, दो अलग मॉडल)
python3 tools/chirja_samay.py milao            → दो जाँचें मिलाकर data/chirja-samay/samay.json (सिर्फ़ जहाँ दोनों एक जैसी; बिना key)
python3 tools/chirja_samay.py suchi            → कौन-से वीडियो बाकी (बिना key)"""
import collections, json, os, re, statistics, sys, time, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemini_bharo as GB, gemini_jaanch as GJ
ROOT = GB.ROOT; K = ROOT / "data/chirja-samay/kacha"; PAR = ROOT / "data/chirja-samay/parakh"
PROMPT = """यह चारणी/राजस्थानी भक्ति-गायन की रिकॉर्डिंग है। आवाज़ ध्यान से सुनो। नीचे इसका पाठ है, हर पंक्ति का नंबर आगे लिखा है।
बताओ कौन-सी पंक्ति किस समय गाना शुरू हुई — गाने के असली क्रम में, शुरू से अंत तक।
नियम:
- गायक टेर और पंक्तियाँ बार-बार दोहराते हैं। हर बार की शुरुआत अलग से लिखो, उसी नंबर के साथ।
- समय उस पल का जब उस पंक्ति का पहला शब्द सुनाई दे; वीडियो की शुरुआत से, "मिनट:सेकंड.दशमलव" (जैसे "3:07.4")।
- सिर्फ़ संगीत/आलाप/बात हो तो उसकी शुरुआत पर नंबर 0 लिखो।
- जो गाया गया पर पाठ में नहीं है, उस पर नंबर -1। गायक के शब्द थोड़े अलग हों पर वही पंक्ति हो तो उसी का नंबर।
- जो पंक्ति नहीं गाई गई उसे मत लिखो। अंदाज़े से बराबर-बराबर समय मत बाँटो; सुनो।
सिर्फ़ JSON array दो: [["0:21.4",1],["0:24.0",2],…]

पाठ:
"""
KHARCH = [0.0]; SEEMA = float(os.environ.get("SEEMA_DOLLAR") or 1e9)  # पेड key पर इतने डॉलर के बाद रुक जाए
def sec(d):
    s = 0
    for x in str(d or 0).split(":"): s = s * 60 + float(x or 0)
    return s
def sun(m, vid, lines, a=None, b=None):
    """एक पुकार: [[सेकंड, पंक्ति-क्रम], …]"""
    vm = {"fps": 0.2}
    if a is not None: vm["startOffset"] = f"{a}s"
    if b is not None: vm["endOffset"] = f"{b}s"
    body = {"contents": [{"parts": [{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={vid}"}, "video_metadata": vm},
                                    {"text": PROMPT + "\n".join(f"{i + 1}. {l}" for i, l in enumerate(lines))}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json", "maxOutputTokens": 60000, "mediaResolution": "MEDIA_RESOLUTION_LOW"}}
    j = GJ.req(f"models/{m}:generateContent", body)
    t = "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"] if not p.get("thought"))
    L = [[round(sec(x[0]), 2), int(x[1])] for x in json.loads(re.sub(r"^```(json)?|```$", "", t.strip()))]
    u = j.get("usageMetadata", {}); ti, to = u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    r = (.5, 2.5) if "lite" in m else (1.5, 7.5) if "4-hydrogen" in m else (3, 18); KHARCH[0] += (ti * r[0] + to * r[1]) / 1e6  # डॉलर, जान-बूझकर ज़्यादा मानकर
    return L, ti
def pukar(M, *q):
    """सूची का पहला चलता मॉडल; सीमा पूरी वाला हटता है"""
    bad = 0
    while M and bad < 6:
        m = M[0]
        try: return (*sun(m, *q), m)
        except urllib.error.HTTPError as e:
            b = e.read().decode("utf-8", "replace"); qd = re.findall(r'"quotaId":\s*"([^"]+)"', b)
            print("  ", m, e.code, qd or b[:300].replace("\n", " "), flush=True)
            if e.code == 429 and qd and not any("PerDay" in x for x in qd): bad += 1; time.sleep(62)
            elif e.code in (429, 404) or e.code == 400 and "model" in b.lower(): m in M and M.remove(m)
            elif e.code in (400, 403): return None, None, m  # वीडियो निजी/बंद
            else: bad += 1; time.sleep(20)
        except Exception as e: print("  ", m, repr(e)[:200], flush=True); bad += 1; time.sleep(8)
    if not M: raise GJ.Khatam("आज की सीमा पूरी")
    return None, None, M[0]
def jana(g, b):
    """जाना हुआ सही समय: देवियांण (तेज़ पाठ) या हरिरस (धीमा गायन)"""
    J = json.load(open(ROOT / f"public/samay/{g}.json", encoding="utf-8"))
    h = (ROOT / f"public/sahitya/isardas-ji/{g}/index.html").read_text(encoding="utf-8")
    tx = {k: re.sub(r"<[^>]+>", "", x) for k, x in re.findall(r'data-al="(\d+-\d+)"[^>]*>(.*?)</div>', h)}
    T = [t for t in J["T"] if t[0] < b]; return J["v"], T, [tx[f"{t[1]}-{t[2]}"] for t in T]
def parakh(only):
    PAR.mkdir(parents=True, exist_ok=True)
    for m in [x for x in GJ.models() if not only or x in only]:
        for g, b in (("deviyaan", 300), ("hariras", 420)):
            v, T, L = jana(g, b)
            try: A, tok, mm = pukar([m], v, L, 0, b)
            except GJ.Khatam: print(m, "आज नहीं"); break
            if not A: continue
            json.dump({"m": m, "L": A}, open(PAR / f"{g}-{m}.json", "w"), ensure_ascii=False)
            d = [t - T[i - 1][0] for t, i in A if 0 < i <= len(T)]
            print(f"★ {g} {m}: टोकन {tok} · पंक्तियाँ {len({i for _, i in A if i > 0})}/{len(T)} · अंतर median {statistics.median(d):+.2f} · 1 से. में {sum(abs(x) <= 1 for x in d)}/{len(d)} · 2 से. में {sum(abs(x) <= 2 for x in d)} · सबसे बड़ा {max(map(abs, d)):.1f}", flush=True); time.sleep(5)
CH = {c["n"]: c for c in json.load(open(ROOT / "public/data.json", encoding="utf-8"))}  # साइट पर दिखने वाला मुख्य रूप ही
BADLE = {6, 8, 9, 40, 44, 47, 49}  # इनके पुराने जवाब (बिना "x") दूसरे रूप के पाठ से थे — काम के नहीं
def panktiyan(n): return [(f"{a}-{b}", l) for a, x in enumerate(CH[n]["s"]) for b, l in enumerate(x["l"])]
SPK = ["narayandan", "govinddan", "kalyansinghpalawat", "ratandan"]  # build.py जैसा
def suchi():
    """[(पट्टी में क्रम, चिरजा, वीडियो, अवधि)] — पक्के मिलान, एक ही चिरजा वाले, 1–20 मिनट; पहले हर चिरजा का पहला"""
    B = {}
    for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"]:
        if x.get("चिरजा"): B.setdefault(x["यूट्यूब"][-11:], []).append(x)
    out = []
    for c in json.load(open(ROOT / "public/data.json", encoding="utf-8")):
        for r in c.get("yv") or []:
            x = B.get(r[0], [])
            if len(x) != 1 or x[0].get("शायद") or x[0].get("शुरू") or not 60 < sec(x[0].get("अवधि")) < 1200: continue
            w = x[0]["कलाकार"]; out.append(((SPK.index(w) if w in SPK else 9, -(x[0].get("views") or 0)), c["n"], r[0], int(sec(x[0]["अवधि"]))))
    kr, res = {}, []  # v67: हर चिरजा में विक्रम जी का कलाकार-क्रम, फिर ज़्यादा सुने हुए
    for w, n, v, d in sorted(out):
        if w[0] == 9 and -w[1] < 1000: continue
        res.append((kr.get(n, 0), n, v, d)); kr[n] = kr.get(n, 0) + 1
    return sorted(res)
def paanch(kitne=5):
    """v172 (विक्रम जी, 29-12-2026): हर चिरजा पर कम से कम पाँच अलग गायक, सबसे ज़्यादा सुने गए पहले. [(व्यू, चिरजा, वीडियो, अवधि, गायक)], सबसे सुना ऊपर.
    जिसे विक्रम जी ने बेसुरा कहा (data/chirja-samay/besura.json: [वीडियो]) वह नहीं, उसकी जगह अगला"""
    f = ROOT / "data/chirja-samay/besura.json"; BS = set(json.load(open(f, encoding="utf-8"))) if f.exists() else set(); Q, o = collections.defaultdict(list), []
    B = {x["यूट्यूब"][-11:]: x for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"] if x.get("चिरजा")}
    for _, n, v, d in suchi():
        if v not in BS: Q[n].append((B[v].get("views") or 0, n, v, d, B[v]["कलाकार"]))
    for L in Q.values():
        dekhe = set()
        for x in sorted(L, reverse=True):
            if x[4] not in dekhe and len(dekhe) < kitne: dekhe.add(x[4]); o.append(x)
    return sorted(o, reverse=True)
def paanch_bharo(kitne, m="gemini-4-hydrogen"):
    """ऊपर वाली सूची में जो पक्का नहीं: पहले सबको एक बार, फिर सिर्फ़ उन्हें दूसरी बार जो किसी पुरानी सुनवाई से नहीं मिले"""
    from concurrent.futures import ThreadPoolExecutor; import threading
    T = threading.Lock(); t0 = time.time(); g = [0]; K.mkdir(parents=True, exist_ok=True); HO = json.load(open(ROOT / "data/chirja-samay/samay.json", encoding="utf-8")); M = [m]
    def pakka(v, n, d):
        B = load(v)["bar"]; P = len(panktiyan(n))
        for i, x in enumerate(B):
            for y in B[i + 1:]:
                if theek(x, y, d, P)[4]: return True
        return False
    for daur in (1, 2):
        KA = [x for x in paanch() if x[2] not in HO and sum("hydrogen" in b["m"] for b in load(x[2])["bar"]) < daur and not pakka(x[2], x[1], x[3])][:max(0, kitne - g[0])]
        print(f"दौर {daur}: {len(KA)} वीडियो", flush=True)
        def ek(x):
            vw, n, v, d, k = x
            if not M or KHARCH[0] >= SEEMA or time.time() - t0 > 160 * 60: return
            P = panktiyan(n)
            try: A, tok, mm = pukar(M, v, [l for _, l in P])
            except GJ.Khatam: return
            if A is None: return
            with T:
                J = load(v); J.update(n=n, d=d, x=1); J["bar"].append({"t": f"{m}-{daur}", "m": m, "L": [[a, P[i - 1][0] if 0 < i <= len(P) else i] for a, i in A]})
                json.dump(J, open(K / f"{v}.json", "w", encoding="utf-8"), ensure_ascii=False); g[0] += 1
                print(f"{g[0]}. चिरजा {n} {v} ({vw:,} बार सुना) टोकन {tok}, अब तक ${KHARCH[0]:.2f}", flush=True)
        with ThreadPoolExecutor(int(os.environ.get("SAATH") or 3)) as E: list(E.map(ek, KA))
    print(f"कुल {g[0]} सुनवाई, खर्च (पेड key हो तो) ${KHARCH[0]:.2f}")
def theek(x, y, d, np, P=None):
    """दो सुनवाई पक्की हैं या नहीं → (सहमति, हिस्सा, पंक्तियों का भाग, T, ok). एक ही मॉडल दो बार सिर्फ़ Hydrogen में, कड़ी कसौटी पर (v170)"""
    saman = re.sub("-preview|^app-", "", x["m"]) == re.sub("-preview|^app-", "", y["m"])
    if saman and "hydrogen" not in x["m"]: return 0, 0, 0, [], False
    mm, h, T = jodi(x["L"], y["L"], d); T = [t for t in T if P is None or t[1] in P]; c = len({t[1] for t in T}) / np
    return mm, h, c, T, mm >= (.9 if saman else .8) and h >= (.8 if saman else .55) and c >= .6
def load(v):
    J = json.load(open(K / f"{v}.json", encoding="utf-8")) if (K / f"{v}.json").exists() else {"bar": []}
    return {"bar": []} if J.get("n") in BADLE and "x" not in J else J
def sahej():
    """Action में: हर थोड़ी देर में जवाब रिपो में — बीच में रुके तो भी कुछ न खोए"""
    if not os.environ.get("GITHUB_ACTIONS"): return
    import subprocess as sp
    sp.run("""git config user.name "Gemini जाँच बॉट"; git config user.email noreply@github.com; git add -A data/chirja-samay
git diff --cached --quiet || git commit -qm "चिरजा का समय: Gemini के जवाब [skip ci]"
for i in 1 2 3; do git pull -q --rebase --autostash origin main && git push -q && break; sleep 8; done""", shell=True)
def teesri(kram, n, v, d):
    """तीसरी जाँच (बड़ा मॉडल, सीमा कम) सिर्फ़ वहाँ जहाँ दो जाँचें नहीं मिलीं, और हर चिरजा के पहले तीन वीडियो तक"""
    B = load(v)["bar"]
    if kram > 2 or len(B) < 2: return False
    m, h, _ = jodi(B[0]["L"], B[1]["L"], d); return m < .8 or h < .55
def bharo(kitne, tarike, sirf=()):
    """tarike: मॉडल के नाम का हिस्सा; जो वीडियो उस तरीके से सुना जा चुका वह नहीं. चार पुकार साथ-साथ"""
    from concurrent.futures import ThreadPoolExecutor; import threading
    K.mkdir(parents=True, exist_ok=True); AL = GJ.models(); t0 = time.time(); T = threading.Lock(); done = [0]
    M = {t: ([t] if t in AL else [m for m in AL if "lite" not in m and "omni" not in m] if t == "bade" else []) for t in tarike}
    KAAM = [(n, v, d, t) for kram, n, v, d in suchi() if not sirf or n in sirf for t in tarike if not any(b["t"] == t for b in load(v)["bar"]) and (t != "bade" or teesri(kram, n, v, d))][:kitne]
    print("पुकार:", len(KAAM), flush=True)
    def ek(x):
        n, v, d, t = x
        if not M[t] or time.time() - t0 > 165 * 60: return
        if KHARCH[0] >= SEEMA: return
        P = panktiyan(n)
        try: A, tok, m = pukar(M[t], v, [l for _, l in P])
        except GJ.Khatam: print(t, "आज की सीमा पूरी", flush=True); return
        if A is None: print("  नहीं मिला", n, v, t, flush=True); return
        with T:
            J = load(v); J.update(n=n, d=d, x=1); J["bar"].append({"t": t, "m": m, "L": [[a, P[i - 1][0] if 0 < i <= len(P) else i] for a, i in A]})
            json.dump(J, open(K / f"{v}.json", "w", encoding="utf-8"), ensure_ascii=False); done[0] += 1
            print(f"{done[0]}. चिरजा {n} {v} {t}: {len(A)} टुकड़े, आख़िरी {A[-1][0] if A else 0:.0f}/{d}", flush=True)
            if done[0] % 20 == 0: sahej()
    with ThreadPoolExecutor(int(os.environ.get("SAATH") or 4)) as E: list(E.map(ek, KAAM))
    print(f"खर्च (पेड key हो तो, ऊपर का अंदाज़ा): ${KHARCH[0]:.2f}" + (" — तय सीमा पर रुका" if KHARCH[0] >= SEEMA else ""), flush=True)
def dhancha(n): return ",".join(str(len(x["l"])) for x in CH[n]["s"])  # पाठ का ढाँचा बदले तो पुराना समय काम में नहीं (build.py देखता है)
def patti(L, d):
    """हर 0.1 से. पर कौन-सी पंक्ति"""
    L = sorted(L, key=lambda x: x[0]); o, j = [], -1
    for k in range(int(d * 10)):
        while j + 1 < len(L) and L[j + 1][0] <= k / 10: j += 1
        o.append(L[j][1] if j >= 0 else 0)
    return o
def jodi(A, B, d):
    """दो जाँचों का मेल → (सहमति, हिस्सा, [[शुरू, पंक्ति, अंत]…]) — जहाँ दोनों एक ही पंक्ति कहें वही"""
    a, b = patti(A, d), patti(B, d); g = lambda x: isinstance(x, str)
    dono = sum(g(x) and g(y) for x, y in zip(a, b)); koi = sum(g(x) or g(y) for x, y in zip(a, b)); ek = sum(g(x) and x == y for x, y in zip(a, b))
    T, k = [], 0
    while k < len(a):
        if not (g(a[k]) and a[k] == b[k]): k += 1; continue
        z = k
        while z < len(a) and a[z] == b[z] == a[k]: z += 1
        if T and T[-1][1] == a[k] and k / 10 - T[-1][2] < 2: T[-1][2] = z / 10
        elif z - k >= 8: T.append([k / 10, a[k], z / 10])
        k = z
    for i, t in enumerate(T):  # दोनों की शुरुआत में ज़रा अंतर: बीच का पल (ज़्यादा से ज़्यादा 1.5 से. पहले)
        k = int(round(t[0] * 10)); f = k
        while f > 0 and k - f < 40 and (a[f - 1] == t[1]) != (b[f - 1] == t[1]): f -= 1
        t[0] = round(max(t[0] - min((k - f) / 20, 1.5), T[i - 1][2] if i else 0), 1)
    for i in range(len(T) - 1):
        if T[i + 1][0] - T[i][2] < 3: T[i][2] = T[i + 1][0]
    return ek / max(1, dono), ek / max(1, koi), T
ROKE = {"KqdZMM7_HlQ": "बीच में 2 मिनट ख़ाली; चिरजा 15 का दूसरा गायन ठीक है", "EsxIvC8T6RE": "जुगलबंदी: पहले 3 मिनट 24 सेकंड और बीच के 7 मिनट ख़ाली", "v1zRI1F_XyQ": "426 सेकंड पर ग़लत पंक्ति; इसी गायन की दो दूसरी प्रतियाँ ठीक हैं", "IeVauDndOQ0": "दूसरा और तीसरा अंतरा नहीं मिला"}  # v137: कसौटी पार, पर क्रम देखकर रोके हुए
def milao():
    S, nahi = {}, []
    sahi = {x[2]: x[1] for x in suchi()}
    for f in sorted(K.glob("*.json")):
        v = f.stem; J = load(v); n = J.get("n")
        if v in ROKE or sahi.get(v) != n or len(J["bar"]) < 2: continue
        P = [i for i, _ in panktiyan(n)]; best = None
        for i, x in enumerate(J["bar"]):
            for y in J["bar"][i + 1:]:
                m, h, c, T, ok = theek(x, y, J["d"], len(P), P)  # v137: कसौटी पार करने वाली जोड़ी पहले, फिर ज़्यादा मेल वाली
                if not T and not ok: continue
                if best is None or (ok, m * h) > (best[4], best[0] * best[1]): best = (m, h, c, T, ok)
        if not best: continue
        m, h, c, T, ok = best
        if ok: S[v] = {"n": n, "p": dhancha(n), "T": T}
        else: nahi.append((n, v, len(J["bar"]), round(m, 2), round(h, 2), round(c, 2)))
    # v137: पहले से पक्के वीडियो चुपचाप न हटें. जो सिर्फ़ कम सुने जाने (1,000 से कम, v67) से सूची के बाहर हैं, उनका समय फ़ाइल में रहे; दिखाना build.py तय करता है
    sf = ROOT / "data/chirja-samay/samay.json"; PU = json.load(open(sf, encoding="utf-8")) if sf.exists() else {}
    AB = {(x["यूट्यूब"][-11:], x.get("चिरजा")) for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"] if not x.get("शायद")}
    rakhe = [v for v, x in PU.items() if v not in S and v not in sahi and (v, x["n"]) in AB and x["p"] == dhancha(x["n"])]; hate = [(v, x["n"]) for v, x in PU.items() if v not in S and v not in rakhe]
    S.update({v: PU[v] for v in rakhe}); print("पुराने रखे (कम सुने, पेज पर नहीं दिखते):", len(rakhe), "; पुराने हटे:", hate)
    json.dump(S, open(sf, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("पक्के:", len(S), "वीडियो,", len({x["n"] for x in S.values()}), "चिरजाएँ; नहीं मिले:", len(nahi)); print(*nahi, sep="\n")
if __name__ == "__main__":
    c = sys.argv[1:] or ["suchi"]
    if c[0] == "milao": milao()
    elif c[0] == "paanch": paanch_bharo(int(c[1]) if c[1:] else 400)  # v172
    elif c[0] == "parakh": parakh(c[1:])
    elif c[0] == "bharo":  # bharo 200 मॉडल,मॉडल 1,4,31
        bharo(int(c[1]) if c[1:] else 300, (c[2] if c[2:] else "gemini-flash-lite-latest,gemini-3.1-flash-lite,bade").split(","), [int(x) for x in c[3].split(",")] if c[3:] else ())
    else:
        S = suchi(); print(len(S), "वीडियो,", len({x[1] for x in S}), "चिरजाएँ,", round(sum(x[3] for x in S) / 3600, 1), "घंटे; पहले वाले", round(sum(x[3] for x in S if x[0] == 0) / 3600, 1)); print(S[:5])
