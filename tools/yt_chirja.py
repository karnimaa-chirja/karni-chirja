"""v162: जिन चिरजाओं का पक्का वीडियो नहीं, उन्हें YouTube की API से खोजना (एक सवाल = 100 इकाई, रोज़ की सीमा 10,000).
Action "API का बाकी काम" (`api-kaam` branch पर push) → data/gherav/chirja-khoj/khoj.csv, puchhe.json → fetch → milao
YT_API_KEY=… python3 tools/yt_chirja.py khojo   → तीन फेरे: टेर + "चिरजा", दूसरी पंक्ति + "चिरजा", सिर्फ़ टेर; पूछे सवाल दोबारा नहीं
python3 tools/yt_chirja.py milao                → किस वीडियो में किस चिरजा की पंक्तियाँ हैं (बिना key); फ़ैसला Claude पढ़कर"""
import csv, json, re, sys
from pathlib import Path
import yt_api as Y
D = Y.ROOT / "data/gherav/chirja-khoj"; F, PU = D / "khoj.csv", D / "puchhe.json"; HAD = 9000
COL = ["id", "शीर्षक", "चैनल", "चैनल_लिंक", "views", "likes", "तारीख", "अवधि", "embed", "सवाल", "विवरण"]
J = lambda p, z=None: json.loads(p.read_text(encoding="utf-8")) if p.exists() else z
def panktiyan(c):
    """चिरजा की पंक्तियाँ, टेर पहले, निशान हटाकर"""
    S = sorted(c["s"], key=lambda s: s["k"] != "टेर"); return [x for s in S for l in s["l"] if not l.startswith("तर्ज") and len((x := re.sub(r"\s+", " ", re.sub(r"[॥।|].*|[\d०-९“”\"‘’.,;!?()\-]", " ", l)).strip()).split()) > 2]
def baki():
    ok = {x.get("चिरजा") for x in J(Y.ROOT / "data/bhajan.json")["भजन"] if not x.get("शायद")}; return [c for c in J(Y.ROOT / "data/chirja.json") if c["n"] not in ok]
def sawal():
    B = [(c["n"], panktiyan(c)) for c in baki()]; k = lambda l: " ".join(l.split()[:6])
    return [(n, k(L[0]) + " चिरजा") for n, L in B if L] + [(n, k(L[1]) + " चिरजा") for n, L in B if len(L) > 1] + [(n, k(L[0])) for n, L in B if L]
def khojo():
    if not Y.KEY: sys.exit("YT_API_KEY नहीं मिली")
    D.mkdir(parents=True, exist_ok=True); R = list(csv.DictReader(open(F, encoding="utf-8"))) if F.exists() else []; mile = {r["id"] for r in R}; P = J(PU, {}); kh = 0
    try:
        for n, q in sawal():
            if q in P: continue
            if kh + Y.used + 105 > HAD: print("हद:", kh + Y.used); break
            L = [x["id"]["videoId"] for x in Y.get("search", part="id", q=q, type="video", maxResults=50, regionCode="IN").get("items", []) if x["id"].get("videoId")]; kh += 99
            nn = [v for v in L if v not in mile]; mile.update(nn)
            if nn:
                for v in Y.get("videos", part="snippet,statistics,contentDetails,status", id=",".join(nn), maxResults=50).get("items", []):
                    s, t = v["snippet"], v.get("statistics", {}); tx = re.sub(r"(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)", "(नंबर)", re.sub(r"\S+@\S+|https?://\S+|\+\d[\d -]{8,}", "", re.sub(r"\s+", " ", s.get("description", ""))))
                    R.append(dict(zip(COL, [v["id"], s["title"], s["channelTitle"], "https://www.youtube.com/channel/" + s["channelId"], t.get("viewCount", ""), t.get("likeCount", ""), s["publishedAt"][:10], Y.dur(v["contentDetails"].get("duration")), v.get("status", {}).get("embeddable", ""), n, tx[:4000]])))
            P[q] = L; print(n, q, "→", len(L), "नए", len(nn), flush=True)
    except SystemExit as e: print(e)
    with open(F, "w", encoding="utf-8", newline="") as h: w = csv.DictWriter(h, COL); w.writeheader(); w.writerows(R)
    PU.write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8"); print("वीडियो", len(R), "सवाल", len(P), "/", len(sawal()), "इकाई", kh + Y.used)
def milao():
    from chirja_milan import norm, STOP
    have = {x["यूट्यूब"][-11:]: x for x in J(Y.ROOT / "data/bhajan.json")["भजन"]}; B = [(c, [[w for w in norm(l) if w not in STOP] for l in panktiyan(c)]) for c in baki()]; o = []
    for r in csv.DictReader(open(F, encoding="utf-8")):
        T = norm(r["शीर्षक"] + " " + r["विवरण"]); W = set(T); TT = set(norm(r["शीर्षक"]))
        for c, L in B:
            m = [sum(w in W for w in l) / len(l) for l in L if len(l) > 2]; h = sum(x >= .8 for x in m); t = L[0] and sum(w in TT for w in L[0]) / len(L[0])
            if (len(L[0]) > 1 and t >= .6) or h: o.append((c["n"], -round(t, 2), -h, r["id"], r["अवधि"], r["embed"], r["views"], r["चैनल"], r["शीर्षक"], "साइट पर" if r["id"] in have else ""))
    for x in sorted(o): print(*x, sep=" | ")
    print(len({x[0] for x in o}), "चिरजाओं के", len(o), "मेल")
if __name__ == "__main__":
    c = (sys.argv[1:] or ["suchi"])[0]
    if c in ("khojo", "milao"): globals()[c]()
    else: S = sawal(); print(len(baki()), "चिरजाएँ,", len(S), "सवाल"); print(*S[:4] + S[60:64], sep="\n")
