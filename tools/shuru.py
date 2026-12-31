#!/usr/bin/env python3
"""शुरू (v116): किसी भी Claude खाते के लिए पहली कमांड. लिमिट ख़त्म हो जाए तो दूसरा खाता ठीक वहीं से उठाता है.
  python3 tools/shuru.py                         → पूरी हालत: लाइव, प्रीव्यू, अधूरा काम, अगला काम, बाकी सवाल
  python3 tools/shuru.py taaza                    → यह प्रति GitHub की ताज़ी redesign पर (पुराने खाते में लौटने पर भी यही)
  python3 tools/shuru.py lo "<काम>" [पोस्ट …]     → काम पर नाम लिखना, ताकि दूसरा खाता वही काम दोबारा न करे
  python3 tools/shuru.py rakho "<बात>" [फ़ाइल …]   → अधूरा काम GitHub पर सहेजना (हर 15-20 मिनट में; साइट नहीं बदलती)
  python3 tools/shuru.py uthao                    → दूसरे खाते का सहेजा अधूरा काम यहाँ लाना
  python3 tools/shuru.py ho-gaya "<बात>"           → काम पूरा (redesign पर push के बाद); नाम और अधूरा हट जाता है
  python3 tools/shuru.py saval "<सवाल>" | jawab <अंक> → विक्रम जी से पूछा सवाल जोड़ना या जवाब मिलने पर हटाना
हालत GitHub की `chalu` branch में (halat.json, adhura.patch, kachcha/). repo खुला है: फ़ोन या ईमेल मिले तो सहेजना रुकता है."""
import datetime as dt, json, os, re, subprocess, sys, tempfile, urllib.request, uuid
from pathlib import Path
R = Path(__file__).resolve().parent.parent; IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); GHANTE = 3
API = "https://api.github.com/repos/karnimaa-chirja/karni-chirja/actions/runs?branch=main&per_page=10"


def git(*a, i=None, env=None, ok=False, b=False):
    p = subprocess.run(["git", "-c", "gc.auto=0", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", *a], cwd=R, input=i, capture_output=True, env={**os.environ, **(env or {})})
    if p.returncode and not ok: sys.exit(f"git {a[0]}: {p.stderr.decode()[-400:]}")
    return "" if p.returncode else p.stdout if b else p.stdout.decode().strip()


def abhi(): return dt.datetime.now(IST)
def samay(s): return dt.datetime.fromisoformat(s)
def kitna(s): m = int((abhi() - samay(s)).total_seconds() // 60); return f"{m} मिनट पहले" if m < 90 else f"{m // 60} घंटे पहले" if m < 2880 else f"{m // 1440} दिन पहले"


def khata():
    f = Path(git("rev-parse", "--absolute-git-dir")) / "khata"
    if not f.exists(): f.write_text(uuid.uuid4().hex[:5])
    return f.read_text().strip()


def lao(): git("fetch", "-q", "origin", "+refs/heads/redesign:refs/remotes/origin/redesign", "+refs/heads/main:refs/remotes/origin/main"); git("fetch", "-q", "origin", "+refs/heads/chalu:refs/remotes/origin/chalu", ok=True)


def halat():
    t = git("show", "origin/chalu:halat.json", ok=True)
    return json.loads(t) if t else {"काम": None, "सवाल": [], "पिछला": []}


def likho(H, F, msg):
    """chalu branch पर एक commit. force नहीं: दूसरे खाते ने इसी बीच लिखा हो तो push रुकता है"""
    ab = git("rev-parse", "-q", "--verify", "origin/chalu", ok=True)
    F = {"halat.json": json.dumps(H, ensure_ascii=False, indent=1).encode(), "README.md": "यह branch साइट नहीं बदलती. कौन-सा खाता क्या कर रहा है और उसका अधूरा काम. पढ़ना: python3 tools/shuru.py\n".encode(), **F}
    with tempfile.TemporaryDirectory() as d:
        E = {"GIT_INDEX_FILE": d + "/index"}
        for n, x in F.items(): git("update-index", "--add", "--cacheinfo", "100644", git("hash-object", "-w", "--stdin", i=x), n, env=E)
        c = git("commit-tree", git("write-tree", env=E), *(["-p", ab] if ab else []), "-m", msg)
    git("push", "-q", "origin", f"{c}:refs/heads/chalu"); git("update-ref", "refs/remotes/origin/chalu", c)


def purana():
    """अभी सहेजी अधूरी फ़ाइलें, ताकि हालत बदलने पर मिटें नहीं"""
    return {n: git("show", f"origin/chalu:{n}", b=True) for n in git("ls-tree", "-r", "--name-only", "-z", "origin/chalu", ok=True).split("\0") if n and n not in ("halat.json", "README.md")}


def taala(H):
    k = H["काम"]
    if k and k["खाता"] != khata() and abhi() - samay(k["समय"]) < dt.timedelta(hours=GHANTE): return k


def jaancho(x, kahan):
    t = x.decode("utf-8", "ignore"); t = "\n".join(l[1:] for l in t.splitlines() if l.startswith("+")) if kahan == "adhura.patch" else t
    m = re.search(r"(?<![\d.])[6-9]\d{4}[ -]?\d{5}(?!\d)|[\w.]+@(?!anthropic|u\.karni)[\w-]+\.\w+", t.replace("9509553600", "").replace("karnimaachirja@gmail.com", "").replace("admin@charans.org", ""))
    if m: sys.exit(f"रुका: {kahan} में फ़ोन या ईमेल जैसा कुछ है ({m[0][:4]}…). repo खुला है, पहले हटाओ.")


def taaza():
    """यह प्रति GitHub की ताज़ी redesign पर. यहाँ का बिना commit का बदलाव मिटता नहीं, git stash में जाता है"""
    lao(); h, r = git("rev-parse", "HEAD"), git("rev-parse", "origin/redesign")
    if subprocess.run(["git", "merge-base", "--is-ancestor", h, r], cwd=R).returncode: sys.exit("रुका: यहाँ ऐसा commit है जो GitHub पर नहीं. पहले push करो (या नई branch में रखो).")
    git("reset", "-q")
    if git("status", "--porcelain"): git("stash", "push", "-u", "-q", "-m", f"taaza {abhi():%d-%m %H:%M}"); print("यहाँ का अधूरा बदलाव git stash में रखा (मिटाया नहीं).")
    git("checkout", "-q", "-B", "redesign", "origin/redesign"); print("ताज़ा:", git("log", "-1", "--format=%s")[:90])


def lo(kaam, P=()):
    lao(); H = halat(); k = taala(H)
    if k: sys.exit(f"रुका: दूसरा खाता यही चला रहा है: {k['क्या']} ({kitna(k['समय'])}). विक्रम जी कहें कि वह बंद है, तो: python3 tools/shuru.py uthao")
    H["काम"] = {"खाता": khata(), "क्या": kaam, "पोस्ट": list(map(int, P)), "शुरू": abhi().isoformat(timespec="minutes"), "समय": abhi().isoformat(timespec="minutes"), "बात": "शुरू किया"}
    likho(H, purana(), f"चालू: {kaam}"); print("नाम लिख दिया:", kaam)


def rakho(baat, FL=(), chup=False):
    lao(); H = halat(); k = taala(H)
    if k: sys.exit(f"रुका: {k['क्या']} पर दूसरे खाते का नाम है. पहले `uthao`.")
    git("add", "-N", "data", "docs", "tools", "src", "PLAN.md", "HANDOFF.md", "CLAUDE.md"); d = git("diff", "--binary", "HEAD", "--", ".", ":!public", b=True); git("reset", "-q"); F = {}  # reset: add -N के निशान रहें तो stash रुकता है
    if d: jaancho(d, "adhura.patch"); F["adhura.patch"] = d
    F.update({n: x for n, x in purana().items() if n.startswith("kachcha/")})
    for f in map(Path, FL): x = f.read_bytes(); jaancho(x, f.name); F["kachcha/" + f.name] = x
    k = H["काम"] or {"क्या": baat, "पोस्ट": [], "शुरू": abhi().isoformat(timespec="minutes")}
    H["काम"] = {**k, "खाता": khata(), "समय": abhi().isoformat(timespec="minutes"), "बात": baat, "आधार": git("rev-parse", "HEAD")}
    likho(H, F, f"सहेजा: {baat}"); print(f"सहेजा: {baat} ({len(d) // 1024} KB, कच्ची फ़ाइलें {sum(n.startswith('kachcha/') for n in F)})")


def uthao():
    lao(); H = halat(); k = H["काम"]
    if not k: print("कोई अधूरा काम सहेजा नहीं. `katar` से अगला लो."); return
    if git("status", "--porcelain", "--untracked-files=no", "--", ".", ":!public"): sys.exit("रुका: यहाँ पहले से बदलाव हैं. यह पुराना खाता हो जिसका काम दूसरे ने उठा लिया, तो: python3 tools/shuru.py taaza, फिर uthao. नहीं तो पहले commit करो.")
    a, h = k.get("आधार"), git("rev-parse", "HEAD"); F = purana()
    if a and git("rev-parse", "-q", "--verify", a + "^{commit}", ok=True) != a: git("fetch", "-q", "origin", a, ok=True)
    if "adhura.patch" in F:
        p = subprocess.run(["git", "apply", "--3way", "--whitespace=nowarn"], cwd=R, input=F["adhura.patch"], capture_output=True)
        if p.returncode: sys.exit(f"अधूरा काम सीधे नहीं बैठा (आधार {a and a[:8]}, यहाँ {h[:8]}). redesign ताज़ा करो और `git show origin/chalu:adhura.patch` देखो.\n" + p.stderr.decode()[-300:])
        git("reset", "-q")
    d = R.parent / "kaam" / "uthaya"
    for n, x in F.items():
        if n.startswith("kachcha/"): d.mkdir(parents=True, exist_ok=True); (d / n[8:]).write_bytes(x); print("कच्ची फ़ाइल:", d / n[8:])
    H["काम"] = {**k, "खाता": khata(), "समय": abhi().isoformat(timespec="minutes")}; likho(H, F, f"उठाया: {k['क्या']}")
    print(f"उठा लिया: {k['क्या']}\nआख़िरी बात: {k['बात']}"); print(git("status", "--short", "--", ".", ":!public")[:1500])


def pura(baat, chalu=""):
    lao(); H = halat(); k = taala(H)
    if k: sys.exit("रुका: इस काम पर दूसरे खाते का नाम है.")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/redesign"): sys.exit("रुका: पहले redesign पर push करो, तभी 'हो गया'.")
    H["पिछला"] = ([{"समय": abhi().isoformat(timespec="minutes"), "क्या": baat}] + H["पिछला"])[:8]; F = purana() if chalu else {}; H["काम"] = H["काम"] if chalu else None; likho(H, F, f"हो गया: {baat}"); print("हो गया:", baat)


def dikhao():
    lao(); H = halat(); g = git("rev-parse", "--abbrev-ref", "HEAD"); h, r, m = (git("rev-parse", x) for x in ("HEAD", "origin/redesign", "origin/main"))
    print("═══ करणी माँ की चिरजाएँ: काम कहाँ है ═══", abhi().strftime("%d-%m-%Y %H:%M"))
    if h != r: print("⚠ यह प्रति GitHub की redesign से अलग है. " + ("यहाँ नया commit है, push बाकी." if git("merge-base", "--is-ancestor", r, h, ok=True) == "" and not subprocess.run(["git", "merge-base", "--is-ancestor", r, h], cwd=R).returncode else "पहले: python3 tools/shuru.py taaza"))
    L = git("log", "--format=%s", f"{m}..{r}").splitlines(); print(f"\n1. असली साइट: {git('log', '-1', '--format=%s', m)[:90]}")
    try:
        J = json.load(urllib.request.urlopen(API, timeout=15))["workflow_runs"]; D = [x for x in J if x["path"].endswith("deploy.yml") and x["conclusion"] == "success"][0]; t = samay(D["created_at"].replace("Z", "+00:00")).astimezone(IST)
        print(f"   आख़िरी बार लाइव {t:%d-%m %H:%M}. " + ("आज हो चुका, अब कल." if t.date() == abhi().date() else "आज अभी नहीं हुआ."))
    except Exception: print("   (लाइव का समय नहीं मिला; GitHub Actions में देखो. दिन में एक ही बार.)")
    print(f"2. प्रीव्यू पर, लाइव बाकी: {len(L)}"); [print("   -", x[:110]) for x in L[:12]]
    k = H["काम"]
    if k:
        t = taala(H); print(f"\n3. अधूरा काम: {k['क्या']}" + (f" (पोस्ट {' '.join(map(str, k['पोस्ट']))})" if k["पोस्ट"] else "") + f"\n   आख़िरी बात: {k['बात']} · {kitna(k['समय'])} · {'इसी खाते का' if k['खाता'] == khata() else 'दूसरे खाते का'}")
        print("   → " + ("दूसरा खाता अभी चला रहा हो सकता है. विक्रम जी से एक बार पूछो कि वह बंद है, फिर: python3 tools/shuru.py uthao" if t else "यहीं से आगे: python3 tools/shuru.py uthao" if k["खाता"] != khata() else "जारी रखो."))
    else: print("\n3. अधूरा काम: कोई नहीं.")
    n = lambda f, x: (re.search(x, (R / f).read_text(encoding="utf-8")) or [0, "?"])[1]
    print(f"\n4. अर्थ बाकी: समाज की वेबसाइट {n('docs/arth-kosh-suchi.md', r'[*][*](\d+) बाकी')} छंद (पहले यही), मूल रचनाएँ {n('docs/arth-suchi.md', r'[*][*](\d+) में बाकी')} छंद. आगे की रचनाएँ:")
    print("   " + subprocess.run([sys.executable, str(R / "tools/karkhana.py"), "katar", "6"], capture_output=True, text=True).stdout.strip().replace("\n", "\n   "))
    print("   Perplexity (docs/PERPLEXITY-BAKI.md): " + subprocess.run([sys.executable, str(R / "tools/pplx_kaam.py"), "haal"], capture_output=True, text=True).stdout.strip().split("\n")[-1])
    print("\n5. विक्रम जी के जवाब का इंतज़ार:" + ("" if H["सवाल"] else " कुछ नहीं.")); [print(f"   {i}. {x}") for i, x in enumerate(H["सवाल"], 1)]
    print("\n6. हाल में पूरा:" ); [print(f"   - {samay(x['समय']):%d-%m %H:%M} {x['क्या']}") for x in H["पिछला"][:4]]
    import importlib.util as u; K = [a for a, b in (("Pillow", "PIL"), ("playwright", "playwright"), ("fonttools", "fontTools"), ("reportlab", "reportlab"), ("numpy", "numpy")) if re.search(rf"^\s*(import|from) .*\b{b}\b", "\n".join(f.read_text(encoding="utf-8") for f in (R / "tools").glob("*.py")), re.M) and not u.find_spec(b)] + ([] if u.find_spec("brotli") else ["brotli"])  # brotli: build में woff2 अक्षर खोलने को (v133)
    if K: print("\n⚠ यहाँ नहीं है, पहले लगाओ: pip install --break-system-packages " + " ".join(K))
    print("""
नया खाता हो तो सबसे पहले: docs/HAWALA-CLAUDE2.md का पहला हिस्सा (ताज़ा हैंडओवर), फिर docs/HAWALA.md, फिर docs/arth-gahrai.md (अर्थ कितने गहरे हों, नमूनों के साथ).
काम का चक्कर: kist.py lao 150 → पूरी रचना पढ़कर लिखो → kist.py lagao <फ़ाइल> (परखता और सहेजता है) → kist.py pakka "<बात>" "<पता>|<पाठ>" (पीछे build, जाँच, redesign) → अगली किस्त
दूसरा काम हो तो: shuru.py lo → build.py → check_site.py ("✓ सब ठीक") → commit → git push origin HEAD:redesign → shuru.py ho-gaya "<बात>"
औज़ार: docs/AUZAR.md पढ़ो (कौन-सा काम किस औज़ार से, अच्छा अर्थ कैसा, कौन-सी गलती हो चुकी); अपना नया तरीका मत बनाओ. ढूँढो: python3 tools/auzar.py <शब्द>
नियम: main पर कुछ भी विक्रम जी की साफ़ हाँ के बिना नहीं (पिछली हाँ v127 तक की थी). पूरे नियम CLAUDE.md, योजना docs/YOJANA.md.""")


if __name__ == "__main__":
    c, A = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if not c: dikhao()
    elif c == "taaza": taaza()
    elif c == "lo": lo(A[0], A[1:])
    elif c == "rakho": rakho(A[0], A[1:])
    elif c == "uthao": uthao()
    elif c == "ho-gaya": pura(*A)
    elif c == "saval": lao(); H = halat(); H["सवाल"].append(A[0]); likho(H, purana(), "सवाल जोड़ा"); print(len(H["सवाल"]), "सवाल")
    elif c == "jawab": lao(); H = halat(); x = H["सवाल"].pop(int(A[0]) - 1); likho(H, purana(), "जवाब मिला"); print("हटाया:", x)
    else: sys.exit(__doc__)
