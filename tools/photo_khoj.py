"""Wikimedia Commons से माँ के मंदिर/मूर्ति की खुले लाइसेंस वाली फ़ोटो खोजना (Action "असली फ़ोटो खोज").
लिखता: photo-khoj/<slug>/<n>.jpg (1600px तक) और photo-khoj/list.json (शीर्षक, फोटोग्राफर, लाइसेंस, पेज)."""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
UA = {"User-Agent": "karni-chirja-photo-khoj/1.0 (https://karni-chirja.web.app)"}
Q = {
 "karni": ["Karni Mata Temple Deshnok", "Karni Mata idol", "Karni Mata", "करणी माता"],
 "aavad": ["Tanot Mata temple", "Temde Rai temple Jaisalmer", "Bhadariya Rai temple", "Awad Mata", "Tanot Mata"],
 "hinglaj": ["Hinglaj Mata temple", "Hinglaj Mata", "Hinglaj cave temple Balochistan"],
 "bayan": ["Baan Mata Chittorgarh", "Ban Mata temple Chittorgarh", "Bayan Mata"],
 "khodiyar": ["Khodiyar temple", "Khodiyar Mataji temple Bhavnagar", "Khodiyar Mata"],
 "mogal": ["Mogal Dham", "Mogal Maa temple", "Mogal Mata"],
 "sonal": ["Sonal Dham Madhada temple", "Sonal Mata temple"],
 "indra-baisa": ["Khurad temple Nagaur", "Indra Baisa temple Khurad"],
 "rajal": ["Rajal Mata temple", "Rajal Baisa temple"],
 "deval": ["Deval Mata temple", "Deval Mata Charan"],
 "chalkanechi": ["Chalaknechi Mata temple", "Chalkana Barmer temple"],
 "chandu": ["Chandu Mata temple Dasori"], "saini": ["Sainal Mata temple", "Junagadh Sainal Mata"],
 "ghanti": ["temple bells India", "brass temple bell India"], "diya": ["diya oil lamp aarti", "akhand jyoti lamp temple"],
}
def get(u):
    for t in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: print("  फिर:", e); time.sleep(5 * (t + 1))
def strip(x): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x or "")).strip()
out = Path("photo-khoj"); L = {}
for sl, qs in Q.items():
    seen, rows = set(), []
    for q in qs:
        b = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=30, gsrsearch=q, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600)))
        if not b: continue
        for p in sorted((json.loads(b).get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            i = (p.get("imageinfo") or [{}])[0]; m = i.get("extmetadata", {})
            if p["title"] in seen or i.get("mime") not in ("image/jpeg", "image/png") or min(i.get("width", 0), i.get("height", 0)) < 700: continue
            seen.add(p["title"])
            rows.append(dict(title=p["title"], w=i["width"], h=i["height"], url=i.get("thumburl") or i["url"], page=i["descriptionurl"], q=q,
                             by=strip(m.get("Artist", {}).get("value")), lic=strip(m.get("LicenseShortName", {}).get("value")), desc=strip(m.get("ImageDescription", {}).get("value"))[:300]))
        time.sleep(1)
    print(sl, "मिले", len(rows)); keep = rows[:16]
    (out / sl).mkdir(parents=True, exist_ok=True)
    for n, r in enumerate(keep, 1):
        d = get(r["url"]); time.sleep(1)
        if d: (out / sl / f"{n}.jpg").write_bytes(d); r["n"] = n
    L[sl] = keep
json.dump(L, open(out / "list.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
