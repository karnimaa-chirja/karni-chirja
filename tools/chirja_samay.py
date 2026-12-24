"""v65: चिरजा के वीडियो में कौन-सी पंक्ति कब गाई गई — Gemini सार्वजनिक YouTube लिंक सुनकर बताता है (Action "चिरजा का समय").
key सिर्फ़ GitHub Secret GEMINI_API_KEY. लिखता: data/chirja-samay/kacha/<वीडियो>.json {"n","d","bar":[{"m":मॉडल,"L":[[सेकंड,"si-li"],…]}]}
python3 tools/chirja_samay.py parakh [मॉडल]   → देवियांण के जाने हुए समय से Gemini की परख
python3 tools/chirja_samay.py bharo [कितने]    → चिरजाओं के वीडियो (हर एक दो बार, दो अलग मॉडल)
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
    return L, j.get("usageMetadata", {}).get("promptTokenCount")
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
            elif e.code in (429, 404) or e.code == 400 and "model" in b.lower(): M.pop(0)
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
CH = {c["n"]: c for c in json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))}
def panktiyan(n): return [(f"{a}-{b}", l) for a, x in enumerate(CH[n]["s"]) for b, l in enumerate(x["l"])]
def suchi():
    """[(पट्टी में क्रम, चिरजा, वीडियो, अवधि)] — पक्के मिलान, एक ही चिरजा वाले, 1–20 मिनट; पहले हर चिरजा का पहला"""
    B = {}
    for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"]:
        if x.get("चिरजा"): B.setdefault(x["यूट्यूब"][-11:], []).append(x)
    out = []
    for c in json.load(open(ROOT / "public/data.json", encoding="utf-8")):
        k = 0
        for r in c.get("yv") or []:
            x = B.get(r[0], [])
            if len(x) != 1 or x[0].get("शायद") or x[0].get("शुरू") or not 60 < sec(x[0].get("अवधि")) < 1200: continue
            out.append((k, c["n"], r[0], int(sec(x[0]["अवधि"])))); k += 1
    return sorted(out)
def load(v): return json.load(open(K / f"{v}.json", encoding="utf-8")) if (K / f"{v}.json").exists() else {"bar": []}
def bharo(kitne, tarike, sirf=()):
    """tarike: मॉडल के नाम का हिस्सा; जो वीडियो उस तरीके से सुना जा चुका वह नहीं"""
    K.mkdir(parents=True, exist_ok=True); AL = GJ.models(); t0 = time.time(); g = 0
    M = {t: ([t] if t in AL else [m for m in AL if "lite" not in m and "omni" not in m] if t == "bade" else []) for t in tarike}
    for kram, n, v, d in suchi():
        if sirf and n not in sirf: continue
        for t in tarike:
            J = load(v)
            if not M[t] or any(b["t"] == t for b in J["bar"]) or J.get("band"): continue
            if g >= kitne or time.time() - t0 > 170 * 60: print("आज के लिए बस"); return
            P = panktiyan(n); g += 1
            try: A, tok, m = pukar(M[t], v, [l for _, l in P])
            except GJ.Khatam: print(t, "आज की सीमा पूरी", flush=True); continue
            if A is None: print("  नहीं मिला", n, v, t, flush=True); continue
            J.update(n=n, d=d); J["bar"].append({"t": t, "m": m, "L": [[a, P[i - 1][0] if 0 < i <= len(P) else i] for a, i in A]})
            json.dump(J, open(K / f"{v}.json", "w", encoding="utf-8"), ensure_ascii=False)
            print(f"चिरजा {n} {v} {t}: {len(A)} टुकड़े, आख़िरी {A[-1][0] if A else 0:.0f}/{d}", flush=True); time.sleep(4)
if __name__ == "__main__":
    c = sys.argv[1:] or ["suchi"]
    if c[0] == "parakh": parakh(c[1:])
    elif c[0] == "bharo":  # bharo 200 मॉडल,मॉडल 1,4,31
        bharo(int(c[1]) if c[1:] else 300, (c[2] if c[2:] else "gemini-flash-lite-latest,gemini-3.1-flash-lite,bade").split(","), [int(x) for x in c[3].split(",")] if c[3:] else ())
    else:
        S = suchi(); print(len(S), "वीडियो,", len({x[1] for x in S}), "चिरजाएँ,", round(sum(x[3] for x in S) / 3600, 1), "घंटे; पहले वाले", round(sum(x[3] for x in S if x[0] == 0) / 3600, 1)); print(S[:5])
