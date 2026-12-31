"""Build public/ from data/chirja.json.  Usage: python3 tools/build.py [SITE_URL]"""
import collections, hashlib, html, json, math, os, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
SITE = (sys.argv[1] if len(sys.argv) > 1 else "https://karni-chirja.web.app").rstrip("/")
OUT = ROOT / "public"
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
# v21: हर चिरजा/भजन की एक ही "मुख्य माँ" — टेर में जो माँ सबसे पहले आए (करणी माँ की चिरजा में "देवल" = माँ की माता, तो करणी)
import re as _re0, unicodedata as _uc0
from maa import PAKKI, PRIM, SHABD, WARTA, prim_of  # v70: माँ की पहचान एक जगह (tools/maa.py)
for c in D:
    c["tags_all"] = c["tags"]
    if c.get("पुस्तक"): continue  # पढ़कर लिखी माँ
    p_ = None if c["n"] in PAKKI else prim_of(c["t"])
    c["tags"] = [p_[0] if p_ else c["tags"][0]]
# v52: पुस्तक का पाठ मुख्य, पहले वाला पाठ दूसरे रूप में (data/pustak/roop.json; chirja.json नहीं बदलती)
_PU = ROOT / "data/pustak"
def _pj(f, d): return json.loads((_PU / f).read_text(encoding="utf-8")) if (_PU / f).exists() else d
ROOP, SLS, CHARIT = _pj("roop.json", {"पाठ": {}, "जुड़वाँ": {}}), _pj("shakti-leela-sagar.json", []), _pj("charitra.json", {})
SLSU = "/sahitya/sohandan-ji/shakti-leela-sagar/"
SHREY, KRN, KRNU = _pj("shrey.json", {}), _pj("karnindra.json", {}).get("सूची", []), "/chirja/karnindra-kala-prakash/"  # v154: छपी पुस्तक से पक्का हुआ रचयिता
_SN = {x["n"]: x["साइट"] for x in SLS}
def slsu(n): return f"/c/{_SN[n]}/"
for c in D:
    _r = ROOP["पाठ"].get(str(c["n"]))
    if _r: c["purana"], c["s"], c["पुस्तक"], c["कवि"] = c["s"], _r["s"], ["शक्ति लीला सागर", _r["पुस्तक"]], _r["कवि"]
NAME = "करणी माँ की चिरजाएँ"
CREDIT = "संकलन एवं सेवा: विक्रम चारण, बाड़मेर (राजस्थान)"

try:  # v40: weasyprint न हो तो पहले से बने PDF वैसे ही रखो (BINA_PDF=1: जल्दी वाला build, पुराने PDF)
    if os.environ.get("BINA_PDF"): raise ImportError
    from weasyprint import HTML, CSS
except ImportError:
    import subprocess as _sp0
    HTML = CSS = None
    _chg = _sp0.run(["git", "status", "--porcelain", "--", "data/chirja.json", "data/chirja-layout.json", "data/sahitya"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if _chg:
        raise SystemExit("weasyprint नहीं है और पाठ-डेटा बदला है — पुराने PDF गलत हो जाएँगे:\n" + _chg)
_OLDPDF = {} if HTML else {p_.relative_to(OUT).as_posix(): p_.read_bytes() for p_ in OUT.rglob("*.pdf")}
_poster = (OUT / "poster.pdf").read_bytes() if (OUT / "poster.pdf").exists() else None  # poster.py से बना, मिटना नहीं चाहिए
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "fonts").mkdir(parents=True)
for f in ("yatra.woff2", "rozha.woff2", "tiro.woff2", "mogra.woff2", "rasa.woff2"):  # बाकी चार सिर्फ़ शेयर की फ़ोटो में, माँगने पर (v181)
    shutil.copy(ROOT / "fonts" / f, OUT / "fonts" / f)
from PIL import Image
import gujarati, mandana, chitra  # v69: गेरू-मांडणा और हाथ से चुनी तस्वीरें
import ui  # v43: चिह्न (sprite), emoji→चिह्न, हल्की फ़ाइलें
shutil.copy(ROOT / "src/vendor/qr.js", OUT / "qr.js")
shutil.copy(ROOT / "src/vendor/fb.js", OUT / "fb.js")  # v35 खाते: Firebase auth+firestore (ज़रूरत पर ही लोड)  # QR बनाने के लिए (शेयर-पत्र खुलने पर ही लोड)
# v43: data का अलग संस्करण — नया वीडियो/पाठ जुड़ते ही सबको ताज़ी सूची मिले (पहले 24 घंटे तक पुरानी रह सकती थी)
DATA_V = hashlib.sha1(b"".join(f.read_bytes() for f in sorted([ROOT / "data/chirja.json", ROOT / "data/chirja-layout.json", ROOT / "data/bhajan.json", *(ROOT / "data/kosh").glob("*.json"), *(ROOT / "data/sahitya").rglob("*.json"), *(ROOT / "tools").glob("*.py")]) if f.exists())).hexdigest()[:8]
# पंक्ति अंदर खिसकी है या नहीं (मूल docx के हिसाब से) — पाठ नहीं बदलता, सिर्फ़ सजावट
LAYOUT = json.load(open(ROOT / "data/chirja-layout.json", encoding="utf-8")) if (ROOT / "data/chirja-layout.json").exists() else {}
LAYOUT = {k: v for k, v in LAYOUT.items() if k not in ROOP["पाठ"]}
import re as _re54
_NB = _re54.compile(r'(<div class="ln[^>]*><span>)([^<\n]*?)([^\s<]{0,16}\s?[॥।|]+\s*(?:[०-९\d]+|टेर|टरे)\s*[॥।|]+)(\s*)</span>')
def roop_html(c): return _NB.sub(r'\1\2<span class="nb">\3</span>\4</span>', _roop(c))
def _roop(c):
    """पाठ के नीचे: स्रोत, दूसरा रूप, जुड़वाँ चिरजा — app.js यही HTML data.json (rh) से लेता है"""
    e, h, tw = html.escape, "", ROOP["जुड़वाँ"].get(str(c["n"]))
    if c.get("पुस्तक"): h += f'<p class="psrc">कवि: {e(c["कवि"])} · पुस्तक: <a href="{SLSU}#ch{c["पुस्तक"][1]}">{e(c["पुस्तक"][0])}, चिरजा {c["पुस्तक"][1]}</a></p>'
    if sr := SHREY.get(str(c["n"])):
        ln = lambda x: f'<a href="{sr["पता"]}">{e(x)}</a>' if sr.get("पता") else e(x)  # v177: पुस्तक न हो तो कवि के नाम पर ही उसके पेज का लिंक
        h += f'<p class="psrc">कवि: {e(sr["कवि"])} · पुस्तक: {ln(sr["पुस्तक"])}, {e(sr["बात"])}</p>' if sr.get("पुस्तक") else f'<p class="psrc">{"रचयिता के बारे में एक और बात" if c.get("पुस्तक") else "कवि"}: {ln(sr["कवि"])} · {e(sr["बात"])}</p>'
    if c.get("purana"):
        h += ('<details class="roop"><summary>दूसरा रूप — पहले वाला पाठ</summary><div class="paper">'
              + "".join(f'<div class="st{" tek" if s["k"] == "टेर" else ""}">' + "".join(f'<div class="ln"><span>{e(l)}</span></div>' for l in s["l"]) + '</div>' for s in c["purana"]) + '</div></details>')
    if tw: h += f'<p class="psrc">यही चिरजा थोड़े अलग रूप में: <a href="/c/{tw}/">चिरजा {tw} ›</a></p>'
    return h
def ytcard(v, k, name, up, title, n, label=None, start=0, sy=False):
    return (f'<button class="yt bj" type="button" data-v="{v}" data-n="{n}" data-k="{k}" data-a="{e(name)}" data-t="{e(title)}"' + (f' data-s="{start}"' if start else "") + f' aria-label="{e(name)} की आवाज़ में सुनें">'
            f'<img src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><span class="pl">▶</span>' + ('<i class="syb">★</i>' if sy else "") +
            f'<b>{e(label or name)}</b><small>{e(up)}</small></button>')
def vfmt(n):
    """6,00,088 → "6 लाख", 45,300 → "45 हज़ार", 1,08,67,799 → "1.1 करोड़" — app.js vfmt() जैसा"""
    if n >= 10000000: return f"{n / 10000000:.1f}".rstrip("0").rstrip(".") + " करोड़"
    if n >= 100000: return f"{n / 100000:.1f}".rstrip("0").rstrip(".") + " लाख"
    if n >= 1000: return f"{n // 1000} हज़ार"
    return str(n)
def cth(n, r=None, sp=None):
    """v69 चिरजा की छोटी तस्वीर: दबाओ तो बजे — ★ हो तो साथ-साथ पाठ, वरना नीचे छोटा वीडियो। app.js के cth() से अक्षरशः एक जैसा"""
    im = lambda v: f'<img src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><i class="pb">{ui.ic("play")}</i>'
    if r is None and sp is None and n in SPV: sp = SPV[n][0]
    if sp: return f'<button class="cth sp noprint" type="button" data-sp="{n}" data-v="{sp[0]}" data-k="{sp[1]}" data-a="{e(sp[2])}" aria-label="चिरजा {n} सुनें, पंक्ति साथ चलेगी">{im(sp[0])}</button>'
    r = r or (YV.get(n) or [None])[0]
    if not r: return ""
    return f'<button class="yt bj cth noprint" type="button" data-v="{r[0]}" data-n="{n}" data-k="{r[1]}" data-a="{e(r[2])}" data-t="{e(r[4])}"' + (f' data-s="{r[7]}"' if r[7] else "") + f' aria-label="चिरजा {n} सुनें">{im(r[0])}</button>'
def crow(c, x="", r=None, go="", sp=None, aur=""):
    """चिरजा की एक पंक्ति: नंबर, टेर, छोटी बात (x), तस्वीर — हर सूची में यही"""
    n = c["n"]
    return f'<li class="cr"><a href="/c/{n}/"{go}><span class="n">{n}</span><span><span class="t">{e(c["t"])}</span>' + (f'<span class="tags">{x}</span>' if x else "") + f'</span></a>{cth(n, r, sp)}{aur}</li>'
def dukan(t, rows, n0, x="चिरजाएँ"):
    """लंबी सूची: पहली n0 पंक्तियाँ सामने, बाकी एक टैप पर"""
    return f'<div class="box kbx"><ul class="list">{"".join(rows[:n0])}</ul>' + (f'<details class="kdx"><summary>बाकी {len(rows) - n0} {x}</summary><ul class="list">{"".join(rows[n0:])}</ul></details>' if len(rows) > n0 else "") + '</div>'
def shrota(L):
    """सुने जाने की छोटी बात: सबसे ज़्यादा सुनी रिकॉर्डिंग"""
    v_ = max((r[5] or 0 for _, r in L), default=0)
    return f"{vfmt(v_)} बार सुनी" if v_ >= 1000 else ""
def vtile(b_, r_, lab, x=""):
    """वीडियो का सादा कार्ड (पट्टियों में)"""
    return ytcard(r_[0], r_[1], r_[2], x or (f"{vfmt(r_[5])} बार सुना गया" if r_[5] else r_[3]), r_[4], b_.get("चिरजा", ""), lab, r_[7])
def nvid(n): return f'{len(YV[n])} वीडियो' if n in YV else ""
def hot_html():
    """🔥 सच में सबसे ज़्यादा सुनी गई: हर चिरजा का सबसे ज़्यादा देखा गया वीडियो (शायद वाले नहीं), फिर उन्हीं में ऊपर से 8"""
    best = []
    for n, l in YV.items():
        ok = [r for r in l if r[5] and r[6] != "अन्य"]  # शायद/गैर-चारण नहीं (विक्रम जी का अंतिम निर्णय)
        if ok:
            r = max(ok, key=lambda r: r[5]); best.append((r[5], n, r))
    seen_v, b2 = set(), []
    for x in sorted(best, reverse=True):
        if x[2][0] not in seen_v:  # एक ही संग्रह-वीडियो कई चिरजाओं में न दोहराए
            seen_v.add(x[2][0]); b2.append(x)
    best = b2[:36]
    if not best:
        return ""
    cards = "".join(f'<div class="kc tkc"><i class="tkn" aria-hidden="true">{i}</i>{ytcard(r[0], r[1], r[2], f"▶ {vfmt(r[5])} बार सुना गया", r[4], n, f"चिरजा {n} · {r[2]}", r[7])}<a class="kread" href="/c/{n}/">{e(next(c["t"] for c in D if c["n"] == n))}\u00a0›</a></div>' for i, (v_, n, r) in enumerate(best, 1))
    return (f'<section id="trend"><div class="sech"><h2>टॉप ट्रेंडिंग</h2><a href="/special/">★ साथ गाएँ ›</a></div><div class="chn" role="tablist"><button type="button" role="tab" data-chn="sune" aria-selected="true">सबसे ज़्यादा सुनी गई</button><button type="button" role="tab" data-chn="pasand" aria-selected="false" hidden>♥ लोगों की पसंद</button></div>'
            f'<div data-chp="sune"><div class="bjr hot chal">{cards}</div></div><div data-chp="pasand" hidden></div></section>')
# 🎵 भजन: data/bhajan.json — हर चिरजा के साथ कलाकारों के YouTube भजन
import re as _re
BHJ = json.load(open(ROOT / "data/bhajan.json", encoding="utf-8")) if (ROOT / "data/bhajan.json").exists() else {"कलाकार": {}, "भजन": []}
KAL = BHJ["कलाकार"]
sys.path.insert(0, str(ROOT / "tools"))
import naam  # v43: दिखाने के लिए साफ़ नाम (data/ नहीं बदलता)
import band  # v76: जो वीडियो साइट के अंदर नहीं चलते, वे कहीं नहीं (data/ नहीं बदलता)
_kp = {_b["कलाकार"] for _b in BHJ["भजन"]}; BHJ["भजन"] = [_b for _b in BHJ["भजन"] if _b["यूट्यूब"][-11:] not in band.BAND]; KHALI = sorted(_kp - {_b["कलाकार"] for _b in BHJ["भजन"]})  # KHALI: जिन कलाकारों का एक भी वीडियो नहीं बचा; उनका पुराना पता सब कलाकारों पर
for _v in KAL.values():
    _v["नाम"] = naam.gayak(_v["नाम"], _v.get("समूह") == "चैनल")
def _ytid(x):
    m = _re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", x) or _re.fullmatch(r"[\w-]{11}", x.strip())
    return m.group(1) if m and m.groups() else (m.group(0) if m else None)
def _rank(b):
    """v23.1 — ⭐ (नारायणदान जी, रतनदान जी, गोविंददान जी) → अपने चारण कलाकार → चैनल → दूसरे; "शायद" वाले हमेशा बाद में; बराबरी में ज़्यादा सुने गए पहले"""
    k = KAL[b["कलाकार"]]
    grp = {"चारण": 0, "चैनल": 1}.get(k.get("समूह", "चारण"), 2)
    return (1 if b.get("शायद") else 0, 0 if (b.get("⭐") or k.get("⭐")) else 1, grp, -int(b.get("views") or 0), -int(b.get("likes") or 0))
YV, ALLB = {}, []
for _b in sorted(BHJ["भजन"], key=_rank):
    _v = _ytid(_b["यूट्यूब"]); _k = _b["कलाकार"]
    assert _v and _k in KAL, f"भजन में गलती: {_b}"
    _row = [_v, _k, KAL[_k]["नाम"], KAL[_k].get("उपाधि", ""), _b.get("शीर्षक", ""), int(_b.get("views") or 0),
            "अन्य" if (KAL[_k].get("समूह") == "अन्य" or _b.get("शायद")) else "", int(_b.get("शुरू") or 0)]
    ALLB.append((_b, _row))
    if _b.get("चिरजा"):
        YV.setdefault(_b["चिरजा"], []).append(_row)
# v40.1: चिरजा-पट्टी का क्रम — ज़्यादा व्यू पहले; व्यू 0 हों तो कलाकार की कुल लोकप्रियता; "शायद" सबसे बाद
_AV = collections.Counter()
for _b, _r in ALLB: _AV[_b["कलाकार"]] += _r[5]
_SH = {(_ytid(_b["यूट्यूब"]), _b.get("चिरजा")) for _b, _ in ALLB if _b.get("शायद")}
# v42.2 (विक्रम जी, 22-12-2026): पट्टी का क्रम — ⭐ तीन भजन-सम्राट → चारण कलाकार → चैनल → दूसरे; हर समूह में ज़्यादा व्यू पहले; "शायद" सबसे बाद
def _grp(k): return 0 if KAL[k].get("⭐") else {"चारण": 1, "चैनल": 2}.get(KAL[k].get("समूह", "चारण"), 3)
def _vord(n): return lambda r: ((r[0], n) in _SH, _grp(r[1]), -r[5], -_AV[r[1]])
# v42.3: 65 में तीन जोड़ियाँ एक ही रचना के दो पाठ-रूप हैं — पाठ/नंबर जैसे हैं वैसे, पर वीडियो दोनों पेजों पर
for _a, _z in ((12, 51), (20, 41), (44, 56)):
    _m = {}
    for _n in (_a, _z):
        for r in YV.get(_n, []):
            _sh = (r[0], _n) in _SH
            if r[0] not in _m or (_m[r[0]][1] and not _sh): _m[r[0]] = (r, _sh)
    for _n in (_a, _z):
        YV[_n] = [r for r, _ in _m.values()]
        for r, _sh in _m.values(): (_SH.add if _sh else _SH.discard)((r[0], _n))
for _n, _L in YV.items():
    _L.sort(key=_vord(_n))
# v65/v67: ★ स्पेशल — चिरजा का साथ-साथ पाठ: वीडियो में हर पंक्ति का समय (tools/chirja_samay.py milao); पाठ का ढाँचा बदला हो तो नहीं
SPK = ["narayandan", "govinddan", "kalyansinghpalawat", "ratandan"]  # विक्रम जी का क्रम; फिर ज़्यादा सुने हुए
SPV = {}
SY, _syf = {}, ROOT / "data/chirja-samay/samay.json"
_syd = json.load(open(_syf, encoding="utf-8")) if _syf.exists() else {}
_sydur = {x["यूट्यूब"][-11:]: sum(int(float(t_ or 0)) * 60 ** i_ for i_, t_ in enumerate(reversed(str(x.get("अवधि") or 0).split(":")))) for x in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"] if x["यूट्यूब"][-11:] in _syd}
shutil.rmtree(OUT / "samay/c", ignore_errors=True); (OUT / "samay/c").mkdir(parents=True)
for c in D:
    _m = [r for r in YV.get(c["n"], []) if _syd.get(r[0], {}).get("n") == c["n"] and _syd[r[0]]["p"] == ",".join(str(len(x["l"])) for x in c["s"])]
    _m.sort(key=lambda r: (SPK.index(r[1]) if r[1] in SPK else 9, -(r[5] or 0)))
    _m = [r for r in _m if r[1] in SPK or (r[5] or 0) >= 10000] or [r for r in _m if (r[5] or 0) >= 1000][:1]
    if _m:
        _js = json.dumps([[r[0], r[2], _sydur[r[0]], [[t_[0], *map(int, t_[1].split("-")), t_[2]] for t_ in _syd[r[0]]["T"]]] for r in _m], ensure_ascii=False, separators=(",", ":")); (OUT / f"samay/c/{c['n']}.json").write_text(_js, encoding="utf-8")
        SPV[c["n"]] = [(r[0], r[1], r[2], _sydur[r[0]], r[5] or 0, _syd[r[0]]["T"]) for r in _m]
        SY[c["n"]] = {"h": hashlib.md5(_js.encode()).hexdigest()[:8], "v": [[r[0], r[2], r[1]] for r in _m]}
SPG = [f"/sahitya/isardas-ji/{x}/" for x in ("hariras", "deviyaan")]
_h = lambda f_: ",".join([f_(f"/c/{n}/") for n in SY] + [f_(u) for u in SPG])
SPCSS = (_h(lambda u: f'a[href="{u}"]>.n') + "," + ",".join(f'article[data-n="{n}"]>.ahead>.n' for n in SY) + "{background:var(--sp)!important;color:#fff!important;position:relative}"
         + _h(lambda u: f'a[href="{u}"]>.n::after') + "," + ",".join(f'article[data-n="{n}"]>.ahead>.n::after' for n in SY) + '{content:"★";position:absolute;right:-5px;top:-7px;font-size:15px;line-height:1;color:#FFCF3F;-webkit-text-stroke:.6px #5B2391}')
def gk(k, v, cls="kav"):
    """गायक की गोल तस्वीर, इसी वीडियो से (चुने हुए चेहरे chitra.KAL में) — app.js kav() जैसी"""
    return chitra.kata(chitra.KAL[k], cls) if k in chitra.KAL else f'<img class="{cls}" src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" decoding="async">'
def spx(n):
    """★ चिरजा के सबसे ऊपर बैंगनी खाना: गायक के साथ गाएँ — app.js के spx() से अक्षरशः एक जैसा"""
    if n not in SY: return ""
    V = SY[n]["v"]; o, d_ = [], {V[0][2]}
    for v, a, k in V[1:]:
        if k not in d_ and len(o) < 4: d_.add(k); o.append(f'<button class="spv" type="button" data-v="{v}">{gk(k, v)}{e(a)}</button>')
    return (f'<div class="spx noprint"><button class="spb" type="button" data-v="{V[0][0]}">{gk(V[0][2], V[0][0])}<span><b>★ साथ गाएँ</b><small>{e(V[0][1])}</small></span><i class="pb">{ui.ic("play")}</i></button>'
            + (f'<div class="spvs">{"".join(o)}</div>' if o else "") + '<p>किसी भी पंक्ति को दबाइए, वहीं से बजेगी</p></div>')
def _spkram():
    """★ का क्रम: चारों भजन-सम्राट बारी-बारी (हर एक में ज़्यादा सुनी पहले), फिर बाकी ज़्यादा सुनी"""
    G = collections.defaultdict(list)
    for n in sorted(SPV, key=lambda n: -SPV[n][0][4]): G[SPV[n][0][1] if SPV[n][0][1] in SPK else ""].append(n)
    out = []
    while any(G[k] for k in SPK): out += [G[k].pop(0) for k in SPK if G[k]]
    return out + G[""]
SPR = _spkram()
(OUT / "app.css").write_text(ui.min_css((ROOT / "src/app.css").read_text(encoding="utf-8") + mandana.css() + (ROOT / "src/jharokha.css").read_text(encoding="utf-8") + SPCSS), encoding="utf-8")
(OUT / "app.js").write_text(ui.min_js(ui.emo_js((ROOT / "src/app.js").read_text(encoding="utf-8").replace("__N__", str(len(D))).replace("__RN__", str(len(list((ROOT / "data/sangrah/rachna").glob("*/*.json"))))).replace("__GHAR__", (json.load(open(ROOT / "data/site.json", encoding="utf-8")).get("awaz") or "").rstrip("/")).replace("__KN__", f"{len(list((ROOT / 'data/kosh/paath').glob('*.json'))) + len(list((ROOT / 'data/sangrah/rachna').glob('*/*.json'))):,}").replace("__SPR__", json.dumps(SPR, separators=(",", ":"))).replace("__KAVX__", json.dumps({k_: [x_[0], chitra.shaili(x_)] for k_, x_ in chitra.KAL.items()}, separators=(",", ":"))).replace("__SPH__", json.dumps({str(n_): x_["h"] for n_, x_ in SY.items()}, separators=(",", ":"))))), encoding="utf-8")
_ks = (ROOT / "src/app.js").read_text(encoding="utf-8"); _kw = (ROOT / "src/khoj-w.js").read_text(encoding="utf-8"); assert _ks.count("/*SANJHA>*/") == _ks.count("/*<SANJHA*/") == 2 and "/*__SANJHA__*/" in _kw
(OUT / "khojw.js").write_text(ui.min_js(_kw.replace("/*__SANJHA__*/", "\n".join(x_.split("/*<SANJHA*/")[0] for x_ in _ks.split("/*SANJHA>*/")[1:]))), encoding="utf-8")  # v197: खोज का दिमाग Web Worker में; चाबी वाला हिस्सा app.js से ज्यों का त्यों
(OUT / "share.js").write_text(ui.min_js((ROOT / "src/share-bol.js").read_text(encoding="utf-8") + (ROOT / "src/share.js").read_text(encoding="utf-8")), encoding="utf-8")  # v158: संदेश और फ़ोटो, शेयर दबाने पर ही
(OUT / "share-gu.json").write_text(json.dumps({l_.split("|", 1)[0]: l_.split("|", 1)[1] for l_ in (ROOT / "data/share-gu.txt").read_text(encoding="utf-8").splitlines() if l_[:1] == "/"}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")  # v182: गुजराती शेयर की बात, सिर्फ़ गुजराती लिपि में शेयर खुलने पर
(OUT / "admin.js").write_text(ui.min_js((ROOT / "src/admin.js").read_text(encoding="utf-8")), encoding="utf-8")  # v156: एडमिन की रिपोर्ट, लॉगिन के बाद ही
(OUT / "tasveer.js").write_text(ui.min_js((ROOT / "src/tasveer.js").read_text(encoding="utf-8")), encoding="utf-8")  # पुरखों की तस्वीर पूरी स्क्रीन पर: छूने पर ही उतरता है
# v74: हर चीज़ की अपनी मुहर (पहले एक ही थी, तो एक पंक्ति बदलने पर सब कुछ दोबारा उतरता था). JSON की मुहरें version.json में
_mh = lambda *f_: hashlib.sha1(b"".join((OUT / x_).read_bytes() for x_ in f_)).hexdigest()[:8]
(OUT / "kavi.css").write_text(ui.min_css((ROOT / "src/kavi.css").read_text(encoding="utf-8")), encoding="utf-8")
(OUT / "ghar.css").write_text(ui.min_css((ROOT / "src/ghar.css").read_text(encoding="utf-8")), encoding="utf-8")  # v180: सिर्फ़ मुख्य पेज
CSS_V, JS_V = _mh("app.css"), _mh("app.js"); KCSS_V = _mh("kavi.css"); ASSET_V = hashlib.sha1((CSS_V + JS_V).encode()).hexdigest()[:8]
KCSS = f'<link rel="stylesheet" href="/kavi.css?v={KCSS_V}">'; GCSS = f'<link rel="stylesheet" href="/ghar.css?v={_mh("ghar.css")}">'
def _extra(c):
    x = {}
    if c["n"] in SY: x["sy"] = SY[c["n"]]
    if str(c["n"]) in LAYOUT: x["in"] = LAYOUT[str(c["n"])]
    if c["n"] in YV: x["yv"] = YV[c["n"]]
    _rh = roop_html(c)
    if _rh: x["rh"] = _rh
    return x
(OUT / "data.json").write_text(json.dumps([dict({k_: v_ for k_, v_ in c.items() if k_ not in ("purana", "पुस्तक", "कवि")}, **_extra(c)) for c in D], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
KCNT = {k: sum(1 for b, _ in ALLB if b["कलाकार"] == k) for k in KAL}
KVIEWS = collections.Counter()
for _b2, _r2 in ALLB:
    KVIEWS[_b2["कलाकार"]] += _r2[5]
KORDER = sorted([k for k in KAL if KCNT[k]], key=lambda k: (0 if KAL[k].get("⭐") else 1, {"चारण": 0, "चैनल": 1}.get(KAL[k].get("समूह", "चारण"), 2), -KVIEWS[k]))  # कलाकार भी: कुल सुने जाने के क्रम से
KPH = {}
for b_, r_ in ALLB:
    if not b_.get("शायद") and (b_["कलाकार"] not in KPH or r_[5] > KPH[b_["कलाकार"]][1]):
        KPH[b_["कलाकार"]] = (r_[0], r_[5])
for b_, r_ in ALLB:
    KPH.setdefault(b_["कलाकार"], (r_[0], r_[5]))
(OUT / "kalakar.json").write_text(json.dumps([[k, KAL[k]["नाम"], KAL[k].get("उपाधि", ""), KCNT[k], (KPH.get(k, ("",))[0])] for k in KORDER], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
e = html.escape

# 🎙 ऑडियो: assets/audio/ → /audio/ (मूल रिकॉर्डिंग data/audio-orig/ में, साइट पर नहीं)
if (ROOT / "assets/audio").is_dir():
    (OUT / "audio").mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "assets/audio").glob("*"):
        if f.suffix.lower() in (".m4a", ".mp3", ".ogg", ".webm"):
            shutil.copy(f, OUT / "audio" / f.name)
# तस्वीरें: assets/img/ में तय नाम की फ़ाइल डालो, अपने आप लग जाएगी (docs/photos.md)
IMG = set()
if (ROOT / "assets/img").is_dir():
    for f in (ROOT / "assets/img").rglob("*"):
        if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg"):
            rel = f.relative_to(ROOT / "assets/img").as_posix()
            (OUT / "img" / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, OUT / "img" / rel)
            IMG.add(rel)
            if f.suffix.lower() in (".jpg", ".jpeg", ".png") and f.stat().st_size > 60_000:  # भारी फ़ोटो का हल्का WebP
                from PIL import Image as _I
                w = rel.rsplit(".", 1)[0] + ".webp"
                _im = _I.open(f).convert("RGB"); _im.thumbnail((1080, 1080)); _im.save(OUT / "img" / w, "WEBP", quality=74, method=4)
                IMG.add(w)
def img(stem):
    """stem जैसे 'hero' या 'devi/karni' — jpg/png/webp में जो मिले उसका पता, नहीं तो None."""
    for ext in (".webp", ".jpg", ".jpeg", ".png"):
        if stem + ext in IMG:
            return f"/img/{stem}{ext}"
    return None
(OUT / "img").mkdir(exist_ok=True)
(OUT / "img/orn.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><g fill="none" stroke="#F3C969" stroke-width="1.2" opacity=".55">'
    + "".join(f'<ellipse rx="13" ry="40" transform="rotate({a}) translate(0,-48)"/>' for a in range(0, 360, 22))
    + "".join(f'<ellipse rx="7" ry="20" transform="rotate({a+11}) translate(0,-26)"/>' for a in range(0, 360, 22))
    + '<circle r="94"/><circle r="90" stroke-dasharray="2 4"/><circle r="12"/><circle r="5" fill="#F3C969"/></g></svg>', encoding="utf-8")

# देवी के नाम: हमेशा आदर से — आगे "श्री", पीछे "माँ" (data.json के tag वैसे ही, सिर्फ़ दिखाने में)
DEVI = [("करणी", "karni", "श्री करणी माँ"), ("आवड़", "aavad", "श्री आवड़ माँ"), ("हिंगलाज", "hinglaj", "श्री हिंगलाज माँ"), ("राजल", "rajal", "श्री राजल माँ"),
        ("देवल", "deval", "श्री देवल माँ"), ("बायण", "bayan", "श्री बायण माँ"), ("इंद्र बाईसा", "indra-baisa", "श्री इंद्र बाईसा"), ("माताजी", "mataji", "श्री माताजी")]
DEVI2 = [("चंदू", "chandu", "श्री चंदू माँ"), ("सैणी", "saini", "श्री सैणी माँ"), ("चाळकनेची", "chalkanechi", "श्री चाळकनेची माँ"), ("सुवा", "", "श्री सुवा माँ"), ("बिरवड़", "", "श्री बिरवड़ माँ"), ("समंद माँ", "", "श्री समंद माँ"), ("दुर्गा माँ", "", "श्री दुर्गा माँ"), ("भैरवनाथ", "", "श्री भैरवनाथ")]  # app.js का DN इसी क्रम में
DN = {t: n for t, _, n in DEVI + DEVI2}
def turl(t): return f"/mata/{SLUG[t]}/" if t in SLUG else "/chirja/?d=" + __import__("urllib.parse").parse.quote(t)
def dcirc(t):
    """गोल बटन के अंदर पूरा नाम: श्री / नाम / माँ"""
    if t == "इंद्र बाईसा":
        return '<span class="dn"><i>श्री</i><b>इंद्र</b><i>बाईसा</i></span>'
    mid = t if t != "माताजी" else "माताजी"
    return f'<span class="dn"><i>श्री</i><b>{e(mid)}</b>' + ('<i>माँ</i>' if t != "माताजी" else "") + '</span>'

JAI = '<div class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</div>'
LPB = '<button class="lpb hindi noprint" type="button" aria-pressed="false" aria-label="पूरी साइट गुजराती लिपि में देखें"><i></i><b>ગુજરાતી</b></button>'  # v179: लिपि का एक ही बटन; app.js JAI में यही रूप
FOOT = ('<div class="foot"><span class="fj">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</span><p class="fsk">संकलन एवं सेवा<b>विक्रम चारण</b>बाड़मेर (राजस्थान)</p>'  # v156: नाम, नंबर और WhatsApp का बटन हर पेज पर (एडमिन का दरवाज़ा यहाँ नहीं, सिर्फ़ परिचय में: v157)
        '<p class="fbt"><a class="fwb" href="https://wa.me/919509553600?text=%E0%A4%9C%E0%A4%AF%20%E0%A4%AE%E0%A4%BE%E0%A4%A4%E0%A4%BE%E0%A4%9C%E0%A5%80%20%E0%A4%B0%E0%A5%80%20%E0%A4%B8%E0%A4%BE%2C%20%E0%A4%9A%E0%A4%BF%E0%A4%B0%E0%A4%9C%E0%A4%BE%20%E0%A4%B8%E0%A4%BE%E0%A4%87%E0%A4%9F%20%E0%A4%95%E0%A5%87%20%E0%A4%B2%E0%A4%BF%E0%A4%8F%20%E0%A4%B8%E0%A5%81%E0%A4%9D%E0%A4%BE%E0%A4%B5%3A%20">' + ui.ic("wa") + 'WhatsApp करें</a><a class="ftl" href="tel:+919509553600">9509553600</a></p>'
        '<p class="fln"><a href="/about/">परिचय</a></p></div>')


ti = lambda k: ui.ic(k, "ti")
TABS = ('<nav class="tabbar noprint" aria-label="मेन्यू">' + "".join(
    f'<a href="{u}" data-tab="{u}"{x}>{ti(k)}<span>{t}</span></a>' for u, k, t, x in (("/", "home", "मुख्य", ""), ("/chirja/", "diya", "चिरजाएँ", " data-go")))
    + '<a href="/special/" data-tab="/special/" class="tsp"><i>★</i><span>स्पेशल</span></a>' + "".join(f'<a href="{u}" data-tab="{u}">{ti(k)}<span>{t}</span></a>' for u, k, t in (("/kalakar/", "mic", "कलाकार"), ("/sahitya/", "book", "साहित्य")))
    + f'<button class="tsh" type="button" data-sh="sheet" aria-label="यह पेज शेयर करें — WhatsApp, लिंक, QR">{ti("share")}<span>शेयर</span></button></nav>')


# 📊 Google Analytics (v32): data/site.json → "ga4"; ख़ाली हो तो कुछ नहीं जुड़ता
GA_ID = (json.load(open(ROOT / "data/site.json", encoding="utf-8")).get("ga4") or "").strip() if (ROOT / "data/site.json").exists() else ""
GA_HEAD = (f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());'
           f'gtag("config","{GA_ID}",{{allow_google_signals:false,allow_ad_personalization_signals:false}});'
           # v43: गिनती का भारी कोड पेज दिखने के बाद लोड — सस्ते फ़ोन पर पहले बोल दिखें
           f'addEventListener("load",function(){{setTimeout(function(){{var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id={GA_ID}";document.head.appendChild(s)}},1500)}});</script>') if _re0.match(r"^G-[A-Z0-9]{4,}$", GA_ID) else ""


# 👤 v35 खाते: data/site.json → "firebase": {apiKey, authDomain, projectId, appId, …} हो तभी चालू
FB_CONF = json.load(open(ROOT / "data/site.json", encoding="utf-8")).get("firebase") if (ROOT / "data/site.json").exists() else None
FB_HEAD = f'<script>window.KC_FB={json.dumps(FB_CONF)};</script>' if FB_CONF and FB_CONF.get("apiKey") else ""
GA_HEAD = GA_HEAD + FB_HEAD


# v99: ऊपर के बटन। हर एक के नीचे छोटा नाम; खाते में नाम का पहला अक्षर app.js (paintTop) भरता है. app.js hdr() में यही रूप
HACC = f'<a class="hb1 hacc" href="/khata/" aria-label="मेरा खाता"><i>{ui.ic("user")}</i><small>खाता</small></a>'
HAPP = f'<button class="hb1 happ" type="button" data-app aria-label="ऐप के रूप में सेव करें"><i>{ui.ic("save")}</i><small>ऐप सेव</small></button>'
HAAB = '<button class="hb1 aab" type="button" aria-label="अक्षर छोटे-बड़े और रंग"><i>अ<sup>±</sup></i><small>अक्षर</small></button>'
HUSB = f'<button class="hb1 usb" type="button" aria-label="सब में खोजें"><i>{ui.ic("search")}</i><small>खोजें</small></button>'
HZ, HZH = f'<div class="hz">{HUSB}{HAPP}{HAAB}</div>', f'<div class="hz">{HUSB}{HAAB}</div>'
def tab_of(path):
    """नीचे की पट्टी में कौन-सा बटन चालू — app.js के markTab() जैसा ही"""
    k = path.strip("/").split("/")[0]
    return {"": "/", "chirja": "/chirja/", "c": "/chirja/", "mata": "/chirja/", "sahitya": "/sahitya/", "kosh": "/sahitya/", "vishay": "/sahitya/", "samaj": "/sahitya/", "kalakar": "/kalakar/", "special": "/special/"}.get(k, "")
def crumb_ld(*items):
    """Google के लिए रास्ता: मुख्य › चिरजाएँ › चिरजा 6"""
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate((("मुख्य", "/"),) + items)]}, ensure_ascii=False) + "</script>"
gin = lambda n: f"{n} चिरजा" if n == 1 else f"{n} चिरजाएँ"
STT = {}
import patti as _patti, shutil as _sh0; _sh0.rmtree(OUT / "patti", ignore_errors=True)
GSC = "".join(f'<meta name="google-site-verification" content="{x_}">' for x_ in [json.loads((ROOT / "data/site.json").read_text(encoding="utf-8")).get("google", "")] if x_)  # v89: Search Console
import khojnam; KHOJ_MAA = {f"/c/{c['n']}/": " और ".join(khojnam.maa(DN.get(t_, t_)) for t_ in c["tags"][:2]) for c in D}
def page(path, title, desc, body, extra_head="", og=None):
    body = _NB.sub(r'\1\2<span class="nb">\3</span>\4</span>', body)  # v54: "॥४॥" अपने आख़िरी शब्द के साथ ही रहे
    body = _re0.sub(r'<div class="hz">.*?</div>', lambda m: HZH if path == "/" else HZ, body, count=1)  # v40: हर पेज की ऊपर की पट्टी एक जैसी
    if '<header class="top' in body:  # v99: जयकारा सबसे ऊपर बीच में; बाएँ दो बटन, बीच में नाम, दाएँ बटन
        body = body.replace(JAI, '', 1); i_ = body.index('<header class="top'); j_ = body.index('>', i_) + 1; body = body[:j_] + JAI + LPB + body[j_:]
        body = body.replace('<span class="logo">माँ</span>', HACC + HAPP, 1) if path == "/" else _re0.sub(r'(<a class="back"[^>]*>[^<]*</a>)', lambda m: m[1] + HACC, body, count=1)
    body = _patti.kaato(body, OUT)  # v140: लंबी पट्टी के पहले 9 कार्ड पेज में, बाकी खिसकाने पर
    if _re0.search(r'class="?hsub', body):
        body = body.replace('<header class="top"', '<header class="top hs2"', 1)
    body = ui.emo(_re0.sub(r'<h1>[^\w<]+(?=\w)', '<h1>', body))
    canon = SITE + path; stt = khojnam.title(path, title, NAME, KHOJ_MAA.get(path, "")); STT[stt] = STT.get(stt, 0) + 1; stt += f" · {STT[stt]}" if STT[stt] > 1 else ""; ot = title  # v89: <title> खोज के लिए, og:title वही पुराना
    og = og or OGMAP.get(path)
    if not og and path.startswith("/sahitya/"): og = next((OGMAP[p_] for p_ in ("/" + "/".join(path.split("/")[1:n_]) + "/" for n_ in range(path.count("/") - 1, 2, -1)) if OGMAP.get(p_)), "/og/p-sahitya.jpg")  # v158: एक छंद या अध्याय के पेज पर उसी ग्रंथ का चित्र
    if not og and path.startswith("/kosh/"): og = "/og/p-sahitya.jpg"
    od = desc.split(": ", 1)[1] if ": " in desc[:140] and desc.split(": ", 1)[0] in ot and len(desc.split(": ", 1)[1]) > 40 else desc  # v158: झलक में नाम दोबारा नहीं, सीधे बात
    ogt = (f'<meta property="og:image" content="{og}"><meta property="og:image:width" content="480"><meta property="og:image:height" content="360">' if og and og.startswith("http") else  # कलाकार: उनके वीडियो का YouTube थंबनेल
           f'<meta property="og:image" content="{SITE}{og}?v={ASSET_V}"><meta property="og:image:width" content="{OGW if "/og/r/" not in og else 600}"><meta property="og:image:height" content="{OGH if "/og/r/" not in og else 315}">' if og else
           f'<meta property="og:image" content="{SITE}/og.jpg?v={ASSET_V}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
    tk = tab_of(path)
    tabs = (TABS.replace('class="tsp"', 'class="tsp on" aria-current="page"') if tk == "/special/" else TABS.replace(f'data-tab="{tk}"', f'data-tab="{tk}" class="on" aria-current="page"', 1)) if tk else TABS
    pre = '<link rel="preconnect" href="https://i.ytimg.com">' if "i.ytimg.com" in body else ""
    doc = f"""<!DOCTYPE html>
<html lang="hi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(stt)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}"><meta name="theme-color" content="#6E1018">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(ot)}"><meta property="og:description" content="{e(od)}"><meta property="og:url" content="{canon}">{ogt}<meta name="twitter:card" content="summary_large_image"><meta property="og:locale" content="hi_IN">
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-192.png">
<meta name="robots" content="max-image-preview:large,max-snippet:-1,max-video-preview:-1"><link rel="alternate" type="application/atom+xml" title="{NAME}: नई रचनाएँ" href="/feed.xml">
<link rel="preload" href="/fonts/yatra.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/app.css?v={CSS_V}">{KCSS if path.split("/")[1] in ("sahitya", "kosh", "vishay", "samaj") else GCSS if path == "/" else ""}{pre}{GA_HEAD}{GSC if path == "/" else ""}{extra_head}
<script>if(/github\.io$/.test(location.hostname))location.replace("{SITE}"+location.pathname.replace(/^\/[^\/]+/,"")+location.search+location.hash);try{{var m=localStorage.getItem("dark");if(m==="1")document.documentElement.classList.add("dark");if(m==="2")document.documentElement.classList.add("bw");if(m==="3")document.documentElement.classList.add("dark","kin");var f=localStorage.getItem("fs");if(f)document.documentElement.style.setProperty("--fs",f+"px");if(localStorage.getItem("inst")==="done"||matchMedia("(display-mode:standalone)").matches||navigator.standalone)document.documentElement.classList.add("noinst")}}catch(e){{}}addEventListener("beforeinstallprompt",function(e){{e.preventDefault();window.__kcDP=e}})</script>
</head><body>{ui.SPRITE}<div id="app">{body}</div>{tabs}<script src="/app.js?v={JS_V}" defer></script></body></html>"""
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(doc, encoding="utf-8")
OGMAP, OGW, OGH = {f"/c/{c['n']}/": f"/og/c-{c['n']}.jpg" for c in D}, 800, 420  # v43: अपने शेयर-चित्र वाले पते
OGAUR = [("p-vishay", "seg-sahitya", "प्राचीन लोक साहित्य", "विषय से पढ़ें", "पाबूजी, प्रताप, धरणा, जमर, नीति", False), ("p-samaj", "seg-sahitya", "पहचान और इतिहास", "चारण समाज", "शाखाएँ, गाँव, कवि, पुरखों की तस्वीरें", False), ("p-tasveer", "purani/kesari-singh", "कवि, क्रांतिकारी, पोथियाँ", "पुरखों की तस्वीरें", "बड़ी और साफ़, परिचय के साथ", False), ("p-sahitya", "seg-sahitya", "पुराने कवियों का पूरा पाठ", "चारण साहित्य", "ईसरदास जी से हिंगलाजदान जी तक", False),
         ("p-special", "karni", "स्पेशल", "गायक गाए, पंक्ति साथ चले", "एक टैप में चालू", True), ("p-jagran", "seg-chirja@66", "जागरण की सूची", "सबके फ़ोन में एक ही क्रम", "खोलिए और साथ गाइए", False),
         ("p-bhav", "aavad", "भाव से चुनें", "जैसा मन का भाव, वैसी चिरजा", "बुलावा, संकट हरण, ओलूँ, आरती", False), ("p-darshan", "page/aarti-darshan@56", "घर बैठे", "लाइव आरती और दर्शन", "करणी माँ, आवड़ माँ, हिंगलाज माँ", False), ("p-kalakar", "seg-chirja@24", "चिरजा गायक", "भजन-सम्राट और चारण कलाकार", "सुनें और साथ गाएँ", False)]
OGMAP.update({"/sahitya/": "/og/p-sahitya.jpg", "/special/": "/og/p-special.jpg", "/jagran/": "/og/p-jagran.jpg", "/bhav/": "/og/p-bhav.jpg", "/aarti-darshan/": "/og/p-darshan.jpg", "/kalakar/": "/og/p-kalakar.jpg"})


def stanzas(c):
    """पारंपरिक रूप: "अंतरा" जैसे शीर्षक नहीं, मूल docx की तरह दूसरी पंक्ति अंदर खिसकी।"""
    ind, k, parts = LAYOUT.get(str(c["n"]), []), 0, []
    for si, s in enumerate(c["s"]):
        lines = ""
        for li, l in enumerate(s["l"]):
            lines += f'<div class="ln{" in" if k < len(ind) and ind[k] else ""}" data-l="{si}-{li}"><span>{e(l)}</span></div>'
            k += 1
        lab = "".join(f'<div class="h">{e(x)}</div>' for x in s.get("h") or (["दोहा"] if s["k"] == "दोहा" else []))
        parts.append(f'<div class="st{" tek" if s["k"] == "टेर" else ""}">{lab}{lines}</div>')
    return '<div class="paper">' + "".join(parts) + "</div>"


# मुख पेज (static; app.js सिर्फ़ नंबर-डिब्बा और "आज की चिरजा" चलाता है)
# v50: सजावट की खुली फ़ोटो का श्रेय (tools/sajavat.py) और धाम-मेला (data/dham.json, हर बात के साथ स्रोत)
SAJ = json.loads((ROOT / "data/photo/sajavat.json").read_text(encoding="utf-8")) if (ROOT / "data/photo/sajavat.json").exists() else {}
DHAM = json.loads((ROOT / "data/dham.json").read_text(encoding="utf-8")) if (ROOT / "data/dham.json").exists() else {}
DHAM = {k: [x for x in l_ if x.get("पुष्टि")] for k, l_ in DHAM.items()}  # v51: सिर्फ़ विक्रम जी की पुष्टि वाली बात दिखे
def dham_box(nm):
    L = DHAM.get(nm)
    if not L: return ""
    return ('<h2 class="sec" id="dham">🛕 धाम और मेला</h2><div class="box dhb">' + "".join(
        f'<div class="dh"><b>{e(x["नाम"])}</b><span>📍 {e(x["कहाँ"])}</span>' + (f'<span>🗓 {e(x["मेला"])}</span>' if x["मेला"] else "") + f'<a href="{e(x["स्रोत"])}" target="_blank" rel="noopener">जानकारी का स्रोत ›</a></div>' for x in L) + '</div>')
def pban(stem, cap=""):
    """पेज के ऊपर की बड़ी तस्वीर (assets/img/page/<stem>.jpg) — हो तो दिखे, न हो तो कुछ नहीं"""
    u = img("page/" + stem)
    if not u: return ""
    x = SAJ.get(stem)
    if not x: return f'<div class="pban"><img src="{u}" alt="" fetchpriority="high"></div>'
    return (f'<a class="pban saj" href="/about/#photo"><img src="{u}" alt="{e(x["jagah"])}" fetchpriority="high"><span class="cap">' + (f'<b>{cap}</b>' if cap else "")
            + f'<small>{e(x["jagah"])} · फ़ोटो: {e(_by(x))}</small></span></a>')
# v43.1: माँ की असली फ़ोटो (assets/img/asli/, श्रेय data/photo/asli.json) — न हो तो devi/ वाला चित्र
ASLI = json.loads((ROOT / "data/photo/asli.json").read_text(encoding="utf-8")) if (ROOT / "data/photo/asli.json").exists() else {}
def asl(sl, i): return img(f"darshan/{sl}-{i}") or img(f"asli/{sl}-{i}")  # v143: हाथ से चुना चौकोर हिस्सा पहले
def dimg(sl):
    return img("asli/" + sl) or img("devi/" + sl)
_by = lambda x: x["by"].split(" from ")[0].strip()
def mshow(sl, nm):
    """माँ के पेज की अपने-आप चलने वाली पट्टी (app.js homeShow चलाता है)"""
    L = [(asl(sl, i), x) for i, x in enumerate(ASLI.get(sl, []), 1) if asl(sl, i)]
    if not L: return ""
    return ('<section class="hero mshow"><div class="show" id="show" role="region" aria-label="' + nm + ' के चित्र"><div class="shw">' + "".join(
        f'<a class="sld{" on" if i == 0 else ""}" href="/about/#photo"><img ' + (f'src="{u}" fetchpriority="high"' if i == 0 else f'data-src="{u}"') + f' alt="{e(x["jagah"])}" decoding="async"><span class="cap"><b>{e(x["jagah"])}</b><small>फ़ोटो: {e(" · ".join(dict.fromkeys(_by(z) for z in x["src"])))}</small></span></a>' for i, (u, x) in enumerate(L))
        + '</div><button class="shp" type="button" aria-label="चित्र रोकें या चलाएँ">' + ui.ic("pause") + '</button><div class="dots" aria-hidden="true">' + "".join(f'<i{" class=on" if i == 0 else ""}></i>' for i in range(len(L))) + '</div></div></section>')
PHOTOC = ('<h2 class="sec" id="photo">📷 माँ की फ़ोटो किसने खींची</h2><p style="font-size:15px">ये फ़ोटो Wikimedia Commons से, इनके खींचने वालों की खुली अनुमति से हैं। साइट के नाप में काटी या जोड़ी गई हैं।</p><ul style="font-size:14px;padding-left:20px;line-height:1.7">'
    + "".join(f'<li>{e(x["jagah"])} — ' + ", ".join((f'<a href="{e(z["page"])}" rel="noopener" target="_blank">{e(_by(z))}</a> ({e(z["lic"])})' if z["page"] else e(_by(z))) for z in x["src"]) + '</li>' for l_ in ASLI.values() for x in l_) + '</ul>'
    + '<p style="font-size:15px">सजावट की फ़ोटो (दीया, घंटी, पोथी वगैरह):</p><ul style="font-size:14px;padding-left:20px;line-height:1.7">' + "".join(f'<li>{e(x["jagah"])} — <a href="{e(x["page"])}" rel="noopener" target="_blank">{e(_by(x))}</a> ({e(x["lic"])})</li>' for x in SAJ.values()) + '</ul>') if ASLI else ""
def pic(stem, cls, alt=""):
    u = img(stem)
    return f'<img class="{cls}" src="{u}" alt="{e(alt)}" loading="lazy">' if u else ""

cnt = {t: sum(1 for c in D if t in c["tags"]) for t, _, _ in DEVI + DEVI2}
hero_img = img("hero")
devi_tiles = "".join(
    f'<a class="dt" href="/chirja/?d={t}"><span class="dc dc-{slug}">{pic("devi/" + slug, "dimg", name) or dcirc(t)}</span>'
    f'<b>{e(name)}</b><small>{gin(cnt[t])}</small></a>' for t, slug, name in DEVI if cnt.get(t))
aaj = json.dumps([[c["n"], c["t"], c["tags"]] for c in D], ensure_ascii=False, separators=(",", ":"))
home_ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "alternateName": ["करणी चिरजा", "Karni Chirja", "karni-chirja.web.app"], "url": SITE + "/", "inLanguage": "hi", "creator": {"@type": "Person", "name": "विक्रम चारण"}}, ensure_ascii=False)
devi_stories = "".join(
    f'<a class="dv" href="/chirja/?d={t}"><span class="dc dc-{slug}">{pic("devi/" + slug, "dimg", name) or dcirc(t)}</span>'
    f'<b>{e(name)}</b><small>{gin(cnt[t])}</small></a>' for t, slug, name in DEVI if cnt.get(t))
sant_img, book_img = img("sant/isardas-ji"), img("granth/isardas-battisi")
# मुख पेज का साहित्य-भाग: data/sahitya से अपने आप (नई किताब डालते ही यहाँ भी दिखेगी)
sys.path.insert(0, str(ROOT / "tools"))
import sahitya, kosh, sangrah, jhalak
import paath as kpaath  # v73: ज्ञान-कोश का पूरा पाठ
def dirgha():
    """v143: साहित्य के ऊपर पुरखों की दीर्घा: असली पुराने चित्र और हाथ के लिखे पन्ने (tasveer.json), सुनहरे चौखट में, अपने-आप बदलते हुए"""
    T = {x["id"]: x for x in json.loads((ROOT / "data/sangrah/tasveer.json").read_text(encoding="utf-8"))["तस्वीर"]}
    # v179: विक्रम जी का क्रम: केसरीसिंह जी, सूर्यमल्ल जी का पत्र, श्यामलदास जी, फिर तेजस्वी कवि, फिर धरोहर, पाबूजी की पड़ सबसे अंत में
    L = [(i, f"/samaj/tasveer/{i}/", T[i]["नाम"], T[i]["काल"], T[i]["पंक्ति"]) for i in ("kesari-singh", "suryamal-patra", "shyamaldas", "hinglajdan", "dula-kag", "krishnasingh", "joravarsingh", "pratapsingh", "balabaksh", "avtar-charitra", "gangaram-pothi", "hathi-siropav")]
    L.append(("pabuji-phad", "/vishay/pabuji/", "पाबूजी की पड़", "कपड़े पर चित्रों में लिखी वीर-गाथा", "फ़ोटो: " + _by(SAJ["pabuji-phad"])))
    src = lambda i: img("page/pabuji-phad") if i == "pabuji-phad" else f"/img/purani/{i}-s.webp"
    return ('<section class="pdr"><div class="show" id="show" role="region" aria-label="पुरखों की दीर्घा"><div class="shw">' + "".join(
        f'<a class="sld{" on" if j == 0 else ""}" href="{u}"><span class="pdf"><img ' + (f'src="{src(i)}" fetchpriority="high"' if j == 0 else f'data-src="{src(i)}"') + f' alt="{e(a)}" decoding="async"></span><span class="pdx"><b>{e(a)}</b><em>{e(b_)}</em><small>{e(c_)}</small></span></a>' for j, (i, u, a, b_, c_) in enumerate(L))
        + '</div><button class="shp" type="button" aria-label="चित्र रोकें या चलाएँ">' + ui.ic("pause") + '</button><div class="dots" aria-hidden="true">' + "".join(f'<i{" class=on" if j == 0 else ""}></i>' for j in range(len(L))) + '</div></div></section>')
sahitya.BAN = dirgha()
kosh.load(ROOT); sangrah.load(ROOT); kosh.pate(ROOT); sangrah.kavi_kosh.load(ROOT, sangrah)  # v70: पुराने कवि, विषय, समाज
import gaon_pej; gaon_pej.load(ROOT, sangrah, [(k_, KAL[k_]["नाम"], KCNT[k_], KPH.get(k_, ("",))[0]) for k_ in KORDER])  # v197: गाँव के अपने पेज
GAY = {x_[0]: i_ for i_, L_ in gaon_pej.GY.items() for x_ in L_}  # गायक → उनका गाँव
KOSHK = {k_: (kosh.LINK[n_], sum(x_["p"] == n_ for x_ in kosh.load(ROOT)["rows"])) for n_, k_ in json.load(open(ROOT / "data/kosh/kavi-id.json", encoding="utf-8"))["कलाकार"].items()}  # कलाकार ⇄ कोश का कवि
sahitya.GVIDS = [b_["ग्रंथ"].replace(" ", "") for b_, _ in ALLB if b_.get("ग्रंथ")]
HOME_SAH = ""
for st_ in sahitya.load(ROOT):
    simg = img(f"sant/{st_.id}")
    HOME_SAH += (f'<a class="card srow" href="/sahitya/{st_.id}/">' + (f'<img class="sp" src="{simg}" alt="">' if simg else f'<span class="sp pf">{e(st_.name.replace("महात्मा ", "")[0])}</span>') +
                 f'<span class="ax"><b>{e(st_.name)}</b><small>{e(" · ".join(b_.d["शीर्षक"] for b_ in st_.books))}</small></span><i class="cv">›</i></a>')
    for b_ in st_.books:
        bimg = img(f"granth/{b_.id}")
        HOME_SAH += (f'<a class="card srow" href="{b_.base}">' + (f'<img class="cov xs" src="{bimg}" alt="">' if bimg else '<span class="cov xs cf"></span>') +
                     f'<span class="ax"><b>{e(b_.d["शीर्षक"])}</b><small>{e(sahitya.book_line(b_))}</small></span><i class="cv">›</i></a>')

# चिरजा सूची /chirja/ — v43: पूरा रूप यहीं (खोज, अक्षर-पैड, फ़िल्टर); app.js इसी को चलाता है, दोबारा नहीं बनाता
def crow_li(c):
    return crow(c, " · ".join(DN.get(t, t) for t in c["tags"]) + (f' · {nvid(c["n"])}' if c["n"] in YV else ""), None, " data-go")
rows = "".join(crow_li(c) for c in D)
KEYS = "क ख ग घ च छ ज झ ट ठ ड ढ त थ द ध न प फ ब भ म य र ल स ह अ इ उ ए ओ".split()
SBAR = ('<div class="sbar"><div class="srch"><span class="si">' + ui.ic("search") + '</span><input id="q" type="search" enterkeyhint="go" autocomplete="off" placeholder="नंबर, शब्द, पहले अक्षर या karni" aria-label="चिरजा खोजें">'
        '</div><div class="kp" id="kp">' + "".join(f'<button type="button" data-k="{k}">{k}</button>' for k in KEYS)
        + '<button type="button" class="w" data-k=" ">खाली</button><button type="button" class="w" data-k="⌫">⌫ मिटाएँ</button></div>'
        '<div class="chips" id="chips"><button class="chip kpbc" id="kpb" type="button" aria-label="पहले अक्षर से खोजें">क ख</button><button class="chip on" type="button" data-t="">सभी <small>' + str(len(D)) + '</small></button>'
        + (f'<button class="chip spc" type="button" data-t="★">★ स्पेशल <small>{len(SY)}</small></button>' if SY else "") + "".join(f'<button class="chip" type="button" data-t="{t}">{nm} <small>{cnt[t]}</small></button>' for t, _, nm in DEVI + DEVI2 if cnt.get(t)) + '</div></div>')
KDWAR = lambda: (f'<a class="card srow" href="{KRNU}"><span class="n">📖</span><span class="ax"><b>करणीन्द्र-कला-प्रकाश: {len(KRN)} चिरजाएँ</b><small>वि.सं. 2010 की पुस्तक, रचयिता के नाम से</small></span><i class="cv">›</i></a>' if KRN else "")
page("/chirja/", f"सभी {len(D)} चिरजाएँ — देवी अनुसार, खोजें | {NAME}", f"करणी, आवड़, हिंगलाज, राजल, देवल माता की {len(D)} चिरजाएँ — नंबर, पहले अक्षर या English से खोजें, बोल पढ़ें और साथ गाएँ।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>चिरजाएँ</h1></div>{HZ}</header>{SBAR}<div class="wrap"><div id="mtop"></div><div class="duo d2"><a class="dcard" href="/bhav/"><b>भाव से चुनें</b><small>बुलावा, संकट हरण, ओलूँ…</small></a><a class="dcard" href="/jagran/"><b>जागरण की सूची</b><small>सबके फ़ोन में एक क्रम</small></a></div><ul class="list card" id="res">{rows}</ul><div id="kdevi"></div>' + (f'<a class="card srow" href="{SLSU}"><span class="n">📖</span><span class="ax"><b>शक्ति लीला सागर — 107 चिरजाएँ</b><small>पुस्तक के क्रम से · सोहनदान जी सिंहढायच</small></span><i class="cv">›</i></a>' if SLS else "") + KDWAR() +
     f'{FOOT}</div>',
     crumb_ld(("चिरजाएँ", "/chirja/")))

def gal(cards, key, first=36):
    """बड़ी सूची: पहले 36 कार्ड पेज में, बाकी /more/<key>.json से "और दिखाएँ" दबाने पर (पेज हल्का रहे)"""
    if len(cards) <= first + 8:
        return f'<div class="kgal">{"".join(cards)}</div>'
    (OUT / "more").mkdir(exist_ok=True)
    rest = [ui.emo(c_) for c_ in cards[first:]]; P = 48  # v39: बाकी कार्ड 48-48 के टुकड़ों में — 17,000+ वीडियो पर भी सस्ता फ़ोन एक बार में थोड़ा ही ले
    for i_ in range(0, len(rest), P):
        (OUT / "more" / f"{key}-p{i_ // P}.json").write_text(json.dumps(rest[i_:i_ + P], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return f'<div class="kgal">{"".join(cards[:first])}</div><button class="more" type="button" data-more="/more/{key}-p" data-np="{(len(rest) + P - 1) // P}" data-left="{len(rest)}">▼ और {len(rest)} वीडियो दिखाएँ</button>'
import suno  # v75: साहित्य के वीडियो (छंद, गीत, बातां): data/sahitya-video.json; v76: माँ की कथाएँ
MATA_RX = [("करणी", "karni", r"करणी|करनी|करनल|करन्नल|किनियाण|मेहाई|आईनाथ|डाढाळी|डाढाली|देशनोक|देशाण"), ("आवड़", "aavad", r"आवड|आवड़|तेमड|तनोट|स्वांगिया|सांगिया"),
           ("हिंगलाज", "hinglaj", r"हिंगलाज|हिंगळाज|हिंगऴाज"), ("राजल", "rajal", r"राजल"), ("देवल", "deval", r"देवल"), ("बायण", "bayan", r"बायण"),
           ("इंद्र बाईसा", "indra-baisa", r"इंद्र|इन्द्र"), ("चंदू", "chandu", r"चंदू|चन्दू"), ("चाळकनेची", "chalkanechi", r"चा[ळल]कने"), ("सोनल", "sonal", r"सोनल"),
           ("मोगल", "mogal", r"मोगल|मोगल"), ("गात्राड़", "gatrad", r"गात्रा?[डळ]"), ("खोडियार", "khodiyar", r"खोडियार|खोडल"), ("सैणी", "saini", r"सैणी|सेणी"), ("माताजी", "mataji", r"माताजी|जगदम्बा|भवानी|अम्बे")]
def mata_of(x):
    x = _uc0.normalize("NFC", x)
    for nm, sl, rx in MATA_RX:
        if _re.search(rx, x):
            return nm, sl
    return None
MDN = lambda nm: DN.get(nm) or ("श्री " + nm if "बाईसा" in nm else f"श्री {nm} माँ")
CT = {c["n"]: c["t"] for c in D}; CN = {c["n"]: c for c in D}
CTAGS = {c["n"]: c["tags"] for c in D}
CPRIM = {c["n"]: c["tags"][0] for c in D}
SLUG = {nm: sl for nm, sl, _ in PRIM}; SLUG["माताजी"] = "mataji"
def bprim(b_):
    """चिरजा की एक ही मुख्य माँ: चिरजा नंबर → उसकी माँ; वरना रचना/शीर्षक में सबसे पहले आई माँ; वरना Perplexity का पहला देवी-नाम"""
    if b_.get("माँ_नहीं"): return None  # v55: शीर्षक में नाम सिर्फ़ उपनाम/मंदिर के अर्थ में
    if b_.get("चिरजा") in CPRIM:
        t = CPRIM[b_["चिरजा"]]; return (t, SLUG[t]) if t in SLUG else ("माताजी", "mataji")
    if b_.get("माँ_पक्की"):  # v46: वीडियो देखकर तय की हुई माँ — शीर्षक के अंदाज़े से ऊपर
        t = b_["माँ_पक्की"]; return (t, SLUG[t]) if t in SLUG else ("माताजी", "mataji")
    if b_.get("प्रकार") == "वार्ता" or _re0.search(WARTA, b_.get("शीर्षक", "") + " " + b_.get("रचना", ""), _re0.I):
        return None  # भाषण/कथा/वक्तव्य — माँ के चिरजाओं में नहीं
    return prim_of(b_.get("रचना", "")) or prim_of(b_.get("शीर्षक", ""))  # नाम साफ़ लिखा हो तभी; अंदाज़े से नहीं
MATA = {}
for b_, r_ in ALLB:
    m_ = bprim(b_)
    if m_: MATA.setdefault(m_, []).append((b_, r_))
MORDER = sorted(MATA, key=lambda m: ([x[1] for x in PRIM] + ["mataji"]).index(m[1]) if m[1] in [x[1] for x in PRIM] + ["mataji"] else 99)
import naksha as _nk; NAK = _nk.Naksha(ROOT, MATA_RX)  # v39: YouTube नक्शा
# v42.1: लाइव आरती दर्शन — माँ के हिसाब से (विक्रम जी: "माता के अनुसार एक अच्छा बटन")
import unicodedata as _ud
_kth = {r_[0] for g_ in suno.maa_load(ROOT).values() for r_ in g_[1]}; AD = [x for x in json.load(open(ROOT / "data" / "aarti-darshan.json", encoding="utf-8")) if x["v"] not in band.BAND and x["v"] not in _kth]  # v76: जो असल में परचा या कथा है, वह कथाओं में
def _adm(x):
    t = _ud.normalize("NFC", (x.get("t") or "") + " " + (x.get("dham") or ""))
    if x.get("dham") == "मानासी धाम" or "मानासी" in t: return ("राजल", SLUG.get("राजल", "rajal"))
    if x.get("dham") == "देशनोक": return ("करणी", SLUG.get("करणी", "karni"))
    m = prim_of(_ud.normalize("NFC", x.get("dham") or "")) or prim_of(t)
    if m: return m
    for rx, nm, sl in ((r"गीगाई|गीगल|gigai", "गीगाई", "gigai"), (r"तखत", "तखत बाईसा", "takhat"), (r"मालण|मालन", "मालण", "malan"),
                       (r"शीलां|शिला|शीला|सीलां", "शीलां", "sheela"), (r"सायर", "सायर बाईसा", "sayar"), (r"खुरद|खुड़द|खुडद|इंद्र", "इंद्र बाईसा", "indra-baisa")):
        if _re0.search(rx, t, _re0.I): return (nm, sl)
    return ("दूसरी शक्तियाँ", "anya")
ADG = collections.OrderedDict()
for x in sorted(AD, key=lambda x: x.get("d", ""), reverse=True):
    ADG.setdefault(_adm(x), []).append(x)
_ord = [m[1] for m in MORDER]
ADG = collections.OrderedDict(sorted(ADG.items(), key=lambda kv: (kv[0][1] == "anya", _ord.index(kv[0][1]) if kv[0][1] in _ord else 50, -len(kv[1]))))
ADSL = {sl for (_, sl) in ADG}

def mcard(b_, r_, show_artist=True):
    lab = ("चिरजा " + str(b_["चिरजा"])) if b_.get("चिरजा") else (b_.get("रचना") or r_[4] or r_[2])[:60]
    links = []
    if b_.get("चिरजा"):
        links.append(f'<a class="kread" href="/c/{b_["चिरजा"]}/">📖 बोल: {e(CT.get(b_["चिरजा"], ""))}\u00a0›</a>')
    elif r_[0] in sangrah.VID:  # v70: यही पाठ साइट पर पूरा है
        links.append(f'<a class="kread" href="{sangrah.base(sangrah.VID[r_[0]])}">📖 पूरा पाठ: {e(sangrah.VID[r_[0]]["शीर्षक"])}\u00a0›</a>')
    elif b_.get("बोल"):
        links.append(f'<a class="kread" href="{e(b_["बोल"])}" target="_blank" rel="noopener">📖 बोल पढ़ें</a>')
    kv_ = naam.kavi(b_.get("रचनाकार")); ku_ = sangrah.rachnakar(kv_)  # v70: कवि का पेज
    meta = "".join(x for x in ([f'<a href="/kalakar/{r_[1]}/">🎤 {e(r_[2])}</a>'] if show_artist else []) + ([(f'<a class="kv" href="{ku_}"' if ku_ else '<span class="kv"') + f' title="रचनाकार">{ui.ic("pen")} <span>{e(kv_)}</span>' + ("</a>" if ku_ else "</span>")] if kv_ else []))
    return f'<div class="kc">{ytcard(r_[0], r_[1], r_[2], f"{vfmt(r_[5])} बार सुना गया" if r_[5] else r_[3], r_[4], b_.get("चिरजा", ""), lab, r_[7])}' + (f'<span class="kmeta">{meta}</span>' if meta else "") + "".join(links) + '</div>'
import sys as _sy; _sy.path.insert(0, str(ROOT / "tools")); import sahitya
def _mchips(mine):
    c_ = collections.Counter(m_ for m_ in (bprim(b_) for b_, _ in mine) if m_)
    return ('<div class="chips wrapc mch">' + "".join(f'<a class="chip" href="/mata/{sl}/">{ui.ic("temple")} {MDN(nm)} <small>{n}</small></a>' for (nm, sl), n in c_.most_common()) + '</div>') if c_ else ""
# chirja pages
def bhajan_block(n):
    """v40.1: पाठ के ऊपर खुली वीडियो-पट्टी — सब वीडियो, ज़्यादा सुने पहले (YV का क्रम), "शायद" बाद में"""
    l = YV.get(n)
    if not l:
        return ""
    cards = "".join(ytcard(x[0], x[1], x[2], (f"{vfmt(x[5])} बार सुना गया" if x[5] else x[3]), x[4], n, None, x[7], x[0] in {y[0] for y in SY.get(n, {"v": ()})["v"]}) for x in l)
    return (f'<div class="bhj vtop noprint" id="bhj{n}"><div class="bhh">सुनें <small>{len(l)} वीडियो</small></div>'
            f'<div class="bjr">{cards}</div></div>')
def same_mata(c, k=3):
    """उसी माँ की अगली चिरजाएँ (घूमकर)"""
    l = [x for x in D if x["tags"][0] == c["tags"][0]]; i = l.index(c)
    return [l[(i + j) % len(l)] for j in range(1, min(k, len(l) - 1) + 1)]
def related(c):
    """v41: चिरजा → गाने वाले, इसी माँ की और चिरजाएँ, माँ का पेज, देवियांण"""
    t = c["tags"][0]; sing = {}
    for x in sorted(YV.get(c["n"], []), key=lambda x: x[6] == "अन्य"):
        sing.setdefault(x[1], x[2])
    h = '<section class="jud noprint"><h3>इससे जुड़ा</h3>'
    if sing:
        h += '<div class="chips judk">' + "".join(f'<a class="chip" href="/kalakar/{k}/">🎤 {e(nm)}</a>' for k, nm in list(sing.items())[:10]) + '</div>'
    sm = same_mata(c)
    if sm:
        h += '<ul class="list card">' + "".join(crow(x, nvid(x["n"]), None, " data-go") for x in sm) + '</ul>'
    m_ = MATA.get((t, SLUG.get(t, "mataji")), [])
    return h + (f'<div class="duo"><a class="dcard" href="{turl(t)}"><b>{MDN(t)}</b><small>सभी चिरजाएँ, कलाकार, वीडियो</small></a>'
                '<a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>देवियांण</b><small>महात्मा ईसरदास जी</small></a></div></section>')
def kosh_more(c):
    """चिरजा के नीचे: ज्ञान-कोश में इसी देवी की और रचनाएँ — खोलने पर ही लोड (app.js fillRel)"""
    if not (ROOT / "data/kosh/charans-org.json").exists():
        return ""
    t = c["tags"][0]
    return f'<details class="kdet noprint" data-d="{t}"><summary>{ui.ic("books")} {DN.get(t, t)} की और रचनाएँ <small>ज्ञान-कोश से</small></summary></details>'
WA_B = ui.ic("wa")
def sya(n): return f' data-sy="{SY[n]["h"]}"' if n in SY else ""
def article(c, first=True):
    """एक चिरजा का पूरा लेख — app.js के chirjaArticle() से अक्षरशः एक जैसा (check_site.py मिलाता है)"""
    n = c["n"]
    tg = "".join(f'<a href="{turl(t)}">{DN.get(t, t)} ›</a>' for t in c["tags"])
    return (f'<article data-n="{n}"><div class="ahead"><span class="n">{n}</span><div class="at"><h2 class="ctitle">{e(c["t"])}</h2></div><span class="abar"><span class="dtags">{tg}</span>'
            f'<button class="ib" type="button" data-a="pm" aria-label="पाठ-मोड: बड़े अक्षर, एक-एक अंतरा">{ui.ic("full")}</button><button class="ib wa" type="button" data-a="wa" aria-label="WhatsApp पर भेजें">{WA_B}</button>'
            f'<button class="ib" type="button" data-sh="sheet" aria-label="शेयर — लिंक, QR, दूसरे ऐप">{ui.ic("share")}</button><a class="ib pdfi" href="/pdf/c/{n}.pdf" download aria-label="PDF डाउनलोड">{ui.ic("pdf")}</a>'
            f'<button class="ib fvb" type="button" data-fu="/c/{n}/" data-t="चिरजा {n}: {e(c["t"])}" data-s="चिरजा · {e(", ".join(c["tags"]))}" aria-label="पसंद">{ui.ic("heart")}</button></span></div>'
            f'{spx(n)}{bhajan_block(n)}<div class="lyr"{sya(n)}>{stanzas(c)}</div>{roop_html(c)}{bhul(n)}<details class="xtra noprint" open><summary>{xsum(c)}</summary><div class="xb">{related(c)}{kosh_more(c)}</div></details></article>')
from urllib.parse import quote as _q
def bhul(n):
    return f'<a class="bhul noprint" href="https://wa.me/919509553600?text={_q("जय माता जी री सा, चिरजा " + str(n) + " में यह सुधार चाहिए: ")}" target="_blank" rel="noopener">पाठ में कोई भूल दिखे तो बताइए ›</a>'
def xsum(c):
    return "कलाकार और जुड़ी चिरजाएँ"
for c in D:
    n = c["n"]
    _vd = next(({"@type": "VideoObject", "name": b_["शीर्षक"][:110], "description": f"चिरजा {n}: {c['t']} · {r_[2]}", "thumbnailUrl": f"https://i.ytimg.com/vi/{r_[0]}/hqdefault.jpg", "uploadDate": b_["तारीख"], "embedUrl": f"https://www.youtube-nocookie.com/embed/{r_[0]}"} for r_ in YV.get(n, [])[:1] for b_, q_ in ALLB if q_[0] == r_[0] and _re0.fullmatch(r"20\d\d-\d\d-\d\d", b_.get("तारीख", ""))), None)  # v140: खोज में वीडियो की झलक
    ld = json.dumps({"@context": "https://schema.org", "@type": "MusicComposition", **({"subjectOf": _vd} if _vd else {}), "isAccessibleForFree": True, "name": f"चिरजा {n} — {c['t']}", "alternateName": [khojnam.roman(c["t"]), f"Karni Mata Chirja {n}"], "genre": "चिरजा", "inLanguage": "raj", "about": [{"@type": "Thing", "name": t + (" माता" if t != "माताजी" else "")} for t in c["tags"]], "lyrics": {"@type": "CreativeWork", "text": "\n".join(l for s_ in c["s"] for l in s_["l"])}, "url": f"{SITE}/c/{n}/", "isPartOf": {"@type": "Book", "name": NAME}}, ensure_ascii=False)
    nav = (f'<a href="/c/{n-1}/">← {n-1}</a>' if n > 1 else "") + '<a href="/chirja/">सूची</a>' + (f'<a href="/c/{n+1}/">{n+1} →</a>' if n < len(D) else "")
    body = (f'<header class="top"><a class="back" href="/chirja/" data-go aria-label="सूची">‹</a><div class="tt">{JAI}<h1>चिरजा {n}</h1></div>{HZ}</header>'
            f'<div class="terbar noprint" id="tb"><b>टेर</b><div class="tm" id="tm"></div></div>'
            f'<div class="wrap"><div id="flow" data-total="{len(D)}">{article(c)}</div><noscript><div class="nav">{nav}</div></noscript><div class="fend">जय माँ करणी · सभी {len(D)} चिरजाएँ पूरी 🙏</div>{FOOT}</div>')
    page(f"/c/{n}/", f"चिरजा {n} — {c['t']} | {NAME}", f"{' '.join(l for s_ in c['s'] for l in s_['l'])[:110].rsplit(' ', 1)[0]}… चिरजा {n}: {' और '.join(DN.get(t_, t_) for t_ in c['tags'])} की चिरजा के पूरे बोल (लिरिक्स), वीडियो और PDF। {khojnam.roman(c['t'])} — {khojnam.roman(KHOJ_MAA[f'/c/{n}/'])} chirja lyrics.", body,
         f'<script type="application/ld+json">{ld}</script>' + crumb_ld(("चिरजाएँ", "/chirja/"), (f"चिरजा {n}", f"/c/{n}/")))

# 🎵 कलाकार पेज — क्रम: ⭐ → प्राथमिकता → सबसे ज़्यादा सुने गए
KURLS = []
# कलाकार की पहचान-तस्वीर: उनके सबसे ज़्यादा सुने गए वीडियो का YouTube थंबनेल (YouTube से ही, कॉपी नहीं)
def kav(k, cls="kav"):
    if k in chitra.KAL: return chitra.kata(chitra.KAL[k], cls)
    v_ = KPH.get(k, ("", 0))[0]
    return f'<img class="{cls}" src="https://i.ytimg.com/vi/{v_}/mqdefault.jpg" alt="" loading="lazy" decoding="async">' if v_ else f'<span class="{cls} pf">{e(KAL[k]["नाम"][:1])}</span>'
OGMAP.update({f"/kalakar/{k}/": f"https://i.ytimg.com/vi/{chitra.KAL[k][0] if k in chitra.KAL else KPH[k][0]}/hqdefault.jpg" for k in KORDER if KPH.get(k, ("",))[0]})  # WhatsApp में उन्हीं के वीडियो का चित्र
SAME = {}  # इसी नाम से दर्ज दूसरे कलाकार-पेज (आपस में लिंक; मिलाते नहीं — अंदाज़े से कोई पहचान नहीं)
for k in KORDER:
    SAME.setdefault(naam.chabi(KAL[k]["नाम"]), []).append(k)
KTOP = [k for k in KORDER if KAL[k].get("समूह", "चारण") == "चारण"]
def _kli(k, halka=True):
    jo = lambda *x: " · ".join(y for y in x if y)
    if halka:
        return f'<li><a href="/kalakar/{k}/"><span><span class="t">{e(KAL[k]["नाम"])}</span><span class="tags">{e(jo(KAL[k].get("उपाधि", ""), f"{KCNT[k]} वीडियो"))}</span></span></a></li>'
    if KAL[k].get("समूह", "चारण") == "चारण":
        return f'<li><a href="/kalakar/{k}/">{kav(k, "kav sm") if k in chitra.KAL or not KPH.get(k, ("",))[0] else f'<img class="kfl" src="https://i.ytimg.com/vi/{KPH[k][0]}/mqdefault.jpg" alt="" loading="lazy" decoding="async">'}<span><span class="t">{"⭐ " if KAL[k].get("⭐") or KAL[k].get("प्राथमिकता", 9) == 1 else ""}{e(KAL[k]["नाम"])}</span><span class="tags">{e(jo(KAL[k].get("उपाधि", ""), f"{KCNT[k]} वीडियो"))}</span></span><i class="cv">›</i></a></li>'
    return f'<li><a href="/kalakar/{k}/"><span class="n">{"⭐" if KAL[k].get("⭐") or KAL[k].get("प्राथमिकता", 9) == 1 else ("📺" if KAL[k].get("समूह") == "चैनल" else "🎤")}</span><span><span class="t">{e(KAL[k]["नाम"])}</span><span class="tags">{e(jo(KAL[k].get("उपाधि", ""), f"{KCNT[k]} वीडियो"))}</span></span><i class="cv">›</i></a></li>'
_kg = [("🎤 माँ की वंदना करने वाले कलाकार", [k for k in KORDER if KAL[k].get("समूह", "चारण") == "चारण"]), ("📺 चैनल", [k for k in KORDER if KAL[k].get("समूह") == "चैनल"]), ("🎤 अन्य कलाकार", [k for k in KORDER if KAL[k].get("समूह") == "अन्य"])]
# v142: पट्टी में चेहरा वही जो साफ़ है (chitra.KAL), वे पहले; बाकी पर लिखावट से भरा थंबनेल नहीं, सुनहरा माइक
KSTRIP = lambda ks: '<div class="hs kst">' + "".join(f'<a class="ka" href="/kalakar/{k}/">{kav(k) if k in chitra.KAL else f"""<span class="kav pk">{ui.ic("mic")}</span>"""}<b>{e(KAL[k]["नाम"].replace(" जी", ""))}</b><small>{KCNT[k]} वीडियो</small></a>' for k in sorted(ks, key=lambda k: k not in chitra.KAL)) + '</div>'
def _kgrp(i, g, ks):
    li = [_kli(k, i > 0 or j >= 30) for j, k in enumerate(ks)]
    ul = lambda x: f'<ul class="list">{"".join(x)}</ul>'
    if i == 0:  # चारण कलाकार हमेशा खुले; पहले 30, बाकी एक टैप पर
        return f'<h2 class="sec" id="kg0">{g} <small class="cnt">{len(ks)}</small></h2><div class="box kbx">{ul(li[:30])}' + (f'<details class="kdx"><summary>और {len(li) - 30} कलाकार</summary>{ul(li[30:])}</details>' if len(li) > 30 else "") + '</div>'
    return f'<details class="box kbx kdg" id="kg{i}"><summary>{g} <small class="cnt">{len(ks)}</small></summary>{ul(li)}</details>'
_klist = ('<input type="hidden" id="kfind"><p id="kfc" hidden></p>'
          + "".join(_kgrp(i, g, ks) for i, (g, ks) in enumerate(_kg) if ks))
# v99 भजन-सम्राट नियम से: चैनल नहीं, 40+ वीडियो और 20 लाख+ बार सुने गए; पहले विक्रम जी के चार, फिर चारण, फिर दूसरे; हर समूह में ज़्यादा सुने हुए पहले
SAM_V, SAM_S = 40, 2000000
SAMR = SPK + sorted([k for k in KAL if k not in SPK and KAL[k].get("समूह", "चारण") != "चैनल" and KCNT[k] >= SAM_V and KVIEWS[k] >= SAM_S], key=lambda k: (KAL[k].get("समूह", "चारण") != "चारण", -KVIEWS[k]))
SAMN = f"जिनके {SAM_V} से ज़्यादा वीडियो हैं और जो {SAM_S // 100000} लाख से ज़्यादा बार सुने गए। गिनती पूरी होते ही नया नाम अपने-आप जुड़ता है।"
KSAM = "".join(f'<a class="ka" href="/kalakar/{k}/">{kav(k)}<b>{e(KAL[k]["नाम"].split(" (")[0].replace(" जी", ""))}</b><small>{KCNT[k]} वीडियो</small></a>' for k in SAMR if KCNT.get(k))
page("/kalakar/", f"चिरजा गायक — चिरजाएँ सुनें | {NAME}", "करणी माँ की चिरजाएँ और लोक साहित्य गाने वाले कलाकार — उनकी आवाज़ में सुनें, पाठ साथ पढ़ें।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>🎤 चिरजा गायक</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><section class="wal"><h2>भजन-सम्राट</h2><p>{SAMN}</p><div class="ksam">{KSAM}</div></section>{_klist}{FOOT}</div>')
KURLS.append("/kalakar/")
CT = {c["n"]: c["t"] for c in D}
for k in KORDER:
    v = KAL[k]
    mine = [(b_, r_) for b_, r_ in ALLB if b_["कलाकार"] == k]
    groups = {}
    for b_, r_ in mine:
        if b_.get("चिरजा"): continue
        _m = bprim(b_)
        groups.setdefault(b_["ग्रंथ"] if b_.get("ग्रंथ") else (MDN(_m[0]) if _m else "और चिरजाएँ व साहित्य"), []).append((b_, r_))
    html_ = ""
    for g in sorted(groups, key=lambda x: (not groups[x][0][0].get("ग्रंथ"), x == "और चिरजाएँ व साहित्य", -len(groups[x]))):
        _gi = list(groups).index(g)
        html_ += f'<h2 class="sec">{g} <small class="cnt">{len(groups[g])}</small></h2>' + gal([mcard(b_, r_, False) for b_, r_ in groups[g]], f"k-{k}-{_gi}")
    # v69: एक चिरजा = एक पंक्ति (पहले हर रिकॉर्डिंग का अलग कार्ड था); बाकी रिकॉर्डिंग उसी पंक्ति में खुलती हैं
    _cn = collections.defaultdict(list)
    for b_, r_ in mine:
        if b_.get("चिरजा"): _cn[b_["चिरजा"]].append((b_, r_))
    def _kr(n):
        L = sorted(_cn[n], key=lambda x: (bool(x[0].get("शायद")), -(x[1][5] or 0))); sp = next((y for y in SPV.get(n, []) if y[1] == k), None)
        aur = f'<details class="aur"><summary>{len(L)} रिकॉर्डिंग</summary><div class="bjr">{"".join(vtile(b_, r_, r_[4]) for b_, r_ in L)}</div></details>' if len(L) > 1 else ""
        return crow(CN[n], shrota(L), None if sp else L[0][1], "", sp, aur)
    _ns = sorted(_cn, key=lambda n: (not any(y[1] == k for y in SPV.get(n, [])), -max(r_[5] or 0 for _, r_ in _cn[n]), n))
    read_ = (f'<h2 class="sec">इनकी गाई चिरजाएँ <small class="cnt">{len(_ns)}</small></h2>' + dukan("", [_kr(n) for n in _ns], 12)) if _ns else ""
    _gr = {b_["ग्रंथ"].replace(" ", "") for b_, _ in mine if b_.get("ग्रंथ")}
    for x_ in {id(sangrah.VID[r_[0]]): sangrah.VID[r_[0]] for _, r_ in mine if r_[0] in sangrah.VID}.values():  # v70
        read_ += f'<a class="card srow" href="{sangrah.base(x_)}"><span class="n">📜</span><span class="ax"><b>{e(x_["शीर्षक"])} — पूरा पाठ</b><small>{e(sangrah.KV[x_["कवि"]]["नाम"])}</small></span><i class="cv">›</i></a>'
    if k in KOSHK: read_ += f'<a class="card srow" href="{KOSHK[k][0]}"><span class="n">✍️</span><span class="ax"><b>इनकी लिखी {KOSHK[k][1]} रचनाएँ</b><small>गीत, छंद और लेख की सूची</small></span><i class="cv">›</i></a>'
    for st_ in sahitya.load(ROOT) if _gr else []:
        for bk_ in st_.books:
            if any(bk_.d["शीर्षक"].replace(" ", "").startswith(g_) for g_ in _gr):
                read_ += f'<a class="card srow" href="{bk_.base}"><span class="n">📜</span><span class="ax"><b>{e(bk_.d["शीर्षक"])} — पूरा पाठ</b><small>{e(st_.name)}</small></span><i class="cv">›</i></a>'
    _tm = collections.Counter(m_ for m_ in (bprim(b_) for b_, _ in mine) if m_).most_common(1)
    _pool = {r_[1] for _, r_ in MATA[_tm[0][0]]} if _tm else set(KTOP)
    _ok = [x for x in KORDER if x != k and x in _pool and KAL[x].get("समूह", "चारण") == "चारण"][:36]
    if len(_ok) < 6: _ok += [x for x in KTOP if x != k and x not in _ok][:12 - len(_ok)]
    same_ = "".join(f'<a class="chip" href="/kalakar/{x}/">{ui.ic("mic")} {e(KAL[x]["नाम"])} <small>{KCNT[x]}</small></a>' for x in SAME[naam.chabi(v["नाम"])] if x != k)
    same_ = f'<div class="chips wrapc same"><span>इसी नाम से और:</span>{same_}</div>' if same_ else ""
    others = f'<div class="sech"><h2>{(MDN(_tm[0][0][0]) + " को गाने वाले और कलाकार") if _tm else "और कलाकार"}</h2><a href="/kalakar/">सभी ›</a></div>' + KSTRIP(_ok)
    _sp = sum(1 for n in SPV if any(y[1] == k for y in SPV[n])); _nm = e(v["नाम"])
    _kc3 = list(dict.fromkeys(b_["चिरजा"] for b_, _ in sorted(mine, key=lambda z: -(z[0].get("views") or 0)) if b_.get("चिरजा")))[:3]
    _ksx = " · ".join(x_ for x_ in (v.get("उपाधि", ""), f"{len(mine)} वीडियो", f"{vfmt(KVIEWS[k])} बार सुने गए" if KVIEWS[k] >= 1000 else "") if x_) + ("\n\nइनकी आवाज़ में सबसे ज़्यादा सुनी गई:\n" + "\n".join(CT[n_] for n_ in _kc3 if n_ in CT) if _kc3 else "")
    _hero = (f'<section class="wal ksh" data-su="/kalakar/{k}/" data-st="{_nm} — चिरजा गायक" data-sx="{e(_ksx)}">{kav(k, "kav lg")}<div><h1>{_nm}</h1><p>{e(" · ".join(x_ for x_ in (v.get("उपाधि", ""), f"{len(mine)} वीडियो", f"{vfmt(KVIEWS[k])} बार सुने गए" if KVIEWS[k] >= 1000 else "") if x_))}</p>'
             f'<div class="smb"><button class="go" type="button" data-pla="">{ui.ic("play")} {"सब लगातार सुनें" if len(mine) > 1 else "सुनें"}</button>' + (f'<a href="/special/?g={k}">★ साथ गाएँ</a>' if _sp and k in SPK else "") + f'<button class="ksb" type="button" data-sh="sheet">{ui.ic("share")} शेयर</button></div></div></section>')
    page(f"/kalakar/{k}/", " — ".join(x_ for x_ in (v["नाम"], v.get("उपाधि", "")) if x_) + f" | चिरजा | {NAME}", v["नाम"] + (f" ({v['उपाधि']})" if v.get("उपाधि") else "") + f" की आवाज़ में {(MDN(_tm[0][0][0]) + ' की ') if _tm else ''}चिरजाएँ और लोक साहित्य: {len(mine)} वीडियो" + (f", जैसे “{_re0.sub(chr(34), '', mine[0][0]['शीर्षक'])[:60].strip()}”" if mine else "") + "। सुनें और पाठ पढ़ें।",
         f'<header class="top"><a class="back" href="/kalakar/" aria-label="कलाकार">‹</a><div class="tt">{JAI}<div class="h1">{"चैनल" if v.get("समूह") == "चैनल" else "चिरजा गायक"}</div></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{_hero}'
         + (f'<a class="card srow" href="{v["साहित्य"]}"><span class="n">📖</span><span class="ax"><b>इनकी रचनाएँ पढ़ें — साहित्य</b><small>आरती, वांणी और दूसरी रचनाएँ</small></span><i class="cv">›</i></a>' if v.get("साहित्य") else "") + (f'<a class="card srow" href="{gaon_pej.pata(GAY[k])}"><span class="n">{ui.ic("home")}</span><span class="ax"><b>गाँव {e(gaon_pej.naam(GAY[k]))}</b><small>यहाँ के कवि, गायक और इतिहास</small></span><i class="cv">›</i></a>' if k in GAY else "") + f'{read_}{html_}{same_}' + (f'<h2 class="sec">किस माँ की कितनी</h2>{_mchips(mine)}' if _mchips(mine) else "") + others + f'{NAK.kalakar(v)}{FOOT}</div>',
         crumb_ld(("कलाकार", "/kalakar/"), (v["नाम"], f"/kalakar/{k}/")) + ("" if v.get("समूह") == "चैनल" else '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": v["नाम"].removesuffix(" जी"), "alternateName": khojnam.roman(v["नाम"].removesuffix(" जी")), "jobTitle": "चिरजा गायक", "url": f"{SITE}/kalakar/{k}/"}}, ensure_ascii=False) + "</script>"))
    KURLS.append(f"/kalakar/{k}/")

def mstrip(skip=""):
    """माँ के पेजों की पट्टी — माँ, साहित्य और कोश सब जगह यही"""
    return '<div class="chips mstr">' + "".join(f'<a class="chip" href="/mata/{sl}/">{MDN(nm)}</a>' for nm, sl in MORDER if sl != skip) + '</div>'
# 🙏 माँ-वार भजन (v19): हर भजन अपनी माँ के पेज पर भी — चिरजा का tag या CSV का "देवी" खाना
TAGSET = {t for c in D for t in c["tags"]}
SLST = {x["n"]: x for x in SLS}
import parche
_KP = [x for _, l_ in CHARIT["करणी"]["भाग"] for x in l_] if CHARIT else []
_PID = {id(x): (f"p{i}", "/mata/karni/charitra/", "श्री करणी माँ") for i, x in enumerate(_KP, 1)}
for _nm, _sl in MATA:
    if isinstance(CHARIT.get(_nm), list): _PID.update({id(x): (f"p{i}", f"/mata/{_sl}/", MDN(_nm)) for i, x in enumerate(CHARIT[_nm], 1)})
def pring(L, full=False):
    """परचों के गोल बटन"""
    return f'<div class="prr{" hs" if len(L) % 4 and len(L) > 3 else ""}">' + "".join(f'<a href="{_PID[id(x)][1] if full else ""}#{_PID[id(x)][0]}">{parche.ring(x["चिह्न"])}<b>{e(x.get("छोटा") or x["शीर्षक"])}</b></a>' for x in L) + '</div>'
def prcha(x):
    p_, u_, m_ = _PID[id(x)]
    return (f'<div class="pc" id="{p_}" data-su="{u_}#{p_}" data-st="{e(x["शीर्षक"])} — {e(m_)}" data-sx="{e(x["पाठ"])}"><div class="pch">{parche.ring(x["चिह्न"], "sm")}<b>{e(x["शीर्षक"])}</b><button class="pcs" type="button" data-sh="wa" aria-label="यह परचा WhatsApp पर भेजें">{ui.ic("wa")}</button></div><p>{e(x["पाठ"])}</p>' + (('<div class="pcl">' + "".join(f'<a href="{slsu(n)}">{e(SLST[n]["टेर"][:34])}{"…" if len(SLST[n]["टेर"]) > 34 else ""}</a>' for n in x["चिरजा"][:3]) + '</div>') if x["चिरजा"] else "") + '</div>')
_ksrc = f'<p class="psrc">आधार: <a href="/sahitya/sohandan-ji/">शक्ति लीला सागर</a>, सोहनदान जी सिंहढायच, देशनोक</p>'
_kd_ = [c for c in D if c["tags"][0] == "करणी"]; _vd = {n for _, _, l_ in parche.VISHAY for n in l_}
VISH = [(t_, i_, [D[n - 1] for n in l_]) for t_, i_, l_ in parche.VISHAY]
assert all(c["tags"][0] == "करणी" for _, _, l_ in VISH for c in l_) and len(_vd) == sum(len(l_) for _, _, l_ in VISH)
VISH.append(("अरज और महिमा", "trishul", [c for c in _kd_ if c["n"] not in _vd]))
def katha_box(nm, sl):
    k = CHARIT.get(nm)
    if not k: return ""
    if isinstance(k, dict):
        n = sum(len(x) for _, x in k["भाग"]); t = [next(x for x in _KP if x["छोटा"] == y) for y in parche.MUKHYA]
        return (f'<h2 class="sec" id="katha">🌟 माँ के परचे <small class="cnt">{n}</small></h2><div class="box prb">{pring(t, True)}<a class="btn go" href="/mata/{sl}/charitra/">माँ की जीवन-कथा और सभी {n} परचे ›</a></div>'
                '<div class="chips vsc">' + "".join(f'<a class="chip" href="/mata/karni/vishay/#v{i}">{e(v_[0])} <small>{len(v_[2])}</small></a>' for i, v_ in enumerate(VISH, 1)) + '</div>')
    return f'<h2 class="sec" id="katha">🌟 माँ के परचे <small class="cnt">{len(k)}</small></h2>{pring(k) if len(k) > 3 else ""}<div class="box pcb">{"".join(prcha(x) for x in k)}{_ksrc}</div>'
if CHARIT:
    _kc = CHARIT["करणी"]; _i = 0; _kh = ""
    for t_, l_ in _kc["भाग"]:
        _i += 1; _ph = {3: 2, 4: 6, 5: 5, 6: 3, 7: 8}.get(_i); _x = ASLI["karni"][_ph - 1] if _ph else 0
        _kh += f'<h2 class="sec chh" id="b{_i}"><span>{"०१२३४५६७८९"[_i]}</span>{e(t_)}</h2>' + (f'<a class="chp" href="/about/#photo"><img src="{img(f"asli/karni-{_ph}")}" alt="{e(_x["jagah"])}" loading="lazy" decoding="async"><small>{e(_x["jagah"])} · फ़ोटो: {e(" · ".join(dict.fromkeys(_by(z) for z in _x["src"])))}</small></a>' if _ph else "") + f'<div class="box pcb">{"".join(map(prcha, l_))}</div>'
    _kn = sum(len(x) for _, x in _kc["भाग"])
    _kd = '<h2 class="sec">इसी पुस्तक के दोहे</h2><div class="box pcb">' + "".join(f'<div class="pc dhq"><p>{"<br>".join(e(y.strip()) for y in _re0.split(r"(?<=[।.]) (?=[^ ])", d_, maxsplit=1))}</p><small>{e(s_)}</small></div>' for s_, d_ in _kc["दोहे"]) + '</div>'
    page("/mata/karni/charitra/", f"श्री करणी माँ — जीवन और परचे | {NAME}", "सुवाप में जन्म, साठीका, देशनोक की स्थापना, झगड़ू शाह की नाव, राव शेखा, दशरथ मेघवाल और दूसरे परचे — श्री करणी माँ की जीवन-कथा।",
         f'<header class="top"><a class="back" href="/mata/karni/" aria-label="करणी माँ">‹</a><div class="tt">{JAI}<h1>श्री करणी माँ</h1><div class="hsub">जीवन और परचे · {_kn} प्रसंग</div></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{pban("mata-karni") or mshow("karni", "श्री करणी माँ")}'
         f'<section class="mshare" data-su="/mata/karni/charitra/" data-st="श्री करणी माँ — जीवन और परचे" data-sx="जय श्री करणी माँ! 🙏 माँ के जीवन और परचों के {_kn} प्रसंग सरल हिन्दी में पढ़िए और भक्तों तक पहुँचाइए।"><p>माँ की यह कथा भक्तों को भेजिए</p><div><button class="msw" type="button" data-sh="wa">{ui.ic("wa")}<span>WhatsApp पर भेजें</span></button><button class="msq" type="button" data-sh="sheet">{ui.ic("share")}<span>QR व लिंक</span></button></div></section>'
         f'<div class="chips wrapc">{"".join(f"""<a class="chip" href="#b{i_}">{e(t_)} <small>{len(l_)}</small></a>""" for i_, (t_, l_) in enumerate(_kc["भाग"], 1))}</div>{_kh}{_kd}{_ksrc}'
         f'<a class="card srow" href="/mata/karni/"><span class="n">🙏</span><span class="ax"><b>श्री करणी माँ की चिरजाएँ</b><small>पढ़ें और सुनें</small></span><i class="cv">›</i></a>{FOOT}</div>',
         crumb_ld(("माँ का गुणगान", "/mata/"), ("श्री करणी माँ", "/mata/karni/"), ("जीवन और परचे", "/mata/karni/charitra/")))
    KURLS.append("/mata/karni/charitra/")
    _vr = lambda c: crow(c, nvid(c["n"]))
    page("/mata/karni/vishay/", f"करणी माँ की चिरजाएँ — विषय से | {NAME}", "करणी माँ की चिरजाएँ विषय से: जन्म, ब्याव, परचे, देशाण और ओरण, दर्शन, आरती, अरज।",
         f'<header class="top"><a class="back" href="/mata/karni/" aria-label="करणी माँ">‹</a><div class="tt">{JAI}<h1>श्री करणी माँ</h1><div class="hsub">विषय से · {gin(len(_kd_))}</div></div>{HZ}</header><div class="wrap" data-sahitya>'
         '<div class="prr">' + "".join(f'<a href="#v{i}">{parche.ring(ic_)}<b>{e(t_)}</b></a>' for i, (t_, ic_, l_) in enumerate(VISH, 1)) + '</div>'
         + "".join(f'<h2 class="sec" id="v{i}">{e(t_)} <small class="cnt">{len(l_)}</small></h2><ul class="list card">{"".join(map(_vr, l_))}</ul>' for i, (t_, _, l_) in enumerate(VISH, 1)) + f'{FOOT}</div>',
         crumb_ld(("माँ का गुणगान", "/mata/"), ("श्री करणी माँ", "/mata/karni/"), ("विषय से", "/mata/karni/vishay/")))
    KURLS.append("/mata/karni/vishay/")
if SLS:  # पुस्तक के क्रम से सूची; हर पंक्ति अपनी चिरजा के पेज पर (पाठ और वीडियो वहीं)
    _slr = lambda x: (f'<li class="cr" id="ch{x["n"]}"><a href="/c/{x["साइट"]}/"><span class="n">{x["n"]}</span><span><span class="t">{e(x["टेर"])}</span><span class="tags">{e(" · ".join(y for y in (DN.get(x["माँ"], x["माँ"]), x.get("विषय", ""), "" if x["कवि"].startswith("सोहनदान") else x["कवि"]) if y))} · साइट पर चिरजा {x["साइट"]}</span></span></a>{cth(x["साइट"])}</li>')
    page(SLSU, f"शक्ति लीला सागर — 107 चिरजाएँ, सोहनदान जी सिंहढायच | {NAME}", "देशनोक के कवि सोहनदान जी सिंहढायच की पुस्तक शक्ति लीला सागर की 107 चिरजाएँ — पाठ, माँ, विषय और वीडियो।",
         f'<header class="top"><a class="back" href="/sahitya/sohandan-ji/" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>शक्ति लीला सागर</h1><div class="hsub">107 चिरजाएँ · सोहनदान जी सिंहढायच</div></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya><p class="intro">पुस्तक के क्रम से सभी चिरजाएँ और आरतियाँ।</p><ul class="list card">{"".join(map(_slr, SLS))}</ul>{FOOT}</div>',
         crumb_ld(("साहित्य", "/sahitya/"), ("सोहनदान जी", "/sahitya/sohandan-ji/"), ("शक्ति लीला सागर", SLSU)))
    KURLS.append(SLSU)
    _dk = collections.Counter(x["माँ"] for x in SLS)
    sahitya.SANTX["sohandan-ji"] = (f'<h2 class="sec">चिरजाएँ</h2><a class="card srow" href="{SLSU}"><span class="n">📖</span><span class="ax"><b>शक्ति लीला सागर — 107 चिरजाएँ</b><small>पूरा पाठ और वीडियो</small></span><i class="cv">›</i></a>'
         '<a class="card srow" href="/mata/karni/charitra/"><span class="n">🌟</span><span class="ax"><b>करणी माँ का जीवन और परचे</b><small>इसी पुस्तक के आधार पर, सरल हिन्दी में</small></span><i class="cv">›</i></a>'
         + pring([next(x for x in _KP if x["छोटा"] == y) for y in parche.MUKHYA], True) +
         '<div class="chips wrapc">' + "".join(f'<a class="chip" href="/chirja/?d={m_}">{e(DN.get(m_, m_))} <small>{n_}</small></a>' for m_, n_ in _dk.most_common()) + '</div>')
if KRN:  # v154: करणीन्द्र-कला-प्रकाश की सूची; पूरा पाठ नहीं (अनुमति और साफ़ पन्नों का इंतज़ार)
    _kbj = json.loads((ROOT / "data/bhajan.json").read_text(encoding="utf-8")); _kvt = {x["यूट्यूब"][-11:]: _kbj["कलाकार"].get(x["कलाकार"], {}).get("नाम", "") for x in _kbj["भजन"]}
    def _krr(x):
        v = next((v_ for v_ in x.get("वीडियो", []) if v_ in _kvt), ""); s_ = x.get("साइट")
        nm = f'<span class="t">{e(x["टेर"])}</span><span class="tags">{e(x["माँ"])} · पन्ना {e(x["पन्ना"])}{f" · पूरा पाठ: चिरजा {s_}" if s_ else ""}</span>'
        aw = (f'<button class="yt bj cth noprint" type="button" data-v="{v}" data-n="" data-k="" data-a="{e(_kvt[v])}" data-t="{e(x["टेर"])}" aria-label="{e(x["टेर"])} सुनें"><img src="https://i.ytimg.com/vi/{v}/mqdefault.jpg" alt="" loading="lazy" width="320" height="180"><i class="pb">{ui.ic("play")}</i></button>' if v else cth(s_) if s_ else "")
        return f'<li class="cr" id="p{x["n"]}">' + (f'<a href="/c/{s_}/"><span class="n">{x["n"]}</span><span>{nm}</span></a>' if s_ else f'<div class="crx"><span class="n">{x["n"]}</span><span>{nm}</span></div>') + aw + '</li>'
    _kb = collections.OrderedDict()
    for x in KRN: _kb.setdefault(x["कवि"], []).append(x)
    _kin = {"हिंगलाजदान जागावत": "जन्म वि.सं. 1944 की कार्तिक गोपाष्टमी, गाँव चारणवास। पुस्तक के मुख्य रचयिता।", "मोहन कुँवरि": "हिंगलाजदान जी जागावत की पुत्री।", "चिमन कुँवरि": "जोधपुर के गणेशदान जी आसिया की धर्मपत्नी। इसी पुस्तक को छपवाने वाली, और इन चिरजाओं की रचयिता।"}
    page(KRNU, f"करणीन्द्र-कला-प्रकाश — {len(KRN)} चिरजाएँ, हिंगलाजदान जागावत | {NAME}", "वि.सं. 2010 में छपी पुस्तक करणीन्द्र-कला-प्रकाश की चिरजाओं की सूची: हिंगलाजदान जागावत, चिमन कुँवरि और मोहन कुँवरि, रचयिता के नाम के साथ।",
         f'<header class="top"><a class="back" href="/chirja/" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>करणीन्द्र-कला-प्रकाश</h1><div class="hsub">{len(KRN)} चिरजाएँ · वि.सं. 2010</div></div>{HZ}</header><div class="wrap" data-sahitya>'
         '<p class="intro">करणी माँ और इन्द्र बाईसा की चिरजाओं की पुरानी छपी पुस्तक। यहाँ हर चिरजा की टेर और उसके रचयिता का नाम है। जिनका वीडियो मिला, तस्वीर दबाकर सुनिए।</p><p class="psrc">संपादक: जुगलकिशोर मिश्र; उप-संपादक: रामनाथदान बारहठ, हाथीपुरा · प्रकाशक: चिमन कुँवरि आढी, जोधपुर · पहली छपाई, 1000 प्रतियाँ, आश्विन नवरात्रि वि.सं. 2010</p>'
         + "".join(f'<h2 class="sec">{e(k_)} <small class="cnt">{len(l_)}</small></h2><p class="intro">{e(_kin[k_])}</p><ul class="list card">{"".join(map(_krr, l_))}</ul>' for k_, l_ in _kb.items())
         + '<div class="box"><p><b>आभार:</b> इन चिरजाओं का पूरा श्रेय इनके रचयिताओं और उनके परिवार को है। यह सूची सिर्फ़ ज्ञान संवर्धन के लिए है। पूरा पाठ परिवार की अनुमति मिलने पर लगेगा।</p>'
         f'<p>आप इनके परिवार से हैं, या कुछ जोड़ना-सुधारना हो तो विक्रम चारण को बताएँ: <a href="https://wa.me/919509553600">9509553600</a></p></div>{FOOT}</div>',
         crumb_ld(("चिरजाएँ", "/chirja/"), ("करणीन्द्र-कला-प्रकाश", KRNU)))
    KURLS.append(KRNU)
JHROOP = {"karni": "lal", "aavad": "jais", "hinglaj": "sang", "indra-baisa": "chandi", "rajal": "sang", "deval": "jais", "khodiyar": "lal", "mogal": "chandi", "sonal": "jais", "saini": "sang", "gatrad": "lal", "chalkanechi": "jais", "bayan": "chandi", "chandu": "lal"}  # v202: किस माँ का झरोखा किस रूप का (tools/dharohar.py)
def jharokha(L, aria, rup="lal"):
    """गेरू की दीवार में झरोखा; फ़ोटो app.js homeShow() बदलता है. L = [(चित्र, नाम, जगह/श्रेय, पता)]"""
    return ('<section class="jh"><div class="show" id="show" role="region" aria-label="' + aria + '"><div class="shw">' + "".join(
        f'<a class="sld{" on" if i == 0 else ""}" href="{u}"{' target="_blank" rel="noopener"' if u.startswith("http") else ""}>' + (chitra.kata(src, "", .985) if isinstance(src, tuple) else '<img ' + (f'src="{src}" fetchpriority="high"' if i == 0 else f'data-src="{src}"') + f' alt="{e(t)}" decoding="async">') + f'<span class="cap"><b>{e(t)}</b><small>{e(x)}</small></span></a>' for i, (src, t, x, u) in enumerate(L))
        + '</div>' + ('<button class="shp" type="button" aria-label="चित्र रोकें या चलाएँ">' + ui.ic("pause") + '</button>' if len(L) > 1 else "") + '<div class="dots" aria-hidden="true">' + "".join(f'<i{" class=on" if i == 0 else ""}></i>' for i in range(len(L))) + '</div></div>' + f'<img class="jhf" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" data-lz="/img/roop/jb-{rup}.webp" alt="" width="640" height="870" decoding="async"></section>')
def chhota(stem, w, h, x=None, q=64):
    """फ़ोटो का ठीक उतना हिस्सा और नाप जितना दिखना है (कम डेटा); x = मूरत कहाँ, बाएँ से %"""
    d_ = stem.startswith("asli/") and img("darshan/" + stem[5:]); u = d_ or img(stem)
    if (w, h) == (212, 240) and (z_ := img("darshan/" + stem.split("/")[1].removesuffix("-1") + "-t")): d_ = u = z_  # v178: छोटे झरोखे का अपना चुना हिस्सा
    if not u: return ""
    x = 50 if d_ else chitra.NAZAR.get(stem, 50) if x is None else x
    f_ = OUT / "img/j" / f"{stem.replace('/', '-')}-{w}x{h}-{hashlib.md5((OUT / u.lstrip('/')).read_bytes() + str((x, q)).encode()).hexdigest()[:5]}.webp"  # नाम में छाप: फ़ोटो बदले तो नया पता
    if not f_.exists():
        im = Image.open(OUT / u.lstrip("/")).convert("RGB"); W0, H0 = im.size; k_ = min(W0 / w, H0 / h); cw, ch = w * k_, h * k_; l_ = max(0, min(W0 - cw, W0 * x / 100 - cw / 2)); t_ = (H0 - ch) * (.12 if d_ else .18 if H0 > W0 else .5)
        f_.parent.mkdir(parents=True, exist_ok=True); im.crop((int(l_), int(t_), int(l_ + cw), int(t_ + ch))).resize((w, h), Image.LANCZOS).save(f_, "WEBP", quality=q, method=5)
    return f"/img/j/{f_.name}"
def maa_img(sl):
    """माँ की छोटी मेहराब: असली फ़ोटो → उनके वीडियो का चुना थंबनेल → चित्र"""
    st = f"asli/{sl}-1" if asl(sl, 1) else f"asli/{sl}" if img(f"asli/{sl}") else None
    if not st and sl in chitra.MAA: return chitra.kata(chitra.MAA[sl], "", 1.14)
    u = chhota(st or ("devi/" + sl if img("devi/" + sl) else "page/mata-" + sl), 212, 240)
    return f'<img src="{u}" alt="" loading="lazy" decoding="async" width="212" height="240">' if u else f'<span class="mph mph-{sl}">{ui.ic("temple")}</span>'
def maa_jh(sl, nm):
    """माँ के पेज का झरोखा: असली फ़ोटो (श्रेय सहित) → चुना हुआ थंबनेल → चित्र"""
    L = [(chhota(f"asli/{sl}-{i}", 640, 630, None, 56), x["jagah"], "फ़ोटो: " + " · ".join(dict.fromkeys(_by(z) for z in x["src"])), "/about/#photo") for i, x in enumerate(ASLI.get(sl, []), 1) if asl(sl, i)]
    if sl in chitra.MAA and not L:
        x = chitra.MAA[sl]; L = [((x[0], max(136, min(344, x[1])), 180, 270), x[4], "वीडियो से · YouTube", f"https://www.youtube.com/watch?v={x[0]}")]
    if not L and img("devi/" + sl): L = [(chhota("devi/" + sl, 640, 630), nm, "", "#kalakar")]
    if not L and img("page/mata-" + sl): L = [(chhota("page/mata-" + sl, 640, 630), "जय " + nm, "", "/about/#photo")]
    return (jharokha(L, nm + " के दर्शन", JHROOP.get(sl, "lal")) + '<div class="jhb"></div>') if L else ""
def mj(nm, sl, x, u=None): return f'<a class="mj" href="{u or f"/mata/{sl}/"}"><span class="ar">{maa_img(sl)}<img class="jf" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" data-lz="/img/roop/jh-{JHROOP.get(sl, "lal")}.webp" alt="" width="300" height="410" decoding="async"></span><b>{nm}</b><small>{x}</small></a>'
for (nm, sl), l in MATA.items():
    any_ = [x for x in l if x[0].get("वर्ग") == "अन्य"]; l = [x for x in l if x[0].get("वर्ग") != "अन्य"]  # प्रवचन, स्वागत, लाइव → सबसे नीचे
    neeche = nm == "देवल"  # पुस्तक का प्रसंग बिना उभारे, नीचे
    ours = [x for x in l if x[0].get("चिरजा")]; more = [x for x in l if not x[0].get("चिरजा")]
    sec = lambda t, xs, j: (f'<h2 class="sec">{t} <small class="cnt">{len(xs)}</small></h2>' + gal([mcard(b_, r_) for b_, r_ in xs], f"m-{sl}-{j}")) if xs else ""
    path_ = [c for c in D if c["tags"][0] == nm]
    _b6 = sorted(path_, key=lambda c: -len(YV.get(c["n"], ())))[:6]; path_ = _b6 + [c for c in path_ if c not in _b6]  # सबसे ज़्यादा गाई जाने वाली पहले, बाकी नंबर से
    _row = lambda c: crow(c, nvid(c["n"]))
    _ka = collections.Counter(r_[1] for _, r_ in l)
    _kk = sorted(_ka, key=lambda k: (KAL[k].get("समूह", "चारण") != "चारण", KAL[k].get("प्राथमिकता", 9), -_ka[k]))[:48]
    hub = '<nav class="hub" aria-label="इस पेज पर">' + ('<a href="#katha">परचे</a>' if CHARIT.get(nm) and not neeche else "") + (f'<a href="#padhen">पढ़ें <small>{len(path_)}</small></a>' if path_ else "") + f'<a href="#kalakar">कलाकार <small>{len(_ka)}</small></a><a href="#sunen">वीडियो <small>{len(l) - len(ours) if len(more) else len(l)}</small></a>' + (f'<a href="#purane">पुराने कवि <small>{len(sangrah.maa_rachna(sl))}</small></a>' if sangrah.maa_rachna(sl) else '<a href="#sahitya">साहित्य</a>') + ('<a href="#dham">धाम</a>' if DHAM.get(nm) else "") + '</nav>'
    top = ""
    if path_:
        top += f'<h2 class="sec" id="padhen">पढ़ें और साथ गाएँ <small class="cnt">{gin(len(path_))}</small></h2>' + dukan("", [_row(c) for c in path_], 8)
    top += '<h2 class="sec" id="kalakar">🎤 ' + MDN(nm) + ' का वंदन करने वाले कलाकार</h2><div class="hs kst">' + "".join(f'<a class="ka" href="/kalakar/{k}/">{kav(k)}<b>{e(KAL[k]["नाम"].replace(" जी", ""))}</b><small>{_ka[k]} वीडियो</small></a>' for k in _kk) + '</div><span id="sunen"></span>'
    _sf = ROOT / f"assets/img/samuh/{sl}.webp"  # v72: पुरानी समूह-फ़ोटो (विक्रम जी की हाँ 25-12-2026), छूते ही पूरी स्क्रीन
    foto_ = ""
    if _sf.exists():
        _w, _h = Image.open(_sf).size; _c = f"{MDN(nm)} की पुरानी समूह-फ़ोटो"
        foto_ = f'<h2 class="sec" id="samuh">पुरानी तस्वीर</h2><figure class="tau"><a class="bada" href="/img/samuh/{sl}.webp" data-bada="{_c}"><img src="/img/samuh/{sl}.webp" alt="{_c}" width="{_w}" height="{_h}" loading="lazy" decoding="async"></a><figcaption>{_c}. छूकर पूरी स्क्रीन पर देखें।</figcaption></figure>'
    sah_ = (foto_ + sangrah.maa_box(sl) + '<h2 class="sec" id="sahitya">📚 साहित्य व ज्ञान-कोश</h2><div class="duo">'
            '<a class="dcard" href="/sahitya/isardas-ji/deviyaan/"><b>📜 देवियांण</b><small>महात्मा ईसरदास जी</small></a>'
            + (f'<a class="dcard" href="/chirja/?d={nm}#kdevi"><b>📚 और रचनाएँ</b><small>{MDN(nm)} — गीत, छंद, लेख</small></a><a class="dcard" href="/kosh/maa/"><b>📚 ज्ञान-कोश</b><small>कवियों की स्तुतियाँ</small></a><a class="dcard" href="/chirja/"><b>🪔 सभी {len(D)} चिरजाएँ</b><small>नंबर से खोलें</small></a>' if nm in TAGSET else '<a class="dcard" href="/kosh/"><b>📚 ज्ञान-कोश</b><small>कवि, ग्रंथ, गीत, छंद</small></a>') + '</div>')
    if any("वर्ग" in x[0] for x in l):
        _v = lambda k: [x for x in l if x[0].get("वर्ग", "चिरजा") == k]
        vids_ = sec(f"🎵 {MDN(nm)} की चिरजाएँ", _v("चिरजा"), 1) + sec(f"📜 {MDN(nm)} के छंद और काव्य", _v("छंद"), 2) + sec(f"🪔 {MDN(nm)} की आरती", _v("आरती"), 3)
    else:  # v69: हमारी चिरजाओं की हर रिकॉर्डिंग का अलग कार्ड नहीं — वे ऊपर की पंक्तियों और चिरजा के पेज पर हैं; यहाँ सबसे ज़्यादा सुनी 12
        _ob, _sv = [], set()
        for b_, r_ in sorted(ours, key=lambda x: -(x[1][5] or 0)):
            if r_[0] not in _sv and not b_.get("शायद"): _sv.add(r_[0]); _ob.append((b_, r_))
        vids_ = (f'<h2 class="sec">सबसे ज़्यादा सुनी</h2><div class="bjr hot2">{"".join(vtile(b_, r_, CT[b_["चिरजा"]], f"{r_[2]} · {vfmt(r_[5])} बार") for b_, r_ in _ob[:12])}</div>' if len(_ob) > 3 else "") + sec("और चिरजाएँ व स्तुतियाँ", more, 2)
    _pr = "".join(f'<p><b>{e(x["शीर्षक"])}</b><br>{e(x["पाठ"])}</p>' for x in CHARIT.get(nm, [])) if neeche else ""
    anya_ = ('<details class="box anya" id="anya"><summary>अन्य विवरण <small class="cnt">' + str(len(any_)) + ' वीडियो</small></summary><p class="intro">प्रवचन, स्वागत, लाइव कार्यक्रम और प्रसंग</p>' + _pr + (_ksrc if _pr else "") + gal([mcard(b_, r_) for b_, r_ in any_], f"m-{sl}-9") + '</details>') if any_ or _pr else ""
    OGMAP[f"/mata/{sl}/"] = f"/og/m-{sl}.jpg"
    # v49: इसी माँ का पेज श्रद्धालुओं को भेजना
    jhalak.maa(sl, MDN(nm)); _mj = (jhalak.MJ.get(sl) or [None])[0]; _gn = (f"{gin(len(path_))} पूरे पाठ के साथ, और " if path_ else "") + f"{len(l):,} वीडियो एक जगह।"
    _sx = f"{_mj[0]}।\n\n{_mj[1]}\n({_mj[3]})\n\n{_gn}" if _mj else _gn  # v158: माँ की महिमा अपने साहित्य की पंक्ति से
    _spn = sum(1 for n in SPV if CN[n]["tags"][0] == nm)
    msh_ = (f'<section class="mshare mkm" data-su="/mata/{sl}/" data-st="{MDN(nm)} — चिरजाएँ व स्तुतियाँ" data-sx="{e(_sx)}">'
            f'<button class="go" type="button" data-pla="">{ui.ic("play")} सब सुनें</button>' + (f'<a class="spa" href="/special/?m={sl}">★ साथ गाएँ</a>' if _spn > 1 else "")
            + f'<button class="ib wa" type="button" data-sh="wa" aria-label="यह पेज WhatsApp पर भेजें">{ui.ic("wa")}</button><button class="ib" type="button" data-sh="sheet" aria-label="QR, लिंक और दूसरे ऐप">{ui.ic("share")}</button></section>')
    page(f"/mata/{sl}/", f"{MDN(nm)} — चिरजा व स्तुति | {NAME}", f"{MDN(nm)} की चिरजाएँ और स्तुतियाँ — भक्त कलाकारों की आवाज़ में सुनें, पाठ पढ़ें।",
         f'<header class="top"><a class="back" href="/mata/" aria-label="माँ">‹</a><div class="tt">{JAI}<h1>{MDN(nm)}</h1></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{maa_jh(sl, MDN(nm))}{msh_}{hub}{jhalak.maa(sl, MDN(nm))}{"" if neeche else katha_box(nm, sl)}{top}{vids_}<!--CHHAND:{sl}-->{suno.maa_row(ROOT, sl, MDN(nm))}{NAK.mata_box(nm, sl, MDN(nm))}{('<a class="card srow adcard" href="/aarti-darshan/' + sl + '/"><span class="n">🪔</span><span class="ax"><b>लाइव आरती दर्शन — ' + MDN(nm) + '</b><small>' + str(len(ADG[(nm, sl)])) + ' वीडियो · नए पहले</small></span><i class="cv">›</i></a>') if (nm, sl) in ADG else ""}{KDWAR() if nm == "करणी" or "इन्द्र" in nm or "इंद्र" in nm else ""}{sah_}{anya_}{dham_box(nm)}<h2 class="sec">और देवी शक्तियाँ</h2>{mstrip(sl)}{FOOT}</div>',
         crumb_ld(("माँ का गुणगान", "/mata/"), (MDN(nm), f"/mata/{sl}/")))
    KURLS.append(f"/mata/{sl}/")
def mimg(sl):
    u = dimg(sl) or img("page/mata-" + sl)
    return f'<img src="{u}" alt="" loading="lazy" decoding="async" width="320" height="160">' if u else f'<span class="mph mph-{sl}">{ui.ic("temple")}</span>'
_npath = collections.Counter(c["tags"][0] for c in D)
_mt = "".join(mj(MDN(nm), sl, " · ".join(x_ for x_ in (gin(_npath[nm]) if _npath.get(nm) else "", f"{len(MATA[(nm, sl)])} वीडियो") if x_)) for nm, sl in MORDER)
page("/mata/", f"माँ का गुणगान — {len(MORDER)} देवी शक्तियाँ | {NAME}", "करणी, आवड़, हिंगलाज, देवल, राजल, इंद्र बाईसा, चंदू माँ — हर माँ की चिरजाएँ और स्तुतियाँ एक जगह।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>माँ का गुणगान</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><div class="mjg">{_mt}</div>' + ('<a class="card srow" href="/youtube/"><span class="n">📺</span><span class="ax"><b>YouTube पर चिरजा चैनल</b><small>माँ के हिसाब से सैकड़ों चैनल</small></span><i class="cv">›</i></a>' if NAK.ok else "") + f'{FOOT}</div>')
KURLS.append("/mata/")
# v42.1: लाइव आरती दर्शन — मुख्य पेज पर माँ के बटन (चित्र + गिनती), हर माँ का अपना पेज /aarti-darshan/<माँ>/
if AD:
    def _adname(nm, sl): return "दूसरी शक्तियाँ" if sl == "anya" else MDN(nm)
    def _adcards(L_): return [f'<div class="kc">{ytcard(x["v"], "", x.get("ch", ""), " · ".join(y for y in (x.get("d", ""), (vfmt(x["views"]) + " बार देखा गया") if x.get("views") else "") if y), x["t"], "", x["t"][:70])}</div>' for x in L_]
    _btn = "".join(mj(_adname(nm, sl), sl, f"{len(L_)} दर्शन", f"/aarti-darshan/{sl}/") for (nm, sl), L_ in ADG.items())
    _latest = sorted(AD, key=lambda x: x.get("d", ""), reverse=True)
    page("/aarti-darshan/", f"लाइव आरती दर्शन — माँ के हिसाब से | {NAME}", "श्री करणी माँ देशनोक, राजल बाईसा मानासी धाम, गीगाई माता, आवड़ माँ, हिंगलाज और दूसरी शक्तियों की लाइव आरती व दर्शन — माँ चुनिए।",
         f'<header class="top"><a class="back" href="/mata/" aria-label="माँ">‹</a><div class="tt">{JAI}<h1>🪔 लाइव आरती दर्शन</h1><div class="hsub">{len(ADG)} माँ · {len(AD)} वीडियो</div></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{pban("aarti-darshan")}<p class="intro">माँ चुनिए — मंदिरों की रोज़ की आरती, जोत, श्रृंगार और मेले के लाइव वीडियो, नए पहले। चिरजाएँ अलग हैं।</p><h2 class="sec">माँ चुनें</h2><div class="mjg">{_btn}</div>'
         f'<h2 class="sec">🆕 सबसे नए लाइव दर्शन</h2>{gal(_adcards(_latest), "aarti-new", 12)}{FOOT}</div>')
    KURLS.append("/aarti-darshan/")
    _chip = lambda cur: "".join(f'<a class="chip{" on" if sl == cur else ""}" href="/aarti-darshan/{sl}/">{_adname(nm, sl)} <small>{len(L_)}</small></a>' for (nm, sl), L_ in ADG.items())
    for (nm, sl), L_ in ADG.items():
        dn_ = _adname(nm, sl)
        page(f"/aarti-darshan/{sl}/", f"{dn_} — लाइव आरती दर्शन | {NAME}", f"{dn_} की लाइव आरती, जोत और दर्शन के {len(L_)} वीडियो — नए पहले।",
             f'<header class="top"><a class="back" href="/aarti-darshan/" aria-label="सब माँ">‹</a><div class="tt">{JAI}<h1>🪔 {dn_}</h1><div class="hsub">लाइव आरती दर्शन · {len(L_)} वीडियो</div></div>{HZ}</header>'
             f'<div class="wrap" data-sahitya><div class="chips adchips">{_chip(sl)}</div>' + (f'<a class="card srow" href="/mata/{sl}/"><span class="n">📖</span><span class="ax"><b>{dn_} की चिरजाएँ</b><small>पाठ और वीडियो</small></span><i class="cv">›</i></a>' if sl in _ord else "") +
             f'{gal(_adcards(L_), "aarti-" + sl, 24)}{FOOT}</div>')
        KURLS.append(f"/aarti-darshan/{sl}/")
_yn, _yb = NAK.page_body(MORDER, MDN) if NAK.ok else (0, "")
if _yn:
    page("/youtube/", f"YouTube पर चिरजा चैनल — {_yn} चैनल | {NAME}", "करणी, आवड़, इंद्र बाईसा, देवल, सोनल और दूसरी माताजी की चिरजा डालने वाले YouTube चैनल — माँ के हिसाब से।",
         f'<header class="top"><a class="back" href="/mata/" aria-label="माँ">‹</a><div class="tt">{JAI}<h1>📺 YouTube पर चिरजा चैनल</h1></div>{HZ}</header>'
         f'<div class="wrap" data-sahitya>{_yb}{FOOT}</div>')
    KURLS.append("/youtube/")
suno.load(ROOT, OUT, mj=mj, maa=MDN, svg=lambda k: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{sangrah.IK[k]}</svg>', yt=ytcard, gin=vfmt, more=gal, purana=lambda v: vsun(v), chehra=lambda k, c: sangrah.chehra(sangrah.kavi_dict(k), c), vishay=lambda v: sangrah.VS[v]["नाम"] if v in sangrah.VS else "",
          kosh_pata=lambda i: kosh.LOC.get(kpaath.ROW[i]["u"].replace(kosh.SRC, ""), "") if i in kpaath.ROW else "", naam=lambda i: kpaath.ROW[int(i[2:])]["t"].split(" – ")[0] if i[1] == "/" and i[0] == "k" else sangrah.RC[tuple(i.split("/"))]["शीर्षक"] if tuple(i.split("/")) in sangrah.RC else {"g/hariras": "हरिरस", "g/deviyaan": "देवियांण"}.get(i, ""))
_sb = []
for b_, r_ in ALLB:
    _m = bprim(b_)
    _lab = ("चिरजा " + str(b_["चिरजा"]) + ": " + CT.get(b_["चिरजा"], "")) if b_.get("चिरजा") else (b_.get("रचना") or r_[4])
    _sb.append([r_[0], _lab[:80], r_[1], r_[7], b_.get("चिरजा", ""), _m[1] if _m else ""])
_sb += suno.khoj_rows()
import khoj as _khoj  # v74: वीडियो के नाम की खोज टुकड़ों में (पहले एक ही 625 KB की फ़ाइल थी)
_khoj.pothi(OUT, "vid", _sb, [r_[1] + " " + KAL[r_[2]]["नाम"] if r_[2] in KAL else r_[1] for r_ in _sb])
def _foto(sl):
    """स्टेटस-फ़ोटो के झरोखे में: अपनी जगह की तस्वीर (YouTube की नहीं — canvas में नहीं आ सकती) और श्रेय"""
    if asl(sl, 1): return [chhota(f"asli/{sl}-1", 640, 460, None, 56), "फ़ोटो: " + " · ".join(dict.fromkeys(_by(z) + " (" + z["lic"] + ")" for z in ASLI[sl][0]["src"]))]
    if img("devi/" + sl): return [chhota("devi/" + sl, 640, 460), ""]
    x = SAJ.get("mata-" + sl); return [chhota("page/mata-" + sl, 640, 460), f"फ़ोटो: {_by(x)} ({x['lic']})" if x else ""]
shutil.copytree(ROOT / "assets/img/share", OUT / "img/share", dirs_exist_ok=True)  # v181: शेयर की फ़ोटो की सामग्री, शेयर खुलने पर ही
for f_, h_ in (("jharokha", 240), ("jharokha-l", 330)): (OUT / f"img/share/{f_}.svg").write_text(mandana.darbar(h_).replace('<svg class="jhs"', f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{h_ * 1080 // 390}"').replace("var(--wall)", "#6E1018"), encoding="utf-8")
(OUT / "img/share/chowk.svg").write_text(mandana.chowk("#FFE9A8").replace("<svg ", '<svg width="940" height="940" ', 1), encoding="utf-8")
(OUT / "img/jharokha.svg").write_text(_re0.sub(r"var\(--sona2?,(#\w+)\)", r"\1", mandana.jharokha(242)).replace('<svg class="jhs"', '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="670"').replace("var(--wall)", "#8C2F1B").replace("var(--khadi,#FFFDF8)", "#FFFDF8").replace("var(--khadi)", "#FFFDF8"), encoding="utf-8")
(OUT / "mata.json").write_text(json.dumps({nm: [sl, len(MATA[(nm, sl)]), MDN(nm)] + _foto(sl) for nm, sl in MORDER}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


# 🏠 मुख्य पेज (v69 "झरोखा"): झरोखा → साथ गाएँ → खोज और नंबर → भजन-सम्राट → ★ → अमर ग्रंथ → माँ → परचे → सुनी गई → द्वार
_books = [b_ for st_ in sahitya.load(ROOT) for b_ in st_.books]
_books.sort(key=lambda b_: {"hariras": 0, "deviyaan": 1}.get(b_.id, 9))
_mins = lambda s_: f"{int(s_) // 60}:{int(s_) % 60:02d}"
def spt(n):
    """★ का चित्र-कार्ड: एक टैप में चालू; data-vs = सब गायक (छँटाई और आवाज़ बदलने के लिए)"""
    v, k, a, d = SPV[n][0][:4]
    vs = "|".join(f"{x[0]}~{x[1]}~{x[2]}~{_mins(x[3])}" for x in SPV[n])
    return (f'<a class="spt" href="/c/{n}/" data-sp="{n}" data-v="{v}" data-m="{SLUG.get(CN[n]["tags"][0], "mataji")}" data-vs="{e(vs)}"><span class="th"><img src="{chitra.yt(v, "mqdefault")}" alt="" loading="lazy" decoding="async" width="320" height="180"><i class="pb">{ui.ic("play")}</i><i class="n">{n}</i><em>{_mins(d)}</em></span>'
            f'<b>{e(CN[n]["t"])}</b><small>{e(a)}</small></a>')
def pothi(b_, x="", ch=False):
    return f'<a class="po" href="{b_.base}"><span class="pn{" ch" if ch or len(b_.d["शीर्षक"]) > 11 else ""}"><b>{e(b_.d["शीर्षक"])}</b></span>{x}</a>'
_bk = {b_.id: b_ for b_ in _books}
GRANTH2 = '<div class="pthr">' + "".join(pothi(_bk[i_], f'<span><i class="pb">{ui.ic("play")}</i><span><strong>सुनें और साथ पढ़ें</strong><span data-pr="{i_}">{x_}</span></span></span>').replace('<a class="po"', f'<a class="po" data-sun="{i_}"') for i_, x_ in (("hariras", "पूरा पाठ · 71 मिनट"), ("deviyaan", "पूरा पाठ · 17 मिनट")) if i_ in _bk) + '</div>'
_SR = {r_["id"]: r_ for r_ in sangrah.RC.values()}
_KN = {b_.base: st_.name for st_ in sahitya.load(ROOT) for b_ in st_.books}  # v99: हर पोथी अपने ही कवि के नीचे
_IS = [b_ for b_ in _books if "/isardas-ji/" in b_.base and b_.id not in ("hariras", "deviyaan")]
AMAR = '<div class="hs hbk2 isr">' + "".join(pothi(b_, "", True) for b_ in _IS) + "".join(sangrah.po(r_, False) for r_ in sangrah.KRC["isardas-ji"]) + sangrah.po_kosh(lambda r: "ईसरदास" in r["p"], 34) + '</div>'
CHAL = '<div class="ptt"><h3>आरती, चालीसा और वाणी</h3><a href="/sahitya/">सब ›</a></div><div class="hs hbk2">' + "".join(pothi(b_, f'<small>{e(_KN[b_.base])}</small>', True) for b_ in _books if "/isardas-ji/" not in b_.base) + sangrah.po_kosh(lambda r: sangrah.re.search("आरती|चा[लळ]ीसा|अष्टक|वाणी|वांणी|स्तोत्र", r["t"]), 34) + '</div>'
HBOOKS = sangrah.pattiyan() + CHAL
SAMRAT = '<div class="hs smr">' + "".join(
    f'<div class="smc"><a href="/kalakar/{k}/" aria-label="{e(KAL[k]["नाम"])}">{kav(k)}</a><div class="smx"><a href="/kalakar/{k}/"><b>{e(KAL[k]["नाम"])}</b><small>{KCNT[k]} वीडियो · {vfmt(KVIEWS[k])} बार सुने गए</small></a>'
    f'<div class="smb"><a class="go" href="/kalakar/{k}/" data-plg="{k}">{ui.ic("play")} सब सुनें</a>' + (f'<a href="/special/?g={k}">★ साथ गाएँ</a>' if k in SPK else "") + '</div></div></div>' for k in SAMR if KCNT.get(k)) + '</div>'
MAAS = '<div class="hs">' + "".join(mj(MDN(nm), sl, gin(_npath[nm]) if _npath.get(nm) else f'{len(MATA[(nm, sl)])} वीडियो') for nm, sl in MORDER if len(MATA[(nm, sl)]) >= 5) + '</div>'
def _dwar(u, t, x, src): return f'<a href="{u}"><img src="{src}" alt="" loading="lazy" decoding="async"><span><b>{t}</b><small>{x}</small></span></a>'
_PUR = len(sangrah.purkhe.T)  # v145: मुख्य मेन्यू, विक्रम जी के दिए स्क्रॉल पर; सिर्फ़ वही पेज जो साइट पर हैं
MENU = [("/chirja/", "diya", "चिरजाएँ", f"{len(D)} Chirja Lyrics"), ("/mata/", "temple", "देवियाँ", "Goddesses"), ("/kalakar/", "mic", "गायक", "Singers and Videos"), ("/sahitya/", "book", "डिंगल साहित्य", "Dingal Literature"),
        ("/samaj/kavi/", "pen", "कवि कोश", "Poets Directory"), ("/kosh/", "books", "ज्ञान-कोश", "Songs, Verses, Articles"), ("/samaj/tasveer/", "group", "पुरखों की तस्वीरें", f"{_PUR} Rare Old Photos"), ("/pasand/", "heart", "मेरी पसंद", "My Playlist")]
DOORS = '<section class="skb" aria-label="मुख्य मेन्यू"><div class="skr1"><i aria-hidden="true"></i><nav>' + "".join(f'<a href="{u}">{ui.ic(k)}<span><b>{t}</b><small lang="en">{x}</small></span><i class="cv">›</i></a>' for u, k, t, x in MENU) + '</nav></div></section>'
# 🎭 भाव से चुनें (tools/bhav.py) और 🪔 जागरण की सूची (app.js jagran())
import bhav; bhav.jaanch(D)
page("/bhav/", f"भाव से चुनें — कैसी चिरजा गानी है? | {NAME}", "माँ को बुलावा, संकट हरण, अरज, ओलूँ और दर्शन की आस, परचे, ब्याव, रास, आरती — अपने मन के भाव से चिरजा चुनिए।",
     f'<header class="top"><a class="back" href="/chirja/" aria-label="चिरजाएँ">‹</a><div class="tt">{JAI}<h1>भाव से चुनें</h1></div>{HZ}</header><div class="wrap" data-sahitya><p class="intro">जैसा मन का भाव, वैसी चिरजा। टेर पढ़कर बाँटी हैं; कुछ चिरजाएँ दो भावों में हैं।</p>'
     '<div class="prr">' + "".join(f'<a href="#b{i}">{parche.ring(ic_)}<b>{e(t_)}</b></a>' for i, (t_, _, ic_, _) in enumerate(bhav.BHAV, 1)) + '</div>'
     + "".join(f'<section id="b{i}" class="bhv"><div class="sech"><h2>{e(t_)} <small>{len(l_)}</small></h2><button class="chip" type="button" data-pla="#b{i}">{ui.ic("play")} लगातार</button></div><p class="bhs">“{e(q_)}”</p>' + dukan("", [crow(CN[n], nvid(n)) for n in sorted(l_, key=lambda n: (-len(YV.get(n, ())), n))], 5) + '</section>' for i, (t_, q_, _, l_) in enumerate(bhav.BHAV, 1)) + f'{FOOT}</div>',
     crumb_ld(("चिरजाएँ", "/chirja/"), ("भाव से चुनें", "/bhav/")))
KURLS.append("/bhav/")
BHAVS = '<div class="hs bhh2">' + "".join(f'<a href="/bhav/#b{i}">{parche.ring(ic_, "sm")}<span><b>{e(t_)}</b><small>{e(q_)}</small></span></a>' for i, (t_, q_, ic_, _) in enumerate(bhav.BHAV, 1)) + '</div>'
page("/jagran/", f"जागरण की सूची — सबके फ़ोन में एक ही क्रम | {NAME}", "जागरण के लिए चिरजाओं का क्रम बनाइए और WhatsApp या QR से भेजिए। सबके फ़ोन में वही सूची, वही क्रम खुलेगा।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>जागरण की सूची</h1></div>{HZ}</header><div class="wrap" data-sahitya><div id="jagran"><p class="intro">सूची खुल रही है…</p></div>{FOOT}</div>',
     crumb_ld(("जागरण की सूची", "/jagran/")))
KURLS.append("/jagran/")
JAGC = f'<a class="jagc" href="/jagran/"><span class="n">{ui.ic("list")}</span><span><b>जागरण की सूची बनाइए</b><small>क्रम एक बार बनाइए, सबके फ़ोन में वही खुले</small></span><i class="cv">›</i></a>'
# झरोखा: सिर्फ़ असली फ़ोटो, झरोखे के नाप में
def _sl():
    nm_ = {sl: nm for nm, sl in MORDER}; out = []
    for st in chitra.JHAROKHA:
        sl, i_ = st.rsplit("-", 1); u = chhota("asli/" + st, 640, 630, None, 56)
        if u and sl in nm_: out.append((u, MDN(nm_[sl]), ASLI[sl][int(i_) - 1]["jagah"], f"/mata/{sl}/"))
    return out
SLIDES = _sl()
# साथ गाएँ: ★ की पहली पंक्तियाँ, असली गाने की चाल से पीली होती हुई (app.js gaaye(); रोज़ दूसरी से शुरू)
def _gaa(n):
    T, ids, seq = SPV[n][0][5], [], []
    for t0, a_, z in ((x[0], tuple(map(int, x[1].split("-"))), x[2]) for x in T):
        if a_ not in ids:
            if len(ids) == 3: break
            ids.append(a_)
        seq.append([ids.index(a_), round(min(3.4, max(1.3, (z - t0) * .55)), 1)])
    return [n, CN[n]["t"], SPV[n][0][2], SPV[n][0][1], [CN[n]["s"][a_]["l"][b_].strip() for a_, b_ in ids], seq[:9]]
from PIL import ImageFont as _IF
_GF = _IF.truetype(str(ROOT / "fonts/mb.ttf"), 100, layout_engine=_IF.Layout.RAQM)
def _gch(L): return max(map(_GF.getlength, L)) * .185  # 18.5px पर सबसे चौड़ी पंक्ति
# मुख्य पेज पर रोज़ किसी भजन-सम्राट की (विक्रम जी: सम्राट मुख्य रहें); वही जिनकी पंक्तियाँ छोटे फ़ोन में भी पूरी आएँ
GAA = [g + [int(_gch(g[4]) > 250), MDN(CN[g[0]]["tags"][0]) + (f" · {vfmt(SPV[g[0]][0][4])} बार सुनी" if SPV[g[0]][0][4] >= 1000 else "")] for g in map(_gaa, SPR) if len(g[4]) == 3 and _gch(g[4]) <= 322][:15]
def gaa_html(g):
    n, t, a, k, L, _, z, m = g
    return (f'<a class="gah" href="/c/{n}/">{kav(k)}<span><b>{e(t)}</b><small>{e(a)}</small></span><i class="n">{n}</i></a><p class="gam">{e(m)}</p><div class="gal{" z1" if z else ""}">' + "".join(f'<p{" class=on" if i == 0 else ""}>{e(l)}</p>' for i, l in enumerate(L)) + '</div>'
            f'<div class="gab"><a class="gap" href="/c/{n}/" data-sp="{n}">{ui.ic("play")} साथ गाएँ</a><button class="gan" type="button">दूसरी चिरजा</button></div><i class="gat" aria-hidden="true"><i></i></i>')
GAAS = ('<section class="gaa" id="gaa" aria-label="गायक के साथ गाएँ">' + gaa_html(GAA[0]) + '</section><script id="gaad" type="application/json">' + json.dumps([GAA, {k: kav(k) for k in sorted({g[3] for g in GAA})}], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>') if GAA else ""
ACCB = ('<button id="accbar" type="button" class="accbar noprint" data-acc=""><span class="ai">' + ui.ic("user") + '</span><span><b>अपना खाता बनाइए</b><small>आपकी पसंद और प्लेलिस्ट हमेशा सुरक्षित रहे</small></span><i>›</i></button>') if FB_HEAD else ""
APPSV = '<button class="appsv noprint" type="button" data-inst><span class="n">' + ui.ic("save") + '</span><span><small>ऐप के रूप में</small><b>सेव करें</b></span></button>'  # v64: सेव होते ही html.noinst से हटता है
KHOJ = ('<div class="khoj"><button class="usbig" type="button" aria-label="सब में खोजें"><span class="ui">' + ui.ic("search") + '</span><span class="tw" id="tw">माँ की आराधना खोजें…</span></button><button class="kmic" type="button" aria-label="बोलकर खोजें">' + ui.ic("mic") + '</button>'
        f'<form class="nb3" id="nf" action="/chirja/"><input id="ni" aria-label="चिरजा नंबर, 1 से {len(D)}" name="n" type="number" inputmode="numeric" min="1" max="{len(D)}" placeholder="नंबर"><button>खोलें</button></form></div>')
_sec = lambda t, u="", x="": f'<div class="sech"><h2>{t}</h2>' + (f'<a href="{u}">{x} ›</a>' if u else "") + '</div>'
_bsec = lambda k, t, u="", x="": f'<div class="bsh b-{k}"><h2><img src="/img/roop/pt-{k}.webp" alt="" width="640" height="214" loading="lazy" decoding="async"><b>{t}</b></h2>' + (f'<a href="{u}">{x} ›</a>' if u else "") + '</div>'  # v202: बड़ी धरोहर पट्टी
HOMESX = f"चिरजा गाते-गाते बोल भूल जाएँ, तो अब हर शब्द आपके फ़ोन में है।\n\n• {len(D)} चिरजाएँ, पूरे बोल के साथ\n• गायक गाए और पंक्ति साथ-साथ चले\n• हर माँ की चिरजाएँ अलग, {len(ALLB):,} वीडियो\n• हरिरस, देवियांण और पुराने कवियों की वाणी, सरल अर्थ के साथ"  # v158: शेयर का संदेश
# v180: मुख्य पेज के हिस्से. हर पट्टी डेटा से: नई चिरजा, नया ग्रंथ या नया कवि जुड़े तो यहाँ भी अपने-आप
_chh = lambda t, u="", x="सब": f'<div class="ptt"><h3>{t}</h3>' + (f'<a href="{u}">{x} ›</a>' if u else "") + '</div>'  # छोटा शीर्षक
KAAM = '<div class="kdo">' + (f'<a href="/aarti-darshan/"><i>{ui.ic("diya")}</i><span><b>लाइव दर्शन</b><small>{len(AD):,} आरती और दर्शन</small></span></a>' if AD else "") + f'<a href="/jagran/"><i>{ui.ic("list")}</i><span><b>जागरण की सूची</b><small>सबके फ़ोन में एक क्रम</small></span></a></div>'
def _pothiyan():
    """पोथियों की छह पट्टियाँ एक ही जगह, छँटाई के साथ (पहले एक के नीचे एक थीं)"""
    P = [("ईसरदास जी", "/sahitya/isardas-ji/", AMAR[AMAR.index(">") + 1:-6])] + [(t_, u_, h_) for t_, u_, h_ in _re0.findall(r'<div class="ptt"><h3>(.*?)</h3><a href="([^"]*)">.*?</div><div class="hs hbk2">(.*?)</div>', HBOOKS, _re0.S)]
    assert len(P) == 6, len(P); nm = {"कृष्ण, राम और महाभारत": "राम, कृष्ण", "आरती, चालीसा और वाणी": "आरती, चालीसा"}
    return ('<div class="chn chnp" role="tablist">' + "".join(f'<button type="button" role="tab" data-chn="p{i}" aria-selected="{"false" if i else "true"}">{nm.get(t_, t_)}</button>' for i, (t_, _, _) in enumerate(P)) + '</div>'
            + "".join(f'<div data-chp="p{i}"{" hidden" if i else ""}><div class="hs hbk2">{h_}</div><a class="chs" href="{u_}">{t_}: सब देखिए ›</a></div>' for i, (t_, u_, h_) in enumerate(P)))
def _naya():
    """सबसे नया ग्रंथ: कागवाणी"""
    L = [_SR[i_] for i_ in ("kagvani-3", "kagvani-4") if i_ in _SR]
    return "" if not L else (f'<section class="nay"><a class="nyf" href="/sahitya/dula-kag/"><img src="/img/purani/dula-kag-s.webp" alt="भगत बापू दुला भाया काग" width="400" height="500" loading="lazy" decoding="async"></a><div><small>नया ग्रंथ</small><h3>मूल कागवाणी</h3><p>भगत बापू दुला भाया काग की {sum(len(r_["खंड"]) for r_ in L)} रचनाएँ, छपी पुस्तक के शब्दों में, अर्थ के साथ।</p>'
            '<div>' + "".join(f'<a href="{sangrah.base(r_)}">{e(r_["शीर्षक"].split(", ")[-1])}</a>' for r_ in L) + '</div></div></section>')
def _purkhe():
    """कवि और पुरखे: जिनकी असली पुरानी तस्वीर है; पेज हो तो सीधे कवि के पेज पर"""
    K = {k_["फ़ोटो"]: k_ for k_ in sangrah.KV.values() if k_.get("फ़ोटो")}; T = {x_["id"]: x_ for x_ in json.loads((ROOT / "data/sangrah/tasveer.json").read_text(encoding="utf-8"))["तस्वीर"]}
    o = [("/sahitya/isardas-ji/", img("sant/isardas-ji"), "महात्मा ईसरदास जी", "ईसरा परमेसरा")] if img("sant/isardas-ji") else []
    for i_ in ["kesari-singh", "shyamaldas", "hinglajdan", "dula-kag", "brahmanand", "kishorsingh", "krishnasingh", "joravarsingh", "pratapsingh"] + list(T):
        if i_ in T and (ROOT / f"assets/purani/{i_}-chehra.webp").exists() and not any(i_ == x_[4] for x_ in o if len(x_) > 4): o.append((sangrah.kbase(K[i_]["id"]) if i_ in K else f"/samaj/tasveer/{i_}/", f"/img/purani/{i_}-chehra.webp", T[i_]["नाम"], T[i_]["काल"], i_))
    return '<div class="hs pkh">' + "".join(f'<a href="{u_}"><span><img src="{s_}" alt="" width="240" height="240" loading="lazy" decoding="async"></span><b>{e(n_)}</b><small>{e(k_)}</small></a>' for u_, s_, n_, k_, *_ in o) + '</div>'
HOME = (
    f'<header class="top home"><span class="logo">माँ</span><div class="tt">{JAI}<h1>{NAME}</h1></div>{HZ}</header>'
    f'<div class="wrap" data-home data-su="/" data-st="करणी माँ की चिरजाएँ — जागरण में सब साथ गाएँ" data-sx="{e(HOMESX)}">{jharokha(SLIDES, "माँ के दर्शन")}<div class="jhb"></div>{GAAS}{KHOJ}{KAAM}<div id="cont"></div>'
    + DOORS + hot_html()
    + (_sec('<i class="st0">★</i>स्पेशल', "/special/", f"सभी {len(SY)}") + f'<div class="hs">{_re0.sub(' data-vs="[^"]*"', "", "".join(map(spt, SPR)))}</div>' if SY else "")
    + '<section class="darb">' + _bsec("hathi", "माँ का दरबार", "/mata/", f"सभी {len(MORDER)} माँ के दर्शन") + MAAS + '</section>'
    + (_chh("करणी माँ के परचे", "/mata/karni/charitra/", f"सभी {len(_KP)}") + pring([next(x for x in _KP if x["छोटा"] == y) for y in parche.MUKHYA], True).replace('"prr"', '"prr hs"') if CHARIT else "")
    + _chh("भाव से चिरजा चुनें", "/bhav/") + BHAVS + '<div id="hfav"></div>'
    + '<section class="gyk">' + _bsec("mor", "माँ के गायक", "/kalakar/", f"सभी {len(KTOP)} गायक") + SAMRAT.replace('<div class="hs smr">', '<p class="gyn">भजन-सम्राट: 40 से ज़्यादा वीडियो, 20 लाख से ज़्यादा बार सुने गए</p><div class="hs smr">')
    + KSTRIP(sorted((k for k in KTOP if k not in SAMR), key=lambda k: (-len({b_["चिरजा"] for b_, _ in ALLB if b_["कलाकार"] == k and b_.get("चिरजा")}), KORDER.index(k)))[:48]) + '</section>'
    + _bsec("oont", "पोथीघर", "/sahitya/", "सारा साहित्य") + GRANTH2 + _naya() + _pothiyan()
    + _chh("विषय के दरवाज़े", "/vishay/", "सब विषय") + sangrah.dwar()
    + _bsec("kamal", "कवि और पुरखे", "/samaj/kavi/", "पूरा कवि कोश") + _purkhe()
    + f'<div class="kdo kdn"><a href="/samaj/"><i>{ui.ic("group")}</i><span><b>हमारी धरोहर</b><small>वंश, शाखाएँ, {len(sangrah.GN["गाँव"]):,} गाँव</small></span></a>'
    + (f'<a href="/sahitya/sohandan-ji/"><i>{ui.ic("book")}</i><span><b>शक्ति लीला सागर</b><small>गुरुदेव सोहनदान जी</small></span></a>' if SLS else "") + f'</div>{FOOT}</div>')
# v144: ★ के बाकी दो हिस्से: छंद (पंक्ति साथ चले) और लोकगीत (माँ की छावली; गाने वाले लोक गायक)
def _chhand():
    import paath, kavi_rup as KR; RCH = {f'{r["कवि"]}/{r["id"]}': r for r in sangrah.RC.values() if len(r["खंड"]) == 1}; R = {r["id"]: r for r in kosh.load(ROOT)["rows"]}; V = {r[0]: r for r in json.loads((ROOT / "data/sahitya-video.json").read_text(encoding="utf-8"))}; o = {}
    for v, x in json.loads((ROOT / "data/chhand-samay/samay.json").read_text(encoding="utf-8")).items():
        if v in V and v not in band.BAND and (x["i"].startswith("k/") or x["i"] in RCH) and V[v][4] > o.get(x["i"], [0] * 5)[4]: o[x["i"]] = V[v]
    return [(f'<a class="spt" href="{sangrah.base(RCH[i]) if i in RCH else paath.pata(int(i[2:]))}" data-sun="{i}"><span class="th"><img src="{chitra.yt(r[0], "mqdefault")}" alt="" loading="lazy" decoding="async" width="320" height="180"><i class="pb">{ui.ic("play")}</i><em>{r[3]}</em></span>'
             f'<b>{e(RCH[i]["शीर्षक"] if i in RCH else KR.saaf(R[int(i[2:])]["t"], R[int(i[2:])]["p"]))}</b><small>स्वर: {e(r[2])}</small></a>') for i, r in sorted(o.items(), key=lambda z: -z[1][4])]
CHD = _chhand()
_lok = _re.compile("छावल[ीि]|छावळी|chh?avl?i|लोक ?गीत|lok ?geet", _re.I)
LOK = sorted(((b_, r_) for b_, r_ in ALLB if _lok.search(r_[4]) and not _re.search("कॉमेडी|comedy|status|स्टेटस", r_[4], _re.I)), key=lambda z: (bool(z[0].get("शायद")), -z[1][5]))
LOKG = [f'<div class="kc">{ytcard(r_[0], r_[1], r_[2], r_[2] + (" · " + vfmt(r_[5]) + " बार सुना" if r_[5] else ""), r_[4], "", r_[4][:70])}</div>' for _, r_ in LOK]
if SY:  # ★ स्पेशल: एक टैप में चालू, सब लगातार, गायक और माँ से छँटाई
    _kc = collections.Counter(k for n in SPV for k in {x[1] for x in SPV[n]}); _mc = collections.Counter(CN[n]["tags"][0] for n in SPV)
    _tot = sum(SPV[n][0][3] for n in SPV)
    page("/special/", f"★ स्पेशल: गायक के साथ गाएँ — {len(SY)} चिरजाएँ, हरिरस, देवियांण | {NAME}", "एक टैप में चिरजा बजे और गाई जा रही पंक्ति अपने-आप पीली हो। नारायणदान रतनू जी, गोविंददान देपावत जी, कल्याण सिंह पलावत जी, रतनदान बारहठ जी की आवाज़ में।",
         f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>★ स्पेशल</h1><div class="hsub">गायक गाए, पंक्ति साथ चले</div></div>{HZ}</header><div class="wrap" data-sahitya data-special>'
         f'<section class="sphd"><p>किसी भी चित्र को दबाइए। चिरजा बजेगी और गाई जा रही पंक्ति अपने-आप पीली होकर सामने रहेगी।</p><button class="gap" id="spall" type="button">{ui.ic("play")} सब लगातार चलाएँ</button><small id="spn">{len(SY)} चिरजाएँ · {round(_tot / 3600)} घंटे से ज़्यादा</small></section>'
         f'<nav class="hub" aria-label="स्पेशल के हिस्से"><a href="#spf">चिरजाएँ <small>{len(SY)}</small></a><a href="#spch">छंद और स्तुति <small>{len(CHD) + 2}</small></a><a href="#splok">लोकगीत <small>{len(LOK)}</small></a></nav>'
         f'<div class="chips spf" id="spf"><button class="chip on" type="button" data-g="">सभी</button>' + "".join(f'<button class="chip" type="button" data-g="{k}">{kav(k, "kav xs")}{e(KAL[k]["नाम"].split(" (")[0].replace(" जी", ""))} <small>{_kc[k]}</small></button>' for k in SPK if _kc.get(k))
         + "".join(f'<button class="chip" type="button" data-mm="{SLUG.get(t_, "mataji")}">{MDN(t_)} <small>{x_}</small></button>' for t_, x_ in _mc.most_common()) + '</div>'
         f'<div class="spg" id="spg">{"".join(map(spt, SPR))}</div><div id="spch">{_sec("छंद और स्तुति")}</div>{GRANTH2}<p class="spk2">कवि की पंक्ति बोली जाए, और वही पंक्ति पीली होकर सामने रहे।</p><div class="spg spc">{"".join(CHD)}</div><div id="splok">{_sec("लोकगीत")}</div><p class="spk2">माँ की छावलियाँ: गाँव के जागरण में लोक गायक ढोलक और मंजीरे पर जो गाते आए हैं।</p>{gal(LOKG, "lok", 12)}{FOOT}</div>')
    KURLS.append("/special/")
page("/", f"{NAME} — जागरण में सब साथ गाएँ 🙏", f"जागरण में चिरजा के बोल अब हर भक्त के मोबाइल में — {len(D)} चिरजाएँ, {len(ALLB):,} वीडियो, हर माँ की चिरजाएँ अलग, महात्मा ईसरदास जी का साहित्य। नंबर बोलिए, सब साथ गाइए। बिना नेट भी चले।",
     _re0.sub(r'<img ([^>]*?)src="(/img/[^"]+)"([^>]*?) loading="lazy"', r'<img \1src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" data-lz="\2"\3', HOME), f'<script type="application/ld+json">{home_ld}</script>')  # v74: नीचे के चित्र पास पहुँचने पर (app.js duurKi)

# ❤️ मेरी पसंद (JS से भरता है, फ़ोन में सेव)
page("/khata/", f"मेरा खाता | {NAME}", "अपना खाता — पसंद के वीडियो, प्लेलिस्ट और रचनाएँ हमेशा सुरक्षित।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>👤 मेरा खाता</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><div id="khata"></div><h2 class="sec">❤️ मेरी पसंद</h2><div id="pasand"></div>{FOOT}</div>')
page("/pasand/", f"मेरी पसंद | {NAME}", "आपकी पसंद की चिरजाएँ, छंद और रचनाएँ — एक जगह।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>❤️ मेरी पसंद</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><p class="intro">जो वीडियो, चिरजा, छंद या रचना पसंद आए, उस पर ♡ दबाइए — सब यहाँ एक जगह, और पसंद के वीडियो आपकी अपनी प्लेलिस्ट बन जाते हैं।</p><div id="pasand"></div>{FOOT}</div>')

# v43: नेट न हो तो यही पेज (service worker देता है); /c/N/ पर app.js यहीं उस चिरजा के बोल बना देता है
page("/offline/", f"बिना नेट | {NAME}", "अभी नेट नहीं है — सभी {len(D)} चिरजाओं के बोल फ़ोन में सेव हैं।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>अभी नेट नहीं है</h1></div>{HZ}</header>'
     f'<div class="wrap" data-offline><div class="box offb">{ui.ic("off", "ti")}<b>कोई बात नहीं, चिरजाएँ फ़ोन में हैं</b><p>सभी {len(D)} चिरजाओं के बोल बिना नेट भी खुलेंगे। नंबर लिखिए या नीचे से चुनिए।</p>'
     f'<form class="numbar" id="nf" action="/chirja/"><input id="ni" aria-label="चिरजा नंबर" name="n" type="number" inputmode="numeric" min="1" max="{len(D)}" placeholder="1–{len(D)}"><button>खोलें</button></form></div>'
     f'<div id="offp"></div><h2 class="sec">🪔 सभी {len(D)} चिरजाएँ</h2><ul class="list card">{rows}</ul>{FOOT}</div>', '<meta name="robots" content="noindex">')

# v115: मालिक के पेज का "क्या छूटा है" (गिनती अपने-आप; संपर्क यहाँ नहीं, निजी शीट में)
import re
_mk = json.loads((ROOT / "data/malik.json").read_text(encoding="utf-8")); _mg = lambda f, r: int(re.search(r, (ROOT / f).read_text(encoding="utf-8"))[1])
(OUT / "malik.json").write_text(json.dumps({"s": _mk["शीट"], "g": __import__("hisab").malik() + [["📌 जानबूझकर छोड़ी चीज़ें", _mk["छूटा"]]]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
assert not re.search(r"\d{10}|@", json.dumps(_mk["छूटा"], ensure_ascii=False)), "malik.json में फ़ोन या ईमेल नहीं"
# 🔐 v35 मालिक का पेज — मेन्यू/sitemap में नहीं; असली ताला firestore.rules में
page("/sankalankarta/", f"एडमिन लॉगिन | {NAME}", "—",
     f'<header class="top"><a class="back" href="/about/" aria-label="परिचय">‹</a><div class="tt">{JAI}<h1>एडमिन लॉगिन</h1></div>{HZ}</header>'
     f'<div class="wrap" data-sahitya><div id="malik"><p class="intro">लोड हो रहा है…</p></div>{FOOT}</div>', '<meta name="robots" content="noindex,nofollow">')

# about (v145: विक्रम जी के शब्दों पर; गिनती सब डेटा से अपने-आप)
_hz = lambda n: f"{n // 1000 * 1000:,}" if n > 3000 else f"{n:,}"
_KR = kosh.load(ROOT)["rows"]
page("/about/", f"परिचय और उद्देश्य | {NAME}", "विक्रम चारण, पुत्र श्री कुंपदान जी मूहड़, गाँव धारोई, बाड़मेर। करणी माँ की चिरजाओं और डिंगल साहित्य का निःशुल्क संकलन: प्रेरणा और उद्देश्य।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>परिचय</h1></div>{HZ}</header>'
     f'<div class="wrap" id="about-tpl"><div class="uds udp"><h2 class="sec">हमारा उद्देश्य</h2><p class="udm">माँ भगवती का गुणगान जन-जन तक पहुँचे और हमारी प्राचीन साहित्यिक धरोहर आने वाली पीढ़ियों तक सुरक्षित रहे।</p>'
     '<section class="snk"><div><h3>हमारे पाँच संकल्प</h3><ol><li><b>माँ का गुणगान, हर कंठ तक</b>जागरण हो या घर का आँगन, चिरजा के बोल हर भक्त के हाथ में हों।</li><li><b>कवि का शब्द, ज्यों का त्यों</b>पुरखों का एक-एक अक्षर अनमोल है। उसे बदलने का अधिकार हमें नहीं।</li><li><b>ज्ञान, बिना किसी रोक के</b>हर छंद के साथ उसका अर्थ और प्रसंग, ताकि आज की पीढ़ी भी उसका रस पाए।</li><li><b>रचना जिसकी, सम्मान उसी का</b>हर रचना पर उसके कवि और स्रोत का नाम रहे।</li><li><b>राजस्थान और गुजरात, एक परिवार</b>देवनागरी हो या गुजराती, वाणी एक है और भक्ति भी एक।</li></ol></div></section><p><a class="btn go" href="/sahitya/sandarbh/">कौन-सी रचना कहाँ से ली गई</a></p>'
     '<p>चारण साहित्य केवल शब्दों का संग्रह नहीं, हमारी आस्था, संस्कृति, इतिहास और आध्यात्मिक चेतना का अनमोल भंडार है। हमारा प्रयास है कि इस अमूल्य विरासत का प्रत्येक मोती सरलता से सबके लिए उपलब्ध हो।</p>'
     f'<p>आज इस मंच पर {len(D)} चिरजाओं के बोल क्रमबद्ध रूप से उपलब्ध हैं, ताकि जागरण और भक्ति के अवसर पर हर कोई आसानी से अपनी मनचाही चिरजा खोज सके। {_hz(len(ALLB))} से अधिक वीडियो माँ भगवती और लोकगायकों की भक्ति-परंपरा से जुड़े हैं।</p>'
     f'<p>महात्मा ईसरदास जी की हरिरस, देवियांण सहित प्राचीन कवियों की {len(_books) + len(sangrah.RC)} मूल रचनाएँ तथा ज्ञानकोश की {len(_KR):,} रचनाएँ और लेख एक ही स्थान पर संकलित हैं।</p>'
     '<p>हमारा विशेष प्रयास है कि कवियों की मूल रचनाओं को यथासंभव उनके मूल स्वरूप में सुरक्षित रखा जाए। प्रत्येक रचना के साथ कवि और उपलब्ध स्रोत का उल्लेख हो, ताकि साहित्य की प्रामाणिकता बनी रहे।</p>'
     f'<p>चिरजाओं के गायन को सहज बनाने के लिए {len(SY)} चिरजाओं में गायक के स्वर के साथ पंक्तियाँ भी क्रमशः दिखाई देती हैं।</p>'
     '<p>यह मंच किसी व्यावसायिक उद्देश्य से नहीं, बल्कि माँ भगवती की आराधना, साहित्य संरक्षण और समाज की सांस्कृतिक सेवा के लिए समर्पित है।</p><p>यह सेवा पूर्णतः निःशुल्क है और सदैव निःशुल्क रहेगी।</p>'
     '<p class="udm udz">माँ की महिमा गूँजती रहे, साहित्य की ज्योति जलती रहे।</p>'
     '<h2 class="sec">संकलनकर्ता</h2><div class="pvn"><img src="/img/patra/vikram.webp" width="560" height="560" alt="विक्रम चारण" loading="lazy"><p><b>विक्रम चारण</b>पुत्र श्री कुंपदान जी मूहड़<br>गाँव धारोई, जिला बाड़मेर, राजस्थान</p></div>'
     '<p>इस परम पुनीत कार्य की प्रेरणा मुझे अपने पूज्य दादोसा श्री मूलदान जी मूहड़ और पूज्य दादीसा श्रीमती हेम कंवर (चालकना) से मिली। महात्मा ईसरदास जी का स्मरण करते हुए, माँ की इस सेवा में अपना छोटा-सा योगदान अर्पित कर रहा हूँ।</p><p class="adl"><a href="/sankalankarta/" rel="nofollow">एडमिन लॉगिन</a></p>'
     f'<h2 class="sec">सुझाव और संपर्क</h2><p>आपके पास कोई चिरजा, छंद, पुरानी पोथी या तस्वीर हो, या पाठ में कोई भूल दिखे, तो WhatsApp पर भेजिए। आपका नाम लेकर उसे यहाँ जोड़ेंगे।</p><a class="btn go" href="https://wa.me/919509553600">{ui.ic("wa")} WhatsApp: 9509553600</a></div>'
     f'<details class="box rintro" id="suraksha"><summary>सुरक्षा और दूसरी जानकारी</summary><h2 class="sec">आपकी जानकारी की सुरक्षा</h2><p>खाता बनाना आपकी मर्ज़ी है। खाते में आपका शुभ नाम, गाँव और मोबाइल नंबर रहता है, ताकि फ़ोन बदलने पर भी आपकी पसंद और प्लेलिस्ट सुरक्षित रहे। मोबाइल नंबर आपकी पहचान है और PIN आपका ताला: कोई दूसरा आपका नंबर डालकर आपकी जानकारी नहीं देख सकता। यह जानकारी संकलनकर्ता विक्रम चारण के पास रहती है, जो समाज, जागरण व नई रचनाओं की सूचना के लिए आपसे संपर्क कर सकते हैं; यह किसी और को बेची या दी नहीं जाती। "मेरा खाता" में जाकर आप कभी भी अपना खाता और सारी जानकारी हमेशा के लिए मिटा सकते हैं।</p>'
     + ('<p>साइट को बेहतर बनाने के लिए Google Analytics से गिनती होती है (कितने लोग आए, कौन-सी रचना पढ़ी गई)। आपका नाम या नंबर नहीं लिया जाता।</p>' if GA_HEAD else '') + PHOTOC + f'<p><b>{CREDIT}</b></p><p>पाठ जैसे स्रोत पुस्तिका में मिला, वैसा ही रखा गया है। कवियों की रचनाएँ उन्हीं की हैं।</p></details>{FOOT}</div>')

# साहित्य (data/sahitya/ की हर किताब अपने आप)
for _b in _books:
    OGMAP[_b.base] = f"/og/g-{_b.id}.jpg"
sahitya.FEATX = GRANTH2; sahitya.AWAZ_GHAR = ""  # v74: GitHub वाला पता अब app.js खुद जोड़ता है (awSuchi), पहुँच देखकर
# v70: पुराने कवि, उनका पूरा पाठ, विषय और चारण समाज — sahitya से पहले, ताकि दोनों पुराने संत-पेज में नई रचनाएँ जुड़ें
_vb = {r_[0]: (b_, r_) for b_, r_ in reversed(ALLB)}
sangrah.OG.update({"/vishay/": "/og/p-vishay.jpg", "/samaj/": "/og/p-samaj.jpg", **{f"/samaj/{x_}/": "/og/p-samaj.jpg" for x_ in ("shakha", "gaon", "kavi", "kavi/gujarat", "bhuj", *(f"kavi/{i_}" for i_ in sangrah.kavi_kosh.SL))}, sangrah.purkhe.B: "/og/p-tasveer.jpg", **{sangrah.purkhe.patA(i_): f"/og/t-{i_}.jpg" for i_ in sangrah.purkhe.T}, **{f"/vishay/{v_}/": "/og/p-vishay.jpg" for v_ in sangrah.VS if v_ != "समूह"}, **{sangrah.kbase(k_): f"/og/k-{k_}.jpg" for k_ in sangrah.KV if k_ not in sangrah.PEHLE}})
for r_ in sangrah.RC.values():
    for u_ in [sangrah.base(r_)] + [sangrah.murl(r_, i_) for i_ in range(1, len(r_["खंड"]) + 1)]:
        sangrah.OG[u_] = f"/og/r-{r_['id']}.jpg"  # v158: हर रचना का अपना चित्र
KAVI_V = collections.defaultdict(list)  # कवि का पेज → उनकी रचनाओं के वीडियो
_ckv = {c_["n"]: c_.get("कवि") or "" for c_ in json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))}; _kvd = set()
for b_, r_ in ALLB:  # v153: रचनाकार वीडियो में न लिखा हो, पर चिरजा का कवि पता हो, तो भी कवि के पेज पर
    kn_ = b_.get("रचनाकार") or (_ckv.get(b_.get("चिरजा"), "") if not b_.get("शायद") else "")
    u_ = "/sahitya/sohandan-ji/" if "सोहनदान जी सिंहढायच" in kn_ else sangrah.rachnakar(naam.kavi(kn_)) if kn_ else None
    if u_ and (u_, r_[0]) not in _kvd: _kvd.add((u_, r_[0])); KAVI_V[u_].append((b_, r_))
def vpatti(u, m=16):
    L = sorted(KAVI_V.get(u, []), key=lambda x: -(x[1][5] or 0))
    return f'<h2 class="sec">इनकी रचनाएँ, गायकों की आवाज़ में <small class="cnt">{len(L)}</small></h2><div class="hs gvs">' + "".join(f'<div class="kc">{vtile(b_, r_, (CT.get(b_["चिरजा"]) if b_.get("चिरजा") else b_.get("रचना") or r_[4] or r_[2])[:60])}<span class="kmeta"><a href="/kalakar/{r_[1]}/">🎤 {e(r_[2])}</a></span></div>' for b_, r_ in L[:m]) + '</div>' if L else ""
_vp0, _ULT = vpatti, {}
def vpatti(u, m=16):
    """v75: गायकों की पट्टी के साथ साहित्य वाली पट्टी भी (उसी कवि की और उन पर)"""
    if not _ULT: _ULT.update({l_: n_ for n_, l_ in kosh.LINK.items() if l_.startswith("/kosh/")})
    k_ = u.split("/")[2] if u.startswith("/sahitya/") else "k:" + _ULT.get(u, "-")
    return _vp0(u, m) + suno.kavi(k_, u.strip("/").replace("/", "-"))
def vsun(v):
    """एक पाठ की एक रिकॉर्डिंग: गायक का नाम, और उनके पेज का लिंक"""
    if v not in _vb: return f'<div class="kc">{kosh.ytbtn(v)}</div>'
    b_, r_ = _vb[v]; return f'<div class="kc">{vtile(b_, r_, r_[2])}<span class="kmeta"><a href="/kalakar/{r_[1]}/">इनके सब वीडियो ›</a></span></div>'
SANG = sangrah.build(ROOT, OUT, page, JAI, FOOT, img, SITE, {sl: MDN(nm) for nm, sl in MORDER}, vsun, vpatti)
for k_ in sangrah.PEHLE: sahitya.ADHIK[k_], sahitya.NICHE[k_], sahitya.ADHIK_NAAM[k_] = [sangrah.po(r_, False, True) for r_ in sangrah.KRC[k_]], sangrah.TUK[k_], [(r_["शीर्षक"], sangrah.base(r_)) for r_ in sangrah.KRC[k_]]
_sr = [r_ for r_ in kosh.load(ROOT)["rows"] if "सोहनदान जी सिढायच" in r_["p"] and sangrah.nahi(r_)]
for k_ in ("chand-bardai", "mahadan-ji", "sohandan-ji"): sahitya.NICHE[k_] = vpatti(f"/sahitya/{k_}/")
_ga = [(b_, r_) for i_, (b_, r_) in _vb.items() if r_[1] == "sohandanratariya"]  # v153: गुरुदेव की अपनी आवाज़, उनके चैनल और एल्बम से
sahitya.NICHE["sohandan-ji"] = f'<h2 class="sec">सोहनदान जी की अपनी आवाज़ में <small class="cnt">{len(_ga)}</small></h2><div class="hs gvs">' + "".join(f'<div class="kc">{vtile(b_, r_, (CT.get(b_["चिरजा"]) if b_.get("चिरजा") else b_.get("रचना") or r_[4])[:60])}</div>' for b_, r_ in sorted(_ga, key=lambda x: -(x[1][5] or 0))) + f'</div><a class="card srow" href="/kalakar/sohandanratariya/"><span class="n">🎤</span><span class="ax"><b>इनके सब वीडियो</b></span></a>' + sahitya.NICHE["sohandan-ji"]
sahitya.NICHE["sohandan-ji"] += kosh.hissa(_sr, "इनकी और रचनाएँ", 6, False)
_nk, _nr, _nc = len(sangrah.log()) - len(sangrah.PEHLE) + len(sahitya.load(ROOT)), len(sangrah.RC) + len(_books), sum(r_["छंद"] for r_ in sangrah.RC.values()) + sum(len(b_.chh) for b_ in _books)
sahitya.UPAR = (f'<p class="intro">{_nk} कवियों की {_nr} रचनाएँ, {_nc:,} छंद, पूरे मूल पाठ में। हरिरस और देवियांण जैसे ग्रंथ अर्थ के साथ।</p>'
    '<nav class="hub" aria-label="इस पेज पर"><a href="#granth">ग्रंथ</a><a href="#stuti">माँ की स्तुतियाँ</a><a href="#kavi">कवि</a><a href="#vishay">विषय</a><a href="/samaj/">समाज</a><a href="#kosh">ज्ञान-कोश</a></nav>')
_JH = ("suryamal-mishran/veer-satsai", "prithviraj-rathore/veli", "bankidas-asiya/kayar-bavani", "dursa-adha/daliddar-ri-pukar", "kriparam-khidiya/rajiya-ra-duha", "umardan-lalas/kaldar-karamat", "isardas-ji/hala-jhala", "ramnath-kaviya/draupadi-vinay", "saman-bai/banasa-madeel", "meghani-zaverchand/charan-kanya", "umardan-lalas/chhapna-ro-chhand", "opa-adha/ghoda-olbho", "kesari-singh-ji/chetavani-ra-chungatya", "prithviraj-rathore/hari-bin-jamaro", "bankidas-asiya/moh-mardan", "jaga-khidiya/ratansingh-vachanika", "pravin-sagar/khat-bhasha", "raysingh-sandu/motiya-sortha", "umardan-lalas/amal-ra-ogan", "opa-adha/charan-vani-geet", "bankidas-asiya/ghar-ra-dhaniyan-geet", "karnidan-kaviya/shahpura-geet", "sanyaji-jhula/nagdaman", "suja-vithu/jaitsi-chhand", "umardan-lalas/sant-asant-saar", "bankidas-asiya/kukavi-battisi", "hinglajdan-kaviya/mrigaya-mrigendra", "dursa-adha/virud-chhihattari", "bankidas-asiya/vachan-vivek-pachisi", "saman-bai/bhakt-rakshak-savaiya", "hinglajdan-kaviya/mehai-mahima", "gopaldan-kaviya/lavarasa")  # v143: नई रचना की झलक भी यहाँ
_RID = {f'{r_["कवि"]}/{r_["id"]}': r_ for r_ in sangrah.RC.values()}
sahitya.JHALAK = jhalak.patte([(k_, _RID[k_]["शीर्षक"], sangrah.base(_RID[k_]), sangrah.KV[_RID[k_]["कवि"]]["नाम"]) for k_ in _JH], "पढ़िए, आनंद आएगा")
sahitya.BEECH = ('<h2 class="sec" id="granth">पुराने कवियों के ग्रंथ</h2>' + sangrah.pattiyan() + '<h2 class="sec" id="stuti">माँ की स्तुतियाँ <small class="cnt">पुराने कवियों की</small></h2><div class="hs">'
    + "".join(mj(MDN(nm), sl, sangrah.ginr(len(sangrah.maa_rachna(sl))), f"/mata/{sl}/#purane") for nm, sl in MORDER if sangrah.maa_rachna(sl)) + '</div>')
sahitya.UPAR = sahitya.UPAR.replace('<a href="#kavi">', '<a href="#suno">सुनिए</a><a href="#kavi">')
for f_ in (OUT / "mata").glob("*/index.html"):  # v142: माँ के छंद-वीडियो (suno माँ के पेज के बाद तैयार होता है)
    h_ = f_.read_text(encoding="utf-8")
    if "<!--CHHAND:" in h_: f_.write_text(_re0.sub(r"<!--CHHAND:([\w-]+)-->", lambda m_: ui.emo(_patti.kaato(suno.maa_chhand(ROOT, m_[1]), OUT)), h_), encoding="utf-8")
sahitya.CHINH = sangrah.chinh; sahitya.KAL = lambda i_: " · ".join(x_ for x_ in (sangrah.KV[i_]["काल"], (sangrah.KV[i_].get("गाँव") or "")) if x_) if i_ in sangrah.KV else ""
sahitya.KAVI = sangrah.kavi_sec() + suno.dwar(); sahitya.TEESRA = sangrah.kag.tile(sangrah, sangrah.KV["dula-kag"])  # v80
SAH = sahitya.build(ROOT, OUT, page, JAI, FOOT, img, SITE)
SANG += suno.build(OUT, page, JAI, FOOT, SITE, sahitya.crumbs)
kosh.BAN = pban("kosh")
# सर्व-खोज के लिए साहित्य का हल्का सूचकांक: [पता, ग्रंथ, छंद-नाम, मूल पाठ]
_si = []
for _s in sahitya.load(ROOT):
    for _b in _s.books:
        for _n, _c, _kk in _b.chh:
            _si.append([_b.chh_url(_n), _b.d["शीर्षक"], sahitya.chhand_label(_c), " / ".join(sahitya.plain(l) for l in _c.get("मूल_पाठ", []))])
_khoj.pothi(OUT, "sah", _si, [x_[3] for x_ in _si])  # v197: 72 KB की पूरी सूची की जगह टुकड़ों में; सिर्फ़ माँगे शब्द का उतरता है
(OUT / "search-sahitya.json").unlink(missing_ok=True); _ank = {}  # "हरिरस 5" के लिए: ग्रंथ → [छंद का नाम, पहला अंक, पते का पहला अंक, कितने]
for u_, _, n_, _ in _si:
    b_, k_ = u_.rstrip("/").rsplit("/", 1); w_, a_ = n_.rsplit(" ", 1); L_ = _ank.setdefault(b_ + "/", []); k_, a_ = int(k_), int(a_) if a_.isdigit() else 0
    if L_ and L_[-1][0] == w_ and L_[-1][1] + L_[-1][3] == a_ and L_[-1][2] + L_[-1][3] == k_: L_[-1][3] += 1
    else: L_.append([w_, a_, k_, 1])
KOSH = kosh.build(ROOT, OUT, page, JAI, FOOT)
KOSH += kpaath.build(ROOT, OUT, page, JAI, FOOT, SITE, sangrah)  # v73: हर रचना और लेख का पूरा पाठ: /kosh/r/<पोस्ट>/
# v43: सर्व-खोज में सबसे ऊपर: माँ, ग्रंथ, संत, कवि, खास पेज — [प्रकार, पता, नाम, छोटी पंक्ति, खोज के और शब्द]
_ent = [["maa", f"/mata/{sl}/", MDN(nm), (f"{gin(_npath[nm])} · " if _npath.get(nm) else "") + f"{len(MATA[(nm, sl)])} वीडियो · कलाकार",
         SHABD.get(sl, "")] for nm, sl in MORDER]
_ent += [["book", b_.base, b_.d["शीर्षक"], b_.sant.name + (" · " + b_.d["उपशीर्षक"] if b_.d.get("उपशीर्षक") else ""), "ग्रंथ" + (" नमस्ते भवानी ज्वालामुखी स्तुति छंद भगवती स्तुति namaste bhavani bhawani jwalamukhi stuti chand bardai" if b_.id == "bhagwati-stuti" else "")] for b_ in _books]
_ent += [["sant", f"/sahitya/{st_.id}/", st_.name, "ग्रंथ और रचनाएँ", ""] for st_ in sahitya.load(ROOT)]
if KRN: _ent += [["book", KRNU, "करणीन्द्र-कला-प्रकाश", f"{len(KRN)} चिरजाएँ · हिंगलाजदान जागावत", "ग्रंथ karnindra kala prakash hinglajdan jagawat chiman kunwari"]]
if SLS: _ent += [["book", SLSU, "शक्ति लीला सागर", "107 चिरजाएँ · सोहनदान जी", "ग्रंथ shakti leela sagar"]]
if 0: _ent += [["page", slsu(x["n"]), x["टेर"], f'शक्ति लीला सागर · {x["n"]} · {x["कवि"]}', x.get("विषय", "")] for x in SLS if "साइट" not in x]
if CHARIT: _ent += [["page", "/mata/karni/charitra/", "करणी माँ का जीवन और परचे", "जन्म, देशनोक, चमत्कार", "कथा कहानी चमत्कार इतिहास परचा karni mata history"]]
_ent += sangrah.ENT + suno.ent() + [["kavi", u_, n_, f"{c_} रचनाएँ · ज्ञान-कोश", "कवि"] for n_, u_, c_ in kosh.KAVI]
_ent += [["page", "/pasand/", "मेरी पसंद", "पसंद के वीडियो और पाठ", "playlist प्लेलिस्ट favourite"],
         ["page", "/khata/", "मेरा खाता", "नाम, गाँव, PIN", "account login लॉगिन"], ["page", "/about/", "साइट के बारे में और संपर्क", "विक्रम चारण", "contact परिचय संकलन"], ["page", "/kosh/", "ज्ञान-कोश", "कवि, गीत, छंद, लेख", ""], ["page", "/mata/", "माँ का गुणगान", f"{len(MORDER)} देवी शक्तियाँ", ""]]
_bada = {sangrah.base(r_): r_["छंद"] or 0 for r_ in sangrah.RC.values()} | {b_.base: len(b_.chh) for b_ in _books}; _bada["/sahitya/isardas-ji/hariras/"] = 99999; _bada["/sahitya/isardas-ji/deviyaan/"] = 99998  # v197: कवि के नीचे उनके बड़े ग्रंथ पहले
_ent = [[*x_[:5], _bada[x_[1]], *([_ank[x_[1]]] if x_[1] in _ank else [])] if x_[0] == "book" and _bada.get(x_[1]) else x_ for x_ in _ent]; gaon_pej.suchi(OUT)
_ent += [["hub", u_, t_, s_, a_] for u_, t_, s_, a_ in (("/chirja/", "सभी चिरजाएँ", f"{len(D)} चिरजाएँ, पूरे बोल", "चिरजा|चिरजाएँ|भजन|chirja|bhajan"), ("/aarti-darshan/", "लाइव आरती दर्शन", "देशनोक और दूसरे धाम", "आरती|आरती दर्शन|लाइव दर्शन|दर्शन|live aarti|aarti"), ("/jagran/", "जागरण", "चिरजाओं की अपनी सूची बनाकर गाएँ", "जागरण|रातीजगा|jagran"), ("/special/", "साथ गाएँ", "गायक के साथ, पंक्ति-पंक्ति", "स्पेशल|साथ गाएँ|karaoke|कराओके|special"), ("/kalakar/", "माँ के गायक", f"{len(KORDER):,} गायक और चैनल", "गायक|कलाकार|singer|भजन सम्राट"), ("/pasand/", "मेरी पसंद", "जो चिरजाएँ आपने सहेजीं", "पसंद|favourite"), ("/about/", "साइट के बारे में", "संकलन, उद्देश्य और संपर्क", "संपर्क|विक्रम चारण|परिचय|contact|vikram charan"))]  # v197: साइट के अपने पेज भी नाम से खुलें
(OUT / "search-ent.json").write_text(json.dumps(_ent, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
# v29: ज्ञान-कोश अब साहित्य के अंदर — /sahitya/ में संतों के नीचे कोश की टाइलें अपने-आप
_sp = OUT / "sahitya/index.html"
if _sp.exists() and kosh.TILES:
    _sp.write_text(_sp.read_text(encoding="utf-8").replace("<!--KOSH-->", ui.emo('<h2 class="sec" id="vishay">विषय से पढ़ें</h2>' + sangrah.dwar() + sangrah.VSTRIP + '<h2 class="sec">हमारी प्राचीन धरोहर</h2><div class="duo">' + "".join(f'<a class="dcard" href="{u_}"><b>{t_}</b><small>{x_}</small></a>' for u_, t_, x_ in (("/samaj/", "समाज का परिचय", "शाखाएँ, इतिहास, अपने शब्द"), ("/samaj/gaon/", "अपना गाँव खोजें", f"{len(sangrah.GN['गाँव']):,} गाँव"), ("/samaj/shakha/", "शाखाएँ और कवि", f"{len(sangrah.SH)} शाखाएँ"), ("/samaj/tasveer/", "पुरखों की तस्वीरें", f"{sangrah.purkhe.ginti()[1]} तस्वीरें और पोथियाँ")))
        + '</div><h2 class="sec" id="kosh">📚 ज्ञान-कोश</h2><p class="intro">आज के और पुराने कवियों की रचनाएँ, इतिहास के लेख और जीवनियाँ, सब पूरे पाठ के साथ।</p>'
        + kosh.TILES + '<p><a class="btn go" href="/kosh/">📚 पूरा ज्ञान-कोश खोलें व खोजें →</a></p>'), 1), encoding="utf-8")  # ज्ञान-कोश: सिर्फ़ सूची + लिंक (docs/kosh-prompt.md)
# संत-पेज पर उनसे जुड़ी ज्ञान-कोश सामग्री (रचनाएँ, लेख, वीडियो) — आपस में जुड़ाव
for _sid, _rx in {"isardas-ji": "ईसरदास|इसरदास|ईशरदास|इशरदास"}.items():
    _f = OUT / "sahitya" / _sid / "index.html"
    _x = kosh.RELATED(_rx, "ईसरदास जी के वीडियो", False)
    if _f.exists() and _x:
        _h = _f.read_text(encoding="utf-8")
        _i = _h.rfind('<div class="foot">')
        _f.write_text(_h[:_i] + ui.emo(_x) + _h[_i:], encoding="utf-8")
# v41: साहित्य और ज्ञान-कोश के हर पेज से माँ, चिरजाएँ और ग्रंथ तक
def _before_foot(f, x):
    h_ = f.read_text(encoding="utf-8"); i_ = h_.rfind('<div class="foot">')
    f.write_text(h_[:i_] + ui.emo(x) + h_[i_:], encoding="utf-8")
_mx = '<h2 class="sec">माँ का गुणगान — सुनें और पढ़ें</h2>' + mstrip()
_cards = lambda *c: '<div class="duo">' + "".join(f'<a class="dcard" href="{u}"><b>{t}</b><small>{x}</small></a>' for u, t, x in c) + '</div>'
_cz = ("/chirja/", f"🪔 {len(D)} चिरजाएँ", "पाठ और वीडियो साथ"); _sz = ("/sahitya/", "📜 हरिरस · देवियांण", "मूल पाठ और अर्थ"); _kz = ("/kalakar/", "🎤 कलाकार", f"{len(ALLB):,} वीडियो"); _oz = ("/kosh/", "📚 ज्ञान-कोश", "कवि, गीत, छंद")
for _f in (OUT / "kosh").rglob("index.html"):
    if "/kosh/r/" in _f.as_posix(): continue  # रचना के पेज हल्के रहें
    _h1 = _re.search(r"<h1>([^<]*)", _f.read_text(encoding="utf-8")).group(1)
    _is = '<a class="card srow" href="/sahitya/isardas-ji/"><span class="n">📜</span><span class="ax"><b>महात्मा ईसरदास जी के ग्रंथ — पूरा पाठ</b><small>हरिरस · देवियांण, अर्थ सहित</small></span><i class="cv">›</i></a>' if "ईसरदास" in _h1 else ""
    _before_foot(_f, _is + _mx + _cards(_cz, _sz))
for _f in (OUT / "sahitya").rglob("index.html"):
    if "/" + _f.parent.relative_to(OUT).as_posix() + "/" in SANG: continue
    _d = len(_f.relative_to(OUT / "sahitya").parts)
    _t = _f.read_text(encoding="utf-8")
    _dv = "/deviyaan/" in _f.as_posix()
    if _d <= 3:  # सूची, संत, ग्रंथ
        _before_foot(_f, (_mx if _dv or _d == 1 else "") + _cards(_cz, _kz if _d == 1 or _dv else _oz))
    else:  # छंद/खंड: छोटा
        _before_foot(_f, _cards(("/mata/", ui.ic("temple") + " माँ का गुणगान", f"{len(MORDER)} देवी शक्तियाँ") if _dv else _cz, _oz))
if _poster:
    (OUT / "poster.pdf").write_bytes(_poster)

# 404
page("/404/", f"पेज नहीं मिला | {NAME}", "यह पेज नहीं मिला।",
     f'<header class="top"><a class="back" href="/" aria-label="मुख्य">‹</a><div class="tt">{JAI}<h1>पेज नहीं मिला</h1></div></header>'
     '<div class="wrap" data-sahitya><div class="box" style="text-align:center;padding:26px 16px"><div style="font-size:46px">🙏</div><h2 style="margin:8px 0">यह पेज नहीं मिला</h2>'
     '<p class="intro">पता बदल गया होगा या गलत लिखा है। नीचे से आगे बढ़िए।</p>'
     f'<p><a class="btn go" href="/">🏠 मुख्य पेज</a></p><p><a href="/chirja/">🪔 सभी {len(D)} चिरजाएँ</a> · <a href="/sahitya/">📜 साहित्य</a> · <a href="/kosh/">📚 ज्ञान-कोश</a></p></div>{FOOT}</div>')
(OUT / "404.html").write_text((OUT / "404/index.html").read_text(encoding="utf-8").replace('<meta name="robots" content="max-image-preview:large">', '<meta name="robots" content="noindex">'), encoding="utf-8")
shutil.rmtree(OUT / "404")

# manifest + icons
(OUT / "manifest.webmanifest").write_text(json.dumps({"id": "/", "name": NAME, "short_name": "चिरजाएँ", "description": "करणी माँ, आवड़ माँ की चिरजाएँ और चारण साहित्य — नंबर से खोलें, बिना नेट पढ़ें", "categories": ["books", "lifestyle"], "lang": "hi", "dir": "ltr", "orientation": "portrait", "start_url": "/?src=app", "scope": "/", "display": "standalone", "related_applications": [{"platform": "webapp", "url": SITE + "/manifest.webmanifest"}], "prefer_related_applications": False,
    "shortcuts": [{"name": "★ स्पेशल", "url": "/special/"}, {"name": "चिरजाएँ", "url": "/chirja/"}, {"name": "जागरण की सूची", "url": "/jagran/"}, {"name": "लाइव दर्शन", "url": "/aarti-darshan/"}], "background_color": "#8C2F1B", "theme_color": "#8C2F1B",
    "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, ensure_ascii=False), encoding="utf-8")
from PIL import Image, ImageDraw, ImageFont
for sz in (192, 512):
    # v69: गेरू पर खड़िया का झरोखा, अंदर "माँ" (बीच के 80% में, ताकि गोल निशान वाले फ़ोन में भी पूरा दिखे)
    S = sz * 4; im = Image.new("RGB", (S, S), "#8C2F1B"); d = ImageDraw.Draw(im); C = S / 2
    def _arch(L_, R_, S_, T_, B_, fill):
        P = mandana._kaman(L_, R_, S_, T_, 4)
        for p_, q_ in zip(P, P[1:]):
            l_ = math.dist(p_, q_); r_ = l_ * .56; h_ = math.sqrt(r_ * r_ - l_ * l_ / 4); cx = (p_[0] + q_[0]) / 2 - (q_[1] - p_[1]) / l_ * h_; cy = (p_[1] + q_[1]) / 2 + (q_[0] - p_[0]) / l_ * h_; d.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], fill=fill)
        d.polygon([(L_, B_)] + P + [(R_, B_)], fill=fill)
    for g_, c_ in ((.045, "#FFFDF8"), (.032, "#8C2F1B"), (0, "#FFFDF8")): _arch(S * (.255 - g_), S * (.745 + g_), S * .47, S * (.185 - g_), S * (.80 + (g_ and .008)), c_)
    d.rectangle([S * .17, S * .80, S * .83, S * .835], fill="#FFCF3F")
    d.text((C, S * .555), "माँ", font=ImageFont.truetype(str(ROOT / "fonts/yatra.woff2"), int(S * .33), layout_engine=ImageFont.Layout.RAQM), fill="#8C2F1B", anchor="mm")
    im.resize((sz, sz), Image.LANCZOS).save(OUT / f"icon-{sz}.png", optimize=True)

# WhatsApp/Facebook शेयर-चित्र (v69): गेरू की दीवार पर झरोखा — दीवार assets/og/diwar.png (tools/mandana.py og), पीछे उसी माँ की फ़ोटो श्रेय सहित
from fontTools.ttLib import TTFont as _TF
_DW, _YC = Image.open(ROOT / "assets/og/diwar.png").convert("RGBA"), set(_TF(str(ROOT / "fonts/yatra.woff2")).getBestCmap())
(OUT / "og").mkdir(exist_ok=True)
_F, _OB = {}, {}
def _ft(z, f="yatra.woff2"): return _F.setdefault((z, f), ImageFont.truetype(str(ROOT / "fonts" / f), z, layout_engine=ImageFont.Layout.RAQM))
def _ogfoto(sl):
    """(फ़ाइल, मूरत कहाँ, श्रेय) — असली फ़ोटो → चित्र → सजावट की फ़ोटो"""
    if sl.startswith("purani/"): return sl, ""
    if img(sl.split("@")[0]): x = SAJ.get(sl.split("@")[0].split("/")[-1]); return sl, f"{_by(x)}, {x['lic']}" if x else ""
    if asl(sl, 1): return asl(sl, 1)[5:].rsplit(".", 1)[0], " · ".join(dict.fromkeys(f"{_by(z)}, {z['lic']}".rstrip(", ") for z in ASLI[sl][0]["src"]))
    if img("devi/" + sl): return "devi/" + sl, ""
    st = "page/mata-" + sl if img("page/mata-" + sl) else "hero"; x = SAJ.get(st[5:]); return st, f"{_by(x)}, {x['lic']}" if x else ""
def _ogbg(st):
    """st = फ़ोटो, या "फ़ोटो@28" (मूरत बाएँ से 28% पर)"""
    if st not in _OB:
        im = Image.new("RGB", (1200, 630), "#3A0A08"); s0, _, x0 = st.partition("@"); u = f"/img/{s0}.webp" if s0.startswith("purani/") else img(s0)
        if u:
            h_ = Image.open(OUT / u.lstrip("/")).convert("RGB")
            if s0 == "purani/dula-kag": h_ = h_.crop(tuple(int(z_ * q_) for z_, q_ in zip((h_.width, h_.height) * 2, (.14, .14, .865, .84))))  # पन्ने की किनारी नहीं, सिर्फ़ तस्वीर
            if s0 == "asli/mataji-1": h_ = h_.crop((0, int(h_.height * .235), h_.width, int(h_.height * .765))); x0 = x0 or 31  # सप्त मातृका: ऊपर की दीवार और नीचे की पट्टिका नहीं
            w, h = 484, 612; k_ = min(h_.width / w, h_.height / h); cw, ch = w * k_, h * k_
            l_ = max(0, min(h_.width - cw, h_.width * float(x0 or chitra.NAZAR.get(s0, 50)) / 100 - cw / 2)); t_ = (h_.height - ch) * (.18 if h_.height > h_.width else .5)
            im.paste(h_.crop((int(l_), int(t_), int(l_ + cw), int(t_ + ch))).resize((w, h), Image.LANCZOS), (660, 14))
        im.paste(_DW, (0, 0), _DW); _OB[st] = im
    return _OB[st].copy()
def _ogcard(out, sl, small, big, line, star=False, full=False, chhota=False):
    small, big, line = map(gujarati.nagari, (small, big, line)); st, shrey = _ogfoto(sl); im = _ogbg(st); d = ImageDraw.Draw(im); Y = lambda t: "yatra.woff2" if all(ord(ch) in _YC or ch == " " for ch in t) else "mb.ttf"
    d.text((56, 42), "जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़", font=_ft(26), fill="#F3C980")
    sz_ = 46
    while d.textlength(small, font=_ft(sz_, Y(small))) > 545 and sz_ > 24: sz_ -= 2  # लंबा नाम झरोखे पर न चढ़े
    d.text((56, 92 + (46 - sz_) // 2), small, font=_ft(sz_, Y(small)), fill="#FFD95A")
    for z in (76, 66, 58, 50, 43):  # जितना बड़ा उस जगह में आ जाए
        f, L, cur = _ft(z, Y(big)), [], ""
        for w in big.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= 545: cur = t
            else: L.append(cur); cur = w
        L = [x for x in L + [cur] if x]
        if len(L) * z * 1.3 <= 258 and max(d.textlength(x, font=f) for x in L) <= 545: break
    for i_, t in enumerate(L[:4]): d.text((56, 172 + i_ * int(z * 1.3)), t, font=f, fill="#FFFDF8")
    f = _ft(33, "mb.ttf")
    if not star and d.textlength(line, font=f) > 545:
        while d.textlength(line + "…", font=f) > 545: line = line[:-1]
        line = line.rstrip(" ,।॥-") + "…"
    if star:
        w = d.textlength(line, font=f); d.rounded_rectangle([56, 440, 56 + w + 86, 504], 32, fill="#5B2391")
        P = [(90 + (17 if q % 2 == 0 else 7.2) * math.sin(math.pi * q / 5), 472 - (17 if q % 2 == 0 else 7.2) * math.cos(math.pi * q / 5)) for q in range(10)]; d.polygon(P, fill="#FFCF3F")
        d.text((116, 472), line, font=f, fill="#FFFDF8", anchor="lm")
    else: d.text((56, 472), line, font=f, fill="#FFE3C4", anchor="lm")
    d.text((56, 556), SITE.replace("https://", ""), font=_ft(34, "mb.ttf"), fill="#FFFDF8", anchor="lm")
    if shrey: w = d.textlength("फ़ोटो: " + shrey, font=_ft(17, "m.ttf")); d.text((1118 - w, 578), "फ़ोटो: " + shrey, font=_ft(17, "m.ttf"), fill="#FFFDF8", stroke_width=3, stroke_fill="#2A0F08")
    (im if full else im.resize((600, 315) if chhota else (OGW, OGH), Image.LANCZOS)).save(OUT / out, quality=80 if full else 46 if chhota else 78, optimize=True)
_ogcard("og.jpg", "karni", "जागरण में सब साथ गाएँ", NAME, f"{len(D)} चिरजाएँ · {len(ALLB):,} वीडियो", full=True)
for c in D:
    n = c["n"]; s_ = SPV.get(n); _ogcard(f"og/c-{n}.jpg", SLUG.get(c["tags"][0], "mataji"), f"चिरजा {n}", c["t"], (f"{s_[0][2].split(' (')[0]} के साथ गाएँ" if len(s_[0][2]) < 26 else "गायक गाए, आप साथ गाएँ") if s_ else "पढ़ें, सुनें, सब साथ गाएँ", bool(s_))
for nm, sl in MORDER:
    _ogcard(f"og/m-{sl}.jpg", sl, "माँ का गुणगान", MDN(nm), (f"{gin(_npath[nm])} · " if _npath.get(nm) else "") + f"{len(MATA[(nm, sl)])} वीडियो")
for b_ in _books:
    _aw = "साथ_पाठ" in b_.d; _ogcard(f"og/g-{b_.id}.jpg", "seg-sahitya", b_.sant.name, b_.d["शीर्षक"], "आवाज़ के साथ-साथ पढ़ें" if _aw else "मूल पाठ और अर्थ", _aw)
_kp = lambda k_: f'purani/{k_["फ़ोटो"]}' if k_.get("फ़ोटो") and (OUT / "img/purani" / f'{k_["फ़ोटो"]}.webp').exists() else "seg-sahitya"
for k_ in sangrah.KV.values():
    if k_["id"] not in sangrah.PEHLE: _ogcard(f"og/k-{k_['id']}.jpg", _kp(k_), "पुराने कवियों की वाणी", k_["नाम"], f"{sangrah.kginti(k_)}, पूरा पाठ" if not k_.get("पेज") else "जीवन, मूल आवाज़ और रचनाएँ")
for r_ in sangrah.RC.values():
    _ogcard(f"og/r-{r_['id']}.jpg", _kp(sangrah.KV[r_["कवि"]]), sangrah.KV[r_["कवि"]]["नाम"], r_["शीर्षक"], f"{sangrah.ginti(r_)}, पूरा मूल पाठ")
(OUT / "og/r").mkdir(exist_ok=True)
for i_, t_, n_, l_ in kpaath.OGL: _ogcard(f"og/r/{i_}.jpg", "seg-sahitya", n_ or "चारण साहित्य", t_, l_, chhota=True)  # v158: ज्ञान-कोश की हर रचना का अपना चित्र, उसी की पंक्ति के साथ
for t_ in sangrah.purkhe.T.values(): _ogcard(f"og/t-{t_['id']}.jpg", f"purani/{t_['id']}", "पुरखों की तस्वीरें", t_["नाम"], t_["काल"])
for k_, sl, a_, b_, c_, st_ in OGAUR: _ogcard(f"og/{k_}.jpg", sl, a_, b_, c_, st_)

# v70: कोश के पुराने कवि-पते → नए पेज (301)
_fb = json.load(open(ROOT / "firebase.json", encoding="utf-8")); _rd = [x for x in _fb["hosting"]["redirects"] if not x.get("source", "").startswith("/kosh/kavi/") and x["destination"] != "/kalakar/"] + [{"source": a_, "destination": b_, "type": 301} for a_, b_ in kosh.MOD.items()] + [{"source": f"/kalakar/{k_}{{,/**}}", "destination": "/kalakar/", "type": 301} for k_ in KHALI]
import suraksha as _su; _sb = _su.lagao(_fb, OUT)  # v156: पेज में लिखी हर script की मुहर; अनजान script नहीं चलती
if _sb: (ROOT / "firebase.json").write_text(json.dumps(_fb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
if _rd != _fb["hosting"]["redirects"]: _fb["hosting"]["redirects"] = _rd; (ROOT / "firebase.json").write_text(json.dumps(_fb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("  firebase.json: कोश के", len(kosh.MOD), "पुराने पते नए पेज पर")

# sitemap, robots, llms.txt
urls = ["/", "/chirja/", "/about/"] + [f"/c/{c['n']}/" for c in D] + SAH + SANG + KOSH + ["/pasand/"] + KURLS
import subprocess, datetime
def gdate(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ""
    return out or datetime.date.today().isoformat()
d_chirja, d_site, d_sang = gdate("data/chirja.json"), gdate("src"), gdate("data/sangrah")
def lastmod(u):
    if u in SANG: return d_sang
    if u.startswith("/c/") or u == "/chirja/":
        return d_chirja
    if u.startswith("/sahitya/"):
        parts = u.strip("/").split("/")
        return gdate("data/sahitya/" + "/".join(parts[1:3])) if len(parts) >= 3 else max(gdate("data/sahitya"), d_sang)
    return d_site
import feed; feed.likho(OUT, ROOT, SITE, NAME)  # v140: नई और बदली रचनाओं की फ़ीड
import khula; khula.bharo(OUT)  # v202: सीधे खुली पुस्तकें
import google_pannen; google_pannen.bharo(OUT)  # v202: जिस पेज पर Google वाली जानकारी कम हो
import sitemap; sitemap.likho(OUT, ROOT, SITE, urls, lastmod)  # v89: भागों में, हर पेज की सच्ची तारीख़; और IndexNow की चाबी
# v74: भारी फ़ोल्डर किसी बॉट के काम के नहीं. _BB वाले बॉट सिर्फ़ डेटा खींचते हैं, पाठक नहीं लाते; Google, Bing, ChatGPT-खोज, Perplexity, WhatsApp/Facebook की झलक पहले जैसी
_BB = "AhrefsBot SemrushBot MJ12bot DotBot BLEXBot DataForSeoBot PetalBot Bytespider SeekportBot serpstatbot Barkrowler ZoominfoBot Amazonbot meta-externalagent ImagesiftBot GPTBot CCBot ClaudeBot anthropic-ai Google-Extended Applebot-Extended cohere-ai cohere-training-data-crawler Diffbot omgili omgilibot FacebookBot img2dataset AI2Bot Timpibot HTTrack WebCopier WebZIP SiteSnagger TeleportPro WebStripper Offline Scrapy".split()  # v140: AI को सिखाने और पूरी साइट उतारने वाले भी; खोज वाले (Googlebot, Bingbot, OAI-SearchBot) खुले
(OUT / "robots.txt").write_text("".join(f"User-agent: {x_}\n" for x_ in _BB) + "Disallow: /\n\n" + "".join(f"User-agent: {x_}\n" for x_ in ("OAI-SearchBot", "PerplexityBot", "*")) + "Allow: /\n"
    + "".join(f"Disallow: {x_}\n" for x_ in ("/audio/", "/khoj/", "/vid/", "/chh/", "/sah/", "/more/", "/patti/", "/samay/", "/*-b.webp$")) + f"\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
(OUT / "llms.txt").write_text(f"# {NAME}\n\n> करणी माता और आवड़ माता की {len(D)} चिरजाएँ (Charan devotional songs, Rajasthani). हर चिरजा का स्थायी नंबर है। {CREDIT}\n\n" + "\n".join(f"- [चिरजा {c['n']}: {c['t']}]({SITE}/c/{c['n']}/)" for c in D) + (f"\n\n## साहित्य\n\n- [संतों के ग्रंथ]({SITE}/sahitya/)\n" + "\n".join(f"- [{t}]({SITE}{u})" for t, u in sahitya.LLMS) + "\n" + "\n".join(f"- [{r_['शीर्षक']} ({sangrah.KV[r_['कवि']]['नाम']})]({SITE}{sangrah.base(r_)})" for r_ in sangrah.KRAM()) + f"\n- [चारण समाज: शाखाएँ, गाँव, इतिहास]({SITE}/samaj/)\n- [विषय-सूची]({SITE}/vishay/)" if SAH else "") + "\n", encoding="utf-8")

# PDF — ऐतिहासिक किनारे वाले पेज (assets/pdf/frame.svg): पूरी पुस्तक, हर चिरजा अलग, हर ग्रंथ अलग
font = (ROOT / "fonts/m.ttf").as_uri(); fontb = (ROOT / "fonts/mb.ttf").as_uri(); frame = (ROOT / "assets/pdf/frame.svg").as_uri()
PDF_CSS = f"""@font-face{{font-family:M;src:url({font});font-weight:400}}@font-face{{font-family:M;src:url({fontb});font-weight:700}}
@page{{size:A4;margin:24mm 22mm 24mm;background:url({frame}) no-repeat;background-size:210mm 297mm;background-position:-22mm -24mm;
 @top-center{{content:"॥ जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़ ॥";font-family:M;font-size:9pt;color:#9a6a1f;padding-top:6mm}}
 @bottom-center{{content:string(ft) " · " counter(page);font-family:M;font-size:8.5pt;color:#7a5a3a;padding-bottom:5mm}}}}
@page:first{{@top-center{{content:none}}}}
body{{font-family:M;font-size:15pt;line-height:1.62;color:#24140a}}
.ft{{string-set:ft content();font-size:0;line-height:0;height:0;overflow:hidden}}.ks{{margin-top:8mm}}.ks h2{{border-top:.3mm solid #c9a76a;padding-top:4mm}}
.cover{{text-align:center;padding-top:42mm;page-break-after:always}}.cover h1{{font-size:32pt;color:#7B1E1E;margin:8mm 0 3mm;line-height:1.25}}
.cover .om{{font-size:30pt;color:#B8862B}}.jai{{color:#C2410C;font-size:13pt}}.sub{{font-size:14pt;color:#5a3a1a}}
.cr{{margin-top:34mm;font-size:12pt;line-height:1.7}}.cr b{{color:#7B1E1E;font-size:14pt}}.url{{color:#7a5a3a;font-size:12pt}}
.orn{{color:#B8862B;letter-spacing:3mm;font-size:12pt;margin:5mm 0}}
.tocw{{page-break-after:always}}.toc{{font-size:12pt;line-height:1.5;border-bottom:.2mm dotted #c9a76a;padding:.6mm 0}}
h2{{color:#7B1E1E;font-size:19pt;margin:0 0 1mm;text-align:center}}h3{{color:#7B1E1E;font-size:15pt;margin:5mm 0 2mm;border-bottom:.3mm solid #B8862B}}
.tg{{color:#8a6a3a;font-size:11pt;margin:0 0 4mm;text-align:center}}
section{{page-break-before:always}}.st{{margin:0 0 4mm;break-inside:avoid}}.st.tek{{background:rgba(226,113,29,.12);padding:2mm 3mm;border-left:1mm solid #C2410C}}
.h{{font-size:10pt;color:#7B1E1E;font-weight:700}}.ln{{padding-left:6mm;text-indent:-6mm}}.ln.in{{padding-left:18mm}}
.ch{{break-inside:avoid;margin:0 0 5mm}}.ch .lb{{font-weight:700;color:#7B1E1E;font-size:12pt}}.mool{{font-size:15pt;margin:1mm 0 1.5mm}}
.ar{{font-size:11.5pt;line-height:1.55;color:#3d2a18;background:rgba(184,134,43,.08);padding:1.5mm 3mm}}.ar b{{color:#7B1E1E}}
.pr{{font-size:12pt;line-height:1.6;margin:0 0 3mm}}.end{{text-align:center;color:#B8862B;margin-top:8mm}}"""
CREDIT_PDF = f"<b>संकलन एवं सेवा: विक्रम चारण</b><br>पुत्र श्री कुंपदान जी मुहड़, गाँव- धारोई<br>बाड़मेर (राजस्थान) · सुझाव: 9509553600"
def pdf(html_body, out, foot):
    out.parent.mkdir(parents=True, exist_ok=True)
    if HTML is None:
        k_ = out.relative_to(OUT).as_posix()
        if k_ not in _OLDPDF:
            raise SystemExit(f"weasyprint नहीं है और पुराना PDF भी नहीं: {k_}")
        out.write_bytes(_OLDPDF[k_])
        return
    HTML(string=f'<html lang="hi"><body><span class="ft">{e(foot)}</span>{html_body}</body></html>').write_pdf(out, stylesheets=[CSS(string=PDF_CSS)])
def cover(title, sub):
    return (f'<div class="cover"><div class="om">॥ श्री ॥</div><p class="jai">जय माँ हिंगलाज · जय माँ करणी · जय माँ आवड़</p><h1>{e(title)}</h1><p class="sub">{e(sub)}</p>'
            f'<div class="orn">✦ ✦ ✦</div><p class="cr">{CREDIT_PDF}</p><p class="url">{SITE.replace("https://", "")}</p></div>')
def chirja_sec(c):
    return f'<section><h2>चिरजा {c["n"]}</h2><h2 style="font-size:16pt">{e(c["t"])}</h2><p class="tg">{" · ".join(DN.get(t, t) for t in c["tags"])}</p>{stanzas(c)}<div class="end">॥ जय माँ ॥</div></section>'
# v140: पूरी पुस्तक की एक PDF अब साइट पर नहीं (थोक में न उतरे); आख़िरी प्रति assets/pdf/karni-chirja-poori.pdf. हर चिरजा की अपनी PDF वैसी ही
for c in D:  # हर चिरजा का अपना PDF
    pdf(chirja_sec(c).replace("<section>", '<section style="page-break-before:auto">') + f'<p class="tg" style="margin-top:10mm">{CREDIT_PDF}<br>{SITE.replace("https://", "")}/c/{c["n"]}/</p>',
        OUT / "pdf/c" / f'{c["n"]}.pdf', f'चिरजा {c["n"]} · {NAME}')
def sah_items(items):
    h = ""
    for x in items:
        if "मूल_पाठ" in x:
            mp = x["मूल_पाठ"]
            lines = mp if sahitya.is_lines(mp) else [mp]
            h += f'<div class="ch"><div class="lb">{e(sahitya.chhand_label(x))}</div><div class="mool">' + "".join(f'<div class="ln">{e(sahitya.plain(l))}</div>' for l in lines) + "</div>"
            vy = x.get("व्याख्या") or []
            if vy:
                h += '<div class="ar"><b>अर्थ:</b> ' + " ".join(e(sahitya.plain(v)) for v in vy) + "</div>"
            h += "</div>"
        elif "पाठ" in x:
            pp = x["पाठ"]
            if sahitya.is_lines(pp):
                h += '<div class="pr">' + "<br>".join(e(sahitya.plain(l)) for l in pp) + "</div>"
            else:
                h += f'<div class="pr">{e(sahitya.plain(pp))}</div>'
        elif "सामग्री" in x:
            h += (f'<h3>{e(x.get("शीर्षक", ""))}</h3>' if x.get("शीर्षक") else "") + sah_items(x["सामग्री"])
    return h
SAH_PDF, SAH_TOP = {}, {}
for _s in sahitya.load(ROOT):
    for _b in _s.books:
        d_ = _b.d
        body = cover(d_["शीर्षक"], (d_.get("उपशीर्षक", "") + " · " + d_.get("रचयिता", _s.name)).strip(" ·"))
        body += f'<div class="tocw"><h2>विषय-सूची</h2>' + "".join(f'<div class="toc">{i}. {e(k["शीर्षक"])}</div>' for i, k in enumerate(d_["खंड"], 1)) + "</div>"
        body += "".join(f'<div class="ks"><h2>{e(k["शीर्षक"])}</h2>{sah_items(k.get("सामग्री", []))}</div>' for k in d_["खंड"])
        pdf(body, OUT / "pdf" / f"{_b.id}.pdf", f'{d_["शीर्षक"]} · {_s.name}')
        SAH_PDF[_b.base] = f"/pdf/{_b.id}.pdf"
        # 🎵 इस ग्रंथ के भजन (data/bhajan.json में "ग्रंथ") — ग्रंथ-पेज पर सबसे ऊपर, हर छंद-पेज पर "🎵 सुनें" बटन
        _gn = d_["शीर्षक"].replace(" ", "")
        _gv = [(b_, r_) for b_, r_ in ALLB if b_.get("ग्रंथ") and (_gn.startswith(b_["ग्रंथ"].replace(" ", "")) or b_["ग्रंथ"].replace(" ", "").startswith(_gn))]
        if _gv:
            SAH_TOP[_b.base] = (_gv, d_["शीर्षक"])
# ग्रंथ के हर पेज के बटनों में उसी ग्रंथ का PDF लिंक
for _base, _pu in SAH_PDF.items():
    _tv = SAH_TOP.get(_base)
    _btn = ""
    if _tv:
        _r = _tv[0][0][1]
        _btn = (f'<button class="yt bj bjs" type="button" data-v="{_r[0]}" data-n="" data-k="{_r[1]}" data-a="{e(_r[2])}" data-t="{e(_r[4])}"' + (f' data-s="{_r[7]}"' if _r[7] else "")
                + f' aria-label="चिरजा सुनें">🎵 सुनें</button><a class="bjall" href="{_base}#bhj">▶ {len(_tv[0])}</a>')
    for _f in (OUT / _base.strip("/")).rglob("index.html"):
        _h = _f.read_text(encoding="utf-8")
        if 'id="fvs"' in _h:
            _ps = ui.emo("<b>♡ पसंद</b>")[3:-4] + "</button></div>"  # page() ने ♡ को चिह्न बना दिया है
            assert _h.count(_ps) == 1, f"{_f}: PDF/सुनें बटन की जगह नहीं मिली"
            _h = _h.replace(_ps, _ps[:-6] + ui.emo(f'<a class="pdfb" href="{_pu}" download>📕 PDF</a>{_btn}</div>'), 1)
        if _tv and _f.parent == OUT / _base.strip("/") and '<nav class="rtoc' in _h:  # ग्रंथ-पेज: सबसे ऊपर चिरजा
            _tl = sorted(_tv[0], key=lambda br: (bool(br[0].get("शायद")), _grp(br[1][1]), -br[1][5], -_AV[br[1][1]]))  # v42.2: ⭐ → चारण → बाकी, हर में ज़्यादा सुने पहले
            _row = (f'<div class="bhj vtop" id="bhj"><div class="bhh">सुनें <small>{len(_tl) + len(suno.KAAM.get("g/" + _base.strip("/").split("/")[-1], []))} वीडियो</small></div><div class="bjr">'
                    + "".join(ytcard(r_[0], r_[1], r_[2], (f"{vfmt(r_[5])} बार सुना गया" if r_[5] else r_[3]), r_[4], "", (r_[2]), r_[7]) for b_, r_ in _tl)
                    + "".join(ytcard(x_[0], "", x_[2], f"{vfmt(x_[4])} बार सुना गया", x_[1], "", x_[2]) for x_ in suno.KAAM.get("g/" + _base.strip("/").split("/")[-1], [])) + "</div></div>")
            _h = _h.replace('<nav class="rtoc', ui.emo(_row) + '<nav class="rtoc', 1)
        _f.write_text(_h, encoding="utf-8")

# PDF लिंक पर संस्करण (?v=) — पुराना PDF फ़ोन/ब्राउज़र की याद से न खुले
_pv = hashlib.sha1(b"".join(p_.read_bytes()[:4096] + str(p_.stat().st_size).encode() for p_ in sorted(OUT.rglob("*.pdf")))).hexdigest()[:8]
for _f in OUT.rglob("*.html"):
    _h = _f.read_text(encoding="utf-8")
    _h2 = _re.sub(r'(href="[^"?]+\.pdf)"', rf'\1?v={_pv}"', _h)
    if _h2 != _h:
        _f.write_text(_h2, encoding="utf-8")
# v74: हर चित्र के पते में उसकी अपनी मुहर (फ़ाइल का sha1). तस्वीर बदले तो पता बदले (फ़ोन एक पते का चित्र साल भर रखता है), और GitHub वाली प्रति से आया चित्र
# sw.js इसी मुहर से परखता है. /img/j/ के नाम में छाप पहले से है. बंडल और version.json इसके बाद ही बनें
_IMR, _IMH = _re.compile(r"""(["'(])(/img/(?!j/)[\w./-]+\.(?:webp|png|jpe?g))(?=["')\\])"""), {}
def _im(m):
    if m[2] not in _IMH: _IMH[m[2]] = _mh(m[2][1:])
    return f"{m[1]}{m[2]}?v={_IMH[m[2]]}"
for _f in [*OUT.rglob("*.html"), *OUT.rglob("*.json")]:
    _h = _f.read_text(encoding="utf-8")
    if "/img/" in _h and (_h2 := _IMR.sub(_im, _h)) != _h: _f.write_text(_h2, encoding="utf-8")
# v73: पूरे पाठ की खोज (/khoj/) और फ़ोन में रखने के बंडल (/pack/)
_khoj.khoj(OUT, kpaath.KHOJ)
_pt = lambda d_: sorted("/" + f_.parent.relative_to(OUT).as_posix() + "/" for f_ in (OUT / d_).rglob("index.html"))
_kr = sorted((u_ for u_ in _pt("kosh") if u_.startswith("/kosh/r/")), key=lambda u_: (kpaath.ROW[int(u_.split("/")[3])]["p"] or "~", int(u_.split("/")[3]), u_))
_sh0.rmtree(OUT / "pack", ignore_errors=True)  # v140: "पूरी साइट फ़ोन में" बंद
# version.json: खुला पुराना पेज इसे देखकर खुद को नया कर लेता है
# v74: v = app.js, c = app.css, d = सब पेज (कोई भी पेज बदला तो), m = बाकी हर फ़ाइल (चित्र, आवाज़, PDF, बंडल; GitHub वाली प्रति आज वाली है या नहीं, यह इन्हीं से), j = {JSON या उसका फ़ोल्डर: मुहर}, b = बचत (data/site.json "bachat")
_SITE = json.load(open(ROOT / "data/site.json", encoding="utf-8"))
_fold = lambda d_: hashlib.sha1(b"".join(f_.name.encode() + f_.read_bytes() for f_ in sorted((OUT / d_).glob("*")) if f_.is_file())).hexdigest()[:8]
JV = {**{f"/{f_.name}": _mh(f_.name) for f_ in sorted(OUT.glob("*.json")) if f_.name != "version.json"}, **{f"/{d_}/": _fold(d_) for d_ in ("khoj", "vid", "chh", "kvk", "sah", "more") if (OUT / d_).is_dir()}, **{f"/{x_}": _mh(x_) for x_ in ("khojw.js", "tasveer.js", "admin.js", "share.js", "qr.js", "fb.js", "img/jharokha.svg") if (OUT / x_).exists()}}
PAGE_V = hashlib.sha1(b"".join(hashlib.sha1(f_.read_bytes()).digest() for f_ in sorted(OUT.rglob("index.html")))).hexdigest()[:8]
BHARI_V = hashlib.sha1(b"".join(f_.relative_to(OUT).as_posix().encode() + hashlib.sha1(f_.read_bytes()).digest() for f_ in sorted(OUT.rglob("*")) if f_.is_file() and f_.suffix != ".html" and f_.name not in ("version.json", "sw.js"))).hexdigest()[:8]
(OUT / "version.json").write_text(json.dumps({"v": JS_V, "c": CSS_V, "d": PAGE_V, "m": BHARI_V, "j": JV, **({"b": 1} if _SITE.get("bachat") else {})}, separators=(",", ":")), encoding="utf-8")

# service worker (src/sw.js): बिना नेट भी 65 चिरजाएँ + मुख्य ग्रंथ
CORE = ["/", "/offline/", "/manifest.webmanifest", "/icon-192.png", f"/app.css?v={CSS_V}", f"/app.js?v={JS_V}", f"/tasveer.js?v={JV['/tasveer.js']}", f"/data.json?v={JV['/data.json']}", "/fonts/yatra.woff2", _IMR.sub(_im, f'"{SLIDES[0][0]}"')[1:-1] if SLIDES else "/icon-192.png", "/chirja/"]
h = hashlib.sha1()
for u in CORE:
    q_ = OUT / u.split("?")[0].strip("/")
    h.update((q_ / "index.html" if q_.is_dir() else q_).read_bytes())
ver = h.hexdigest()[:10]
_sw = (ROOT / "src/sw.js").read_text(encoding="utf-8")
_sw = _sw.replace('const V = "__V__"', f'const V = "kc-{ver}"').replace('const CORE = __CORE__, JV = __JV__, GHR = "__GHAR__";', f"const CORE = {json.dumps(CORE)}, JV = {json.dumps(JV)}, GHR = {json.dumps((_SITE.get('awaz') or '').rstrip('/'))};")
assert "__V__\"" not in _sw and "= __" not in _sw
(OUT / "sw.js").write_text(ui.min_js(_sw), encoding="utf-8")
total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
print("built", len(urls), "pages; पट्टियाँ", len(_patti.G), "; total", total // 1024, "KB; sw", ver)
