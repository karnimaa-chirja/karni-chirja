"""साहित्य हिस्सा: data/sahitya/<संत>/<ग्रंथ>/<ग्रंथ>.json से public/sahitya/ बनाता है.

build.py इसे अपने आप चलाता है. नई किताब जोड़ने के लिए बस उसका फ़ोल्डर
data/sahitya/<संत-id>/<ग्रंथ-id>/ में डालें (देखें HANDOFF.md).

नियम: पाठ का एक भी अक्षर नहीं बदलता. build के अंत में check() हर JSON
टुकड़े को पेज में अक्षरशः और सही क्रम में ढूँढता है; न मिले तो build रुक जाता है.
docx / pdf / md कभी public/ में नहीं जाते.
"""
import html, json, re, shutil
from pathlib import Path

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


def type_count(b):
    """जैसे "32 सवैया · 16 सोरठा" — छंद-प्रकार के हिसाब से गिनती."""
    c = {}
    for _, x, _ in b.chh:
        c[x["प्रकार"]] = c.get(x["प्रकार"], 0) + 1
    return " · ".join(f"{v} {k}" for k, v in c.items()) or "छंद"


def is_chhand(x):
    return isinstance(x, dict) and "मूल_पाठ" in x


def plain(rr):
    return "".join(r["t"] for r in rr if not r.get("sup"))


class Book:
    def __init__(self, sant, folder, data):
        self.sant, self.folder, self.d = sant, folder, data
        self.id = folder.name
        self.base = f"/sahitya/{sant.id}/{self.id}/"
        self.chh = []      # (क्रम, छंद, खंड-क्रम)
        self.khand_of = {}
        self.prasang = {}  # छंद → उसके ऊपर वाले उप-भाग का शीर्षक (जैसे "2. कच्छावतार प्रसंग")
        for ki, k in enumerate(data["खंड"], 1):
            self._collect(k.get("सामग्री", []), ki)
        self.imgs = sorted(p for p in (folder / "images").glob("*") if p.suffix.lower() in IMG_EXT) if (folder / "images").is_dir() else []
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
            n = book.khand_of[id(x)]
            first = plain(x["मूल_पाठ"][0]) if is_lines(x["मूल_पाठ"]) else plain(x["मूल_पाठ"])
            h.append(f'<a class="crow" href="{book.chh_url(n)}"><span class="n">{x["संख्या"]}</span><span><span class="t">{e(chhand_label(x))}</span><span class="tags">{e(first)}</span></span></a>')
            continue
        t = x.get("प्रकार", "")
        if isinstance(x.get("सामग्री"), list) and "पाठ" not in x:  # अध्याय जैसा उप-भाग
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


CTL = '<div class="ctl noprint"><button id="sh" aria-label="भेजें">📤 भेजें</button></div>'


def toc_block(book, open_=False, here=None):
    ks = []
    for ki, k in enumerate(book.d["खंड"], 1):
        nums = [(n, c) for n, c, kk in book.chh if kk == ki]
        ks.append(f'<li><a href="{book.k_url(ki)}">{e(k["शीर्षक"])}</a>')
        if nums:
            ks.append('<div class="grid">' + "".join(
                f'<a href="{book.chh_url(n)}"{" class=on" if n == here else ""}>{c["संख्या"]}</a>' for n, c in nums) + "</div>")
        ks.append("</li>")
    return f'<details class="toc box"{" open" if open_ else ""}><summary>📖 विषय-सूची</summary><ol class="kl">{"".join(ks)}</ol></details>'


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
            self.books.append(Book(self, bf, json.load(open(j, encoding="utf-8"))))
        order = meta.get("क्रम")
        if order:
            self.books.sort(key=lambda b: order.index(b.id) if b.id in order else 999)
        self.name = meta.get("नाम") or (self.books[0].d.get("विषय_संत", [None])[0] if self.books else None) or self.id
        self.intro = meta.get("परिचय", "")


def build(ROOT, OUT, page, JAI, FOOT, img=lambda stem: None, SITE_=""):
    src = ROOT / "data/sahitya"
    if not src.is_dir():
        return []
    sants = [Sant(p) for p in sorted(src.iterdir()) if p.is_dir()]
    sants = [s for s in sants if s.books]
    urls, checks = [], []

    def put(path, title, desc, inner, pg=None, back="/sahitya/", h1="साहित्य", sub="", ld=None):
        body = (f'<header class="top"><a class="back" href="{back}" aria-label="पीछे">‹</a><div class="tt">{JAI}'
                f'<h1>{e(h1)}</h1>{f"<div class=hsub>{e(sub)}</div>" if sub else ""}</div>'
                '<div class="hz"><button class="fsm" aria-label="अक्षर छोटे">A−</button><button class="fsp" aria-label="अक्षर बड़े">A+</button></div></header>'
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
        return f'<img class="{cls}" src="{u}" alt="{e(sant.name)}" loading="lazy">' if u else f'<span class="{cls} pf">{e(sant.name.replace("महात्मा ", "")[0])}</span>'

    def cover(b, cls="cov"):
        u = img(f"granth/{b.id}")
        if u:
            return f'<img class="{cls}" src="{u}" alt="{e(b.d["शीर्षक"])}" loading="lazy">'
        return f'<span class="{cls} cf"><span>{e(b.d["शीर्षक"])}</span><small>{e(b.sant.name)}</small></span>'

    cards = []
    for s in sants:
        cards.append(f'<a class="sant" href="/sahitya/{s.id}/">{portrait(s, "sp")}<span class="sx"><b>{e(s.name)}</b>'
                     f'<small>{len(s.books)} ग्रंथ · {" · ".join(e(b.d["शीर्षक"]) for b in s.books)}</small><i>रचनाएँ देखें →</i></span></a>')
    total_ch = sum(len(b.chh) for s in sants for b in s.books)
    put("/sahitya/", "साहित्य — महात्मा ईसरदास जी और चारण कवियों के ग्रंथ | करणी माँ की चिरजाएँ", "चारण साहित्य: संत, ग्रंथ, छंद — मूल पाठ, व्याख्या और शब्दार्थ सहित।",
        f'<p class="intro">संतों और चारण कवियों के ग्रंथ, मूल पाठ, हिन्दी व्याख्या और शब्दार्थ के साथ। अभी {len(sants)} संत, '
        f'{sum(len(s.books) for s in sants)} ग्रंथ, {total_ch} छंद। आगे और ग्रंथ जुड़ते रहेंगे।</p>'
        f'<h2 class="sec">संत और कवि</h2><div class="sants">{"".join(cards)}</div>', back="/")

    for s in sants:
        own, about = [], []
        intros = []
        stem = s.name.replace("महात्मा ", "").replace(" जी", "").strip()
        for b in s.books:
            d = b.d
            by = d.get("रचयिता", "")
            mine = (not by) or stem in by
            card = (f'<a class="book" href="{b.base}">{cover(b)}<span class="bx"><b>{e(d["शीर्षक"])}</b><small>{e(d.get("उपशीर्षक", ""))}</small>'
                    + ("" if mine else f'<small class="by">रचयिता: {e(by)}</small>') +
                    f'<small>{e(type_count(b))} · {len(d["खंड"])} खंड</small><i>पढ़ें →</i></span></a>')
            (own if mine else about).append(card)
            LLMS.append((f'{d["शीर्षक"]} (' + (f"रचयिता: {by}; विषय: {s.name}" if not mine else f"रचयिता: {s.name}") + ")", b.base))
            for ki, k in enumerate(d["खंड"], 1):
                if "परिचय" in k["शीर्षक"]:
                    intros.append(f'<a class="crow" href="{b.k_url(ki)}"><span class="n">📖</span><span><span class="t">{e(k["शीर्षक"])}</span><span class="tags">{e(d["शीर्षक"])} से</span></span></a>')
        put(f"/sahitya/{s.id}/", f"{s.name} — रचनाएँ | साहित्य", f"{s.name}: रचनाएँ, ग्रंथ और परिचय — मूल पाठ और व्याख्या सहित।",
            crumbs((None, s.name)) +
            f'<div class="santhero">{portrait(s, "sp big")}<div><h2>{e(s.name)}</h2>' + (f"<p>{e(s.intro)}</p>" if s.intro else "") +
            f'<small>{len(s.books)} ग्रंथ</small></div></div>' +
            (f'<h2 class="sec">रचनाएँ</h2><div class="books">{"".join(own)}</div>' if own else f'<h2 class="sec">रचनाएँ</h2><p class="intro">{e(s.name)} की अपनी रचनाएँ जल्दी जुड़ेंगी।</p>') +
            (f'<h2 class="sec">इनके बारे में ग्रंथ</h2><div class="books">{"".join(about)}</div>' if about else "") +
            (f'<h2 class="sec">परिचय</h2><div class="box">{"".join(intros)}</div>' if intros else ""),
            h1=s.name)

        for b in s.books:
            d = b.d
            # ग्रंथ पेज
            pg = Page()
            head = f'<h2>{pg.txt(d["शीर्षक"])}</h2>' + (f'<p class="sub">{pg.txt(d["उपशीर्षक"])}</p>' if d.get("उपशीर्षक") else "")
            info = []
            for key in ("रचयिता", "संपादक", "छंद"):
                if d.get(key):
                    info.append(f"<div><b>{key}:</b> {pg.txt(d[key])}</div>")
            if d.get("भाषा"):
                info.append("<div><b>भाषा:</b> " + ", ".join(pg.txt(x) for x in d["भाषा"]) + "</div>")
            start = f'<a class="btn go" href="{b.chh_url(1)}">पढ़ना शुरू करें →</a>' if b.chh else ""
            inner = (crumbs((f"/sahitya/{s.id}/", s.name), (None, d["शीर्षक"])) +
                     f'<div class="box binfo"><div class="bhead">{cover(b, "cov sm")}<div>{head}</div></div>' +
                     "".join(info) + start + "</div>" + toc_block(b, open_=True))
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

            # पढ़ने का क्रम (flow.json): खंड, फिर उसके छंद
            K = d["खंड"]
            order = []
            for ki_, k_ in enumerate(K, 1):
                order.append({"u": b.k_url(ki_), "t": k_["शीर्षक"]})
                order += [{"u": b.chh_url(n_), "t": chhand_label(c_)} for n_, c_, kk in b.chh if kk == ki_]
            (OUT / b.base.strip("/")).mkdir(parents=True, exist_ok=True)
            (OUT / b.base.strip("/") / "flow.json").write_text(json.dumps({"book": d["शीर्षक"], "items": order}, ensure_ascii=False), encoding="utf-8")
            FLOW = lambda u: f'<div class="sflow" data-flow="{b.base}flow.json" data-cur="{u}">'
            # खंड पेज
            b.img_i = 0
            for ki, k in enumerate(K, 1):
                pg = Page()
                body = f'<h2 class="kh">{pg.txt(k["शीर्षक"])}</h2>' + render_items(pg, b, k.get("सामग्री", []))
                nav = ((f'<a href="{b.k_url(ki-1)}">← पिछला</a>' if ki > 1 else "") + f'<a href="{b.base}">सूची</a>' +
                       (f'<a href="{b.k_url(ki+1)}">अगला →</a>' if ki < len(K) else ""))
                inner = (crumbs((f"/sahitya/{s.id}/", s.name), (b.base, d["शीर्षक"]), (None, k["शीर्षक"])) + toc_block(b) + CTL +
                         FLOW(b.k_url(ki)) + f'<article class="sbody">{body}</article></div><div class="nav">{nav}</div>')
                put(b.k_url(ki), f'{k["शीर्षक"]} — {d["शीर्षक"]} | साहित्य', f'{d["शीर्षक"]}: {k["शीर्षक"]}', inner, pg,
                    back=b.base, h1=k["शीर्षक"], sub=d["शीर्षक"])

            # छंद पेज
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
                mool = "".join(f'<div class="ln"><span>{runs(pg, l, sup_href)}</span></div>' for l in mp) if is_lines(mp) else f'<div class="ln"><span>{runs(pg, mp, sup_href)}</span></div>'
                vy = c.get("व्याख्या") or []
                vyh = f'<div class="h">{pg.txt(c["व्याख्या_शीर्षक"])}</div>' if c.get("व्याख्या_शीर्षक") else ""
                vyb = "".join(f'<p class="tx">{runs(pg, p if isinstance(p, list) else [p])}</p>' for p in vy)
                shb = ("<div class=\"st sha\"><div class=\"h\">शब्दार्थ</div>" + "".join(f'<div class="tx" id="w{n}-{i}">{pg.txt(w)}</div>' for i, w in enumerate(sha, 1)) + "</div>") if sha else ""
                extra = render_items(pg, b, c.get("सामग्री", []))
                prev = f'<a href="{b.chh_url(n-1)}">← {e(chhand_label(b.chh[n-2][1]))}</a>' if n > 1 else f'<a href="{b.k_url(ki)}">← {e(K[ki-1]["शीर्षक"])}</a>'
                nxt = f'<a href="{b.chh_url(n+1)}">{e(chhand_label(b.chh[n][1]))} →</a>' if n < len(b.chh) else f'<a href="{b.base}">सूची →</a>'
                inner = (crumbs((f"/sahitya/{s.id}/", s.name), (b.base, d["शीर्षक"]), (b.k_url(ki), K[ki-1]["शीर्षक"]), (None, lab)) +
                         toc_block(b, here=n) + CTL + FLOW(b.chh_url(n)) +
                         f'<article>{prs}<div class="ahead"><span class="n">{c["संख्या"]}</span><div class="at"><h2 class="ctitle">{e(lab)}</h2></div></div>'
                         f'<div class="st mool lyr">{mool}</div>' +
                         (f'<div class="st vy">{vyh}{vyb}</div>' if vyh or vyb else "") + shb + extra +
                         f'</article></div><div class="nav">{prev}<a href="{b.base}">सूची</a>{nxt}</div>')
                put(b.chh_url(n), f'{lab} — {d["शीर्षक"]} | साहित्य', f'{d["शीर्षक"]}, {lab}: ' + " ".join(plain(l) for l in (mp if is_lines(mp) else [mp]))[:150],
                    inner, pg, back=b.base, h1=lab, sub=d["शीर्षक"],
                    ld=[{"@context": "https://schema.org", "@type": "Chapter", "name": f'{d["शीर्षक"]} — {lab}', "position": n, "inLanguage": "raj", "url": SITE_ + b.chh_url(n),
                         "isPartOf": {"@type": "Book", "name": d["शीर्षक"], "url": SITE_ + b.base}},
                        bc(("साहित्य", "/sahitya/"), (s.name, f"/sahitya/{s.id}/"), (d["शीर्षक"], b.base), (lab, b.chh_url(n)))])

    check(OUT, sants, checks)
    return urls


def strings(o, skip=("प्रकार", "id")):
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
