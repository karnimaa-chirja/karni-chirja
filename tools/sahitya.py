"""साहित्य हिस्सा: data/sahitya/<संत>/<ग्रंथ>/<ग्रंथ>.json से public/sahitya/ बनाता है.

build.py इसे अपने आप चलाता है. नई किताब जोड़ने के लिए बस उसका फ़ोल्डर
data/sahitya/<संत-id>/<ग्रंथ-id>/ में डालें (देखें HANDOFF.md).

नियम: पाठ का एक भी अक्षर नहीं बदलता. build के अंत में check() हर JSON
टुकड़े को पेज में अक्षरशः और सही क्रम में ढूँढता है; न मिले तो build रुक जाता है.
docx / pdf / md कभी public/ में नहीं जाते.
"""
import difflib, hashlib, html, json, re, shutil
from pathlib import Path
import ui

e = html.escape
LLMS = []  # build.py इसे llms.txt में लिखता है
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}


class Page:
    """एक पेज + उसमें अक्षरशः आने वाले पाठ-टुकड़ों की क्रमवार सूची."""
    def __init__(self):
        self.h, self.expect = [], []

    def txt(self, s):  # पुस्तक का पाठ (जाँच में शामिल)
        self.expect.append(s)
        return e(s)


SANTX = {}  # संत-पेज पर रचनाओं के ऊपर: {id: HTML}
AUR = []  # बिना पूरे पाठ वाले कवि: [(पता, नाम, छोटी पंक्ति)]
CHX = lambda b, c: ""  # छंद-पेज पर पाठ के ऊपर (जैसे वीडियो)
JHALAK = BAN = ""  # ऊपर की सजावटी फ़ोटो (build.py भरता है)
ADHIK, NICHE, ADHIK_NAAM = {}, {}, {}  # v70: संत-पेज पर और रचनाओं के कार्ड · सबसे नीचे के जुड़ाव (sangrah.py से)
UPAR = BEECH = KAVI = ""  # v70: /sahitya/ का परिचय और पट्टी · ग्रंथ और स्तुतियाँ · सदी के क्रम में कवि
FEATX = ""  # v69: हरिरस और देवियांण की पोथियाँ (build.py भरता है)

def runs(pg, rr, sup_href=None):
    out = []
    for r in rr:
        t = pg.txt(r["t"])
        if r.get("sup"):
            href = sup_href(r["t"]) if sup_href else None
            out.append(f'<sup><a href="{href}">{t}</a></sup>' if href else f"<sup>{t}</sup>")
        else:
            out.append(t)
    return "".join(out)


def is_lines(p):
    return bool(p) and isinstance(p[0], list)


def chhand_label(c):
    return f'{c["प्रकार"]} {c["संख्या"]}'


GVIDS = []  # build.py भरता है: हर चिरजा का "ग्रंथ" नाम (बिना स्पेस) — कार्ड पर वीडियो-गिनती के लिए


def vcount(b):
    t = b.d["शीर्षक"].replace(" ", "")
    return sum(1 for g in GVIDS if g and (t.startswith(g) or g.startswith(t)))


def book_line(b):
    """कार्ड की छोटी पंक्ति: "32 सवैया · 16 सोरठा · 5 खंड" या अलग रचना के लिए किताब का नाम; चिरजा हों तो "▶ N वीडियो"."""
    v = vcount(b)
    vt = f" · ▶ {v} वीडियो" if v else ""
    if b.parent:
        return f'“{b.parent.d["शीर्षक"]}” पुस्तक से{vt}'
    if not b.chh:
        return b.d.get("रचना_प्रकार", "रचना") + vt
    nk = len(b.d["खंड"])
    return f'{type_count(b)}' + (f' · {nk} खंड' if nk > 1 else "") + vt


def type_count_n(nums):
    c = {}
    for _, x in nums:
        c[x["प्रकार"]] = c.get(x["प्रकार"], 0) + 1
    return " · ".join(f"{v} {k}" for k, v in c.items())


def type_count(b):
    """जैसे "32 सवैया · 16 सोरठा" — छंद-प्रकार के हिसाब से गिनती."""
    c = {}
    for _, x, _ in b.chh:
        c[x["प्रकार"]] = c.get(x["प्रकार"], 0) + 1
    if len(c) > 3: return f"{sum(c.values())} छंद"
    return " · ".join(f"{v} {k}" for k, v in c.items()) or "छंद"


def tek(book, rr):
    """टेक (बार-बार आने वाली पंक्ति) — अलग रंग के लिए class; पाठ नहीं बदलता."""
    t = plain(rr).strip().lstrip("'")
    return " tek" if any(t.startswith(p) for p in book.d.get("टेक", [])) else ""


def aawaz(ROOT, f):
    """v62: साथ-पाठ की अपनी आवाज़ (assets/audio/) — मालिक की अनुमति हो तभी `src` लिखें."""
    return f"/audio/{f}?v={hashlib.md5((ROOT / 'assets/audio' / f).read_bytes()).hexdigest()[:8]}"


AWAZ_GHAR = ""  # data/site.json → "awaz": आवाज़ कहीं और से भी (जैसे GitHub Pages); वह न खुले तो अपनी जगह से
def aawazen(ROOT, f):
    """v69: उसी आवाज़ की सूची — पहले हल्की (Opus, आधी से कम), पुराने iPhone के लिए m4a: [[पता, प्रकार], …]"""
    w = f.rsplit(".", 1)[0] + ".webm"; L = []
    if (ROOT / "assets/audio" / w).exists(): L.append([aawaz(ROOT, w), 'audio/webm; codecs="opus"'])
    L.append([aawaz(ROOT, f), "audio/mp4"])
    return ([[AWAZ_GHAR + u, t] for u, t in L] if AWAZ_GHAR else []) + L


def tukde(ROOT, f):
    """v74: हल्की आवाज़ (webm) की विषय-सूची, ताकि जितना सुनें उतना ही उतरे"""
    w = ROOT / "assets/audio" / (f.rsplit(".", 1)[0] + ".webm")
    if not w.exists(): return {}
    import webm_suchi; return {"tk": webm_suchi.suchi(w)}


def samay_jodo(ROOT, d):
    """v56: सेव किए समय को आज के पाठ से जोड़ना — पंक्ति के **पाठ** से, नंबर से नहीं. वर्तनी सुधरे, पंक्ति जुड़े/हटे तो भी क्रम वही."""
    sp = d["साथ_पाठ"]; J = json.load(open(ROOT / sp["समय_फ़ाइल"], encoding="utf-8")); A = J["पंक्तियाँ"]  # [शुरू, अंत, पाठ]
    B, n = [], 0
    def walk(items):
        nonlocal n
        for x in items:
            if is_chhand(x):
                n += 1; m_ = n
                if is_lines(x["मूल_पाठ"]): B.extend((m_, li, plain(l)) for li, l in enumerate(x["मूल_पाठ"], 1))
            if isinstance(x, dict): walk(x.get("सामग्री", []) or [])
    for k in d["खंड"]: walk(k.get("सामग्री", []))
    saf = lambda t: re.sub(r"[^\u0904-\u0939\u093e-\u094c\u0958-\u0963]", "", t)
    a, b = [saf(x[2]) for x in A], [saf(x[2]) for x in B]
    def mel(x, y): return 1.0 if x == y else difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
    N, M = len(a), len(b); S = [[0.0] * (M + 1) for _ in range(N + 1)]; W = {}
    for i in range(1, N + 1):
        for j in range(1, M + 1):
            v = max(S[i-1][j], S[i][j-1])
            if a[i-1] == b[j-1] or abs(i - j) <= 40:
                r = W[i, j] = mel(a[i-1], b[j-1])
                if r >= 0.55: v = max(v, S[i-1][j-1] + r)
            S[i][j] = v
    out, i, j = [], N, M
    while i and j:
        if S[i][j] == S[i-1][j]: i -= 1
        elif S[i][j] == S[i][j-1]: j -= 1
        else: out.append([A[i-1][0], B[j-1][0], B[j-1][1], A[i-1][1]]); i -= 1; j -= 1
    out.reverse()
    print(f"  🟡 साथ-साथ पाठ — {d['शीर्षक']}: रिकॉर्डिंग की {N} में से {len(out)} पंक्तियाँ जुड़ीं")
    assert len(out) >= 0.9 * N and all(x[0] < y[0] and (x[1], x[2]) < (y[1], y[2]) for x, y in zip(out, out[1:])), "साथ-पाठ का क्रम टूटा"
    return {"v": J["यूट्यूब"], "d": J["लंबाई"], "a": J["स्वर"], "T": out, **({"w": 1} if J.get("खिड़की") else {}), **({"src": aawaz(ROOT, sp["src"]), "srcs": aawazen(ROOT, sp["src"]), **tukde(ROOT, sp["src"]), "mb": round((ROOT / "assets/audio" / aawazen(ROOT, sp["src"])[-2 if (ROOT / "assets/audio" / (sp["src"].rsplit(".", 1)[0] + ".webm")).exists() else -1][0].split("/")[-1].split("?")[0]).stat().st_size / 1e6)} if sp.get("src") else {})}  # v60: w = ऊपर-नीचे दोनों पंक्तियाँ हरी


def sbtn(book, n=0):
    s = book.d.get("साथ_पाठ")
    if not s or (n and not any(x[1] == n for x in s["_"]["T"])): return ""
    import ui
    mi = round(s["_"]["d"] / 60)
    return (f'<button class="saath spk noprint" type="button" data-tf="{s["_u"]}" data-yv="{s["_"]["v"]}" data-c="{n or 0}"><span class="ai">{ui.ic("play")}</span><span><b>{"यह छंद सुनें, साथ पढ़ें" if n else "सुनें और साथ पढ़ें"}</b>'
            f'<small>{e(s["_"]["a"])}{"" if n else f" · {mi} मिनट"}<br>किसी भी पंक्ति को दबाइए, वहीं से बजेगी</small></span></button>')


def al(book, n, li):
    if book.d.get("साथ_पाठ"): return f' data-al="{n}-{li}"' if (n, li) in book.d["साथ_पाठ"]["_k"] else ""
    return f' data-al="{n}-{li}"' if book.d.get("ऑडियो") else ""


def abtn(book, start=0):
    """🎙 कवि की आवाज़ — बटन; app.js इसे साथ चलने वाले ऑडियो-प्लेयर में बजाता है"""
    a = book.d.get("ऑडियो")
    if not a:
        return ""
    return (f'<button class="aplay noprint" type="button" data-src="{e(a["src"])}" data-u="{book.base}" data-ti="{e(book.d["शीर्षक"])}" data-ar="{e(a.get("नाम", ""))}"'
            f' data-st="{start}"{' data-w="1"' if a.get("मिलान") == "खिड़की" else ""} data-t="{e(json.dumps(a.get("समय", [])))}"><span class="ai">▶</span><span><b>सुनें</b><small>{e(a.get("नाम", ""))}</small></span></button>')


def is_chhand(x):
    return isinstance(x, dict) and "मूल_पाठ" in x


def plain(rr):
    return "".join(r["t"] for r in rr if not r.get("sup"))


def has_prose(k):
    """खंड में छंदों के अलावा कुछ पाठ (गद्य/पद्य) है?"""
    for x in k.get("सामग्री", []):
        if is_chhand(x):
            continue
        if isinstance(x.get("सामग्री"), list) and "पाठ" not in x and x["सामग्री"] and all(is_chhand(y) for y in x["सामग्री"]):
            continue
        return True
    return False


def is_mool(k):
    """खंड "मूल रचना" है (कविता) या परिचय/भूमिका जैसा लेख."""
    return "मूल" in (k.get("प्रकार") or "")


class Book:
    def __init__(self, sant, folder, data, vid=None, parent=None):
        self.sant, self.folder, self.d = sant, folder, data
        self.id = vid or folder.name
        self.parent = parent  # अलग दिखाई गई रचना हो तो मूल किताब
        self.base = f"/sahitya/{sant.id}/{self.id}/"
        self.chh = []      # (क्रम, छंद, खंड-क्रम)
        self.khand_of = {}
        self.prasang = {}  # छंद → उसके ऊपर वाले उप-भाग का शीर्षक (जैसे "2. कच्छावतार प्रसंग")
        for ki, k in enumerate(data["खंड"], 1):
            self._collect(k.get("सामग्री", []), ki)
        self.imgs = [] if parent else (sorted(p for p in (folder / "images").glob("*") if p.suffix.lower() in IMG_EXT) if (folder / "images").is_dir() else [])
        self.img_i = 0

    def _collect(self, items, ki, parent=None):
        for x in items:
            if is_chhand(x):
                self.chh.append((len(self.chh) + 1, x, ki))
                self.khand_of[id(x)] = len(self.chh)
                if parent:
                    self.prasang[id(x)] = parent
                self._collect(x.get("सामग्री", []), ki)
            elif isinstance(x, dict) and isinstance(x.get("सामग्री"), list):
                self._collect(x["सामग्री"], ki, x.get("शीर्षक"))

    def chh_url(self, n):
        return f"{self.base}{n}/"

    def k_url(self, ki):
        return f"{self.base}k/{ki}/"


def render_items(pg, book, items, depth=0):
    h = []
    for x in items:
        if is_chhand(x):
            continue  # छंद अपने पेज पर हैं; खंड-पेज पर सिर्फ़ बाकी पाठ
        t = x.get("प्रकार", "")
        if isinstance(x.get("सामग्री"), list) and "पाठ" not in x:  # अध्याय जैसा उप-भाग
            if x["सामग्री"] and all(is_chhand(y) for y in x["सामग्री"]):
                continue  # सिर्फ़ छंद वाला प्रसंग — नाम छंद-पेज पर ऊपर दिखता है
            if x.get("शीर्षक"):
                h.append(f'<h3 class="sh">{pg.txt(x["शीर्षक"])}</h3>')
            h.append(render_items(pg, book, x["सामग्री"], depth + 1))
            continue
        if t == "चित्र":
            if book.img_i < len(book.imgs):
                im = book.imgs[book.img_i]
                h.append(f'<img class="pic" src="{book.base}img/{im.name}" alt="" loading="lazy">')
            book.img_i += 1
            continue
        p = x.get("पाठ", [])
        if is_lines(p) and t == "पद्य" and book.d.get("टेक"):
            body = "".join(f'<span class="pl{tek(book, l)}">{runs(pg, l)}</span>' for l in p)
        else:
            body = "<br>".join(runs(pg, l) for l in p) if is_lines(p) else runs(pg, p)
        cls = {"शीर्षक": "s-title", "छंद-नाम": "s-cn", "पद्य": "s-pd"}.get(t, "s-gd")
        h.append(f'<p class="tx {cls}">{body}</p>')
    return "".join(h)


def crumbs(*parts):
    out = ['<a href="/sahitya/">साहित्य</a>']
    seen = set()
    for href, name in parts:
        if name in seen:
            continue
        seen.add(name)
        out.append(f'<a href="{href}">{e(name)}</a>' if href else f"<span>{e(name)}</span>")
    return '<nav class="crumb">' + " › ".join(out) + "</nav>"


SRCNOTE = '<small class="srcn">गुजराती स्रोत (पाठ ख) से · महादान जी का पाठ मिलने पर बदलेगा</small>'
CTL = '<div class="ctl noprint"><button data-sh="sheet" type="button" aria-label="भेजें — WhatsApp, लिंक, QR">📤 भेजें</button><button class="fvb" id="fvs" data-fu="" aria-label="पसंद">♡ पसंद</button></div>'
NITYA = {"hariras", "deviyaan"}  # v97 (विक्रम जी, 27-12-2026): रोज़ के पाठ, इनमें अर्थ छिपा खुलता है; बाकी हर जगह अर्थ दिखता है
def ctl(b):
    """अर्थ का बटन सिर्फ़ उस ग्रंथ में, जिसमें अर्थ है"""
    if not any(c.get("व्याख्या") or c.get("शब्दार्थ") for _, c, _ in b.chh): return CTL
    n = b.base.strip("/").split("/")[-1] in NITYA
    return CTL.replace('noprint">', 'noprint">' + ui.arpt(False, n, ' id="arb"'), 1)


def toc_block(book, open_=False, here=None):
    """छंद-पेज के ऊपर छोटी विषय-सूची: खंडों के नाम (ग्रंथ-पेज पर उसी जगह), बिना नंबर-ग्रिड."""
    mool, rest = [], []
    for ki, k in enumerate(book.d["खंड"], 1):
        nums = [n for n, c, kk in book.chh if kk == ki]
        if is_mool(k):
            mool.append(f'<a class="chip" href="{book.base}#k{ki}">{e(k["शीर्षक"])}' + (f' <small>{len(nums)}</small>' if nums else "") + '</a>')
        else:
            rest.append(f'<a class="chip" href="{book.k_url(ki)}">📖 {e(k["शीर्षक"])}</a>')
    here_a = f'<a class="btn go sm" href="{book.base}#c{here}">📜 पूरे ग्रंथ में यहीं से लगातार पढ़ें ›</a>' if here else ""
    return f'<details class="toc box"{" open" if open_ else ""}><summary>📜 विषय-सूची</summary>{here_a}<div class="chips wrapc">{"".join(mool + rest)}</div></details>'


class Sant:
    def __init__(self, folder):
        self.folder, self.id = folder, folder.name
        meta = {}
        if (folder / "sant.json").exists():
            meta = json.load(open(folder / "sant.json", encoding="utf-8"))
        self.books = []
        for bf in sorted(p for p in folder.iterdir() if p.is_dir()):
            j = bf / f"{bf.name}.json"
            if not j.exists():
                print("  ⚠ छोड़ा (json नहीं मिला):", bf)
                continue
            data = json.load(open(j, encoding="utf-8"))
            site = json.load(open(bf / "site.json", encoding="utf-8")) if (bf / "site.json").exists() else {}
            parts = []
            for sp in site.get("अलग_रचना", []):  # किताब का कोई खंड अलग रचना की तरह (पाठ वही, सिर्फ़ जगह अलग)
                ks = [k for k in data["खंड"] if k["शीर्षक"] == sp["खंड"]]
                if not ks:
                    raise SystemExit(f"site.json: खंड नहीं मिला: {sp['खंड']}")
                data = dict(data, **{"खंड": [k for k in data["खंड"] if k is not ks[0]]})
                vd = {k: data[k] for k in ("रचयिता", "संपादक", "भाषा", "विषय_संत") if data.get(k)}
                vd.update({"शीर्षक": ks[0]["शीर्षक"], "खंड": [ks[0]]})
                parts.append((sp["id"], vd))
            main = Book(self, bf, data)
            self.books.append(main)
            for vid, vd in parts:
                self.books.append(Book(self, bf, vd, vid=vid, parent=main))
        order = meta.get("क्रम")
        if order:
            self.books.sort(key=lambda b: order.index(b.id) if b.id in order else 999)
        self.name = meta.get("नाम") or (self.books[0].d.get("विषय_संत", [None])[0] if self.books else None) or self.id
        self.intro = meta.get("परिचय", "")
        self.meta = meta


# विक्रम जी का स्थायी नियम: महात्मा ईसरदास जी हमेशा सबसे ऊपर, फिर महाकवि चंद बरदाई
import kavi_rup as KR
TEESRA = ""
CHINH = lambda i: ""  # कवि का सुनहरा चिह्न; KAL = काल और गाँव (build.py, sangrah.py से)
KAL = lambda i: ""
KRAM = ["isardas-ji", "chand-bardai", "sohandan-ji", "mahadan-ji", "kesari-singh-ji", "raja-man"]
def aksh(n):
    """गोल चित्र का अक्षर: उपाधि छोड़कर नाम का"""
    return re.sub(r"^(महात्मा|महाकवि|ठाकुर|राजा|कवि) ", "", n)[0]


def load(ROOT):
    src = ROOT / "data/sahitya"
    if not src.is_dir():
        return []
    sants = sorted((Sant(p) for p in sorted(src.iterdir()) if p.is_dir()), key=lambda s: KRAM.index(s.id) if s.id in KRAM else 99)
    return [s for s in sants if s.books]


def build(ROOT, OUT, page, JAI, FOOT, img=lambda stem: None, SITE_=""):
    sants = load(ROOT)
    if not sants:
        return []
    for s_ in sants:
        for b in s_.books:
            sp = b.d.get("साथ_पाठ")
            if not sp: continue
            sp["_"] = dict(samay_jodo(ROOT, b.d), t=b.d["शीर्षक"], u=b.base); sp["_k"] = {(x[1], x[2]) for x in sp["_"]["T"]}
            js = json.dumps(sp["_"], ensure_ascii=False, separators=(",", ":")); (OUT / "samay").mkdir(exist_ok=True)
            sp["_u"] = f"/samay/{b.id}.json?v={hashlib.md5(js.encode()).hexdigest()[:8]}"; (OUT / "samay" / f"{b.id}.json").write_text(js, encoding="utf-8")
    urls, checks = [], []

    def put(path, title, desc, inner, pg=None, back="/sahitya/", h1="साहित्य", sub="", ld=None):
        body = (f'<header class="top"><a class="back" href="{back}" aria-label="पीछे">‹</a><div class="tt">{JAI}'
                f'<h1>{e(h1)}</h1>{f"<div class=hsub>{e(sub)}</div>" if sub else ""}</div>'
                '<div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button><button class="md hmd" type="button" aria-label="रंग-मोड बदलें">🌙</button></div></header>'
                f'<div class="wrap" data-sahitya>{inner}{FOOT}</div>')
        head = ""
        if ld:
            head = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
        page(path, title, desc, body, head)
        urls.append(path)
        if pg is not None:
            checks.append((path, pg))

    # /sahitya/
    def portrait(sant, cls):
        u = img(f"sant/{sant.id}")
        return f'<img class="{cls}" src="{u}" alt="{e(sant.name)}" loading="lazy">' if u else KR.tamga(CHINH(sant.id), cls)

    def cover(b, cls="cov"):
        u = img(f"granth/{b.id}")
        if u:
            return f'<img class="{cls}" src="{u}" alt="{e(b.d["शीर्षक"])}" loading="lazy">'
        return f'<span class="{cls} cf{" lng" if len(b.d["शीर्षक"]) > 18 else ""}"><span>{e(b.d["शीर्षक"])}</span><small>{e(b.sant.name)}</small></span>'

    cards = []
    for s in sants:
        _st = s.name.replace("महात्मा ", "").replace(" जी", "").strip().split()[0]  # दूसरे कवि के पन्ने में रखी, पर इन्हीं की लिखी पुस्तक भी गिनें (कवि-पेज जैसी गिनती)
        _nm = [(b.d["शीर्षक"], b.base) for b in s.books] + [(b.d["शीर्षक"], b.base) for x in sants if x is not s for b in x.books if not b.parent and _st in b.d.get("रचयिता", "")] + ADHIK_NAAM.get(s.id, [])
        cards.append(KR.kard(f"/sahitya/{s.id}/", portrait(s, "sp"), s.name, s.id, f"{len(_nm)} रचनाएँ" if len(_nm) > 1 else "1 रचना", _nm))
    for u_, n_, t_ in AUR:
        cards.append(KR.kard(u_, KR.tamga(cls="sp"), n_, n_, t_))
    # v29: हरिरस और देवियांण — हमेशा सबसे ऊपर (विक्रम जी: "ये सबसे महत्वपूर्ण, इन्हें आगे बढ़ाना है")
    if TEESRA: cards.insert(3, TEESRA)  # v80: ईसरदास जी, चंद बरदाई और गुरुदेव सोहनदान जी के बाद काग बापू
    FEAT = ("hariras", "deviyaan")
    fb = [b for fid in FEAT for s_ in sants for b in s_.books if b.id == fid]
    feat = f'<h2 class="sec">महात्मा ईसरदास जी के अमर ग्रंथ</h2>{FEATX}' if fb else ""
    put("/sahitya/", "राजस्थानी लोक साहित्य — महात्मा ईसरदास जी और प्राचीन कवियों के ग्रंथ | करणी माँ की चिरजाएँ", "डिंगल और चारण साहित्य: संत, ग्रंथ, छंद — मूल पाठ, व्याख्या और शब्दार्थ सहित।",
        BAN + UPAR + feat + JHALAK + f'<h2 class="sec" id="kavi">संत और कवि</h2><p class="intro">हमारी प्राचीन धरोहर: जिनकी वाणी से यह भाषा, भक्ति और इतिहास हम तक पहुँचा।</p><div class="kpl">{"".join(cards)}</div>' + BEECH + f'<h2 class="sec" id="sadi">सदी के क्रम में कवि</h2>{KAVI}<!--KOSH-->', back="/", h1="साहित्य व ज्ञान-कोश")

    for s in sants:
        own, about = [], []
        intros = []
        stem = s.name.replace("महात्मा ", "").replace(" जी", "").strip().split()[0]
        def bcard(b, by_=True):
            d = b.d
            by = d.get("रचयिता", "")
            return (f'<a class="book" href="{b.base}">{cover(b)}<span class="bx"><b>{e(d["शीर्षक"])}</b><small>{e(d.get("उपशीर्षक", ""))}</small>'
                    + (f'<small class="by">रचयिता: {e(by)}</small>' if by_ and by else "") +
                    f'<small>{e(book_line(b))}</small></span></a>')
        BYID = {x.id: x for x in sants}
        stuti = [bcard(bb) for si_, bi_ in s.meta.get("स्तुति", []) if si_ in BYID for bb in BYID[si_].books if bb.id == bi_]
        other_own = [bb for x in sants if x is not s for bb in x.books if not bb.parent and stem in bb.d.get("रचयिता", "")]
        sampadit = [bcard(bb) for x in sants if x is not s for bb in x.books if not bb.parent and stem in bb.d.get("संपादक", "") and bb not in other_own]
        for b in s.books:
            d = b.d
            by = d.get("रचयिता", "")
            mine = (not by) or stem in by
            card = (f'<a class="book" href="{b.base}">{cover(b)}<span class="bx"><b>{e(d["शीर्षक"])}</b><small>{e(d.get("उपशीर्षक", ""))}</small>'
                    + ("" if mine else f'<small class="by">रचयिता: {e(by)}</small>') +
                    f'<small>{e(book_line(b))}</small></span></a>')
            (own if mine else about).append(card)
            LLMS.append((f'{d["शीर्षक"]} (' + (f"रचयिता: {by}; विषय: {s.name}" if not mine else f"रचयिता: {s.name}") + ")", b.base))
            for ki, k in enumerate(d["खंड"], 1):
                if "परिचय" in k["शीर्षक"]:
                    intros.append(f'<a class="crow" href="{b.k_url(ki)}"><span class="n">📖</span><span><span class="t">{e(k["शीर्षक"])}</span><span class="tags">{e(d["शीर्षक"])} से</span></span></a>')
        pk = lambda b: KR.pothi(b.d["शीर्षक"], b.base, book_line(b))
        apni = [pk(b) for b in s.books if not b.d.get("रचयिता", "") or stem in b.d["रचयिता"]] + [pk(b) for b in other_own] + ADHIK.get(s.id, [])
        if s.id == "isardas-ji": apni = [x for x in apni if "/hariras/" not in x and "/deviyaan/" not in x]
        kitaben = (FEATX if s.id == "isardas-ji" else "") + (__import__("khula").sant(s.books[0], KR, book_line(s.books[0])) if len(apni) == 1 and len(s.books) == 1 else KR.almari(apni, "इनकी पोथियाँ" if s.id != "isardas-ji" else "और पोथियाँ", ids=' id="rachna"') if apni else f'<h2 class="sec">रचनाएँ</h2><p class="intro">{e(s.name)} की अपनी रचनाएँ जल्दी जुड़ेंगी।</p>')
        put(f"/sahitya/{s.id}/", f"{s.name} — रचनाएँ | साहित्य", f"{s.name}: रचनाएँ, ग्रंथ और परिचय — मूल पाठ और व्याख्या सहित।",
            crumbs((None, s.name)) +
            KR.patta(s.name, portrait(s, "sp big"), s.id, KAL(s.id), f'{len(s.books) + len(other_own) + len(ADHIK.get(s.id, []))} {"रचनाएँ" if len(s.books) + len(other_own) + len(ADHIK.get(s.id, [])) > 1 else "रचना"}', pata=f"/sahitya/{s.id}/", kaam=[b.d["शीर्षक"] for b in s.books]) +
            KR.dibba("पूरा परिचय", (f'<div class="kprc"><p>{e(s.intro)}</p></div>' if s.intro else "") + "".join(intros)) + kitaben +
            (f'<a class="card srow" href="/kalakar/{e(s.meta["कलाकार"])}/"><span class="n">🎤</span><span class="ax"><b>इनकी आवाज़ में सुनें</b><small>कलाकार पेज — इनके गाए सारे वीडियो</small></span><i class="cv">›</i></a>' if s.meta.get("कलाकार") else "") +
            (f'<h2 class="sec">🪔 {e(s.name.replace("महात्मा ", ""))} की आरती व स्तुति</h2><div class="books stuti">{"".join(stuti)}</div>' if stuti else "") +
            SANTX.get(s.id, "") +
            (f'<h2 class="sec">इनके बारे में ग्रंथ</h2><div class="books">{"".join(about)}</div>' if about else "") +
            (f'<h2 class="sec">इनके द्वारा संपादित ग्रंथ</h2><div class="books">{"".join(sampadit)}</div>' if sampadit else "") +
            NICHE.get(s.id, ""),
            h1=s.name)

        for b in s.books:
            d = b.d
            # ग्रंथ पेज
            def next_books(b0):
                """v40: ग्रंथ पूरा होने पर रास्ता बंद न हो — दूसरे ग्रंथ"""
                L = [x for x in sants for x in x.books if x is not b0]
                L.sort(key=lambda x: (x.sant is not b0.sant, {"hariras": 0, "deviyaan": 1}.get(x.id, 9)))
                return '<h2 class="sec">आगे पढ़ें</h2><div class="hs hbk">' + "".join(f'<a class="hb" href="{x.base}">{cover(x)}<b>{e(x.d["शीर्षक"])}</b></a>' for x in L) + '</div>'
            pg = Page()
            head = f'<h2>{pg.txt(d["शीर्षक"])}</h2>' + (f'<p class="sub">{pg.txt(d["उपशीर्षक"])}</p>' if d.get("उपशीर्षक") else "")
            info = []
            for key in ("रचयिता", "संपादक", "छंद"):
                if d.get(key):
                    info.append(f"<div><b>{key}:</b> {pg.txt(d[key])}</div>")
            if d.get("भाषा"):
                info.append("<div><b>भाषा:</b> " + ", ".join(pg.txt(x) for x in d["भाषा"]) + "</div>")
            K = d["खंड"]
            first_mool = next((ki for ki, k in enumerate(K, 1) if is_mool(k)), 1)
            first_u = next((b.chh_url(n) for n, c, kk in b.chh if kk == first_mool), b.k_url(first_mool))
            start = f'<a class="btn go" href="{first_u}">📜 पढ़ना शुरू करें →</a>'
            if b.parent:
                info.append(f'<div class="fromb">“{e(b.parent.d["शीर्षक"])}” पुस्तक से · <a href="{b.parent.base}">पूरी पुस्तक ›</a></div>')
            # v22: नंबर-ग्रिड नहीं — मूल रचना सीधे, लगातार
            chips, read, tp = [], [], []
            koi = any(is_mool(k) for k in K)  # v205: जिस पुस्तक में सिर्फ़ परिचय या चरित्र हो (मूल छंद नहीं), उसका वही पाठ खुला रहे, ख़ाली पन्ना कभी नहीं
            b.img_i = 0
            for ki, k in enumerate(K, 1):
                nums = [(n, c) for n, c, kk in b.chh if kk == ki]
                if koi and not is_mool(k):
                    tp.append(f'<a class="crow" href="{b.k_url(ki)}"><span class="n">📖</span><span><span class="t">{e(k["शीर्षक"])}</span></span><i class="cv">›</i></a>')
                    continue
                chips.append(f'<a class="chip" href="#k{ki}">{e(k["शीर्षक"])}</a>')
                sec_ = [f'<section class="rk" id="k{ki}"><h3 class="rkh"><span>{pg.txt(k["शीर्षक"])}</span>' + (f'<small>{e(type_count_n(nums))}</small>' if nums else "") + '</h3>']
                if has_prose(k) or not koi:
                    sec_.append(f'<div class="rkp{"" if koi else " lekh"}{" aarti" if k.get("शैली") == "आरती" else ""}">{render_items(pg, b, k.get("सामग्री", []))}</div>')
                last_pr = None
                for n, c in nums:
                    pr_ = b.prasang.get(id(c))
                    if pr_ and pr_ != last_pr:
                        sec_.append(f'<div class="prs">{pg.txt(pr_)}</div>')
                    last_pr = pr_
                    mp = c["मूल_पाठ"]
                    lines = "".join(f'<div class="ln{tek(b, l)}"{al(b, n, li)}>{runs(pg, l)}</div>' for li, l in enumerate(mp, 1)) if is_lines(mp) else f'<div class="ln">{runs(pg, mp)}</div>'
                    has_a = bool(c.get("व्याख्या") or c.get("शब्दार्थ"))
                    sec_.append(f'<div class="rc" id="c{n}"><div class="rcl">{lines}</div><a class="rcn{"" if has_a else " na"}" href="{b.chh_url(n)}"><b>{e(c["प्रकार"])} {e(str(c["संख्या"]))}</b><i>{"अर्थ ▾" if has_a else "›"}</i></a><button class="shc noprint" type="button" data-sh="sheet" aria-label="यह छंद भेजें">📤</button></div>')
                read.append("".join(sec_) + "</section>")
            b.img_i = 0
            tabs = (f'<nav class="rtoc hs">{"".join(chips)}</nav>' if len(chips) > 1 else '<nav class="rtoc"></nav>') + \
                   (f'<div class="ptx"><div class="artg artn noprint">{ui.arpt(False, b.base.strip("/").split("/")[-1] in NITYA, f' data-artj="{b.base}arth.json"')}</div>' if "अर्थ ▾" in "".join(read) else "<div>") + f'<div class="rread lyr">{"".join(read)}</div></div>' + \
                   ("" if b.chh or not koi else f'<a class="btn go sm" href="{b.k_url(first_mool)}">🎶 सिर्फ़ पाठ — बड़े पन्ने पर ›</a>') + \
                   (f'<details class="box rintro"><summary>📖 परिचय व भूमिका <small>{len(tp)}</small></summary>{"".join(tp)}</details>' if tp else "")
            inner = (crumbs((f"/sahitya/{s.id}/", s.name), (None, d["शीर्षक"])) +
                     f'<div class="box binfo mukh">{head.replace("<h2>", """<h2 class="pn ch mk"><b>""", 1).replace("</h2>", "</b></h2>", 1)}<small class="bcount">{e(book_line(b))}</small><div class="mkr"><a class="kby" href="/sahitya/{s.id}/">{portrait(s, "sp xs")}<span>{e(s.name)}</span></a></div>' +
                     '<details class="bmeta"><summary>ग्रंथ परिचय</summary><div class="meta">' + "".join(info) + "</div>" + __import__("sandarbh").pratiyan(b.base.strip("/").removeprefix("sahitya/")) + "</details>" + f'<div class="shr noprint" data-su="{b.base}" data-st="{e(d["शीर्षक"])} — {e(s.name)}"{__import__("share").granth(b.base, d)}></div>' + "</div>" + abtn(b) + sbtn(b) + tabs + next_books(b))
            bc = lambda *items: {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n_, "item": SITE_ + u_} for i, (n_, u_) in enumerate(items)]}
            book_ld = {"@context": "https://schema.org", "@type": "Book", "name": d["शीर्षक"], "alternativeHeadline": d.get("उपशीर्षक", ""), "inLanguage": ["raj", "hi"],
                       "author": {"@type": "Person", "name": d.get("रचयिता", "")}, "editor": {"@type": "Person", "name": d.get("संपादक", "")},
                       "about": {"@type": "Person", "name": s.name}, "url": SITE_ + b.base}
            put(b.base, f'{d["शीर्षक"]} — {s.name} | साहित्य', f'{d["शीर्षक"]}: {d.get("उपशीर्षक", "")} — {len(b.chh)} छंद, मूल पाठ और व्याख्या सहित।',
                inner, pg, back=f"/sahitya/{s.id}/", h1=d["शीर्षक"], sub=s.name,
                ld=[book_ld, bc(("साहित्य", "/sahitya/"), (s.name, f"/sahitya/{s.id}/"), (d["शीर्षक"], b.base))])

            # images (सिर्फ़ तस्वीरें; docx/pdf कभी नहीं)
            if b.imgs:
                (OUT / b.base.strip("/") / "img").mkdir(parents=True, exist_ok=True)
                for im in b.imgs:
                    shutil.copy(im, OUT / b.base.strip("/") / "img" / im.name)

            # पढ़ने के दो क्रम: flow.json = मूल रचना (खंड + उसके छंद), flow-p.json = परिचय व भूमिका
            om, op = [], []
            for ki_, k_ in enumerate(K, 1):
                kids = [n_ for n_, c_, kk in b.chh if kk == ki_]
                tgt = om if is_mool(k_) else op
                if not kids or has_prose(k_):  # सिर्फ़ छंदों वाला खंड-पेज धारा में नहीं, सीधे छंद
                    tgt.append({"u": b.k_url(ki_), "t": k_["शीर्षक"]})
                tgt += [{"u": b.chh_url(n_), "t": chhand_label(c_)} for n_, c_, kk in b.chh if kk == ki_]
            (OUT / b.base.strip("/")).mkdir(parents=True, exist_ok=True)
            (OUT / b.base.strip("/") / "flow.json").write_text(json.dumps({"book": d["शीर्षक"], "items": om}, ensure_ascii=False), encoding="utf-8")
            (OUT / b.base.strip("/") / "flow-p.json").write_text(json.dumps({"book": d["शीर्षक"], "items": op}, ensure_ascii=False), encoding="utf-8")
            FLOW = lambda u, ki_=None: f'<div class="sflow" data-flow="{b.base}{"flow.json" if ki_ is None or is_mool(K[ki_-1]) else "flow-p.json"}" data-cur="{u}">'
            # खंड पेज
            b.img_i = 0
            for ki, k in enumerate(K, 1):
                pg = Page()
                body = f'<h2 class="kh">{pg.txt(k["शीर्षक"])}</h2>' + render_items(pg, b, k.get("सामग्री", []))
                kids_ = [(n_, c_) for n_, c_, kk in b.chh if kk == ki]
                if kids_:  # v41: सिर्फ़ शीर्षक वाला पेज खाली न लगे
                    body += f'<a class="btn go sm" href="{b.base}#k{ki}">📜 पूरे ग्रंथ में यहीं से पढ़ें ›</a><ul class="list card">' + "".join(
                        f'<li><a href="{b.chh_url(n_)}"><span class="n">{e(str(c_["संख्या"]))}</span><span><span class="t">{e(plain(c_["मूल_पाठ"][0] if is_lines(c_["मूल_पाठ"]) else c_["मूल_पाठ"]))}</span><span class="tags">{e(chhand_label(c_))}</span></span><i class="cv">›</i></a></li>' for n_, c_ in kids_) + '</ul>'
                nav = ((f'<a href="{b.k_url(ki-1)}">← पिछला</a>' if ki > 1 else "") + f'<a href="{b.base}">सूची</a>' +
                       (f'<a href="{b.k_url(ki+1)}">अगला →</a>' if ki < len(K) else ""))
                inner = (crumbs((f"/sahitya/{s.id}/", s.name), (b.base, d["शीर्षक"]), (None, k["शीर्षक"])) + toc_block(b) + ctl(b) +
                         FLOW(b.k_url(ki), ki) + f'<article class="sbody">{body}</article></div><div class="nav">{nav}</div>')
                put(b.k_url(ki), f'{k["शीर्षक"]} — {d["शीर्षक"]} | साहित्य', f'{d["शीर्षक"]}: {k["शीर्षक"]}', inner, pg,
                    back=b.base, h1=k["शीर्षक"], sub=d["शीर्षक"])

            # छंद पेज
            AJ = {}  # v97: पूरे ग्रंथ वाले पेज के "अर्थ दिखाएँ" के लिए, माँगने पर ही उतरता है
            for n, c, ki in b.chh:
                pg = Page()
                lab = chhand_label(c)
                prs = f'<div class="prs">{pg.txt(b.prasang[id(c)])}</div>' if b.prasang.get(id(c)) else ""
                sha = c.get("शब्दार्थ") or []
                ids = {}
                for i, w in enumerate(sha, 1):
                    m = re.match(r"\s*(\d+)", w)
                    ids.setdefault(m.group(1) if m else str(i), f"w{n}-{i}")
                def sup_href(t, ids=ids):
                    k_ = ids.get(t.strip())
                    return f"#{k_}" if k_ else None
                mp = c["मूल_पाठ"]
                mool = "".join(f'<div class="ln{tek(b, l)}"{al(b, n, li)}><span>{runs(pg, l, sup_href)}</span></div>' for li, l in enumerate(mp, 1)) if is_lines(mp) else f'<div class="ln"><span>{runs(pg, mp, sup_href)}</span></div>'
                vy = c.get("व्याख्या") or []
                vyh = f'<div class="h">{pg.txt(c["व्याख्या_शीर्षक"])}</div>' if c.get("व्याख्या_शीर्षक") else ""
                vyb = "".join(f'<p class="tx">{runs(pg, p if isinstance(p, list) else [p])}</p>' for p in vy)
                shb = ("<div class=\"st sha\"><div class=\"h\">शब्दार्थ</div>" + "".join(f'<div class="tx" id="w{n}-{i}">{pg.txt(w)}</div>' for i, w in enumerate(sha, 1)) + "</div>") if sha else ""
                extra = render_items(pg, b, c.get("सामग्री", []))
                prev = f'<a href="{b.chh_url(n-1)}">← {e(chhand_label(b.chh[n-2][1]))}</a>' if n > 1 else f'<a href="{b.k_url(ki)}">← {e(K[ki-1]["शीर्षक"])}</a>'
                nxt = f'<a href="{b.chh_url(n+1)}">{e(chhand_label(b.chh[n][1]))} →</a>' if n < len(b.chh) else f'<a href="{b.base}">सूची →</a>'
                inner = (crumbs((f"/sahitya/{s.id}/", s.name), (b.base, d["शीर्षक"]), (b.k_url(ki), K[ki-1]["शीर्षक"]), (None, lab)) +
                         toc_block(b, here=n) + ctl(b) + FLOW(b.chh_url(n)) +
                         f'<article>{prs}<div class="ahead"><span class="n">{c["संख्या"]}</span><div class="at"><h2 class="ctitle">{e(lab)}</h2>{SRCNOTE if c.get("स्रोत") == "पाठ ख" else ""}</div></div>' +
                         abtn(b, next((t_ for t_, p_, l_ in (b.d.get("ऑडियो") or {}).get("समय", []) if p_ == n), 0)) +
                         sbtn(b, n) + CHX(b, c) + f'<div class="st mool lyr">{mool}</div>' +
                         ((f'<details class="arth"{"" if b.base.strip('/').split('/')[-1] in NITYA else " open"}><summary>अर्थ</summary>' + (f'<div class="st vy">{vyh}{vyb}</div>' if vyh or vyb else "") + shb + '</details>') if (vyh or vyb or shb) else "") + extra +
                         f'</article></div><div class="nav">{prev}<a href="{b.base}">सूची</a>{nxt}</div>')
                if vyh or vyb or shb: AJ[b.chh_url(n)] = re.sub(r'(<sup><a) [^>]*>', r"\1>", re.sub(r' id="[^"]*"', "", (f'<div class="st vy">{vyh}{vyb}</div>' if vyh or vyb else "") + shb))
                ek = sum(chhand_label(x[1]) == lab for x in b.chh) < 2; pahli = plain((mp if is_lines(mp) else [mp])[0])[:34].rsplit(" ", 1)[0].strip(" ,।॥|")  # v70: एक ही नाम के कई छंद हों तो शीर्षक में पहली पंक्ति भी
                put(b.chh_url(n), f'{lab}{"" if ek else ": " + pahli} — {d["शीर्षक"]} | साहित्य', f'{d["शीर्षक"]}, {lab}: ' + " ".join(plain(l) for l in (mp if is_lines(mp) else [mp]))[:150],
                    inner, pg, back=b.base, h1=lab, sub=d["शीर्षक"],
                    ld=[{"@context": "https://schema.org", "@type": "Chapter", "name": f'{d["शीर्षक"]} — {lab}', "position": n, "inLanguage": "raj", "url": SITE_ + b.chh_url(n),
                         "isPartOf": {"@type": "Book", "name": d["शीर्षक"], "url": SITE_ + b.base}},
                        bc(("साहित्य", "/sahitya/"), (s.name, f"/sahitya/{s.id}/"), (d["शीर्षक"], b.base), (lab, b.chh_url(n)))])
            if AJ: (OUT / b.base.strip("/") / "arth.json").write_text(json.dumps(AJ, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    check(OUT, sants, checks)
    return urls


def strings(o, skip=("प्रकार", "id", "स्रोत", "कुल", "विषय_संत", "टेक", "रचना_प्रकार", "शैली", "ऑडियो", "साथ_पाठ")):
    if isinstance(o, str):
        yield o
    elif isinstance(o, list):
        for x in o:
            yield from strings(x, skip)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in skip:
                yield from strings(v, skip)


def check(OUT, sants, checks):
    """अक्षरशः जाँच: (1) हर पेज में उसके टुकड़े सही क्रम में, (2) किताब का हर टुकड़ा किसी पेज में."""
    bad = 0
    pages = {}
    for path, pg in checks:
        doc = (OUT / path.strip("/") / "index.html").read_text(encoding="utf-8")
        doc = re.sub(r'<span class="nb">(.*?)</span>', r"\1", doc)
        pages[path] = doc
        pos = 0
        for s in pg.expect:
            i = doc.find(e(s), pos)
            if i < 0:
                bad += 1
                print("  ✗ क्रम/पाठ नहीं मिला:", path, repr(s[:60]))
            else:
                pos = i + len(e(s))
    for s in sants:
        for b in s.books:
            mine = "".join(v for k, v in pages.items() if k.startswith(b.base))
            n = 0
            for t in strings(b.d):
                n += 1
                if e(t) not in mine:
                    bad += 1
                    print("  ✗ पाठ छूट गया:", b.id, repr(t[:60]))
            print(f"  ✓ {b.id}: {n} पाठ-टुकड़े, {len(b.chh)} छंद, {len(b.d['खंड'])} खंड")
    if bad:
        raise SystemExit(f"साहित्य जाँच फेल: {bad} गड़बड़ियाँ. build रोका गया.")
    leak = [p for p in OUT.rglob("*") if p.suffix.lower() in (".docx", ".doc", ".md") or (p.suffix.lower() == ".pdf" and "sahitya" in p.parts)]
    if leak:
        raise SystemExit(f"मूल प्रति public/ में आ गई: {leak}")
