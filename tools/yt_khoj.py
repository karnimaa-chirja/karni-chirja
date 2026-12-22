"""YouTube API की खोज से नए चैनल ढूँढना (जो हमारी 320 चैनल वाली सूची में नहीं हैं).
GitHub Action "YouTube सूची" में gali=khoj देने पर चलता है. एक खोज = 100 इकाई (रोज़ 10,000 मुफ़्त), इसलिए ~40 खोज.
नतीजा: data/gherav/api-naye-chainal.json (चैनल, कितने वीडियो खोज में आए, किन शब्दों से) — फिर Claude इन्हें api-kram.json की नई गलियों में जोड़ता है."""
import json, os, sys, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
KEY = os.environ.get("YT_API_KEY", "").strip()
Q = ["चिरजा", "करणी माता चिरजा", "आवड़ माता चिरजा", "इंद्र बाईसा चिरजा", "हिंगलाज माता चिरजा", "सायर माँ चिरजा", "गीगाई माता चिरजा",
     "राजल बाईसा चिरजा", "देवल माता चिरजा", "सोनल माँ छंद", "मोगल माँ छंद", "चाळकनेची चिरजा", "तेमड़ाराय चिरजा", "सुवा बाईसा चिरजा",
     "चंदू माँ चिरजा", "डिंगल छंद माताजी", "देवियांण पाठ", "हरिरस पाठ", "प्रभाती चिरजा", "चारण चिरजा", "chirja", "karni mata chirja",
     "aavad mata chirja", "indra baisa chirja", "chirja live", "मेहाई चिरजा", "करणी माता आरती देशनोक", "चारणी साहित्य",
     "शीलां माता चिरजा", "खोडियार माँ छंद चारण", "रवेची माँ छंद", "नागबाई माँ", "सोनबाई माँ", "जोगमाया चिरजा", "बिरवड़ी माता"]

def get(ep, **p):
    p["key"] = KEY
    try:
        with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + ep + "?" + urllib.parse.urlencode(p), timeout=30) as r:
            return json.load(r)
    except Exception as e:
        print("  त्रुटि:", e); return {}

if __name__ == "__main__":
    if not KEY: sys.exit("YT_API_KEY नहीं मिली")
    kram = json.load(open(ROOT / "data/gherav/gali-kram.json", encoding="utf-8"))
    known = {urllib.parse.unquote(g["link"]).lower().rstrip("/").split("/")[-1].lstrip("@") for g in kram}
    found = {}
    for q in Q:
        j = get("search", part="snippet", q=q, type="video", maxResults=50, regionCode="IN")
        for it in j.get("items", []):
            sn = it["snippet"]; cid = sn["channelId"]
            f = found.setdefault(cid, {"id": cid, "name": sn["channelTitle"], "hits": 0, "q": []})
            f["hits"] += 1
            if q not in f["q"]: f["q"].append(q)
        print(q, "→", len(j.get("items", [])))
    # हैंडल लेकर पुरानी सूची वाले हटाओ
    ids = list(found)
    for i in range(0, len(ids), 50):
        j = get("channels", part="snippet,statistics", id=",".join(ids[i:i + 50]))
        for c in j.get("items", []):
            h = (c["snippet"].get("customUrl") or "").lower().lstrip("@")
            found[c["id"]].update({"handle": h, "videos": int(c["statistics"].get("videoCount", 0)),
                                   "link": "https://www.youtube.com/" + (("@" + h) if h else "channel/" + c["id"])})
    new = sorted([f for f in found.values() if f.get("handle", "") not in known], key=lambda x: -x["hits"])
    out = ROOT / "data/gherav/api-naye-chainal.json"
    json.dump(new, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"खोज में {len(found)} चैनल, इनमें नए {len(new)} → {out.name}")
