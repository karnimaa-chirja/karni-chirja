"""charans.org कैटलॉग (final2.json, poetmap.json, oembed.json) से data/kosh/charans-org.json बनाता है।
सिर्फ़ मेटाडेटा (शीर्षक, कवि, विधा, लिंक, वीडियो) — रचनाओं का पूरा पाठ नहीं।
उपयोग: python3 tools/kosh_import.py <catalogue ch फ़ोल्डर>"""
import json, sys, re
from pathlib import Path
SRC = Path(sys.argv[1]); ROOT = Path(__file__).resolve().parent.parent
F = json.load(open(SRC / "final2.json", encoding="utf-8"))
PM = json.load(open(SRC / "poetmap.json", encoding="utf-8"))
OE = json.load(open(SRC / "oembed.json", encoding="utf-8")) if (SRC / "oembed.json").exists() else {}
VID = {"poetry (mixed)": "काव्य", "lekh": "लेख", "kavita": "कविता", "doha": "दोहे", "geet": "गीत", "baat": "बात", "chhand": "छंद",
       "gazal": "ग़ज़ल", "biography": "जीवनी", "other": "अन्य", "kavitt/savaiya": "कवित्त-सवैया", "chirja": "चिरजा", "video": "वीडियो", "granth index": "ग्रंथ-सूची"}
MAA = re.compile("करणी|करनी|करनीजी|चिरज|आवड़|आवड|हिंगलाज|हिंगळाज|देशनोक|तेमड़|तनोट|चाळराय|चालराय|डूंगरराय|इन्द्रबाई|इंन्द्रबाई|इन्द्रकँवर|सायर|माताजी|मातेश्वरी|भवानी|देवी|बिरवड़ी|सोनल|मोगल|खोडियार|राजल|देवल|बायण|सैणी|चायणदे")
DEAD = {"2jUB9TZN8mw", "Ho4JZI80k5s", "UjdZg9C2jdU", "c8GdTg4bDW0"}  # YouTube से हट चुके
def vid_of(x):
    m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", x) or re.fullmatch(r"([\w-]{11})", x)
    return m and m.group(1)
rows, seen = [], set()
for r in F["rows"]:
    if r["section"] == "About" or r["url"] in seen:
        continue
    seen.add(r["url"])
    poet = PM.get(r["poet"], r["poet"]) if r["poet"] else ""
    cats = r.get("cats", [])
    head = re.sub(r"करणीदान|देवीदान|देवी दान|करणी ई |न करणी|गंगा", "", r["title"].split(" – ")[0].split(" - ")[0])
    maa = r["type"] == "chirja" or bool(MAA.search(head)) or any(c in ("माँ करनी", "देवियाँ", "तीर्थस्थल", "चिरजायें") for c in cats)
    rows.append({"id": r["id"], "t": r["title"], "p": poet, "v": VID.get(r["type"], "अन्य"), "s": r["section"].replace("Other (not under any menu section)", "अन्य"),
                 "sub": r["sub"], "g": r["granth"], "u": r["url"], "d": r["date"], "yt": [v for v in dict.fromkeys(vid_of(y) for y in r["yt"]) if v and v not in DEAD], "maa": maa})
vids, vseen = [], set()
for y in F["ytrows"]:
    vid = re.search(r"v=([\w-]{11})", y[4]); vid = vid and vid.group(1)
    if not vid or vid in vseen or vid in DEAD: continue
    vseen.add(vid)
    o = OE.get(vid, {})
    vids.append({"v": vid, "t": o.get("t") or y[6] or y[1], "ch": o.get("a") or y[3], "on": y[2], "pg": y[5]})
out = ROOT / "data/kosh"; out.mkdir(parents=True, exist_ok=True)
json.dump({"स्रोत": "https://charans.org", "सूचना": "सिर्फ़ सूची/मेटाडेटा। रचनाएँ उनके कवियों की; पूरा पाठ charans.org पर।", "तारीख़": "2026-12-19",
           "rows": rows, "videos": vids}, open(out / "charans-org.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(rows), "रचनाएँ/पेज,", len({r['p'] for r in rows if r['p']}), "कवि,", len(vids), "वीडियो,", sum(r["maa"] for r in rows), "माँ से जुड़ी")
