"""Gemini रोज़ाना जाँच (Action "Gemini रोज़ाना जाँच"): पहले 'शायद' मिलान, फिर शक वाले वीडियो — मुफ़्त सीमा तक.
पढ़ता: data/gherav/galiN/api-chhoda.csv (कारण "… Gemini जाँच बाकी") · लिखता: data/gherav/gemini/{shayad,galiN}.json
हर जवाब में "m" = किस मॉडल ने पढ़ा. छोटे (lite) मॉडल का "रखो" भरोसे लायक नहीं (22-12 को परखा: मेलडी/दशा/जीण भी रखे) —
वह सिर्फ़ हटा सकता है; उसका "रखो" बड़ा flash मॉडल दोबारा पढ़ता है. जवाब साइट पर अपने-आप नहीं जाते (PLAN.md v44).
python3 tools/gemini_jaanch.py ginti  → कितने बाकी (बिना key)"""
import csv, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemini_bharo as GB, gemini_shayad as GS
ROOT = GB.ROOT; G = ROOT / "data/gherav/gemini"; API = "https://generativelanguage.googleapis.com/v1beta/"
NBATCH = 60
load = lambda p: json.load(open(p, encoding="utf-8")) if p.exists() else {}
def save(p, d): json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
def req(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"Content-Type": "application/json", "x-goog-api-key": GB.KEY})
    with urllib.request.urlopen(r, timeout=240) as f: return json.load(f)
def models():
    """खाते में मिलने वाले flash मॉडल: बड़े/नए पहले, lite बाद में"""
    L = [m["name"].split("/")[1] for m in req("models?pageSize=200").get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    L = [m for m in L if ("flash" in m or "hydrogen" in m) and not re.search(r"image|tts|audio|live|exp|thinking|robot|computer|embed", m)]
    ver = lambda m: float((re.search(r"(\d+\.?\d*)", m) or [0, 99])[1])
    return sorted(L, key=lambda m: ("lite" in m, -ver(m), m))
class Khatam(Exception): pass
def ask(M, prompt):
    """जवाब (list) और मॉडल; दिन की सीमा पूरी वाला मॉडल सूची से हटता है; कोई न बचे तो Khatam"""
    bad = 0
    while M and bad < 9:
        m = M[0]
        try:
            j = req(f"models/{m}:generateContent", {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json", "maxOutputTokens": 60000}})
            a = json.loads(re.sub(r"^```(json)?|```$", "", "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"]).strip()))
            if isinstance(a, list): return a, m
            bad += 1
        except urllib.error.HTTPError as e:
            b = e.read().decode("utf-8", "replace"); q = re.findall(r'"quotaId":\s*"([^"]+)"', b)
            print("  ", m, e.code, q or b[:160].replace("\n", " "), flush=True)
            if e.code == 429 and any("PerMinute" in x for x in q) and not any("PerDay" in x for x in q) and bad < 3: bad += 1; time.sleep(65)
            elif e.code in (400, 401, 403) and "API key" in b: raise Khatam("key काम नहीं कर रही")
            elif e.code in (429, 400, 403, 404): M.pop(0); bad = 0
            else: bad += 1; time.sleep(20); M.append(M.pop(0))
        except Exception as e:
            print("  ", m, str(e)[:160], flush=True); bad += 1; time.sleep(5)
    if not M: raise Khatam("आज की सीमा पूरी")
    return [], ""
import api_bharo as AB
SAAF = """\nसावधान: rakho=true से पहले पूछो — क्या यह ऊपर गिनाई चारण-शक्ति ही है? बहुचर, मेलडी, दशा माँ, आशापुरा, चामुंडा, जीण, अंबे/अंबा की आम आरती-गरबा, मोमाई, विहत, सधी, उमिया, महाकाली, हरसिद्धि, सती, भैरूजी, कथा/वार्ता, कॉमेडी = false।
rakho=false हो तो सिर्फ़ {"id":"...","rakho":false,"karan":"2-3 शब्द"} लिखो, बाकी खाने नहीं।\n"""
MARATHI = re.compile(r"किर्तन|कीर्तन|माझ्या|आणि|नाही|पाटील|महाराज .*(विनोदी|यांच)|kirtan", re.I)
def bekar(t):
    """बिना Gemini के ही बाहर: दूसरे देव/विषय का शब्द है और न चारण-शक्ति का नाम, न "चिरजा" """
    t = re.sub(r"#\S+", " ", t)
    return bool((AB.OTHER.search(t) or MARATHI.search(t)) and not AB.SPEC.search(t) and not re.search(r"चिरजा|चीरजा|चिरज|chirja|chiraj|chirza|charaj|ચરજ", t, re.I))
def shak(lite=False):
    """lite=True: जिन्हें किसी ने नहीं पढ़ा; False: वे + जिन्हें सिर्फ़ lite ने "रखो" कहा"""
    have = {x["यूट्यूब"][-11:] for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"]}
    pj = ROOT / "data/gherav/pplx-jawab.json"
    out, seen = [], set(load(pj))  # Perplexity से जाँचे हुए दोबारा नहीं
    for f in sorted((ROOT / "data/gherav").glob("gali*/api-chhoda.csv")):
        g = f.parent.name; R = load(G / f"{g}.json"); A = ROOT / f"data/gherav/api/{g}.csv"
        D = {r["youtube_link"][-11:]: r["विवरण"] for r in csv.DictReader(open(A, encoding="utf-8"))} if A.exists() else {}
        for r in csv.DictReader(open(f, encoding="utf-8")):
            v = r["youtube_link"][-11:]
            if "Gemini जाँच बाकी" not in r["कारण"] or v in have or v in seen or bekar(r["वीडियो_शीर्षक"]): continue
            if v in R and (lite or not (R[v].get("rakho") and "lite" in R[v].get("m", ""))): continue
            seen.add(v); out.append(("गुजराती" in r["कारण"], -int(re.sub(r"\D", "", r["views"] or "") or 0), g, v, r["वीडियो_शीर्षक"], D.get(v, "")[:300], r["चैनल"]))
    return sorted(out)
def keep(ans, ids, R, m):
    n = 0
    for x in ans:
        if isinstance(x, dict) and x.get("id") in ids: x["m"] = m; R(x); n += 1
    return n
if __name__ == "__main__":
    S = load(GS.OUT); done = 0; todo = [(v, x) for v, x in GS.rows() if v not in S]; K = shak()
    print(f"बाकी: शायद {len(todo)}, शक वाले {len(K)} (इनमें गुजराती चैनल {sum(k[0] for k in K)})", flush=True)
    if sys.argv[1:] == ["ginti"] or not (todo or K): sys.exit()
    if not GB.KEY: sys.exit("GEMINI_API_KEY नहीं मिली")
    M = models(); print("मॉडल:", M, flush=True); G.mkdir(parents=True, exist_ok=True); t0 = time.time()
    try:
        for i in range(0, len(todo), 60):
            P = todo[i:i + 60]
            a, m = ask(M, GS.PROMPT + GS.teks() + "\n\nवीडियो:\n" + "\n".join(json.dumps({"id": v, "t": x.get("शीर्षक", ""), "abhi": x["चिरजा"]}, ensure_ascii=False) for v, x in P))
            keep(a, {v for v, _ in P}, lambda x: S.__setitem__(x["id"], x), m); save(GS.OUT, S); print("  शायद", len(S), m, flush=True); time.sleep(7)
        known = "\n".join(GB.names())
        BADE, CHHOTE = [m for m in M if "lite" not in m], [m for m in M if "lite" in m]
        for nam, MM in (("बड़ा", BADE), ("छोटा", CHHOTE)):  # पहले बड़े मॉडल; उनकी सीमा पूरी हो तो छोटे सिर्फ़ छाँटने को
            K = shak(nam == "छोटा"); done = 0; print(nam, "मॉडल:", len(K), "बाकी", flush=True)
            try:
                for i in range(0, len(K), NBATCH):
                    if time.time() - t0 > 165 * 60: print("समय पूरा"); break
                    P = K[i:i + NBATCH]; gl = {k[3]: k[2] for k in P}
                    a, m = ask(MM, GB.RULES + SAAF + "\nजाने-पहचाने कलाकार (इनके नाम ठीक इसी रूप में):\n" + known + "\n\nवीडियो:\n" + "\n".join(json.dumps({"id": k[3], "t": k[4], "d": k[5], "ch": k[6]}, ensure_ascii=False) for k in P))
                    N = {}
                    done += keep(a, set(gl), lambda x: N.setdefault(gl[x["id"]], []).append(x), m)
                    for g, l in N.items():
                        R = load(G / f"{g}.json"); R.update({x["id"]: x for x in l}); save(G / f"{g}.json", R)
                    print(f"  {nam} {done}/{len(K)} {m} रखे {sum(bool(x.get('rakho')) for l in N.values() for x in l)}", flush=True); time.sleep(7)
            except Khatam as e: print("रुके:", nam, e, flush=True)
            print(f"{nam}: आज {done}", flush=True)
    except Khatam as e: print("रुके:", e)
    print("अब बाकी:", len(shak()))
