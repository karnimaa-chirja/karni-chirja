"""Firebase Hosting की जगह: कितने पुराने संस्करण पड़े हैं, और सिर्फ़ आख़िरी N रखने की सीमा.
.github/workflows/firebase-jagah.yml से चलता है (key सिर्फ़ GitHub Secrets में है, यहाँ कभी छपती नहीं).
  python3 tools/firebase_jagah.py       सिर्फ़ देखना, कुछ नहीं बदलता
  python3 tools/firebase_jagah.py 5?    सिर्फ़ सूची: 5 रखें तो कौन-सी प्रतियाँ हटेंगी
  python3 tools/firebase_jagah.py 5     live और redesign दोनों की आख़िरी 5 प्रतियाँ; बाकी हमेशा के लिए हटती हैं (GitHub में सब सुरक्षित). विक्रम जी की हाँ 28-12-2026, 19:20
"""
import collections, json, os, sys
from google.auth.transport.requests import AuthorizedSession
from google.oauth2 import service_account
G = "https://www.googleapis.com/auth/"
S = AuthorizedSession(service_account.Credentials.from_service_account_info(json.loads(os.environ["SA"]), scopes=[G + "firebase", G + "firebase.hosting", G + "monitoring.read"]))
B, SITE = "https://firebasehosting.googleapis.com/v1beta1/", "sites/karni-chirja"
gb = lambda n: f"{n / 1e9:.2f} GB"
def lo(p, **q):
    r = S.get(B + p, params=q, timeout=60)
    if r.status_code != 200: sys.exit(f"✗ {p}: {r.status_code} {r.json().get('error', {}).get('message', '')[:200]}")
    return r.json()
def sab(p, key, **q):
    L, t = [], ""
    while True:
        j = lo(p, pageSize=100, **({"pageToken": t} if t else {}), **q); L += j.get(key, []); t = j.get("nextPageToken", "")
        if not t: return L
def dekho():
    V = sab(SITE + "/versions", "versions"); H = collections.Counter(v.get("status") for v in V); F = [v for v in V if v.get("status") == "FINALIZED"]
    print("संस्करण:", dict(H)); print(f"इनमें रखे हुए {len(F)}; हर एक का पूरा नाप जोड़ें तो {gb(sum(int(v.get('versionBytes', 0)) for v in F))}")
    for v in sorted(F, key=lambda v: v["createTime"])[-3:]: print("   नया:", v["createTime"][:16], v.get("fileCount"), "फ़ाइलें", gb(int(v.get("versionBytes", 0))))
    if F: print("   सबसे पुराना रखा हुआ:", min(v["createTime"] for v in F)[:16])
    print("साइट की सेटिंग:", json.dumps(lo(SITE + "/config")))
    C = sab(SITE + "/channels", "channels")
    for c in C: print("   रास्ता", c["name"].split("/")[-1], "| पिछले कितने रखने हैं:", c.get("retainedReleaseCount", "कोई सीमा नहीं"), "| अभी का:", c.get("release", {}).get("version", {}).get("name", "?").split("/")[-1], c.get("release", {}).get("releaseTime", "")[:16], "| ख़त्म:", c.get("expireTime", "कभी नहीं")[:16])
    print("असली साइट के लाइव:", len(sab(SITE + "/channels/live/releases", "releases")), "बार"); return C
def kharch():  # इस महीने कितना गया और कितनी जगह भरी; deploy वाली key को यह देखने की इजाज़त न हो तो छोड़ देते हैं
    import datetime as d
    z = d.datetime.now(d.timezone.utc)
    for nm, m in (("इस महीने गया", "network/monthly_sent"), ("भरी हुई जगह", "storage/total_bytes")):
        r = S.get("https://monitoring.googleapis.com/v3/projects/karni-chirja/timeSeries", timeout=60, params={"filter": f'metric.type="firebasehosting.googleapis.com/{m}"', "interval.startTime": (z - d.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ"), "interval.endTime": z.strftime("%Y-%m-%dT%H:%M:%SZ")})
        if r.status_code != 200: print(f"{nm}: इस key को देखने की इजाज़त नहीं ({r.status_code})"); return
        for s in r.json().get("timeSeries", []): p = s["points"][0]; x = p["value"]; print(f"{nm}: {gb(float(x.get('int64Value', x.get('doubleValue', 0))))} ({p['interval']['endTime'][:16]})", s.get("resource", {}).get("labels", {}).get("domain_name", ""))
print("== अभी"); dekho(); kharch()
def bachao(n):  # हर रास्ते (live, redesign) की आख़िरी n प्रतियाँ, और जो अभी खुली है वह हर हाल में
    R = {}
    for c in sab(SITE + "/channels", "channels"):
        nm = c["name"].split("/")[-1]; L = []
        for r in sorted(sab(f"{SITE}/channels/{nm}/releases", "releases"), key=lambda r: r["releaseTime"], reverse=True):
            v = r.get("version", {}).get("name", "").split("/")[-1]
            if v and v not in L: L.append(v)
        abhi = c.get("release", {}).get("version", {}).get("name", "").split("/")[-1]
        if not abhi or not L or L[0] != abhi: sys.exit(f"✗ {nm}: अभी वाली प्रति ({abhi}) सूची के सबसे ऊपर नहीं; कुछ नहीं हटाया")
        R[nm] = L[:n]
    if "live" not in R: sys.exit("✗ live नहीं मिला; कुछ नहीं हटाया")
    return R
def hatao(n, sach):
    R = bachao(n); rakho = {v for L in R.values() for v in L}
    F = [v for v in sab(SITE + "/versions", "versions") if v.get("status") == "FINALIZED"]
    X = sorted((v for v in F if v["name"].split("/")[-1] not in rakho), key=lambda v: v["createTime"])
    for nm, L in R.items(): print("   रहेंगी", nm, len(L), L)
    print(f"== हटेंगी {len(X)} ({gb(sum(int(v.get('versionBytes', 0)) for v in X))}), रहेंगी {len(F) - len(X)}")
    for v in X: print("   -", v["createTime"][:16], v["name"].split("/")[-1])
    if not sach: print("(सिर्फ़ सूची, कुछ नहीं हटाया)"); return
    for nm in R:
        r = S.patch(f"{B}{SITE}/channels/{nm}", params={"updateMask": "retainedReleaseCount"}, json={"retainedReleaseCount": n}, timeout=60); print("सीमा", nm, r.status_code, r.json().get("retainedReleaseCount"))
        if r.status_code != 200: sys.exit("✗ सीमा नहीं लगी; कुछ नहीं हटाया")
    ok = 0
    for v in X:
        r = S.delete(B + SITE + "/versions/" + v["name"].split("/")[-1], timeout=60)
        if r.status_code == 200: ok += 1
        else: print("   ✗", v["name"].split("/")[-1], r.status_code, r.text[:200].replace("\n", " "))
    print(f"== हटीं {ok} / {len(X)}"); dekho()
n = (sys.argv[1] if len(sys.argv) > 1 else "").strip(); sach = not n.endswith("?"); n = n.rstrip("?")
if n:
    if not n.isdigit() or not 5 <= int(n) <= 100: sys.exit("✗ संख्या 5 से 100 के बीच दें")
    hatao(int(n), sach)
