"""किसी एक रचना के सारे वीडियो YouTube पर खोजना (v61). Action "YouTube सूची" में gali=geet देने पर.
सवाल: data/gherav/geet-khoj.json {"नाम":…, "सवाल":[…]} → नतीजा data/gherav/geet/<नाम>.csv (Claude देखकर जोड़ता है)."""
import csv, json, re, sys
from pathlib import Path
import yt_api as Y
if __name__ == "__main__":
    if not Y.KEY: sys.exit("YT_API_KEY नहीं मिली")
    K = json.load(open(Y.ROOT / "data/gherav/geet-khoj.json", encoding="utf-8")); ids = {}
    for q in K["सवाल"]:
        tok = None; n = 0
        for _ in range(K.get("पन्ने", 2)):
            j = Y.get("search", part="id", q=q, type="video", maxResults=50, regionCode="IN", **({"pageToken": tok} if tok else {}))
            for x in j.get("items", []): n += x["id"]["videoId"] not in ids; ids.setdefault(x["id"]["videoId"], q)
            tok = j.get("nextPageToken")
            if not tok: break
        print(q, "→ नए", n, flush=True)
    L = list(ids); out = Y.ROOT / "data/gherav/geet"; out.mkdir(parents=True, exist_ok=True)
    with open(out / (K["नाम"] + ".csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "शीर्षक", "चैनल", "चैनल_लिंक", "views", "likes", "तारीख", "अवधि", "embed", "विवरण"])
        for i in range(0, len(L), 50):
            for v in Y.get("videos", part="snippet,statistics,contentDetails,status", id=",".join(L[i:i + 50])).get("items", []):
                s, t = v["snippet"], v.get("statistics", {})
                w.writerow([v["id"], s["title"], s["channelTitle"], "https://www.youtube.com/channel/" + s["channelId"], t.get("viewCount", ""), t.get("likeCount", ""), s["publishedAt"][:10],
                            Y.dur(v["contentDetails"].get("duration")), v.get("status", {}).get("embeddable", ""), re.sub(r"\s+", " ", s.get("description", ""))[:900]])
    print("कुल", len(L), "इकाइयाँ", Y.used)
