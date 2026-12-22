"""Gemini API से API-सूची के वीडियो "पढ़वाना": माताजी का है या नहीं, गायक, टेर, मुख्य माँ.
GitHub Action "Gemini भराई" से चलता है (key: GitHub Secret GEMINI_API_KEY — कभी chat/कोड में नहीं).
उपयोग: python3 tools/gemini_bharo.py 17   (या 17-20)
पढ़ता: data/gherav/api/galiN.csv · लिखता: data/gherav/gemini/galiN.json  {video_id: {...}}
फिर tools/api_bharo.py N अपने-आप इस फ़ाइल को काम में लेता है (नियमों से पहले)."""
import csv, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODELS = [m for m in os.environ.get("GEMINI_MODEL", "").split(",") if m] + ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]
BATCH = 60
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api_bharo as AB  # वही छलनी — Gemini को सिर्फ़ माताजी-संभावित वीडियो

def sec(d):
    s = 0
    for x in (d or "0").split(":"): s = s * 60 + int(x or 0)
    return s

def names():
    B = json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))
    from collections import Counter
    c = Counter(x["कलाकार"] for x in B["भजन"])
    K = B["कलाकार"]
    return [K[k]["नाम"] for k, _ in c.most_common(260) if k in K and K[k].get("समूह") != "चैनल"]

RULES = """तुम चारण समाज की माताजी-भक्ति (चिरजा) के जानकार हो। नीचे YouTube वीडियो की सूची है (id, शीर्षक, विवरण का टुकड़ा, चैनल)।
हर वीडियो के लिए JSON दो। सिर्फ़ JSON array, और कुछ नहीं:
[{"id":"...","rakho":true/false,"karan":"छोटा कारण","kalakar":"","artist_english":"","tek":"","devi":"","granth":"","prakar":""}]

rakho=true सिर्फ़ तब जब वीडियो चारण-देवियों/शक्तियों का गीत/पाठ हो: करणी माता (मेहाई, देशनोक, किनियाणी), आवड़ (तेमड़ाराय, तनोट, भादरिया, डूंगरराय, आईनाथ), हिंगलाज, इंद्र बाईसा (खुड़द), गीगाई, राजल, देवल, सोनल, मोगल, खोडियार, चाळकनेची/चालराय, सायर, सुवा, चंदू, शीलां, सैणल, बिरवड़ी, गोमां, लूंग, सोनबाई, रवेची, नागबाई, जोगमाया, आदि चारण-शक्तियाँ — चिरजा, स्तुति, छंद, आरती, प्रभाती, जागरण, देवियांण, हरिरस, डिंगल पाठ, मंदिर के लाइव दर्शन/आरती।
rakho=false: काली/कालका/दुर्गा/वैष्णो/गो-माता/जीण/नागणेची/चामुंडा (अगर चारण-शक्ति न हो), भैरव/भेरूजी, रामदेव, शिव, हनुमान, कृष्ण, गुरु-महिमा, चेतावनी/सत्संग भजन, कथा/प्रवचन, ख़बर, व्लॉग, शादी/बन्ना गीत, कॉमेडी, ट्रैवल, DJ/रीमिक्स, स्टेटस/रील, गरबा, सिर्फ़ संगीत/तबला।

kalakar: गायक/स्वर का नाम **सिर्फ़ तब जब शीर्षक या विवरण में साफ़ लिखा हो** — अंदाज़ा कभी नहीं। देवनागरी में, उपनाम सहित, गाँव कोष्ठक में, अंत में " जी" (जैसे "शंकरदान बिठू (बासनी, जोधपुर) जी")। दो गायक हों तो "क जी व ख जी"। तबला/कैमरा/निर्देशक/लेखक/अपलोड करने वाला गायक नहीं। अगर नाम नीचे दी "जाने-पहचाने कलाकार" सूची के किसी नाम से मिलता हो तो **ठीक वही नाम** लिखो। रचनाकार (कवि) गायक नहीं है।
artist_english: वही नाम A-Z अक्षरों में।
tek: चिरजा की पहली पंक्ति, जैसी शीर्षक/विवरण में देवनागरी में लिखी है (बदले बिना); न हो तो ""।
devi: एक मुख्य माँ (जिसका नाम पहले आए), जैसे "करणी माता", "आवड़ माता", "इंद्र बाईसा"; पता न हो तो "माताजी"।
granth: "देवियांण" (ईसरदास जी कृत) या "हरिरस" हो तो लिखो, नहीं तो ""।
prakar: "दर्शन" अगर मंदिर का लाइव दर्शन/आरती (बिना गायक), वरना ""।
"""

def call(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}).encode()
    last = ""
    for m in MODELS:
        for t in range(4):
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                         data=body, headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    j = json.load(r)
                txt = j["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(re.sub(r"^```(json)?|```$", "", txt.strip())), m
            except urllib.error.HTTPError as e:
                last = f"{m} {e.code} {e.read().decode()[:200]}"
                if e.code == 404: break           # यह मॉडल नहीं — अगला
                if e.code == 429: print("  429 रुको", m, flush=True); time.sleep(20 * (t + 1)); continue
                time.sleep(5)
            except Exception as e:
                last = f"{m} {e}"; time.sleep(5)
    print("  विफल:", last, flush=True); return None, None

if __name__ == "__main__":
    if not KEY: sys.exit("GEMINI_API_KEY नहीं मिली (GitHub Secret में डालें)")
    a, _, b = sys.argv[1].partition("-")
    known = "\n".join(names())
    have = {re.search(r"([\w-]{11})$", x["यूट्यूब"]).group(1) for x in json.load(open(ROOT / "data/bhajan.json"))["भजन"]}
    out_dir = ROOT / "data/gherav/gemini"; out_dir.mkdir(parents=True, exist_ok=True)
    for g in range(int(a), int(b or a) + 1):
        src = ROOT / f"data/gherav/api/gali{g}.csv"
        if not src.exists(): print("सूची नहीं:", src.name); continue
        outp = out_dir / f"gali{g}.json"
        res = json.load(open(outp, encoding="utf-8")) if outp.exists() else {}
        rows = [r for r in csv.DictReader(open(src, encoding="utf-8"))
                if sec(r["अवधि"]) >= 60 and r["youtube_link"][-11:] not in have and r["youtube_link"][-11:] not in res
                and not AB.JUNK.search(r["वीडियो_शीर्षक"])
                and (AB.STRONG.search(r["वीडियो_शीर्षक"]) or AB.WEAK.search(r["वीडियो_शीर्षक"]))]
        lim = int(os.environ.get("GEMINI_MAX", "0") or 0)
        if lim: rows = rows[:lim]
        print(f"गली {g}: Gemini को {len(rows)} वीडियो", flush=True)
        for i in range(0, len(rows), BATCH):
            part = rows[i:i + BATCH]
            items = "\n".join(json.dumps({"id": r["youtube_link"][-11:], "t": r["वीडियो_शीर्षक"], "d": r["विवरण"][:350], "ch": r["चैनल"]},
                                         ensure_ascii=False) for r in part)
            ans, model = call(RULES + "\nजाने-पहचाने कलाकार (इनके नाम ठीक इसी रूप में):\n" + known + "\n\nवीडियो:\n" + items)
            if ans is None: continue
            for x in ans if isinstance(ans, list) else []:
                if isinstance(x, dict) and x.get("id"): res[x["id"]] = x
            json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print(f"  {i + len(part)}/{len(rows)} ({model})", flush=True)
            time.sleep(4)
        print(f"गली {g}: रखे {sum(1 for v in res.values() if v.get('rakho'))} / {len(res)}")
