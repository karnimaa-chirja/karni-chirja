"""साइट के वीडियो आज भी साइट के अंदर चलते हैं या नहीं (v75). Action "YouTube सूची" में gali=jaanch (साहित्य) या gali=jaanch-chirja (चिरजाएँ) देने पर; 50 वीडियो = 1 इकाई.
पहले सिर्फ़ वे जो कभी नहीं जाँचे; ऐसा कोई न हो तो सब (views ताज़ा).
data/sahitya-video.json → data/gherav/sahitya-jaanch.csv: id, चलेगा (1/0), कारण, views, अवधि. sahitya_milan.py न चलने वाले हटा देता है और views ताज़ा करता है.
data/bhajan.json → data/gherav/chirja-jaanch.csv: सिर्फ़ सूची; साइट पर क्या करना है, यह build और विक्रम जी के फ़ैसले से."""
import csv, json, sys
import yt_api as Y
CH = sys.argv[1:] == ["chirja"]; F = Y.ROOT / ("data/gherav/chirja-jaanch.csv" if CH else "data/gherav/sahitya-jaanch.csv")
if __name__ == "__main__":
    if not Y.KEY: sys.exit("YT_API_KEY नहीं मिली")
    ids = list(dict.fromkeys(b["यूट्यूब"][-11:] for b in json.load(open(Y.ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"])) if CH else [r[0] for r in json.load(open(Y.ROOT / "data/sahitya-video.json", encoding="utf-8"))]; O = {}
    purana = {r["id"]: r for r in csv.DictReader(open(F, encoding="utf-8"))} if F.exists() else {}
    ids = [v for v in ids if v not in purana] or ids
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
