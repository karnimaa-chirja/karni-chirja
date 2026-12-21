"""v39.2: "देशनोक से लाइव आरती दर्शन" — रोज़ की लाइव आरती/सत्संग वाले वीडियो चिरजाओं से अलग (विक्रम जी, 21-12-2026).
उपयोग (गली की CSV आने पर, chirja_milan से पहले):
  python3 tools/aarti_darshan.py आई.csv बाकी.csv
- लाइव आरती/दर्शन/सत्संग वाली पंक्तियाँ → data/aarti-darshan.json (दोहराव नहीं, तारीख़ के क्रम से)
- बाकी पंक्तियाँ → बाकी.csv (उसे chirja_milan.py से मिलाकर bhajan_import.py)
ये वीडियो bhajan.json में नहीं जाते — न चिरजा, न माँ, न कलाकार की गिनती, न खोज। सिर्फ़ /aarti-darshan/ पेज पर."""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "data" / "aarti-darshan.json"
LIVE = re.compile(r"aarti|arti\b|darsh?an|आरती|दर्शन|पूजन|मंगला\s*आरती|संध्या\s*आरती|सांय\s*आरती|सायं\s*आरती|शयन\s*आरती|श्रृंगार\s*दर्शन|श्रृंगार\s*आरती|सत्संग|दर्शन\s*live|darshan|aarti", re.I)
CHIRJA = re.compile(r"चिरजा|chirja|चिरंजा|भजन|bhajan", re.I)
def vid(u):
    m = re.search(r"(?:v=|youtu\.be/|live/|shorts/)([\w-]{11})", u or ""); return m.group(1) if m else None
DESH = re.compile(r"deshno|देशनो|देशाण|karni\s*kripa\s*studio", re.I)
def is_live(r):
    t = (r.get("वीडियो_शीर्षक") or "") + " " + (r.get("नोट") or "")
    # सिर्फ़ देशनोक मंदिर की आरती/दर्शन/पूजन — "लाइव रिकॉर्डिंग" वाली चिरजा यहाँ नहीं
    return bool(LIVE.search(t)) and bool(DESH.search(t + " " + (r.get("चैनल") or ""))) and not CHIRJA.search(r.get("वीडियो_शीर्षक") or "")  # शीर्षक में चिरजा/भजन हो तो चिरजा ही
if __name__ == "__main__":
    src, rest = sys.argv[1], sys.argv[2]
    old = json.load(open(F, encoding="utf-8")) if F.exists() else []
    have = {x["v"] for x in old}; add = keep = 0; out = []
    rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
    for r in rows:
        v = vid(r.get("youtube_link"))
        if v and is_live(r):
            if v not in have:
                old.append({"v": v, "t": re.sub(r"\s+", " ", r.get("वीडियो_शीर्षक", "")).strip(), "ch": (r.get("चैनल") or "").strip(),
                            "d": (r.get("अपलोड_तारीख") or "").strip(), "views": int(re.sub(r"\D", "", r.get("views") or "") or 0), "len": (r.get("अवधि") or "").strip()})
                have.add(v); add += 1
        else:
            out.append(r); keep += 1
    old.sort(key=lambda x: x["d"], reverse=True)
    json.dump(old, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if rows:
        w = csv.DictWriter(open(rest, "w", encoding="utf-8", newline=""), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(out)
    print(f"लाइव आरती दर्शन: +{add} (कुल {len(old)}) · चिरजा के लिए बाकी: {keep}")
