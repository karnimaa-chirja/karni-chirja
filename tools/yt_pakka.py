#!/usr/bin/env python3
"""वीडियो का असली शीर्षक, चैनल और विवरण YouTube से (v153), ताकि किसी के बताए "पक्का" को हम ख़ुद टेर से मिला सकें. key सिर्फ़ Action में.
  data/gherav/yt-pakka.txt में एक पंक्ति में एक वीडियो id → git push origin HEAD:refs/heads/jaanch → data/gherav/yt-pakka.csv (फ़ोन नंबर, ईमेल और लिंक हटे हुए). 50 वीडियो = 1 इकाई.
  data/gherav/yt-pakka-chainal.txt में किसी चैनल का कोई एक वीडियो id → उस पूरे चैनल के वीडियो data/gherav/api/gali46.csv में (chirja_apne.py bol और शीर्षक-मिलान उसे अपने-आप पढ़ते हैं)."""
import csv, re
import yt_api as Y
S = Y.ROOT / "data/gherav/yt-pakka.txt"; F = Y.ROOT / "data/gherav/yt-pakka.csv"
def saf(t): return re.sub(r"\s+", " ", re.sub(r"https?://\S+|\S+@\S+\.\w+|(?:\+?\d[\s-]?){9,}\d", "", t or "")).strip()
if __name__ == "__main__":
    ids = S.read_text().split() if S.exists() else []; purana = {r["id"]: r for r in csv.DictReader(open(F, encoding="utf-8"))} if F.exists() else {}
    naye = [v for v in dict.fromkeys(ids) if v not in purana]
    for i in range(0, len(naye), 50):
        mila = {v["id"]: v for v in Y.get("videos", part="snippet,status,contentDetails,statistics", id=",".join(naye[i:i + 50]), maxResults=50).get("items", [])}
        if not mila: break
        for v in naye[i:i + 50]:
            x = mila.get(v)
            if not x: purana[v] = {"id": v, "चलेगा": 0, "शीर्षक": "हट चुका या निजी"}; continue
            s, c, st = x["snippet"], x["contentDetails"], x.get("statistics", {})
            purana[v] = {"id": v, "चलेगा": int(bool(x["status"].get("embeddable")) and "IN" not in c.get("regionRestriction", {}).get("blocked", [])), "शीर्षक": saf(s["title"]), "चैनल": s["channelTitle"], "तारीख": s["publishedAt"][:10], "अवधि": Y.dur(c.get("duration")), "views": st.get("viewCount", ""), "likes": st.get("likeCount", ""), "विवरण": saf(s.get("description"))[:900]}
    if purana:
        with open(F, "w", encoding="utf-8", newline="") as h: w = csv.DictWriter(h, ["id", "चलेगा", "शीर्षक", "चैनल", "तारीख", "अवधि", "views", "likes", "विवरण"]); w.writeheader(); w.writerows(purana.values())
    print("पूछे", len(naye), "| कुल", len(purana), "| इकाइयाँ", Y.used)
    CH = Y.ROOT / "data/gherav/yt-pakka-chainal.txt"; G = Y.ROOT / "data/gherav/api/gali46.csv"
    if CH.exists():
        H = list(csv.DictReader(open(G, encoding="utf-8"))) if G.exists() else []; hain = {r["चैनल_लिंक"] for r in H}
        for v in Y.get("videos", part="snippet", id=",".join(CH.read_text().split())).get("items", []):
            l = "https://www.youtube.com/channel/" + v["snippet"]["channelId"]
            if l in hain: continue
            hain.add(l); R = Y.videos(l, v["snippet"]["channelTitle"]); print(v["snippet"]["channelTitle"], len(R))
            for r in R: r["विवरण"] = saf(r["विवरण"]); r["वीडियो_शीर्षक"] = saf(r["वीडियो_शीर्षक"])
            H += R
        with open(G, "w", encoding="utf-8", newline="") as h: w = csv.DictWriter(h, Y.COLS, restval="", extrasaction="ignore"); w.writeheader(); w.writerows(H)
