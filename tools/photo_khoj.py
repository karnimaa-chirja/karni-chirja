"""Wikimedia Commons से माँ के मंदिर/मूर्ति की खुले लाइसेंस वाली फ़ोटो खोजना (Action "असली फ़ोटो खोज").
लिखता: photo-khoj/<slug>/<n>.jpg (1600px तक) और photo-khoj/list.json (शीर्षक, फोटोग्राफर, लाइसेंस, पेज)."""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
UA = {"User-Agent": "karni-chirja-photo-khoj/1.0 (https://karni-chirja.web.app)"}
Q = {
 "temda": ["Temda Rai", "Temdarai", "Temde Rai Jaisalmer", "तेमड़ाराय"],
 "tanot": ["Tanot Mata", "Tanot temple", "Tanot Rai"],
 "aavad": ["Ghantiyali Mata", "Bhadriya Rai", "Avad Mata", "Awad Mata temple"],
 "hinglaj": ["Hinglaj Mata", "Nani Mandir Hinglaj", "Hingol Hinglaj temple"],
 "thar": ["Jaisalmer desert dunes sunset", "Rajasthani manuscript painting", "Pabuji phad painting"],
}
BAD = re.compile(r"women|football|basketball|olympic|cooch|dighi|softball|handball|\bmap\b|station|train|railway", re.I)
def get(u):
    for t in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: print("  फिर:", e); time.sleep(5 * (t + 1))
def strip(x): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x or "")).strip()
out = Path("photo-khoj"); L = {}
for sl, qs in Q.items():
    seen, rows = set(), []
    for q in qs:
        u = ("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=50, gsrsearch=q, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600))); b = get(u)
        for _t in range(5):  # Commons कभी 200 के साथ error JSON देता है
            if b and "query" in json.loads(b): break
            print("  खाली:", q, (b or b"")[:160]); time.sleep(15); b = get(u)
        if not b: continue
        for p in sorted((json.loads(b).get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            i = (p.get("imageinfo") or [{}])[0]; m = i.get("extmetadata", {})
            if p["title"] in seen or i.get("mime") not in ("image/jpeg", "image/png") or min(i.get("width", 0), i.get("height", 0)) < 700: continue
            if BAD.search(p["title"]): continue
            seen.add(p["title"])
            rows.append(dict(title=p["title"], w=i["width"], h=i["height"], url=i.get("thumburl") or i["url"], page=i["descriptionurl"], q=q,
                             by=strip(m.get("Artist", {}).get("value")), lic=strip(m.get("LicenseShortName", {}).get("value")), desc=strip(m.get("ImageDescription", {}).get("value"))[:300]))
        time.sleep(1)
    print(sl, "मिले", len(rows)); keep = rows[:40]
    (out / sl).mkdir(parents=True, exist_ok=True)
    for n, r in enumerate(keep, 1):
        d = get(r["url"]); time.sleep(1)
        if d: (out / sl / f"{n}.jpg").write_bytes(d); r["n"] = n
    L[sl] = keep
json.dump(L, open(out / "list.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
