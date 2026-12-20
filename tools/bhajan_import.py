"""Perplexity से आई CSV फ़ाइलों को data/bhajan.json में जोड़ता है।
उपयोग: python3 tools/bhajan_import.py भाग1.csv भाग2.csv ...
- गलत/टूटे लिंक, Shorts, डुप्लिकेट अपने-आप हटते हैं।
- "शायद" मिलान वाले अलग फ़ाइल docs/bhajan-jaanch.md में — विक्रम जी देखकर हाँ कहें तो चिरजा से जुड़ें।
- पुरानी पंक्तियाँ कभी नहीं हटतीं; सिर्फ़ नई जुड़ती हैं, views/likes ताज़ा होते हैं।"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data/bhajan.json"
B = json.load(open(P, encoding="utf-8"))
K, L = B["कलाकार"], B["भजन"]
def ytid(x):
    m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", x or "")
    return m and m.group(1)
def num(x):
    x = re.sub(r"[^\d.kKmMलाखहज़ार]", "", str(x or ""))
    try:
        if x[-1:] in "kK": return int(float(x[:-1]) * 1e3)
        if x[-1:] in "mM": return int(float(x[:-1]) * 1e6)
        return int(float(x)) if x else 0
    except ValueError:
        return 0
def slug(en, hi):
    s = re.sub(r"[^a-z0-9]+", "", (en or "").lower())
    if not s:
        s = "k" + str(abs(hash(hi)) % 100000)
    base, i = s, 2
    while s in K and K[s]["नाम"] != hi:
        s = f"{base}{i}"; i += 1
    return s
byname = {v["नाम"].replace(" जी", "").strip(): k for k, v in K.items()}
seen = {ytid(x["यूट्यूब"]): x for x in L}
new = upd = skip = 0; maybe = []
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        v = ytid(r.get("youtube_link", ""))
        dur = r.get("अवधि", "")
        if not v or re.fullmatch(r"0?:?[0-5]?\d", dur.strip() or "9:99"):
            skip += 1; continue
        hi = (r.get("कलाकार") or "अज्ञात").strip()
        key = byname.get(hi.replace(" जी", "").strip())
        if not key:
            key = slug(r.get("artist_english"), hi)
            K[key] = {"नाम": hi if hi.endswith("जी") else hi + " जी", "उपाधि": "", "प्राथमिकता": 9}
            byname[hi.replace(" जी", "").strip()] = key
        row = {"यूट्यूब": f"https://youtu.be/{v}", "कलाकार": key, "शीर्षक": r.get("वीडियो_शीर्षक", "").strip(),
               "प्रकार": r.get("प्रकार", "").strip(), "चैनल": r.get("चैनल", "").strip(), "views": num(r.get("views")), "likes": num(r.get("likes")),
               "तारीख": r.get("अपलोड_तारीख", "").strip(), "अवधि": dur.strip()}
        cn = re.sub(r"\D", "", r.get("चिरजा_नंबर", "") or "")
        if r.get("ग्रंथ", "").strip(): row["ग्रंथ"] = r["ग्रंथ"].strip()
        if cn:
            if (r.get("मिलान") or "").strip() == "पक्का": row["चिरजा"] = int(cn)
            else: row["शायद_चिरजा"] = int(cn); maybe.append((cn, row))
        if v in seen:
            old = seen[v]
            for k2 in ("views", "likes"):
                if row.get(k2): old[k2] = row[k2]
            upd += 1
        else:
            L.append(row); seen[v] = row; new += 1
json.dump(B, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if maybe:
    (ROOT / "docs/bhajan-jaanch.md").write_text("# जाँच के लिए — 'शायद' मिलान\n\n" + "\n".join(f"- चिरजा {c}: {r['शीर्षक']} — {K[r['कलाकार']]['नाम']} — {r['यूट्यूब']}" for c, r in maybe) + "\n", encoding="utf-8")
print(f"नए {new}, ताज़ा {upd}, छोड़े {skip}, 'शायद' {len(maybe)}; कुल भजन {len(L)}, कलाकार {len(K)}")
