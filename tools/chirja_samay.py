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
if __name__ == "__main__":
    c = sys.argv[1:] or ["suchi"]
    if c[0] == "parakh":
        try: parakh(c[1:])
        except GJ.Khatam as e: print(e)
