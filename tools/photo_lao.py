"""CSV (Perplexity) की दर्जा A वाली Wikimedia फ़ोटो: लाइसेंस Commons API से खुद लेकर मिलाना, फिर डाउनलोड → photo-lao/<n>.jpg, list.json
python3 tools/photo_lao.py data/photo/pplx-photo-1.csv"""
import csv, json, re, sys, time, urllib.parse
from pathlib import Path
import photo_khoj_api as P
out = Path("photo-lao"); out.mkdir(exist_ok=True); L = []
for n, r in enumerate(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")), 1):
    if r["दर्जा"].strip() != "A" or "commons.wikimedia.org/wiki/File" not in r["फ़ोटो का पेज लिंक"]: continue
    t = urllib.parse.unquote(r["फ़ोटो का पेज लिंक"].split("/wiki/")[1])
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", titles=t, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1920))
    for _ in range(6):
        b = P.get(u); j = json.loads(b) if b else {}
        if "query" in j: break
        time.sleep(15)
    p = next(iter(j.get("query", {}).get("pages", {"x": {}}).values())); i = (p.get("imageinfo") or [None])[0]
    if not i: print(n, "नहीं मिला", t); continue
    m = i["extmetadata"]; lic = P.strip(m.get("LicenseShortName", {}).get("value"))
    d = P.get(i.get("thumburl") or i["url"]); time.sleep(1)
    if d: (out / f"{n}.jpg").write_bytes(d)
    L.append(dict(n=n, devi=r["देवी"], kya=r["क्या दिख रहा है"], title=p["title"], w=i["width"], h=i["height"], lic=lic, lic_csv=r["लाइसेंस"], by=P.strip(m.get("Artist", {}).get("value")), page=i["descriptionurl"], desc=P.strip(m.get("ImageDescription", {}).get("value"))[:300], ok=bool(d)))
    print(n, lic, "|", r["लाइसेंस"], "|", p["title"])
json.dump(L, open(out / "list.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
