"""YouTube Data API v3 से चैनल के सारे वीडियो (गली-वार) — GitHub Action "YouTube सूची" से चलता है.
key सिर्फ़ GitHub Secret YT_API_KEY में (कभी chat/कोड में नहीं).
उपयोग: YT_API_KEY=... python3 tools/yt_api.py 6        (गली 6)
       python3 tools/yt_api.py 6-9                       (गली 6 से 9)
आउटपुट: data/gherav/api/gali<N>.csv — Perplexity वाले खाने + "विवरण" (गायक/टेर/देवी पहचानने के लिए),
देवी/कलाकार/पहली_पंक्ति खाली; उन्हें tools/api_bharo.py भरता है (Claude)."""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = os.environ.get("YT_API_KEY", "").strip()
API = "https://www.googleapis.com/youtube/v3/"
COLS = ["वीडियो_शीर्षक", "youtube_link", "चैनल", "कलाकार", "artist_english", "views", "likes", "अपलोड_तारीख", "अवधि",
        "पहली_पंक्ति", "देवी", "नोट", "रचनाकार", "विवरण", "चैनल_लिंक"]
used = 0

def get(ep, **p):
    global used
    p["key"] = KEY
    url = API + ep + "?" + urllib.parse.urlencode(p)
    for t in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                used += 1
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode()[:300]
            if e.code in (403, 400) and "quota" in body.lower(): sys.exit("YouTube की आज की सीमा पूरी — कल फिर चलाएँ. " + body)
            if e.code in (400, 403, 404): print("  त्रुटि", e.code, body); return {}
            time.sleep(2 * (t + 1))
        except Exception as e:
            print("  फिर कोशिश:", e); time.sleep(2 * (t + 1))
    return {}

def dur(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m: return ""
    d, h, mi, s = (int(x or 0) for x in m.groups()); h += 24 * d
    return f"{h}:{mi:02d}:{s:02d}" if h else f"{mi}:{s:02d}"

def channel_id(link):
    tail = urllib.parse.unquote(link.rstrip("/").split("/")[-1])
    if tail.startswith("UC") and len(tail) == 24: return tail
    j = get("channels", part="id", forHandle=tail.lstrip("@"))
    it = j.get("items") or []
    return it[0]["id"] if it else None

def videos(ch_link, ch_name, cap=2500):
    cid = channel_id(ch_link)
    if not cid: print("  चैनल नहीं मिला:", ch_name, ch_link); return []
    up = "UU" + cid[2:]
    ids, tok = [], None
    while len(ids) < cap:
        j = get("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {}))
        ids += [x["contentDetails"]["videoId"] for x in j.get("items", [])]
        tok = j.get("nextPageToken")
        if not tok: break
    rows = []
    for i in range(0, len(ids), 50):
        j = get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50)
        for v in j.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            rows.append({"वीडियो_शीर्षक": sn["title"], "youtube_link": "https://www.youtube.com/watch?v=" + v["id"],
                         "चैनल": sn.get("channelTitle") or ch_name, "views": st.get("viewCount", ""), "likes": st.get("likeCount", ""),
                         "अपलोड_तारीख": sn.get("publishedAt", "")[:10], "अवधि": dur(v["contentDetails"].get("duration")),
                         "विवरण": re.sub(r"\s+", " ", sn.get("description", ""))[:1500], "चैनल_लिंक": ch_link,
                         "नोट": "Live" if sn.get("liveBroadcastContent") == "live" else ""})
    return rows

if __name__ == "__main__":
    if not KEY: sys.exit("YT_API_KEY नहीं मिली (GitHub Secret में डालें)")
    a, _, b = sys.argv[1].partition("-")
    gl = range(int(a), int(b or a) + 1)
    Q = json.load(open(ROOT / "data/gherav/api-kram.json", encoding="utf-8"))
    out = ROOT / "data/gherav/api"; out.mkdir(parents=True, exist_ok=True)
    for g in gl:
        rows = []
        for c in [q for q in Q if q["gali"] == g]:
            r = videos(c["link"], c["name"]); print(f"गली {g}: {c['name']} — {len(r)} वीडियो"); rows += r
        if not rows: continue
        with open(out / f"gali{g}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
            for r in rows: w.writerow({k: r.get(k, "") for k in COLS})
        print(f"गली {g}: कुल {len(rows)} → data/gherav/api/gali{g}.csv")
    print("API इकाइयाँ खर्च:", used, "(रोज़ की मुफ़्त सीमा 10,000)")
