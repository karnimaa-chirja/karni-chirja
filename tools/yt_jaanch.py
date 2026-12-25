"""साइट के वीडियो आज भी साइट के अंदर चलते हैं या नहीं (v75). Action "YouTube सूची" में gali=jaanch (साहित्य और माँ की कथाएँ), gali=jaanch-chirja (चिरजाएँ) या gali=jaanch-aur (आरती-दर्शन और कोश) देने पर; 50 वीडियो = 1 इकाई.
पहले सिर्फ़ वे जो कभी नहीं जाँचे (किसी भी सूची में); ऐसा कोई न हो तो सब (views ताज़ा). जो नहीं चलते, tools/band.py उन्हें पूरी साइट से बाहर रखता है.
data/sahitya-video.json → data/gherav/sahitya-jaanch.csv: id, चलेगा (1/0), कारण, views, अवधि. sahitya_milan.py न चलने वाले हटा देता है और views ताज़ा करता है.
data/bhajan.json → data/gherav/chirja-jaanch.csv · data/aarti-darshan.json, कोश और संग्रह के वीडियो → data/gherav/aur-jaanch.csv"""
import csv, json, sys
import band, yt_api as Y
G = (sys.argv[1:] or ["sahitya"])[0]; F = Y.ROOT / f"data/gherav/{G}-jaanch.csv"; J = lambda p: json.load(open(Y.ROOT / p, encoding="utf-8"))
def suchi():
    if G == "chirja": return [b["यूट्यूब"][-11:] for b in J("data/bhajan.json")["भजन"]]
    if G == "sahitya": M = J("data/gherav/maa-katha.json"); return [r[0] for r in J("data/sahitya-video.json")] + [v for s in M["माला"] for _, v in s["दिन"]] + [v for L in M["एक"].values() for v in L] + [v for k in M["कतार"] for v in k["v"]]
    y = lambda P: [b["y"] for b in P if "y" in b]
    return [a["v"] for a in J("data/aarti-darshan.json")] + [v for f in sorted((Y.ROOT / "data/kosh/paath").glob("*.json")) for v in y(json.load(open(f, encoding="utf-8"))["p"])] \
        + [v for f in sorted((Y.ROOT / "data/sangrah/arth").glob("*/*.json")) for v in y([b for _, _, b in json.load(open(f, encoding="utf-8"))["p"]])] + [v for L in J("data/sangrah/video.json")["वीडियो"].values() for v in L]
if __name__ == "__main__":
    if not Y.KEY: sys.exit("YT_API_KEY नहीं मिली")
    ids = list(dict.fromkeys(suchi())); O = {}
    purana = {r["id"]: r for r in csv.DictReader(open(F, encoding="utf-8"))} if F.exists() else {}
    J_ = band.jaanch(); ids = [v for v in ids if v not in J_] or ids
    try:
        for i in range(0, len(ids), 50):
            P = ids[i:i + 50]; mila = {v["id"]: v for v in Y.get("videos", part="status,contentDetails,statistics", id=",".join(P), maxResults=50).get("items", [])}
            if not mila: print("जवाब नहीं आया, इन्हें छोड़ा:", P[0], "…"); continue
            for v in P:
                x = mila.get(v)
                if not x: O[v] = [v, 0, "हट चुका या निजी", "", ""]; continue
                s, c = x["status"], x["contentDetails"]; R = c.get("regionRestriction", {})
                k = "साइट पर चलाने की मनाही" if not s.get("embeddable") else "निजी" if s.get("privacyStatus") == "private" else "भारत में बंद" if "IN" in R.get("blocked", []) or ("allowed" in R and "IN" not in R["allowed"]) else ""
                O[v] = [v, 0 if k else 1, k, x.get("statistics", {}).get("viewCount", ""), Y.dur(c.get("duration"))]
    except SystemExit as e: print(e)  # आज की सीमा पूरी: जितना जाँचा, उतना सहेजो
    for v, r in purana.items(): O.setdefault(v, list(r.values()))
    with open(F, "w", encoding="utf-8", newline="") as h: w = csv.writer(h); w.writerow(["id", "चलेगा", "कारण", "views", "अवधि"]); w.writerows(O.values())
    print("जाँचे", len(O), "| नहीं चलेंगे:", [(r[0], r[2]) for r in O.values() if str(r[1]) == "0"], "| इकाइयाँ", Y.used)
