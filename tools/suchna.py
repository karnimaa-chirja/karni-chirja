"""v89 — IndexNow: बदले हुए पेज Bing और साथी खोज-इंजनों को बताना. GitHub Action (deploy.yml) चलाता है.
python3 tools/suchna.py pehle  → deploy से पहले चल रही साइट का नक़्शा सहेजो
python3 tools/suchna.py baad   → deploy के बाद नए नक़्शे से मिलाकर सिर्फ़ बदले पेज भेजो (पहली बार सब)"""
import json, os, pathlib, re, sys, time, urllib.error, urllib.request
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
    if "[sab-pej]" in os.environ.get("SANDESH", ""): P = {}  # commit के संदेश में [sab-pej] लिखो तो सब पेज भेजे (पहली बार या जवाब 403 आया हो)
    L = [] if P is None else [u for u, d in N.items() if P.get(u) != d]
    if not L: print("कुछ नहीं बदला, सूचना नहीं भेजी"); sys.exit()
    if lao(f"{SITE}/{CHABI}.txt").strip() != CHABI: print("चाबी अभी साइट पर नहीं खुली, सूचना नहीं भेजी"); sys.exit()
    for i in range(0, len(L), 9000):
        J = json.dumps({"host": "karni-chirja.web.app", "key": CHABI, "urlList": L[i:i + 9000]}).encode()
        for k in range(5):  # नई चाबी की जाँच में उन्हें थोड़ा समय लगता है
            try: print("IndexNow:", len(L[i:i + 9000]), "पेज, जवाब", urllib.request.urlopen(urllib.request.Request("https://api.indexnow.org/indexnow", J, {"Content-Type": "application/json; charset=utf-8"}), timeout=60).status); break
            except urllib.error.HTTPError as x: print("IndexNow जवाब", x.code, x.read()[:200]); time.sleep(60) if k < 4 else sys.exit(1)
