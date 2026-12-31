"""v73 — पूरा संग्रह साइट के अंदर: data/kosh/paath/<पोस्ट>.json → /kosh/r/<पोस्ट>/ (लंबा लेख भागों में /kosh/r/<पोस्ट>/2/ …).

पाठ का एक अक्षर नहीं बदलता: jaanch() हर पंक्ति को बने हुए पेज में उसी क्रम में ढूँढती है; न मिले तो build रुकता है.
रूप (पद्य, अर्थ, गद्य) सिर्फ़ दिखाने का फ़र्क है और यहीं तय होता है. डेटा का ढाँचा: tools/sangrah-nikalo/paath_lao.py; नियम: data/kosh/README.md
हटाना हो: data/kosh/hatao.json में पोस्ट का नंबर या लेखक का नाम."""
import sandarbh
import hashlib, html, json, re, shutil
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import band
import kosh, suno, ui

e = html.escape
import kavi_rup as KR
B = "/kosh/r/"
HAI, ROW, NIYAM, SRC_ID = {}, {}, {}, {}   # पोस्ट → खंड · पोस्ट → कोश की पंक्ति · नियम · charans.org पता → पोस्ट
LAMBA, BHAG = 45000, 30000              # इतने अक्षर से लंबा लेख भागों में; एक भाग लगभग इतना
IMG = {}                                # चित्र → (फ़ाइल, चौड़ाई, ऊँचाई[, पूरे नाप की फ़ाइल])
KHOJ = []                               # [(पता, शीर्षक, कवि, पाठ)] पूरे पाठ की खोज के लिए (tools/khoj.py)
_tag = re.compile(r"<[^>]+>")
sada = lambda h: html.unescape(_tag.sub("", h.replace("<br>", "\n")))
EMO = re.compile("[\U0001F000-\U0001FAFF\u2190-\u21FF\u2600-\u27BF\u2B00-\u2BFF\u25A0-\u25FF]")


def pata(i, n=1): return f"{B}{i}/" + (f"{n}/" if n > 1 else "")


def hatao(ROOT):
    J = json.loads((ROOT / "data/kosh/hatao.json").read_text(encoding="utf-8")); return {int(k) for k in J["पोस्ट"]}, set(J["लेखक"])


def load(ROOT, LOC):
    """कोश की हर पोस्ट का हमारा अपना पता LOC में. kosh.load() से पहले छाँटी हुई सूची आ चुकी होती है"""
    if ROW: return
    NIYAM.update(json.loads((ROOT / "data/kosh/paath-niyam.json").read_text(encoding="utf-8")))
    for r in kosh.load(ROOT)["rows"]: ROW[r["id"]] = r; SRC_ID[r["u"].replace(kosh.SRC, "")] = r["id"]
    for f in (ROOT / "data/kosh/paath").glob("*.json"):
        i = int(f.stem)
        if i in ROW: HAI[i] = None; LOC[ROW[i]["u"].replace(kosh.SRC, "")] = pata(i)
    for u, l in kosh.HATE.items():  # सिर्फ़ सूची वाले पेज → हमारी पूरी सूची
        if l: LOC[u] = l
    M = ROOT / "assets/kosh/chitra.json"
    if M.exists(): IMG.update(json.loads(M.read_text(encoding="utf-8")))


def khand(ROOT, i):
    if HAI[i] is None:
        HAI[i] = json.loads((ROOT / f"data/kosh/paath/{i}.json").read_text(encoding="utf-8"))
        if i in NIYAM.get("गद्य_बने_दोहे", ()):  # v127: दोहे की दोनों पंक्तियाँ अलग-अलग पैरा में छपी थीं, इसलिए अर्थ की गिनती से छूट जाती थीं
            P = HAI[i]["p"]; o = []; j = 0
            while j < len(P):
                a, b = P[j], P[j + 1] if j + 1 < len(P) else {}
                if "x" in a and "x" in b and not {"h", "q"} & (a.keys() | b.keys()) and not DOHA.search(sada(a["x"])) and DOHA.search(sada(b["x"])) and max(len(sada(a["x"])), len(sada(b["x"]))) < CH: o.append({"l": [a["x"], b["x"]], **({"c": 1} if b.get("c") else {})}); j += 2
                else: o.append(a); j += 1
            HAI[i]["p"] = o
    return HAI[i]


# ---------- लिंक ----------
def link(h):
    """डेटा के पते → साइट के पते: k:123 हमारी पोस्ट, c:/पता/ charans.org का पता, http… लेखक का दिया संदर्भ"""
    def f(m):
        a, x = html.unescape(m[1]), m[2]
        if a.startswith("k:"): u = kosh.LOC.get(ROW[int(a[2:])]["u"].replace(kosh.SRC, "")) if int(a[2:]) in ROW else kosh.LOC.get(kosh.HATE_ID.get(int(a[2:]), ""))
        elif a.startswith("c:"):
            u = kosh.LOC.get(a[2:]) or NIYAM["और_पता"].get(a[2:]) or (("/samaj/gaon/") if re.match(r"/(cv_|states|districts)", a[2:]) else None)
            if not u and a[2:] in NIYAM["अब_नहीं"]: return f'<span class="nhi">{x}</span>'
        else: return f'<a href="{e(a)}" target="_blank" rel="noopener nofollow">{x}</a>'
        return f'<a href="{u}">{x}</a>' if u else x
    return re.sub(r'<a href="([^"]*)">(.*?)</a>', f, h) if "<a " in h else h


def surakshit(h):
    """सजावटी emoji को entity बनाना, ताकि ui.emo() पाठ के अंदर के चिह्न न बदले"""
    return EMO.sub(lambda m: f"&#{ord(m[0])};", h.replace("\xa0", " "))


def chitra(k, alt=""):
    """छूने पर बड़े पर्दे में (src/tasveer.js); पूरे नाप का रूप हो (-b) तो वहाँ वही उतरता है"""
    f, w, h, *b = IMG[k]; return f'<a class="gbd" href="/img/kosh/{b[0] if b else f}" data-bada="{e(alt)}"><img src="/img/kosh/{f}" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async"></a>'


def chitra_naam(h, t):
    """जिस चित्र का नाम नहीं: नीचे की पंक्ति हो तो वही, वरना रचना का शीर्षक और चित्र का नंबर"""
    n = iter(range(1, 999))
    def f(m):
        c = re.match(r"</a><figcaption>(.*?)</figcaption>", h[m.end():m.end() + 900], re.S); i = next(n)
        if m[2]: return m[0]
        z = e(" ".join(sada(c[1]).split())[:90]) if c else e(f"{t}, चित्र {i}"); return f'{m[1]}{z}{m[3]}{z}{m[5]}'
    return re.sub(r'(<a class="gbd" href="[^"]*" data-bada=")([^"]*)("><img [^>]*?alt=")([^"]*)("[^>]*>)', f, h)


# ---------- पद्य, अर्थ, गद्य की पहचान (सिर्फ़ रूप के लिए) ----------
ARTH = re.compile(r"^[\s*(“\"‘'–-]*(?:हिन्दी|हिंदी|राजस्थानी|सरल)?\s*(?:भावार्थ|शब्दार्थ|सब्दार्थ|अर्थात|अर्थ|भावानुवाद|अनुवाद|व्याख्या|टीका|टिप्पणी|प्रसंग|कठिन शब्द|ભાવાર્થ|શબ્દાર્થ|અર્થ|भावारथ|अरथ|अरथात)(?![\u0900-\u097f\u0a80-\u0aff])")
LEB = re.compile(r"^\s*[।॥|]+\s*[^\d०-९।॥|]{2,26}\s*[।॥|]+\s*$")  # ।।चौपाई।।
PADYA = re.compile(r"[।॥|]|[०-९\d]+\s*$|,\s*$")
DOHA = re.compile(r"[।|॥]\s*[।|॥]?\s*\(?[\d०-९]{1,3}\)?\s*[।|॥]*\s*\)?\s*$")
CH = 95  # इससे लंबी पंक्ति गद्य


def padya(ts):
    """छोटी पंक्तियों का समूह पद्य है या बातचीत/गद्य? (सादी पंक्तियाँ)"""
    n = len(ts); d = sum(bool(re.search(r"[।॥|][।॥|\s\d०-९)”’\"']*$|[०-९\d]+\s*$", t)) for t in ts)
    if re.search(r"[-–—:]\s*$", ts[0]) and re.match(r"\s*[“\"‘'”]", ts[1] if n > 1 else ""): return False
    if d * 3 >= n and max(map(len, ts)) <= 80: return True
    if sum(bool(re.match(r"\s*[“\"‘'”]", t)) for t in ts) and d * 3 < n: return False
    return sum(map(len, ts)) / n <= 50


def ln(h):
    if LEB.match(sada(h)): return f'<div class="ln lb">{h}</div>'
    return f'<div class="ln">{NBX.sub(lambda m: f"""<span class="nb">{m[1]}</span>""", h) if "<" not in h[-34:] else h}</div>'
NBX = re.compile(r"([^\s<>]{0,16}\s?[॥।|]{1,2}\s*[०-९\d]+\s*[॥।|]{0,2})$")


ANK = re.compile(r"(?:^|[।॥|.\s\"”’])\s*[(\[]?([\d०-९]{1,3})[)\]]?\s*[।॥|.]*\s*$")


TEK = re.compile(r"\W*(?:टेर|टैर)\W")  # v148: छंद के बाद अकेली छपी टेर उसी छंद के साथ, अलग टुकड़ा नहीं


def tukde(T, jodi=False):
    """v118: कई दोहे एक साथ छपे हों तो हर अंक पर एक टुकड़ा → [[पंक्ति का अंक, …], …]; एक ही हो तो [[सब]]. पाठ नहीं बदलता, सिर्फ़ बीच में अर्थ रखने की जगह"""
    O, c = [], []
    if isinstance(jodi, list):  # v122: paath-niyam.json "पद_बाँटो": हर नया हिस्सा किस पंक्ति से (1 से गिनती)
        S = [0, *(x - 1 for x in jodi), len(T)]; assert S == sorted(set(S)), f"पद_बाँटो की पंक्तियाँ ग़लत: {jodi}, कुल {len(T)}"
        return [list(range(a, b)) for a, b in zip(S, S[1:])]
    if jodi and not any(ANK.search(t) for t in T) and len(T) > 4:  # v121: दोहों पर अंक छपे नहीं (paath-niyam.json: दोहे_बिना_अंक): "।।" पर ख़त्म दूसरी पंक्ति पर टुकड़ा
        for j, t in enumerate(T):
            c.append(j)
            if len(c) > 1 and t.rstrip().endswith("।।"): O.append(c); c = []
        if not c: return O
        O, c = [], []
    for j, t in enumerate(T):
        c.append(j)
        if ANK.search(t) and len(re.sub(r"[\W\d_०-९]", "", t)) > 3: O.append(c); c = []
    if c and O and (T[c[0]].lstrip().startswith("~") or len(c) == 1 and TEK.match(re.sub(r"<[^>]+>", "", T[c[0]])) or all(len(re.sub(r"[\W\d_०-९]", "", T[j])) < 4 for j in c)): O[-1] += c; c = []
    if c: O.append(c)
    return O


@lru_cache(None)
def jodi(ROOT, i, n):
    N = json.loads((Path(ROOT) / "data/kosh/paath-niyam.json").read_text()); return N.get("पद_बाँटो", {}).get(str(i), {}).get(str(n)) or str(i) in N.get("दोहे_बिना_अंक", {})


class Rup:
    """खंडों को html में बदलता है; छंदों का क्रमांक n आगे बढ़ता रहता है"""
    def __init__(s, n=0, pre="c"): s.n, s.pre, s.arth, s.pichhla, s.jodi = n, pre, 0, "", False

    samay, tk = {}, 0  # v144: "टुकड़ा-पंक्ति" जिनका बोलने का समय पता है (data/chhand-samay), और अब तक के पद्य-टुकड़े
    bhav = {}  # v114: छंद का अंक → [पहरा, html] (data/kosh/bhav/<पोस्ट>.txt)

    def chhand(s, L):
        s.n += 1; i = f"{s.pre}{s.n}"; s.pichhla = "पद्य"; b = s.bhav.get(s.n)
        if b:
            assert _nz(sada(L[0])).startswith(b[0]), f"कोश का अर्थ ग़लत छंद पर: {i} पहरा {b[0]!r}, पंक्ति {sada(L[0])!r}"
            s.arth += 1; b.append(1)
        if (s.n, 1) in s.bhav:  # v118: हर दोहे के ठीक नीचे उसका अर्थ
            h = []
            for k, J in enumerate(tukde([sada(x) for x in L], s.jodi and s.jodi(s.n)), 1):
                b = s.bhav.get((s.n, k)); t = sada(L[J[0]]); d = i if k == 1 else f"{i}-{k}"
                if b: assert _nz(t).startswith(b[0]), f"कोश का अर्थ ग़लत दोहे पर: {d} पहरा {b[0]!r}, पंक्ति {t!r}"; s.arth += 1; b.append(1)
                h.append(f'<div class="gc" id="{d}">{"".join(ln(L[j]) for j in J)}<a class="gn" href="#{d}" data-sh="sheet" aria-label="यह छंद भेजें"></a></div>' + (b[1] if b else ""))
            return "".join(h)
        return f'<div class="gc" id="{i}">{"".join(map(ln, L))}<a class="gn" href="#{i}" data-sh="sheet" aria-label="यह छंद भेजें"></a></div>' + (b[1] if b else "")

    def gadya(s, h, cls=""):
        t = sada(h); ar = bool(ARTH.match(t))
        if ar: s.arth += 1; s.pichhla = "अर्थ"; return f'<p class="mtl">{h}</p>'
        s.pichhla = "गद्य"
        if re.match(r"^\s*~", t) and len(t) < 160: cls += " ls"
        return f'<p class="{cls.strip()}">{h}</p>' if cls.strip() else f"<p>{h}</p>"

    def panktiyan(s, b):
        """पंक्तियों का समूह: छोटी पंक्तियाँ पद्य, उनके बाद की लंबी पंक्ति अर्थ, अकेली छोटी पंक्ति + लंबी = गद्य"""
        o, buf, L = [], [], [link(surakshit(h)) for h in b["l"]]; s.tk += 1
        if s.samay: L = [f'<span data-al="{s.tk}-{j}">{h}</span>' if f"{s.tk}-{j}" in s.samay else h for j, h in enumerate(L)]
        N = [len(sada(h)) for h in L]; pd = False
        cls = "cc" if b.get("c") and len(L) == 1 else "rr" if b.get("r") else ""
        def nikas(aage=False):
            nonlocal buf, pd
            if not buf: return
            ts = [sada(x) for x in buf]
            if any(t.lstrip().startswith("~") for t in ts) and len(ts) <= 6 and not any("॥" in t or "।।" in t for t in ts):  # भेजने/लिखने वाले का नाम
                o.append(f'<p class="ls">{"<br>".join(buf)}</p>'); s.pichhla = "गद्य"
            elif len(buf) == 1 and (aage or re.search(r"[-–—:]\s*$", ts[0]) or not PADYA.search(ts[0])):
                o.append(f'<p class="pg">{buf[0]}</p>' if re.fullmatch(r"[\W\d_०-९]{1,9}", ts[0].strip()) else s.gadya(buf[0], cls)); pd = False
            elif len(buf) > 1 and not padya(ts): o.append(s.gadya("<br>".join(buf), cls)); pd = False
            else: o.append(s.chhand(buf)); pd = len(buf) > 1
            buf = []
        for h, n in zip(L, N):
            if n <= CH and not (ARTH.match(sada(h)) and buf): buf.append(h); continue
            nikas(True)
            if pd or ARTH.match(sada(h)): o.append(f'<p class="mtl">{h}</p>'); s.arth += 1; s.pichhla = "अर्थ"
            else: o.append(s.gadya(h))
        nikas()
        return "".join(o)

    def ek(s, b, hn=None):
        f = lambda h: link(surakshit(h))
        if "h" in b:
            s.pichhla = "शीर्षक"; return f'<h{min(b["h"], 3) + 2} class="gh g{min(b["h"], 3)}{" cc" if b.get("c") else ""}"' + (f' id="h{hn}"' if hn else "") + f'>{f(b["x"])}</h{min(b["h"], 3) + 2}>'
        if "l" in b:
            if b.get("q"): return f'<blockquote>{s.panktiyan(b)}</blockquote>'
            return s.panktiyan(b)
        if "u" in b:
            s.pichhla = "गद्य"; return '<ul class="gul">' + "".join(f'<li class="s{min(v, 2)}"' + (f' data-m="{e(m)}"' if m else "") + f'>{f(h)}</li>' for m, v, h in b["u"]) + '</ul>'
        if "t" in b:
            s.pichhla = "गद्य"; g = lambda c, th: (lambda k: f'<{k}' + (f' colspan="{c[1]}"' if len(c) > 1 and c[1] > 1 else "") + (f' rowspan="{c[2]}"' if len(c) > 2 and c[2] > 1 else "") + f'>{re.sub(r"<img src=.([^>]*?).>", lambda m: chitra(m[1]), f(c[0]))}</{k}>')("th" if th else "td")
            return '<div class="gtb"><table>' + "".join("<tr>" + "".join(g(c, b.get("hd") and j == 0) for c in r) + "</tr>" for j, r in enumerate(b["t"])) + '</table></div>'
        if "i" in b: return f'<figure class="gfg">{chitra(b["i"], sada(b.get("x", ""))[:90])}' + (f'<figcaption>{f(b["x"])}</figcaption>' if "x" in b else "") + '</figure>' if b["i"] in IMG else ""
        if "y" in b: return f'<div class="gyt">{kosh.ytbtn(b["y"])}</div>'
        if "hr" in b: return '<hr class="ghr">'
        if "a" in b: return f'<p><a class="btn go" href="{b["a"]}">सभी रचनाएँ देखें</a></p>'
        cls = "cc" if b.get("c") else "rr" if b.get("r") else "in" if b.get("in") else ""
        h = s.gadya(f(b["x"]), cls); return f"<blockquote>{h}</blockquote>" if b.get("q") else h


def saath(ROOT, OUT, i, t, pat=None):
    """v144: छंद, गीत या कविता जिसकी हर पंक्ति का समय जाँचा जा चुका: (बटन, पंक्तियों की चाबियाँ)"""
    f = ROOT / "data/chhand-samay/samay.json"; vi = {r[0]: r for r in json.loads((ROOT / "data/sahitya-video.json").read_text(encoding="utf-8"))} if f.exists() else {}
    L = [(v, x) for v, x in json.loads(f.read_text(encoding="utf-8")).items() if x["i"] == (i if pat else f"k/{i}") and v in vi and v not in band.BAND] if f.exists() else []
    if not L: return "", {}
    nf = "r-" + i.replace("/", "-") if pat else f"k{i}"  # v170: मूल रचनाएँ भी (i = "कवि/रचना", pat = पता)
    (OUT / "samay").mkdir(exist_ok=True); o = []
    for v, x in sorted(L, key=lambda z: -vi[z[0]][4])[:1]:
        T = [[a, *map(int, k.split("-")), z] for a, k, z in x["T"]]; mm = vi[v][3].split(":")
        js = json.dumps({"v": v, "a": vi[v][2], "d": int(mm[0]) * 60 + int(mm[1]), "T": T, "u": pat or pata(i), "t": t}, ensure_ascii=False, separators=(",", ":"))
        (OUT / f"samay/{nf}.json").write_text(js, encoding="utf-8")
        o.append(f'<button class="saath spk noprint" type="button" data-tf="/samay/{nf}.json?v={hashlib.md5(js.encode()).hexdigest()[:8]}" data-yv="{v}" data-c="0"><span class="ai">{ui.ic("play")}</span><span><b>सुनें और साथ पढ़ें</b><small>{e(vi[v][2])} · {vi[v][3]}<br>किसी भी पंक्ति को दबाइए, वहीं से बजेगी</small></span></button>')
    return "".join(o), {f"{a}-{b}" for _, a, b, _ in T}
def sirf_arth(h, mool=False):
    """v202 (विक्रम जी): छंद के नीचे सिर्फ़ एक अर्थ खुला रहे. हर छंद के बाद की बातों में: हमारा भावार्थ हो तो वही; न हो तो छपा हुआ पहला अर्थ.
    बाकी (शब्दार्थ, टिप्पणी, टीका) पर "tk" लगता है, जो "शब्द व कथा" से खुलता है. लेख के बीच का गद्य (जो "अर्थ/टीका" से शुरू नहीं) कोश में नहीं छिपता."""
    P = h.split('<div class="gc'); o = [P[0]]
    for s in P[1:]:
        a = 'class="mtl sr-a"' in s; mila = [a]
        def x(m):
            t = re.sub("<[^>]+>", "", m[1])[:60].strip(); sh = re.match(r"[\W\d]*(कठिन|शब्दार्थ|शब्द|टिप्पणी|विशेष|प्रसंग|नोट|पाठ)", t)
            if a: return m[0].replace('class="mtl"', 'class="mtl tk"', 1) if mool or ARTH.match(t) or sh else m[0]
            return m[0].replace('class="mtl"', 'class="mtl tk"', 1) if sh and ('भावार्थ' in s or 'अर्थ' in s[s.find(m[0]) + len(m[0]):]) and mool else m[0]
        o.append(re.sub(r'<p class="mtl">(.*?)</p>', x, s, flags=re.S))
    return '<div class="gc'.join(o)


def bhav_padho(ROOT, i):
    """v114: ज्ञान-कोश की रचना के अर्थ, हमारे लिखे. पंक्ति: "#छंद:पहला शब्द|भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग" (औज़ार tools/kosh_arth.py)"""
    f = ROOT / f"data/kosh/bhav/{i}.txt"; O = {}
    if not f.exists(): return O
    for no, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not l.strip() or re.match(r"#(?!\d)", l): continue
        q = (l.split("|") + [""] * 4)[:5]; n, _, g = q[0][1:].partition(":"); n = tuple(map(int, n.split("."))) if "." in n else int(n); W = [w.strip().split("=", 1) for w in q[2].split(";") if w.strip()]
        assert l[0] == "#" and g.strip() and n not in O and q[1].strip() and all(len(w) == 2 for w in W) and l.count("|") <= 4, f"{f.name} पंक्ति {no}"
        X = [("a", "भावार्थ", q[1]), ("s", "कठिन शब्द", " · ".join(f"{a.strip()} = {b.strip()}" for a, b in W)), ("p", "प्रसंग", q[4]), ("v", "विचार", q[3])]
        O[n] = [_nz(g.replace("¦", "|")), "".join(f'<p class="mtl sr-{k}"><b>{t}:</b> {e(x.strip())}</p>' for k, t, x in X if x.strip())]
    return O


def bhav_shabd(ROOT, i):
    """हमारे लिखे अर्थ का सादा पाठ: नाम के जोड़ और खोज के लिए"""
    f = ROOT / f"data/kosh/bhav/{i}.txt"; return "\n".join(l.partition("|")[2] for l in f.read_text(encoding="utf-8").splitlines() if re.match(r"#\d", l)) if f.exists() else ""


def dohe_(b):
    """एक साथ छपे दोहे अलग-अलग: [{"l": [...]}, …]"""
    T = [sada(x) for x in b["l"]]; return [{"l": [b["l"][j] for j in J]} for J in tukde(T)]


def panktiyan(P):
    """खंडों की हर पंक्ति, सादे अक्षरों में, क्रम से (जाँच और खोज के लिए)"""
    for b in P:
        for h in ([b["x"]] if "x" in b else []) + b.get("l", []) + [q[2] for q in b.get("u", [])] + [c[0] for r in b.get("t", []) for c in r]:
            for t in sada(h).split("\n"):
                if t.strip(): yield t


def baanto(P):
    """लंबे लेख को भागों में: शीर्षक पर, नहीं तो खंड के बीच में"""
    N = [sum(map(len, panktiyan([b]))) for b in P]
    if sum(N) <= LAMBA: return [P]
    o, cur, n = [], [], 0; k = max(2, round(sum(N) / BHAG)); had = sum(N) / k
    for j, b in enumerate(P):
        bada = b.get("h", 9) <= 2 or (b.get("h") == 3)
        if cur and len(o) < k - 1 and (n >= had * .8 and bada or n >= had * 1.15) and not (cur and "h" in cur[-1]): o.append(cur); cur, n = [], 0
        cur.append(b); n += N[j]
    return o + [cur]


def _nz(s): return re.sub(r"[\s\u200b-\u200f\u202a-\u202e\ufeff]+", "", s)


def jaanch(OUT, JA):
    """हर पंक्ति अपने पेज पर, उसी क्रम में. JA: [(पता, [पंक्तियाँ])]"""
    bad = n = ak = 0
    for u, L in JA:
        d = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"); d = d[d.find('<article class="gr'):d.find("</article>")]
        d = _nz(html.unescape(_tag.sub("", d))); p = 0
        for l in L:
            z = _nz(l); n += 1; ak += len(z); i = d.find(z, p)
            if i < 0: bad += 1; print("  ✗ कोश: पाठ नहीं मिला", u, repr(l[:70]))
            else: p = i + len(z)
    if bad: raise SystemExit(f"कोश के पाठ की जाँच फेल: {bad} पंक्तियाँ. build रोका गया.")
    print(f"  ✓ कोश: {len({u.split('/')[3] for u, _ in JA})} रचनाएँ और लेख {len(JA)} पेजों पर, {n:,} पंक्तियाँ और {ak:,} अक्षर, सब अपनी जगह")


# ---------- पेज ----------
def samay(n): m = max(1, round(n / 850)); return f"{m} मिनट" if m < 90 else f"{round(m / 60)} घंटे"
def tarikh(d): return "-".join(reversed(d.split("-"))) if d else ""


def kram(rs):
    """ग्रंथ के अध्याय अपने क्रम में: सूची-पेज पहले, फिर तारीख"""
    return sorted(rs, key=lambda r: (r["v"] != "ग्रंथ-सूची", r["d"], r["id"]))


OGL = []  # v158: शेयर-चित्र: (पोस्ट, नाम, कवि, पंक्ति)
def build(ROOT, OUT, page, JAI, FOOT, SITE, S):
    """S = sangrah: विषय, माँ और कवि के जोड़ वहीं से. पते लौटाता है"""
    K = kosh.load(ROOT)["rows"]; urls, JA = [], []; out = OUT / "img/kosh"; out.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/kosh").glob("*.webp"): shutil.copy(f, out / f.name)
    kahan = lambda r: kosh.LOC[r["u"].replace(kosh.SRC, "")]
    G, KV, VT = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in K:
        if r["g"]: G[r["g"]].append(r)
        if r["p"]: KV[r["p"]].append(r)
        for v in S.tags(r): VT[v].append(r)
    for g in G: G[g] = kram(G[g])
    for p in KV: KV[p].sort(key=lambda r: (r["d"], r["id"]))
    YAHAN = json.loads((ROOT / "data/kosh/yahan.json").read_text(encoding="utf-8"))["यहाँ"]
    crumbs = lambda *L: '<nav class="crumb">' + " › ".join(f'<a href="{u}">{e(t)}</a>' if u else f"<span>{e(t)}</span>" for u, t in L) + "</nav>"
    bc = lambda *L: {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(L, 1)]}
    for i in sorted(HAI):
        r = ROW[i]; J = khand(ROOT, i); P = J["p"]; t = r["t"]; nm = r["p"]; ku = kosh.LINK.get(nm, "/kosh/kavi/"); u0 = pata(i)
        P = [dict(b, a=ku if b["a"] == "कवि" else b["a"]) if "a" in b else b for b in P if b.get("y") not in band.BAND]
        kul = json.dumps(P, ensure_ascii=False)
        if sum(len(sada(x)) for x in re.findall(r"<b>(.*?)</b>", kul)) > .5 * sum(map(len, panktiyan(P))): P = json.loads(re.sub(r"</?b>", "", kul))  # पूरी पोस्ट ही मोटे अक्षर में हो तो सादे में, ताकि आँख न थके
        M = baanto(P)
        ak = sum(map(len, panktiyan(P))); vid = sum("y" in b for b in P); chi = sum("i" in b for b in P); vg = kosh.VORDER.index(r["v"]) if r["v"] in kosh.VORDER else 99
        # ऊपर का खाना
        tn = " · ".join(x for x in (e(r["v"]), samay(ak) if ak > 300 else "", f"{vid} वीडियो" if vid else "", f"{chi} चित्र" if chi > 1 else "") if x)
        nx = len(KV[nm]) if nm else 0
        kby = f'<a class="kby" href="{ku}">{S.chehra(S.kavi_dict(nm), "sp xs")}<span>{e(nm)}<small>{f"इनकी {nx} रचनाएँ" if nx > 1 else "परिचय"}</small></span></a>' if nm else ""
        sir = lambda sub, su: KR.mukh(KR.saaf(t, nm), sub, tn, kby, f'<div class="shr noprint" data-su="{su}" data-st="{e(t + (" — " + nm if nm else ""))}"{jsx}></div>', bool(sunie) and not sub, jh="" if "/" in su.replace(u0, "") else jbt)
        sunie = suno.kaam_patti(f"k/{i}", {b["y"] for b in P if "y" in b}).replace('<h2 class="sec">', '<h2 class="sec" id="sunie">', 1)  # v75: इसी रचना की आवाज़ (जो वीडियो पोस्ट में पहले से है, वह नहीं)
        crm = crumbs(("/sahitya/", "साहित्य"), ("/kosh/", "ज्ञान-कोश"), *([(ku, nm)] if nm else [(f"/kosh/vidha/{vg}/", r["v"])]), (None, t))
        import jhalak; jbt = jhalak.dabba(f"k/{i}"); jb, jp = jhalak.ab(f"k/{i}"); jsx = f' data-sx="{e(jb + (chr(10) * 2 + chr(10).join(jp) if jp else ""))}"' if jb else ""  # v144
        # यही रचना साइट पर दूसरे रूप में भी
        yh = YAHAN.get(r["u"].replace(kosh.SRC, "")); yh = f'<a class="card srow" href="{yh}"><span class="n">{ui.ic("diya" if yh.startswith("/c/") else "book")}</span><span class="ax"><b>{"इस चिरजा का गाने वाला पाठ" if yh.startswith("/c/") else "इस ग्रंथ का मुख्य पाठ"}</b><small>{"वीडियो के साथ" if yh.startswith("/c/") else "अर्थ और आवाज़ के साथ"}</small></span><i class="cv">›</i></a>' if yh else ""
        wp = S.lekh_wapas(i); wp = f'<h2 class="sec">इस लेख से जुड़ी मूल रचना</h2>{"".join(S.card(x) for x in wp)}' if wp else ""  # v88
        # विषय-सूची
        H = [(n, j, b) for n, m in enumerate(M, 1) for j, b in enumerate(m) if b.get("h", 9) <= 3 and len(sada(b["x"])) < 140]
        hid = {(n, j): z for z, (n, j, b) in enumerate(H, 1)}
        def suchi(n): return ('<details class="kdx gsu"' + (" open" if len(M) > 1 and n == 1 and len(H) < 30 else "") + f'><summary>इस लेख में <small>{len(H)} शीर्षक</small></summary><ul class="gsl">'
                              + "".join(f'<li class="s{b["h"]}"><a href="{"" if x == n else pata(i, x)}#h{hid[x, j]}">{e(" ".join(sada(b["x"]).split()))}</a></li>' for x, j, b in H) + '</ul></details>') if len(H) >= 4 else ""
        # नीचे के जोड़
        g = G.get(r["g"], []); gi = next((j for j, x in enumerate(g) if x is r), -1)
        gnav = ('<div class="nav">' + (f'<a href="{kahan(g[gi-1])}">← पिछला</a>' if gi > 0 else "") + '<a href="/kosh/granth/">ग्रंथ</a>' + (f'<a href="{kahan(g[gi+1])}">अगला →</a>' if gi + 1 < len(g) else "") + '</div>'
                f'<details class="kdx gsu"><summary>{e(r["g"])} <small>{len(g)} भाग</small></summary>{kosh.rlist(g, False)}</details>') if len(g) > 1 else ""
        tg = [v for v in S.tags(r) if v in S.VS]; ms = S.maa_of(r)
        import jod; jd = f'<h2 class="sec">इसी से जुड़ा</h2><div class="chips wrapc vjd">{"".join(S.mchip(sl) for sl in ms)}{"".join(map(S.vchip, tg))}</div>' if tg or ms else ""; jd += jod.html_naam(u0, [ku, *(f"/mata/{x}/" for x in ms), *(f"/vishay/{x}/" for x in tg)])
        aur = []
        if nx > 1 and len(g) <= 1:
            L = KV[nm]; j = next(z for z, x in enumerate(L) if x is r); aur = (L[j + 1:] + L[:j])[:5]
        sath = [x for v in tg for x in VT[v] if x["p"] != nm and x not in g]; sath = list({x["id"]: x for x in sath}.values()); k0 = i % max(1, len(sath)); sath = (sath[k0:] + sath[:k0])[:4]
        niche = (wp + jd + (f'<h2 class="sec">{e(nm)} की और रचनाएँ</h2><div class="box kbx">{kosh.rlist(aur, False)}</div><p><a class="btn go" href="{ku}">सभी {nx} रचनाएँ</a></p>' if aur else "")
                 + (f'<h2 class="sec">इसी विषय पर दूसरों की</h2><div class="box kbx">{kosh.rlist(sath)}</div>' if sath else ""))
        bh = J.get("भेजा", ""); bh = f' भेजने वाले: {e(bh)}.' if bh and bh != "Charans.org" and _nz(bh)[:6] not in _nz(nm) else ""
        srot = f'<p class="gsrc">{"लेखक: " + e(nm) + ". " if nm else ""}पहले प्रकाशित: charans.org{", " + tarikh(r["d"]) if r["d"] else ""}.{bh} पाठ में कोई भूल दिखे, या लेखक का परिवार कुछ कहना चाहे, तो नीचे के नंबर पर बताएँ।</p>'
        mv = f'<div class="box kprc"><p class="mv">{S.MOOL}</p></div>' if r["v"] not in ("लेख", "बात", "जीवनी", "वीडियो", "ग्रंथ-सूची") and "अष्टक – " not in t and (i in NIYAM.get("मूल_विचार", ()) or S.KV.get(ku.strip("/").split("/")[-1], {}).get("मूल_विचार")) else ""  # v81
        sbt, sk = saath(ROOT, OUT, i, KR.saaf(t, nm)) if len(M) == 1 else ("", {})
        R = Rup(); R.samay = sk; R.bhav = bhav_padho(ROOT, i); R.jodi = lambda n: jodi(ROOT, i, n)
        if R.bhav: srot = srot.replace('<p class="gsrc">', '<p class="gsrc">हर छंद के नीचे का सरल भावार्थ, कठिन शब्द और प्रसंग इस साइट के लिए तैयार किए गए हैं, कवि के नहीं हैं. ', 1)
        for n, m in enumerate(M, 1):
            h, run = [], []
            for j, b in enumerate(m):  # लगातार तीन से ज़्यादा फ़ोटो (जीवनी, कवि-सम्मेलन) आड़ी पट्टी में
                h.append(R.ek(b, hid.get((n, j))))
            if z := DEVN.get(i):  # v156: देवनागरी वाला रूप ऊपर, गुजराती लिपि नीचे; पाठ और अर्थ के नंबर नहीं बदलते
                h = ['<h2 class="gh lipi">देवनागरी में</h2>'] + h[z:] + ['<h2 class="gh lipi">गुजराती लिपि में</h2>'] + h[:z]
            h = patti(m, h, i); u = pata(i, n); su = f"भाग {n}/{len(M)}" if len(M) > 1 else ""
            nv = ('<div class="nav">' + (f'<a href="{pata(i, n-1)}">← पिछला भाग</a>' if n > 1 else "") + f'<span>{n} / {len(M)}</span>' + (f'<a href="{pata(i, n+1)}">अगला भाग →</a>' if n < len(M) else "") + '</div>') if len(M) > 1 else ""
            tt = t + (f" — भाग {n}" if n > 1 else ""); q = " ".join(" ".join(panktiyan(m)).split())[:150]
            ld = [{"@context": "https://schema.org", "@type": "Article" if r["v"] in ("लेख", "बात", "जीवनी") else "CreativeWork", "headline" if r["v"] in ("लेख", "बात", "जीवनी") else "name": tt, "inLanguage": "en" if re.match(r"^[\x00-\x7f–]+$", t) else "gu" if re.search("[\u0a80-\u0aff]{3}", t) else "hi", "url": SITE + u, **({"author": {"@type": "Person", "name": nm}} if nm else {}), **({"datePublished": r["d"]} if r["d"] else {}), "genre": r["v"], **({"about": [{"@type": "Thing", "name": S.VS[v]["नाम"]} for v in tg if v in S.VS]} if tg else {}), "isAccessibleForFree": True, "isPartOf": {"@type": "WebSite", "name": "करणी माँ की चिरजाएँ", "url": SITE + "/"}}, bc(("साहित्य", "/sahitya/"), ("ज्ञान-कोश", "/kosh/"), (t, u0))]
            body = (f'<header class="top"><a class="back" href="{ku if nm else "/kosh/"}" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>{e(KR.saaf(t, nm) + (f" — भाग {n}" if n > 1 else ""))}</h1>' + (f'<div class="hsub">{e(nm)}</div>' if nm else "") + '</div><div class="hz"></div></header>'
                    f'<div class="wrap" data-sahitya data-kosh>{crm}{sir(su, u)}{yh if n == 1 else ""}{suchi(n)}' + (nv if n > 1 else "")
                    + sbt + '<div class="ptx">' + (f'<div class="artg noprint">{ui.arpt()}</div>' if 'class="mtl' in "".join(h) else "") + f'<article class="gr lyr pth">{chitra_naam(sirf_arth("".join(h)), tt)}</article></div>{nv}{sunie if n == 1 else ""}{gnav if n == len(M) else ""}{niche if n == len(M) else ""}{KR.dibba("अन्य जानकारी: श्रेय और स्रोत", (mv if n == 1 else "") + srot + sandarbh.kosh_dibba(i))}{FOOT}</div>')
            page(u, f"{tt}{' — ' + nm if nm else ''} | चारण साहित्य", f"{t}{' — ' + nm if nm else ''}: " + (jb + " " + " ".join(jp) if jb and n == 1 else q), body, "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld), f"/og/r/{i}.jpg")
            if n == 1: OGL.append((i, KR.saaf(t, nm), nm, (jp[0] if jb and jp else next((x for x in panktiyan(m) if len(x) > 14), "")).strip()))
            urls.append(u); zz = DEVN.get(i, 0); JA.append((u, list(panktiyan(m[zz:] + m[:zz])))); KHOJ.append((u, tt, nm, "\n".join([t, nm, *JA[-1][1], bhav_shabd(ROOT, i) if len(M) == 1 or n == 1 else ""])))
        assert all(len(b) == 3 for b in R.bhav.values()), f"कोश का अर्थ बिना छंद के: पोस्ट {i} {[k for k, b in R.bhav.items() if len(b) < 3]}"
    jaanch(OUT, JA)
    return urls


IK = {"चिरजा": "diya", "गीत": "note", "छंद": "mala", "दोहे": "pen", "कवित्त-सवैया": "books", "काव्य": "flower", "कविता": "pen", "ग़ज़ल": "note", "बात": "chat", "लेख": "book", "जीवनी": "user", "वीडियो": "play", "ग्रंथ-सूची": "books"}
PATTI = {580, 2575, 283, 1806, 5228}  # यहाँ की फ़ोटो आड़ी पट्टी में


DEVN = {2417: 11}  # पोस्ट: देवनागरी वाला रूप किस खंड से शुरू (एक ही पेज वाली पोस्ट)
def patti(m, h, i):
    """जीवनी के ऊपर की दर्जन भर फ़ोटो एक आड़ी पट्टी में, ताकि परिचय तक पहुँचने में देर न लगे"""
    if i not in PATTI: return h
    o, run = [], []
    def nikas():
        nonlocal run
        if len(run) > 2: o.append(f'<div class="hs fpt">{"".join(run)}</div>')
        else: o.extend(run)
        run = []
    for j, (b, x) in enumerate(zip(m, h)):
        if "i" in b: run.append(x); continue
        if run and "x" in b and b.get("c") and "h" not in b and run[-1].endswith("</figure>") and "figcaption" not in run[-1] and len(sada(b["x"])) < 260 and ("i" in (m[j + 1] if j + 1 < len(m) else {}) or "i" in m[j - 1]):
            run[-1] = run[-1][:-9] + f'<figcaption>{x[x.index(">") + 1:-4]}</figcaption></figure>'; continue
        nikas(); o.append(x)
    nikas(); return o
