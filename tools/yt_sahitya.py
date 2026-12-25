"""साहित्य के वीडियो YouTube की आधिकारिक API से (v75). Action "YouTube सूची" में gali=sahitya देने पर.
दो काम, data/gherav/sahitya-khoj.json से:
  "सवाल"  : कवि, ग्रंथ, छंद के नाम से खोज (एक सवाल = 100 इकाई). पहले पूछे सवाल दोबारा नहीं पूछता
  "चैनल"  : [[नाम, लिंक, ज़्यादा से ज़्यादा कितने]] साहित्य वाले चैनलों के सारे वीडियो (50 वीडियो = 2 इकाई). जो चैनल हो चुके, वे छोड़ता है
नतीजा: data/gherav/sahitya/khoj.csv, data/gherav/sahitya/chainal.csv (हर सवाल/चैनल के बाद सहेजता है, सीमा बीच में पूरी हो तो भी किया हुआ बचे).
मिलान: tools/sahitya_milan.py. आज कितनी इकाई तक: "हद" (रोज़ की मुफ़्त सीमा 10,000)."""
import csv, json, re, sys
import yt_api as Y
D = Y.ROOT / "data/gherav/sahitya"; COL = ["id", "शीर्षक", "चैनल", "चैनल_लिंक", "views", "likes", "तारीख", "अवधि", "embed", "सवाल", "विवरण"]
def padho(f): return list(csv.DictReader(open(D / f, encoding="utf-8"))) if (D / f).exists() else []
def likho(f, R):
    D.mkdir(parents=True, exist_ok=True)
    with open(D / f, "w", encoding="utf-8", newline="") as h: w = csv.DictWriter(h, COL); w.writeheader(); w.writerows(R)
def byora(ids, sawal):
    R = []
    for i in range(0, len(ids), 50):
        for v in Y.get("videos", part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i + 50]), maxResults=50).get("items", []):
            s, t = v["snippet"], v.get("statistics", {})
            R.append(dict(zip(COL, [v["id"], s["title"], s["channelTitle"], "https://www.youtube.com/channel/" + s["channelId"], t.get("viewCount", ""), t.get("likeCount", ""), s["publishedAt"][:10],
                Y.dur(v["contentDetails"].get("duration")), v.get("status", {}).get("embeddable", ""), sawal, re.sub(r"\s+", " ", s.get("description", ""))[:1500]])))
    return R
if __name__ == "__main__":
    if not Y.KEY: sys.exit("YT_API_KEY नहीं मिली")
    K = json.load(open(Y.ROOT / "data/gherav/sahitya-khoj.json", encoding="utf-8")); hua = set(K.get("पूछे", [])); kh = 0; HAD = K.get("हद", 9500)
    def kharch(): return kh + Y.used  # Y.used = कितनी बार पूछा; खोज के 99 अलग से
    R = padho("khoj.csv"); mile = {r["id"] for r in R}
    try:
        C = padho("chainal.csv"); hc = set(K.get("हुए_चैनल", [])); cm = {r["id"] for r in C}
        for nm, link, had in K.get("चैनल", []):
            if link in hc: continue
            if kharch() + 2 * (had // 50 + 2) > HAD: print("आज की हद:", kharch()); break
            cid = Y.channel_id(link)
            if not cid: print("चैनल नहीं मिला:", nm); continue
            ids, tok = [], None
            while len(ids) < had:
                j = Y.get("playlistItems", part="contentDetails", playlistId="UU" + cid[2:], maxResults=50, **({"pageToken": tok} if tok else {}))
                ids += [x["contentDetails"]["videoId"] for x in j.get("items", [])]; tok = j.get("nextPageToken")
                if not tok: break
            n = [v for v in ids if v not in cm]; cm.update(n); C += byora(n, "चैनल: " + nm); hc.add(link); likho("chainal.csv", C); print(f"चैनल {nm}: {len(ids)}", flush=True)
        for q in K.get("सवाल", []):
            if q in hua: continue
            if kharch() + 101 > HAD: print("आज की हद:", kharch()); break
            j = Y.get("search", part="id", q=q, type="video", maxResults=50, regionCode="IN", relevanceLanguage="hi"); kh += 99
            if not j.get("items") and kharch() + 101 < HAD: j = Y.get("search", part="id", q=q, type="video", maxResults=50); kh += 99  # YouTube कभी-कभी खाली लौटाता है: एक बार और, बिना देश-भाषा
            L = [x["id"]["videoId"] for x in j.get("items", []) if x["id"].get("videoId")]; n = [v for v in L if v not in mile]; mile.update(n)
            R += byora(n, q); hua.add(q); likho("khoj.csv", R); print(f"{q} → {len(L)}, नए {len(n)}", flush=True)
        K["हुए_चैनल"] = sorted(hc)
    except SystemExit as e: print(e)  # आज की सीमा पूरी; जितना हुआ सहेजा जा चुका है
    K["पूछे"] = [q for q in K.get("सवाल", []) if q in hua]
    json.dump(K, open(Y.ROOT / "data/gherav/sahitya-khoj.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("कुल वीडियो", len(R), "इकाइयाँ लगभग", kharch())
