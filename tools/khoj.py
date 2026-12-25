"""v73 — पूरे पाठ की खोज और "बिना नेट" वाले बंडल (build.py के अंत में चलता है).

khoj(): हर रचना, लेख और अर्थ का हर शब्द → किस पेज पर है. टुकड़े /khoj/<दो अक्षर>.json में, ताकि खोजने पर सिर्फ़ ज़रूरत का टुकड़ा आए.
        शब्द की चाबी वही जो src/app.js के rk() की है (हिंदी, गुजराती, English एक रूप में); check_site.py दोनों को मिलाता है.
pothi(): (v74) लंबी सूची की खोज टुकड़ों में: /vid/ = हर वीडियो का नाम, /chh/ = पुराने कवियों का हर छंद. app.js Pothi() पढ़ता है.
pack(): पेजों का पाठ gzip बंडलों में, /pack/<नाम>.bin (नाम = अंदर की चीज़ का hash, इसलिए बदले तो ही दोबारा आए) और /pack/suchi.json.
        फ़ोन में रखने का काम app.js (saveOffline), बिना नेट पेज बनाने का काम sw.js (packPage)."""
import gzip, hashlib, html, json, re, unicodedata
from collections import defaultdict

RK = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसह", "kkggnccjjnttddnttddnppbbmyrllvsssh"))
RK.update({"इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ए": "e", "ऐ": "i", "ओ": "o", "औ": "u", "ऋ": "ri", "ऑ": "o", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "े": "e", "ै": "i", "ो": "o", "ौ": "u", "ृ": "ri", "ॉ": "o", "ं": "n"})


def rk2(o): return re.sub(r"y$", "i", re.sub(r"n(?=[pb])", "m", re.sub(r"([a-z])\1+", r"\1", o)))


def rkD(w):
    """देवनागरी शब्द → एक या दो चाबियाँ (ड़ = d या r)"""
    o = o2 = ""
    for i, c in enumerate(w):
        k = RK.get(c, c if c in "0123456789" else ""); o += k
        o2 += "r" if c in "डढ" and w[i + 1:i + 2] == "़" else k
    o, o2 = rk2(o), rk2(o2); return (o,) if o == o2 else (o, o2)


def rkL(w):
    w = re.sub(r"ch+", "\1", w).replace("c", "k").replace("\1", "c").replace("sh", "s").replace("ph", "p"); w = re.sub(r"([kgjtdb])h", r"\1", w)
    for a, b in (("w", "v"), ("f", "p"), ("z", "j"), ("q", "k"), ("x", "ks")): w = w.replace(a, b)
    w = re.sub(r"ee|ii", "i", w); w = re.sub(r"oo|uu|ou|au", "u", w); return (rk2(w.replace("ai", "i").replace("ei", "e").replace("a", "")),)


_GU = {c: c - 0x180 for c in range(0x0a80, 0x0b00)}; _DG = {c: c - 0x936 for c in range(0x0966, 0x0970)}
def shabd(s):
    """पाठ → शब्दों की चाबियाँ (app.js rk जैसी)"""
    s = unicodedata.normalize("NFD", s.lower()).translate(_GU).translate(_DG).replace("ज\u094dञ", "गय"); s = re.sub(r"\u0902(?![\u0900-\u097f])", "", s)
    s = re.sub(r"([a-z])(?=[\u0900-\u0963\u0970-\u097f])|([\u0900-\u0963\u0970-\u097f])(?=[a-z])", lambda m: m[0] + " ", s)  # "liveआरती" = दो शब्द
    for w in re.sub(r"[^\u0900-\u0963\u0970-\u097fa-z0-9]+", " ", s).split():
        yield from (k for k in (rkL(w) if re.search("[a-z]", w) else rkD(w)) if k.isascii())  # अजीब मिले-जुले अक्षर वाले शब्द छोड़े


def _b36(n):
    s = ""
    while True:
        n, r = divmod(n, 36); s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not n: return s


def khoj(OUT, L):
    """L: [(पता, शीर्षक, कवि, पाठ)]"""
    d = OUT / "khoj"; d.mkdir(exist_ok=True); W = defaultdict(list); memo = {}
    for i, (_, _, _, t) in enumerate(L):
        for k in sorted({k for k in shabd(t) if len(k) > 1}): W[k].append(i)
    S = defaultdict(dict)
    for k, v in W.items():
        if len(v) > .45 * len(L) and len(k) < 3: continue  # "है", "रा" जैसे शब्द, जो हर जगह हैं
        o = []; p = 0
        for x in v: o.append(_b36(x - p)); p = x
        S[k[:2]][k] = ".".join(o)
    for a, m in S.items(): (d / f"{a}.json").write_text(json.dumps(dict(sorted(m.items())), separators=(",", ":")), encoding="utf-8")
    (d / "p.json").write_text(json.dumps([[u, t, k] for u, t, k, _ in L], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = sum(f.stat().st_size for f in d.glob("*")); print(f"  🔎 पूरे पाठ की खोज: {len(L)} पेज, {len(W):,} शब्द, {len(S)} टुकड़े, {n // 1024} KB")


def _ant(v):
    o, p = [], 0
    for x in v: o.append(_b36(x - p)); p = x
    return ".".join(o)


def pothi(OUT, nm, rows, paath, N=40):
    """rows = दिखाने लायक पंक्तियाँ (सबसे काम की पहले), paath = हर पंक्ति का वह पाठ जिसमें खोजना है.
    /<nm>/<दो अक्षर>.json: {चाबी: "पंक्ति-नंबर"} · /<nm>/t<n>.json: N पंक्तियों की एक पोथी. खोज में एक-दो टुकड़े और कुछ पोथियाँ ही उतरती हैं."""
    d = OUT / nm; d.mkdir(exist_ok=True); W, S = defaultdict(list), defaultdict(dict)
    for i, t in enumerate(paath):
        for k in sorted({k for k in shabd(t) if len(k) > 1}): W[k].append(i)
    for k, v in W.items():
        if len(k) < 3 and len(v) > .2 * len(rows): continue  # "री", "है" जैसे शब्द
        S[k[:2]][k] = _ant(v)
    for a, m in S.items(): (d / f"{a}.json").write_text(json.dumps(dict(sorted(m.items())), separators=(",", ":")), encoding="utf-8")
    for i in range(0, len(rows), N): (d / f"t{i // N}.json").write_text(json.dumps(rows[i:i + N], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    n = sum(f.stat().st_size for f in d.glob("*")); print(f"  🔎 /{nm}/: {len(rows):,} पंक्तियाँ, {len(W):,} शब्द, {len(S)} टुकड़े, {n // 1024} KB")


SHURU, ANT = '<div id="app">', '<nav class="tabbar'
def pack(OUT, KHAND, jsons, bada=900_000):
    """KHAND: [(हिस्से का नाम, [पते])]; jsons: साथ में रखी जाने वाली खोज की फ़ाइलें"""
    d = OUT / "pack"; d.mkdir(exist_ok=True); P, seen = [], set()
    def likho(rows):
        b = gzip.compress(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0); f = hashlib.sha1(b).hexdigest()[:12] + ".bin"; (d / f).write_bytes(b)
        P.append([f, len(b), [r[0] for r in rows]])
    for nm, L in KHAND:
        rows, n = [], 0
        for u in L:
            if u in seen: continue
            seen.add(u); h = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"); i = h.index(SHURU) + len(SHURU); j = h.rindex(ANT); b = h[i:j]; b = b[:b.rindex("</div>")]
            t = html.unescape(re.search(r"<title>(.*?)</title>", h)[1]); rows.append([u, t, b]); n += len(b.encode())
            if n > bada: likho(rows); rows, n = [], 0
        if rows: likho(rows)
    rows, n = [], 0
    for f in jsons:
        s = f.read_text(encoding="utf-8"); rows.append(["/" + f.relative_to(OUT).as_posix(), "", s]); n += len(s.encode())
        if n > bada: likho(rows); rows, n = [], 0
    if rows: likho(rows)
    v = hashlib.sha1("".join(p[0] for p in P).encode()).hexdigest()[:10]; kul = sum(p[1] for p in P)
    (d / "suchi.json").write_text(json.dumps({"v": v, "b": kul, "p": P}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"  📦 फ़ोन में रखने के बंडल: {len(P)} फ़ाइलें, {len(seen)} पेज, {kul / 1e6:.1f} MB"); return v, kul
