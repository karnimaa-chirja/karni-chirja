"""v89 — IndexNow: बदले हुए पेज Bing और साथी खोज-इंजनों को बताना. GitHub Action (deploy.yml) चलाता है.
python3 tools/suchna.py pehle  → deploy से पहले चल रही साइट का नक़्शा सहेजो
python3 tools/suchna.py baad   → deploy के बाद नए नक़्शे से मिलाकर सिर्फ़ बदले पेज भेजो (पहली बार सब)"""
import json, pathlib, re, sys, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from sitemap import CHABI
SITE, F = "https://karni-chirja.web.app", pathlib.Path("/tmp/naksha-purana.json")


def lao(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "karni-chirja-suchna"}), timeout=40).read().decode("utf-8")
    except Exception as x: print("नहीं खुला", u, x); return ""


def jodi(t): return dict(re.findall(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)", t))
if sys.argv[1] == "pehle":
    s = lao(f"{SITE}/sitemap.xml"); D = jodi(s)
    for u in re.findall(r"<sitemap><loc>([^<]+)", s): D.update(jodi(lao(u)))
    F.write_text(json.dumps(D if lao(f"{SITE}/{CHABI}.txt").strip() == CHABI else {}))
else:
    P = json.loads(F.read_text()) if F.exists() else None
    N = {}; [N.update(jodi(f.read_text(encoding="utf-8"))) for f in pathlib.Path("public").glob("sitemap-*.xml")]
    L = [] if P is None else [u for u, d in N.items() if P.get(u) != d]
    if not L: print("कुछ नहीं बदला, सूचना नहीं भेजी"); sys.exit()
    if lao(f"{SITE}/{CHABI}.txt").strip() != CHABI: print("चाबी अभी साइट पर नहीं खुली, सूचना नहीं भेजी"); sys.exit()
    for i in range(0, len(L), 9000):
        r = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps({"host": "karni-chirja.web.app", "key": CHABI, "urlList": L[i:i + 9000]}).encode(), {"Content-Type": "application/json; charset=utf-8"})
        try: print("IndexNow:", len(L[i:i + 9000]), "पेज, जवाब", urllib.request.urlopen(r, timeout=60).status)
        except urllib.error.HTTPError as x: print("IndexNow जवाब", x.code, x.read()[:200])
