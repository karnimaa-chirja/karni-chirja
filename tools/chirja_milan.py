"""घेराव योजना, चरण 2 का साथी: Perplexity से आई "चैनल/गायक की पूरी सूची" (बिना चिरजा-नंबर) को
हमारी सभी चिरजाओं से अपने-आप मिलाता है, और bhajan_import.py वाली 18 खानों की CSV बनाता है।
उपयोग: python3 tools/chirja_milan.py आई.csv data/bhajan-csv/gherav-<नाम>.csv
- मिलान शीर्षक (और "पहली_पंक्ति" खाना हो तो उससे) पर: टेर की पहली पंक्ति के शब्द कितने मिले।
- ≥0.75 → पक्का, 0.5–0.75 → शायद, कम → चिरजा-नंबर खाली (वीडियो फिर भी कलाकार/माँ के पेज पर जुड़ेगा)।"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def norm(s):
    s = (s or "").replace("़", "").replace("ण", "न").replace("ळ", "ल").replace("ऋ", "रि").replace("ॉ", "ा").replace("ँ", "ं")
    s = s.replace("ी", "ि").replace("ू", "ु").replace("ै", "े").replace("ौ", "ो").replace("ं", "").replace("ः", "").replace("्", "")  # छोटी-बड़ी मात्रा, अनुस्वार एक
    s = s.replace("श", "स").replace("ष", "स").replace("व", "ब").replace("ड", "ड").replace("ढ", "ड")
    return [w for w in re.findall(r"[\u0900-\u097F]+", s) if len(w) > 1]
STOP = set(norm("जी ए ओ हे रे री रा थे म्हारी मोरी माँ मां मात अम्बे करणी सा है में की का के"))
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
TEK = {}
for c in D:
    s0 = next((s for s in c["s"] if s["k"] == "टेर"), c["s"][0]) if c.get("पुस्तक") else c["s"][0]
    t = [l for l in s0["l"] if not l.startswith("तर्ज")]
    w = [x for x in norm(re.sub(r"।।.*", "", t[0])) if x not in STOP]
    TEK[c["n"]] = list(dict.fromkeys(w))
def best(text, both=False):
    ws = set(norm(text)); out = (0, 0); sc2 = 0
    for n, w in TEK.items():
        if len(w) < 3: continue
        hit = sum(1 for x in w if x in ws)
        if hit < 3: continue
        sc = hit / len(w) + hit / 100  # बराबरी हो तो ज़्यादा शब्द मिलने वाली जीते
        if sc > out[1]: sc2 = out[1]; out = (n, min(sc, 1.0))
        elif sc > sc2: sc2 = sc
    return (out[0], out[1], sc2) if both else out
DEVI = [("मेहाई", "करणी"), ("करणी", "करणी"), ("करनी", "करणी"), ("हिंगलाज", "हिंगलाज"), ("सुवा", "सुवा"), ("सुआ", "सुवा"), ("सैणल", "सैणल"), ("आवड़", "आवड़"), ("इन्द्र", "इंद्र बाईसा"), ("इंद्र", "इंद्र बाईसा"), ("सोनल", "सोनल"), ("मोगल", "मोगल"), ("देवल", "देवल"), ("राजल", "राजल"), ("बायण", "बायण"), ("खोडियार", "खोडियार"), ("चाळकनेची", "चाळकनेची")]
H = "प्रकार,चिरजा_नंबर,ग्रंथ,वीडियो_शीर्षक,youtube_link,चैनल,कलाकार,artist_english,views,likes,अपलोड_तारीख,अवधि,मिलान,नोट,देवी,रचना,रचनाकार,बोल_लिंक".split(",")
if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    rows, stat = [], {"पक्का": 0, "शायद": 0, "बिना-नंबर": 0}
    for r in csv.DictReader(open(src, encoding="utf-8-sig")):
        if not (r.get("youtube_link") or "").strip(): continue
        text = (r.get("वीडियो_शीर्षक") or "") + " " + (r.get("पहली_पंक्ति") or "")
        g = (r.get("ग्रंथ") or "").strip()  # हरिरस/देवियांण पाठ — चिरजा से नहीं मिलाते
        n, sc, sc2 = best(text, True) if not g else (0, 0, 0)
        m = "पक्का" if sc >= .75 and sc - sc2 > .1 else (f"शायद — शीर्षक-मिलान {int(sc*100)}%" + (" (दूसरी चिरजा से भी मिलता)" if sc - sc2 <= .1 else "") if sc >= .5 else "")
        stat["पक्का" if m == "पक्का" else "शायद" if m else "बिना-नंबर"] += 1
        dv = []
        for k, v in DEVI:
            if k in (r.get("देवी") or "") + text and v not in dv: dv.append(v)
        rows.append({"प्रकार": "ग्रंथ" if g else "चिरजा", "चिरजा_नंबर": n if m else "", "ग्रंथ": g, "वीडियो_शीर्षक": re.sub(r"\s+", " ", r.get("वीडियो_शीर्षक", "")).strip(),
            "youtube_link": r["youtube_link"].strip(), "चैनल": (r.get("चैनल") or "").strip(), "कलाकार": (r.get("कलाकार") or "").strip(),
            "artist_english": r.get("artist_english", ""), "views": r.get("views", ""), "likes": r.get("likes", ""), "अपलोड_तारीख": r.get("अपलोड_तारीख", ""),
            "अवधि": r.get("अवधि", ""), "मिलान": m, "नोट": r.get("नोट", ""), "देवी": ",".join(dv[:2]), "रचना": "", "रचनाकार": r.get("रचनाकार", ""), "बोल_लिंक": ""})
    w = csv.DictWriter(open(dst, "w", encoding="utf-8", newline=""), fieldnames=H); w.writeheader(); w.writerows(rows)
    print(len(rows), stat)
