"""v70 — संग्रह: पुराने कवियों का मूल पाठ, विषय, चारण समाज, और सबका आपसी जुड़ाव.

डेटा: data/sangrah/ (kavi.json, rachna/<कवि>/<रचना>.json, vishay.json, shakha.json, tasveer.json (tools/purkhe.py), video.json)
      data/kosh/ (charans-org.json सूची, vishay-tag.json, yahan.json, kavi-id.json, gaon.json)
पेज:  /sahitya/<कवि>/ · /sahitya/<कवि>/<रचना>/ (+ k/N/) · /vishay/ · /samaj/
जुड़ाव हाथ से नहीं: कवि ⇄ रचना ⇄ वीडियो ⇄ विषय ⇄ माँ ⇄ कोश ⇄ शाखा ⇄ गाँव, सब यहीं डेटा से.
पाठ का एक अक्षर नहीं बदलता: jaanch() हर पंक्ति को पेज में उसी क्रम में ढूँढती है; न मिले तो build रुकता है. नियम: PLAN.md v70, data/sangrah/README.md"""
import functools, html, json, re, shutil, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import band, chitra, gaon_pej, gujarat, kag, kavi_kosh, kosh, paath as kpaath, parche, purani, purkhe, saral, shodh, suno, ui
import jankari, jod, khula, sandarbh
from gujarati import nagari

e = html.escape
SADI = {15: "15वीं सदी", 16: "16वीं सदी", 17: "17वीं सदी", 18: "18वीं सदी", 19: "19वीं सदी", 20: "20वीं सदी"}
SHELF = ["veli", "veer-satsai", "pandav-yashendu-chandrika", "nagdaman", "rajiya-ra-duha", "mehai-mahima", "hala-jhala", "raghuvar-jas-prakas", "virud-chhihattari",
         "draupadi-vinay", "chetavani-ra-chungatya", "durga-bahattari", "mrigaya-mrigendra", "salgirah-shatak", "gogade-rupak"]
PEHLE = ("isardas-ji", "kesari-singh-ji")  # इनके पेज पहले से हैं (sahitya.py); यहाँ से सिर्फ़ नई रचनाएँ और जुड़ाव जाते हैं
ULTA = {"काका": "भतीजे", "भतीजे": "काका", "छोटे भाई": "बड़े भाई", "बड़े भाई": "छोटे भाई", "पिता": "बेटी", "बेटी": "पिता", "गुरु": "शिष्य", "शिष्य": "गुरु",
        "आठवीं पीढ़ी के वंशज": "पूर्वज", "आठ पीढ़ी पहले के पूर्वज": "वंशज"}
# विषय-चिह्न, जो parche.py में नहीं
_ak = lambda c: f'<text x="12" y="19" text-anchor="middle" font-size="22" font-weight="600" fill="currentColor" stroke="none">{c}</text>'
IK = {"sword": '<path d="M19.500 3.500 9 14M19.500 3.500l-1 4.500L10.500 16M19.500 3.500 15 4.500 7.500 13M5.500 12l6.500 6.500M8.500 15.500 4 20"/>',
      "flag": '<path d="M6 21V3.500M6 4c3-1.500 5 1.500 8 .5 1.700-.6 3-1 4.500-.5v8c-1.500-.5-2.800-.1-4.500.5-3 1-5-2-8-.5"/>',
      "shield": '<path d="M12 3c2.500 1.500 5 2.200 7.500 2.200 0 7-2.200 12-7.500 15.300C6.700 17.200 4.500 12.200 4.500 5.200 7 5.200 9.500 4.500 12 3zM12 7v9M8.800 8c0 4.200 6.400 4.200 6.400 0"/>',
      "pen": '<path d="M4 20l1.200-4.500L16.500 4.200a2 2 0 0 1 2.800 0l.5.500a2 2 0 0 1 0 2.800L8.500 18.800zM14.500 6.200l3.300 3.300"/>',
      "heart": '<path d="M12 20C6 15.500 3.500 12.500 3.500 9a4.300 4.300 0 0 1 8.500-1.200A4.300 4.300 0 0 1 20.500 9c0 3.500-2.500 6.500-8.500 11z"/>',
      "user": '<circle cx="12" cy="8" r="4"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/>',
      "books": '<path d="M4 4h4v16H4zM8 6h4v14H8zM13 6.500l3.800-1 3.700 14-3.800 1z"/>',
      "group": '<circle cx="12" cy="8" r="3"/><circle cx="5" cy="10" r="2.200"/><circle cx="19" cy="10" r="2.200"/><path d="M6.500 20c.3-4 2.500-6 5.500-6s5.200 2 5.500 6M1.800 18c.2-2.600 1.500-4 3.700-4M22.200 18c-.2-2.600-1.500-4-3.700-4"/>',
      "mala": '<circle cx="12" cy="9.500" r="6.500" stroke-dasharray="1.500 2.600"/><path d="M12 16v2.500m0 0-2 3m2-3 2 3"/>',
      "note": '<path d="M9 18V6l10-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="16.500" cy="16" r="2.500"/>',
      "foto": '<path d="M3.500 6h17v12.500h-17zM4 16.500l4.500-4.500 4 4 3-3 4.500 4"/><circle cx="15.500" cy="9.700" r="1.300"/>',
      "gaon": '<path d="M3 20h18M4.500 20v-7M10.500 20v-7M3 13l4.500-6 4.500 6zM13.500 20v-6M19.500 20v-6M12.500 14l4-5.500 4 5.500zM7.500 20v-3.500"/>',
      "aag": '<path d="M12 21c-4 0-6.500-2.700-6.500-6.200 0-3.300 2.200-4.800 3.200-7.300.5 1.500 1 2.300 2 2.800C10.500 7 11 4.500 13.500 3c0 3.500 5 6 5 11.500 0 3.800-2.500 6.500-6.500 6.500zM12 21c-1.700 0-2.800-1.200-2.800-2.800 0-1.700 1.600-2.500 2.800-4.200 1.200 1.700 2.800 2.500 2.800 4.200 0 1.600-1.100 2.800-2.800 2.800z"/>',
      "bansuri": '<path d="M3 18.500 18.500 3l2.500 2.500L5.500 21zM8.500 14.500l1 1M11 12l1 1M13.500 9.500l1 1M16 7l1 1M5.500 16l2.500 2.500"/><path d="M19 13c1.500 1 2 2.500 1.500 4.500-2 .3-3.300-.5-4-2"/>',
      "dhanush": '<path d="M5 19C5 10 10 5 19 5M5 19 19 5M8 5h11v11M4 13c4 .5 6.500 3 7 7"/>',
      "gada": '<circle cx="16.500" cy="7.500" r="4.700"/><path d="M13 11 4.500 19.500M3.500 18.500l2 2M20 4l1.300-1.300M13.700 5.500c1.500 2.500 3 4 5.200 5"/>',
      "modak": '<path d="M12 4c.5 3 8 6.500 8 11.500 0 3-3.500 4.500-8 4.500s-8-1.500-8-4.500C4 10.500 11.500 7 12 4zM12 8v12M9.500 9.500C8 12.500 7.500 16 8 19.500M14.500 9.500c1.500 3 2 6.500 1.500 10"/>',
      "veena": '<circle cx="7.500" cy="16.500" r="4.700"/><circle cx="17.800" cy="7" r="2.600"/><path d="M10.200 12.600 15.500 8.200M11.500 14.300l4.700-5.200M19.600 5.200 21.500 3M20.500 2.500l1.500 1.500M5.500 17.500l3.500-3"/>',
      "bhala": '<path d="M4 20 15 9M15 9l-1-3.500L21 3l-2.500 7zM13 14l-3-3M10.500 16.500l-3-3"/>',
      "mukut": '<path d="M4 18.500 3 8l5 4 4-7.500L16 12l5-4-1 10.500zM4 21h16M12 15.500h.01M8 16h.01M16 16h.01"/>',
      "katar": '<path d="M12 21 8.500 11h7zM12 11v7M8 11V3.500M16 11V3.500M8 5h8M8 8h8M6.500 11h11"/>',
      "suraj": '<path d="M3 18.500h18M6 18.500a6 6 0 0 1 12 0M12 9V5.500M5.600 12.100 3.500 10M18.400 12.100 20.500 10M8.700 9.700 7.500 7M15.300 9.700 16.500 7M7 21.500h10"/>',
      "padak": '<circle cx="12" cy="15.500" r="5"/><path d="M9 11 5.500 3h4L12 9l2.500-6h4L15 11M12 13l.8 1.600 1.700.2-1.200 1.200.3 1.700-1.600-.8-1.600.8.3-1.700-1.200-1.200 1.700-.2z"/>',
      "rath": '<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="2.200"/><path d="M12 9.800V3.500M12 14.200v6.300M9.800 12H3.500M14.200 12h6.300M10.500 10.500 6 6M13.500 13.500 18 18M13.500 10.500 18 6M10.500 13.500 6 18"/>',
      "tula": '<path d="M12 4v16M8 20h8M4 7h16M6.500 7l-3 6.500h6zM17.500 7l-3 6.500h6zM3.500 13.500c.3 2 1.500 3 3 3s2.700-1 3-3M14.500 13.500c.3 2 1.500 3 3 3s2.700-1 3-3"/>',
      "patti": '<path d="M5 19C4 11 9 4.500 20 4c.5 10-5.500 16-13 14.500M4 21c2-5.500 5.500-9 10.500-11.500M9 14.500V10M12.500 11.700h4"/>',
      "dhol": '<path d="M6 6.500C3.800 8 3.800 16 6 17.500h12c2.200-1.500 2.200-9.500 0-11zM6 6.500c2.200 1.500 2.200 9.500 0 11M18 6.500c-2.200 1.500-2.200 9.500 0 11M7.600 8 12 17.500 16.400 8M7.600 16 12 6.500l4.400 9.500"/>',
      "hansi": '<circle cx="12" cy="12" r="8.500"/><path d="M8 10.200c.5-.9 1.700-.9 2.200 0M13.800 10.200c.5-.9 1.700-.9 2.200 0M7.500 13.500c.6 2.500 2.300 4 4.500 4s3.900-1.500 4.500-4z"/>',
      "ga": _ak("ગ"), "la": _ak("ळ")}
import kavi_rup as KR, jhalak
IMAP = {"snake": "saanp"}
NBX = re.compile(r"(\S{0,16}\s?[॥।|]{1,2}\s*[०-९\d]+\s*[॥।|]{0,2})$")  # "॥४॥" अपने आख़िरी शब्द के साथ रहे

ARTH = {}  # (कवि, रचना) → [[खंड, टुकड़ा, खंड-डेटा]] (tools/sangrah-nikalo/arth_lao.py)
KV, RC, VS, LOC, TAG, VID = {}, {}, {}, {}, {}, {}  # कवि · रचना · विषय · charans.org पता → हमारा पता · विषय-टैग · वीडियो → रचना
KRC = defaultdict(list)                              # कवि → रचनाएँ
SH, GN, GKI = [], {}, {}                              # शाखाएँ · गाँव-निर्देशिका · कवि → उसकी पंक्ति
_nk = lambda s: unicodedata.normalize("NFC", s)      # ड़/ढ़ दो तरह से लिखे होते हैं (एक अक्षर या दो); मिलान से पहले एक जैसे
RX, MAA, ENT, TUK, OG = [], {}, [], {}, {}                   # {माँ-slug: नाम} · सर्व-खोज · कवि-पेज के जुड़ाव · {पता: शेयर-चित्र}
SARAL = set()  # जिन रचनाओं के सरल अर्थ हमने लिखे (tools/saral.py)
ARTHK = {}  # किसका लिखा अर्थ (data/sangrah/arth/_arthkar.json)
PUR, IMG = Path("."), (lambda s: None)
VSTRIP = ""


def _j(ROOT, p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def base(r): return f"/sahitya/{r['कवि']}/{r['id']}/"
def kbase(k): return f"/sahitya/{k}/"
GEET = {}
def geet_u(n): return f"/sahitya/anek-kavi/dingal-geet/k/{GEET[n][0]}/"
def log(): return [k for k in KV.values() if not k.get("संकलन")]  # सचमुच के कवि ("अलग-अलग कवि" जैसे संकलन के बिना)
def mkavi(m):
    """v82: संकलन के भाग का अपना कवि; कवि कोश में हों तो वहीं खुलता है"""
    o = next((o for o in kavi_kosh.L if o["n"] == m.get("kn")), None)
    if m.get("kn_aur"):  # v209: कई कवियों ने मिलकर कही रचना; हर नाम अपने कवि से जुड़े
        N = [x.strip() for x in m["कवि"].split(",")]; KN = [m["kn"]] + m["kn_aur"]; assert len(N) == len(KN), m["कवि"]
        return '<p class="kvn">कवि: ' + ", ".join(f'<a href="{kavi_kosh.spata(next(o for o in kavi_kosh.L if o["n"] == k))}">{e(x)}</a>' for x, k in zip(N, KN)) + "</p>"
    return "" if not m.get("कवि") else f'<p class="kvn">कवि: ' + (f'<a href="{kavi_kosh.spata(o)}">{e(m["कवि"])}</a>' if o else e(m["कवि"])) + "</p>"
def kn_rachna(n):
    """v88: कवि कोश का नंबर → उनकी रचनाएँ [(पता, नाम)]; डिंगळ गीत "गीत" से पहले से जुड़े हैं"""
    return [(murl(r, i), m["t"] if len(r["खंड"]) > 1 else r["शीर्षक"]) for r in RC.values() for i, m in enumerate(r["खंड"], 1) if n in [m.get("kn"), *m.get("kn_aur", [])] and not m.get("गीत")]
def lekh_wapas(p):
    """v88: ज्ञान-कोश की पोस्ट → वे मूल रचनाएँ, जिनके "लेख" में यह पोस्ट है"""
    return sorted((r for r in RC.values() if p in r.get("लेख", [])), key=lambda r: r["क्रम"])
def murl(r, i): return base(r) + (f"k/{i}/" if len(r["खंड"]) > 1 else "")


def load(ROOT):
    if KV: return
    for k in _j(ROOT, "data/sangrah/kavi.json")["कवि"]: KV[k["id"]] = k
    for f in sorted((ROOT / "data/sangrah/rachna").glob("*/*.json")):
        r = json.loads(f.read_text(encoding="utf-8")); RC[r["कवि"], r["id"]] = r
    for r in sorted(RC.values(), key=lambda r: r["क्रम"]): KRC[r["कवि"]].append(r)
    GEET.update({m["गीत"]: (i, m["t"]) for i, m in enumerate(RC["anek-kavi", "dingal-geet"]["खंड"], 1)})  # v82: गीत का पक्का नंबर (पुस्तक का क्रम) → भाग
    for r in RC.values():
        for i, (u, _) in enumerate(r["स्रोत"], 1): LOC.setdefault(u.replace(kosh.SRC, ""), murl(r, i) if len(r["स्रोत"]) > 1 else base(r))
    for f in (ROOT / "data/sangrah/arth").glob("*/*.json"): ARTH[f.parent.name, f.stem] = json.loads(f.read_text(encoding="utf-8"))["p"]
    for k in RC:  # v96: सरल अर्थ और कठिन शब्द, हमारे शब्दों में (docs/arth-niyam.md)
        if L := saral.padho(*k): SARAL.add(k); ARTH[k] = ARTH.get(k, []) + L
        if RC[k].get("लिपि"): ARTH[k].sort(key=lambda x: (x[0], x[1], "taspn".index(x[2]["sr"])))  # v178: टीका, हिंदी, शब्द, प्रसंग, नोट
    ARTHK.update({tuple(x.split("/")): v for x, v in _j(ROOT, "data/sangrah/arth/_arthkar.json")["किसका"].items()})  # v73: अर्थ, टिप्पणी, भूमिका, चित्र
    kosh.load(ROOT); kosh.LOC = LOC; kpaath.load(ROOT, LOC)  # बाकी हर रचना का अपना पेज /kosh/r/<पोस्ट>/
    J = _j(ROOT, "data/sangrah/vishay.json"); VS["समूह"] = J["समूह"]
    for v in J["विषय"]: VS[v["id"]] = v
    TAG.update({u: (t.split(), l, m) for u, (t, l, m) in _j(ROOT, "data/kosh/vishay-tag.json")["रचना"].items()})
    for i, t in _j(ROOT, "data/kosh/vishay-jodo.json")["रचना"].items():  # v127: जो बिना विषय के रह गई थीं
        r = kpaath.ROW.get(int(i))
        if r: u = r["u"].replace(kosh.SRC, ""); x = TAG.get(u, ([], 0, 0)); TAG[u] = (list(dict.fromkeys(x[0] + t.split())), *x[1:])
    kosh.ARTH.update(int(f.stem) for f in (ROOT / "data/kosh/bhav").glob("*.txt"))
    SH.extend(_j(ROOT, "data/sangrah/shakha.json")["शाखा"]); purkhe.load(ROOT); GN.update(_j(ROOT, "data/kosh/gaon.json"))
    GN["जिले"] = [[_nk(j[0]), _nk(j[1]), *j[2:]] for j in GN["जिले"]]; GN["गाँव"] = [["" if x == "—" else _nk(x) for x in g] for g in GN["गाँव"]]  # [नाम, तहसील, जिला, शाखा, जानकारी?, लिंक?]
    gx = defaultdict(list)
    for i, g in enumerate(GN["गाँव"]): gx[g[0], g[2]].append(i)
    for k in KV.values():  # कवि का गाँव निर्देशिका की ठीक किस पंक्ति में है: "सूची" लिखी हो तो वही, नहीं तो नाम और जिला मिलने पर
        if k.get("सूची"):
            GKI[k["id"]] = [i for i, g in enumerate(GN["गाँव"]) if g[:3] == [_nk(x) for x in k["सूची"]]]
            assert len(GKI[k["id"]]) == 1, f'गाँव-निर्देशिका में नहीं मिला: {k["id"]} {k["सूची"]}'
        elif k.get("गाँव"): GKI[k["id"]] = gx.get((_nk(re.split(r"[,(]", k["गाँव"])[0].strip()), _nk(k.get("जिला", ""))), [])
    for x, L in _j(ROOT, "data/sangrah/video.json")["वीडियो"].items():
        r = RC[tuple(x.split("/"))]; L = [v for v in L if v not in band.BAND]; r["वीडियो"] = L[:]
        for v in L: VID[v] = r
    for r in kosh.load(ROOT)["rows"]:  # कोश की पोस्ट में लगे वीडियो
        lo = LOC.get(r["u"].replace(kosh.SRC, ""), "").strip("/").split("/")
        x = RC.get(tuple(lo[1:3])) if len(lo) >= 3 else None
        for v in r["yt"] if x else []:
            if v not in x.setdefault("वीडियो", []): x["वीडियो"].append(v)
            VID.setdefault(v, x)
    RX.extend((re.compile(_n(r), re.I), k) for r, k in _j(ROOT, "data/sangrah/rachnakar.json")["रचनाकार"])


_n = lambda s: unicodedata.normalize("NFC", s)
@functools.lru_cache(None)
def rachnakar(nm):
    """वीडियो का रचनाकार → उस कवि का पेज (सिर्फ़ पक्की पहचान पर), नहीं तो "" """
    k = next((k for r, k in RX if r.search(_n(nm))), "") if nm else ""
    return kosh.LINK.get(k) or (kbase(k) if k else "")


# ---------- छोटे टुकड़े ----------
def ring(k, cls=""):
    p = parche.P.get(IMAP.get(k, k)) or IK.get(k) or parche.P["flower"]
    return f'<span class="prg {cls}"><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></span>'
def ikon(k): return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{IK[k]}</svg>'
def aksh(n): return re.sub(r"^(महात्मा|महाकवि|ठाकुर|कविराजा|भक्तिमति|जनकवि|स्वामी|कवि|राजा)\s+", "", n)[0]


def kavi_dict(nm):
    """कोश का नाम → कवि (पुराने कवियों का पूरा परिचय, बाकी का सिर्फ़ नाम)"""
    i = kosh.LINK.get(nm, "").strip("/").split("/"); return KV.get(i[-1]) if i[0] == "sahitya" and i[-1] in KV else dict(id="-", नाम=nm, चेहरा=next((s[2] for s in suno.AAWAZ if s[3] == nm and s[2]), None))


def chinh(i):
    """कवि का सुनहरा चिह्न: उनकी रचनाओं का सबसे बड़ा विषय; कुछ न हो तो कलम"""
    c = Counter(v for r in KRC.get(i, []) for v in r["विषय"] if v in VS)
    if not c: return ""
    k = VS[c.most_common(1)[0][0]]["चिह्न"]; p = parche.P.get(IMAP.get(k, k)) or IK.get(k); return f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>' if p else ""
def chehra(k, cls="sp"):
    """कवि का गोल चेहरा: पुरानी तस्वीर, नहीं तो अक्षर"""
    f = k.get("फ़ोटो", "")
    if k.get("चेहरा") and not f: return chitra.kata(tuple(k["चेहरा"]), cls)  # उनके अपने चैनल का थंबनेल
    if f and (PUR / f"{f}-chehra.webp").exists():
        return f'<img class="{cls}" src="/img/purani/{f}-chehra.webp" alt="{e(k["नाम"])}" width="240" height="240" loading="lazy" decoding="async">'
    u = IMG(f"sant/{k['id']}")
    return f'<img class="{cls}" src="{u}" alt="{e(k["नाम"])}" loading="lazy">' if u else KR.tamga(chinh(k["id"]), cls)


def cov(r, cls="cov"):
    t = r["शीर्षक"]; w = max(map(len, re.split(r"[\s-]+", t)))  # सबसे लंबा शब्द लाल रेखाओं के अंदर आए
    return f'<span class="{cls} cf{" lng" if len(t) > 15 or w > 9 else ""}{" xl" if w > 11 else ""}"><span>{e(t)}</span></span>'
def ginti(r):
    n, k = r["छंद"], len(r["खंड"])
    return (f"{k} {'रचनाएँ' if r.get('लिपि') else 'भाग'} · " if k > 1 else "") + (f"{n} अनुच्छेद" if r.get("गद्य") else f"{n} {'खंड' if r.get('लिपि') else 'छंद'}" if n > 3 else f"{r['पंक्तियाँ']} पंक्तियाँ")
def samay(r):
    m = max(1, round(sum(len(l.split()) for k in r["खंड"] for x in k["p"] for l in x.get("l", [])) / 160) if r.get("गद्य") else round(r["पंक्तियाँ"] / 14)); return f"{m} मिनट" if m < 90 else f"{round(m / 60)} घंटे"
def kal(k): return k["काल"].split(" (")[0]
def kitab(p):
    """v77: छपी पुस्तक से पढ़ा हुआ पाठ — कौन-सी पुस्तक, किसकी. बाहर का लिंक नहीं"""
    return f' यह पाठ इस पुस्तक से पढ़कर लिखा है: “{e(p["नाम"])}”' + (f', संपादक {e(p["संपादक"])}' if p.get("संपादक") else "") + f'; {e(", ".join(x for x in (p.get("प्रकाशक"), p["साल"]) if x))}.' + (f' {e(p["नोट"])}' if p.get("नोट") else "")
# v81 (विक्रम जी, 26-12-2026): मूल रचना का कोई छंद नहीं रुकता; साथ में यह संदर्भ. डेटा: रचना या कवि में "मूल_विचार": true (रचना की बात कवि से ऊपर)
MOOL = "यह कवि की मूल रचना है। इसमें कही बातें कवि के अपने मूल विचार हैं, उनके अपने ज़माने के। यहाँ यह सिर्फ़ साहित्य को पहुँचाने के लिए है।"
def abhar(r):
    """v92 (विक्रम जी, 27-12-2026): आज के या हाल के लेखक की रचना पर आभार, और कोई बात हो तो सीधे विक्रम जी को फ़ोन"""
    if not r.get("आभार"): return ""
    t = e(r["आभार"]).replace("kagsahitya.org", '<a href="https://kagsahitya.org/" target="_blank" rel="noopener">kagsahitya.org</a>')
    return (f'<div class="box kgab"><p><b>आभार:</b> {t}</p><p>यह साइट निःशुल्क है। इस रचना के बारे में लेखक का परिवार या कोई भी कुछ कहना चाहे, तो सीधे विक्रम चारण को फ़ोन करें: <a href="tel:+919509553600">9509553600</a></p></div>')
def mool(r): return bool(r.get("मूल_विचार", KV[r["कवि"]].get("मूल_विचार")))  # भगवान या संत की सीधी वंदना पर false
def shrey(r):
    """v96 (विक्रम जी): किसकी मेहनत है, वह सबसे ऊपर: मूल कवि, अर्थ लिखने वाले, पुस्तक और संपादक, भेजने वाले"""
    y = r["कवि"], r["id"]; p = r.get("पुस्तक") or {}; L = [("मूल कवि", KV[r["कवि"]]["नाम"])] if r["कवि"] != "anek-kavi" else []
    a = r.get("अर्थकार") or ARTHK.get(y, ""); n = sum(j != -1 and bool(set(b) & {"x", "l"}) and "sr" not in b for _, j, b in ARTH.get(y, []))
    if a: L.append(("अर्थ और टिप्पणी", a))
    elif n > 2 and not p: L.append(("अर्थ और टिप्पणी", "लिखने वाले का नाम स्रोत में नहीं मिला। आपको पता हो तो 9509553600 पर बताएँ, नाम जोड़ेंगे।"))
    if y in SARAL: L.append(("कठिन शब्द" if r.get("छपा_भावार्थ") and a else "सरल भावार्थ", (r["अर्थ_आधार"] + " के छपे अर्थ को पढ़कर, " if r.get("अर्थ_आधार") else "") + "इस साइट के लिए तैयार"))
    if p: L.append(("पुस्तक", f'{p["नाम"]}, {p["साल"]}')); L += [("संपादक", p["संपादक"])] if p.get("संपादक") else []
    if r.get("श्रेय"): L.append(("पाठ", r["श्रेय"]))
    elif r.get("भेजा"): L.append(("भेजने वाले", ", ".join(r["भेजा"][:2])))
    return '<dl class="box shry">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in L) + "<div><dt>उद्देश्य</dt><dd>मूल रचना ऊपर लिखे कवि और विद्वानों की मेहनत है, उन्हीं का श्रेय है। यहाँ ज्ञान संवर्धन के लिए दी गई है।</dd></div></dl>" if len(L) > 1 else ""
def parichay(r, srot=""):
    """v202 (विक्रम जी): ऊपर सिर्फ़ कवि का नाम; परिचय, श्रेय, "कहाँ से" और संदर्भ सब पाठ के नीचे इस डिब्बे में. → (डिब्बा, लंबी रचना में सीधे किसी छंद पर जाने के बटन)"""
    P = "".join(f"<p>{e(x)}</p>" for x in r.get("परिचय", [])) + (f'<p class="mv">{MOOL}</p>' if mool(r) else "")
    J = "".join(f'<a class="chip" href="#c{n}">{n}</a>' for n in range(1, r["छंद"], 50)) if r.get("पुस्तक") and r["छंद"] > 150 and len(r["खंड"]) == 1 else ""
    return KR.dibba("अन्य जानकारी: परिचय, श्रेय और संदर्भ", (f'<div class="kprc">{P}</div>' if P else "") + sandarbh.pankti(r) + shrey(r) + sandarbh.dibba(r, KV[r["कवि"]]["नाम"] if r["कवि"] != "anek-kavi" else r["खंड"][0].get("कवि", "") if len(r["खंड"]) == 1 else "अनेक कवि", base(r)) + srot), f'<details class="kdx chjd noprint"><summary>सीधे किसी छंद पर</summary><nav class="rtoc chj" aria-label="सीधे इस छंद पर">{J}</nav></details>' if J else ""


def card(r, kavi=True):
    k = KV[r["कवि"]]
    return (f'<a class="book" href="{base(r)}">{cov(r)}<span class="bx"><b>{e(r["शीर्षक"])}</b>' + (f'<small>{e(r["उपशीर्षक"])}</small>' if r.get("उपशीर्षक") else "")
            + (f'<small class="by">{e(k["नाम"])}</small>' if kavi else "") + f'<small>{e(r["विधा"])} · {ginti(r)}{" · वीडियो" if r.get("वीडियो") else ""}</small></span></a>')
def cards(L, first=5, kavi=True):
    return f'<div class="books">{"".join(card(r, kavi) for r in L[:first])}</div>' + (f'<details class="kdx kdb"><summary>और {len(L) - first} देखें</summary><div class="books">{"".join(card(r, kavi) for r in L[first:])}</div></details>' if len(L) > first else "")
def hb(r): return f'<a class="hb" href="{base(r)}">{cov(r)}<b>{e(r["शीर्षक"])}</b><small>{e(KV[r["कवि"]]["छोटा"])}</small></a>'
def kgol(k, x=None): return f'<a class="kvg" href="{kbase(k["id"])}">{chehra(k)}<b>{e(k["छोटा"])}</b><small>{e(x if x is not None else kal(k))}</small></a>'
def krow(k, x): return f'<a class="card srow rst" href="{kbase(k["id"])}">{chehra(k, "sp xs")}<span class="ax"><b>{e(k["नाम"])}</b><small>{e(x)}</small></span><i class="cv">›</i></a>'
def vchip(v, n=None): return f'<a class="chip" href="/vishay/{v}/">{e(VS[v]["नाम"])}' + (f' <small>{n}</small>' if n else "") + '</a>'
def mchip(sl, n=None): return f'<a class="chip" href="/mata/{sl}/">{ui.ic("temple")} {e(MAA[sl])}' + (f' <small>{n}</small>' if n else "") + '</a>'

KRAM = lambda: sorted(RC.values(), key=lambda r: r["क्रम"])
def vrachna(v): return [r for r in KRAM() if v in r["विषय"]]
def maa_rachna(sl): return [r for r in KRAM() if sl in r["माँ"]]
def nahi(r): return not LOC[r["u"].replace(kosh.SRC, "")].startswith("/sahitya/")  # कोश की वह रचना, जिसका पेज /kosh/r/ में है (पुराने कवि के अपने पेज पर नहीं)
def tags(r): return TAG.get(r["u"].replace(kosh.SRC, ""), ([], 0, 0))[0]
def maa_of(r): return [sl for sl in kosh.maa_of(r) if sl in MAA]


def arth_paath(r, i):
    """रचना के भाग i के नीचे लिखे अर्थ का सादा पाठ (नाम और खोज के लिए)"""
    return [kpaath.sada(t) for k, _, b in ARTH.get((r["कवि"], r["id"]), []) if k == i - 1 for t in ([b["x"]] if "x" in b else b.get("l", []))]


def maa_box(sl):
    """माँ के पेज पर: पुराने कवियों की स्तुतियाँ, पूरे पाठ के साथ; v127: ज्ञान-कोश की इसी माँ की रचनाएँ भी"""
    L = maa_rachna(sl); Q = [r for r in kosh.load(None)["rows"] if sl in kosh.maa_of(r) and nahi(r)]; Q.sort(key=lambda r: (r["id"] not in kosh.ARTH, kosh.VORDER.index(r["v"]) if r["v"] in kosh.VORDER else 99))
    return (f'<h2 class="sec" id="purane">पुराने कवियों की स्तुतियाँ <small class="cnt">{len(L)}</small></h2>{cards(L, 4)}' if L else "") + kosh.hissa(Q, "ज्ञान-कोश से: गीत, छंद और लेख", 5)


def kavi_x(n, rs):
    """कोश के कवि-पेज के ऊपर: इनकी रचनाएँ किन विषयों पर"""
    c = Counter(v for r in rs for v in tags(r))
    return f'<div class="chips wrapc vjd">{"".join(vchip(v, m) for v, m in c.most_common(10))}</div>' if len(c) > 1 else ""


# ---------- पाठ ----------
def lp(r, l): return nagari(l) if r.get("लिपि") else l  # v178: गुजराती रचना का देवनागरी रूप (जोड़, खोज और सूची में)
def paath(kh, pg, nichod=(), adha=False, sk=(), gu=False):
    """एक भाग का पाठ → HTML; pg में जाँच के लिए क्रमवार पंक्तियाँ. nichod: [(किस टुकड़े के बाद, खंड)] — अर्थ, टिप्पणी, चित्र (v73).
    लौटाता है: (भूमिका का html, उसके अक्षर), पाठ का html, अर्थ की गिनती"""
    h, n = [], 0; N = defaultdict(list); R = kpaath.Rup(pre="t")
    for j, b in nichod: N[j].append(b)
    nb_ = lambda l: NBX.sub(lambda m: f"""<span class="nb">{m[1]}</span>""", e(l))
    def ln(l, al=""):
        a, z, b = l.partition(", ")  # v77: दोहे की पंक्ति छोटे फ़ोन पर टूटे तो बीच के विराम पर ही टूटे
        return f'<div class="ln"{al}><span class="adhp">{e(a)},</span> <span class="adhp">{nb_(b)}</span></div>' if adha and z and ", " not in b and len(l) < 90 else f'<div class="ln"{al}>{nb_(l)}</div>'
    def tip(b, chhand, dohra=False):
        """टुकड़े के नीचे की बात: छंद के बाद का गद्य अर्थ है; शीर्षक, सूची, तालिका, चित्र अपने रूप में"""
        P = list(kpaath.panktiyan([b])); pg.extend(("a", x) for x in P)
        if gu and b.get("sr") in ("t", "s"): pg.append(("a", nagari(b["x"]))); l_, x_ = b["x"].split(": ", 1); return "".join(f'<p class="mtl sr-{"p" if b["sr"] == "t" else "s"} {c}"{g}><b>{e(l_)}:</b> {e(f(x_))}</p>' for c, g, f in (("gu", ' lang="gu"', str), ("dvn", "", nagari)))
        if gu and not dohra and any("\u0a80" <= z <= "\u0aff" for x in P for z in x):  # v179: नोट के भीतर का गुजराती शब्द भी चुनी हुई लिपि में
            del pg[-len(P):]; na0 = R.arth; o = tip(b, chhand, True); pg.extend(("a", nagari(x)) for x in P); R.arth = min(R.arth, na0 + 1); return f'<div class="gu">{o}</div><div class="dvn ntd">{nagari(o)}</div>'
        if "sr" in b:  # v96: भावार्थ, कठिन शब्द, विचार — तीनों अलग पहचान के साथ
            l_, x_ = b["x"].split(": ", 1); R.arth += b["sr"] == "a"; return f'<p class="mtl sr-{b["sr"]}"><b>{e(l_)}:</b> {e(x_)}</p>'
        if chhand and ("x" in b and "h" not in b and "i" not in b or "l" in b) and not b.get("q"):
            L = [b["x"]] if "x" in b else b["l"]; S = [kpaath.sada(x) for x in L]
            if len(S) == 1 and re.fullmatch(r"[\W\d_०-९]{1,9}", S[0].strip()): return f'<p class="pg">{L[0]}</p>'
            if adha and "x" in b and "c" not in b or max(map(len, S)) > 60 or any(kpaath.ARTH.match(x) for x in S): R.arth += 1; return "".join(f'<p class="mtl">{kpaath.link(kpaath.surakshit(x))}</p>' for x in L)
        return R.ek(b)
    bhum = "".join(tip(b, False) for b in N.get(-1, [])); nb = sum(len(x) for b in N.get(-1, []) for x in kpaath.panktiyan([b]))
    for j, x in enumerate(kh["p"]):
        if "s" in x: pg.append(("m", x["s"])); h.append(f'<h4 class="gh">{e(x["s"])}</h4>')
        elif "tb" in x:
            for row in x["tb"]: pg += [("m", c) for c in row]
            h.append('<div class="gtb"><table>' + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in row) + "</tr>" for row in x["tb"]) + "</table></div>")
        else:
            n += 1; pg += [("m", l) for l in x["l"]]
            if gu:  # v178: वही पंक्तियाँ दोनों लिपियों में; कौन-सी दिखे, पढ़ने वाला चुने (ui.lipi)
                D_ = [nagari(l) for l in x["l"]]; pg += [("m", l) for l in D_]
                h.append(f'<div class="gc{" gd" if max(map(len, x["l"])) > 120 else ""}" id="c{n}"><span class="kga">{e(x["n"])}</span><div class="gu" lang="gu">{"".join(map(ln, x["l"]))}</div><div class="dvn">{"".join(map(ln, D_))}</div><a class="gn" href="#c{n}" data-sh="sheet" aria-label="यह छंद भेजें"></a></div>'); h += [tip(b, True) for b in N.get(j, [])]; continue
            h.append(f'<div class="gc{" gd" if max(map(len, x["l"])) > 120 else ""}" id="c{n}">{"".join(ln(l, f' data-al="{n}-{z}"' if f"{n}-{z}" in sk else "") for z, l in enumerate(x["l"]))}<a class="gn" href="#c{n}" data-sh="sheet" aria-label="यह छंद भेजें"></a></div>')
        h += [tip(b, "s" not in x) for b in N.get(j, [])]
    return (bhum, nb), "".join(h) if gu else kpaath.sirf_arth("".join(h), True), R.arth


def seedha(m):
    """v178: गीत से पहले लंबा गद्य हो तो सीधे गीत पर जाने का रास्ता"""
    c = [x["n"] or "" for x in m["p"] if "l" in x and "n" in x]; j = max((i + 1 for i, n in enumerate(c) if n.startswith(("भाव", "भूमिका", "टिप्पणी"))), default=0) if m.get("pid") else 0; j = 0 if j >= len(c) else j
    return f'<p class="sdh noprint"><a class="chip" href="#c{j + 1}">सीधे गीत पर ↓</a></p>' if j > 2 and not m.get("गद्य") else ""


def build(ROOT, OUT, page, JAI, FOOT, img, SITE, maa, vcard, vpatti):
    """सारे नए पेज बनाता है; पते लौटाता है. maa = {slug: नाम}; vcard(vid) → वीडियो का कार्ड; vpatti(पता) → उस कवि की गाई गई रचनाओं की पट्टी"""
    global PUR, IMG, VSTRIP
    PUR, IMG = ROOT / "assets/purani", img
    MAA.update(maa); load(ROOT); KR.load(ROOT); urls, JA = [], []
    (OUT / "img/purani").mkdir(parents=True, exist_ok=True)
    for f in PUR.glob("*.webp"): shutil.copy(f, OUT / "img/purani" / f.name)
    purkhe.dhaancha(ROOT, __import__("sys").modules[__name__])
    K = kosh.load(ROOT)["rows"]; kosh.KAVI_X = lambda n, rs: (jhalak.patte([(f"k/{r['id']}", r["t"], kpaath.pata(r["id"]), "") for r in sorted(rs, key=lambda r: not jhalak.ab(f"k/{r['id']}")[1])][:12] if len(rs) > 1 else [], "एक झलक") + kavi_x(n, rs) + kavi_kosh.saathi(kosh.LINK[n]), vpatti(kosh.LINK[n]) + purani.patti(kosh.LINK[n]))

    kosh.CHEHRA = kosh_chehra
    jod.sab([*((LOC[r["u"].replace(kosh.SRC, "")], r["t"], r["p"], r["v"], "\n".join([r["t"], *kpaath.panktiyan(P), kpaath.bhav_shabd(ROOT, r["id"])]), [[kpaath.sada(x) for l in b["l"] for x in [l]] for b in P if "l" in b for b in kpaath.dohe_(b)], kosh.LINK.get(r["p"], ""))
               for r in K if r["id"] in kpaath.HAI and nahi(r) for P in [kpaath.khand(ROOT, r["id"])["p"]]),
             *((murl(r, i), m["t"] if len(r["खंड"]) > 1 else r["शीर्षक"], KV[r["कवि"]]["छोटा"], r["विधा"], "\n".join([r["शीर्षक"], *(lp(r, l) for x in m["p"] for l in x.get("l", [])), *arth_paath(r, i)]), [[lp(r, l) for l in x["l"]] for x in m["p"] if "l" in x], kbase(r["कवि"])) for r in KRAM() for i, m in enumerate(r["खंड"], 1))])  # v127

    def put(path, title, desc, inner, back, h1, sub="", ld=None):
        body = (f'<header class="top"><a class="back" href="{back}" aria-label="पीछे">‹</a><div class="tt">{JAI}<h1>{e(h1)}</h1>' + (f'<div class="hsub">{e(sub)}</div>' if sub else "")
                + f'</div><div class="hz"></div></header><div class="wrap" data-sahitya data-kosh>{inner}{FOOT}</div>')
        page(path, title, desc, body, "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld or []), OG.get(path))
        urls.append(path)
    crumbs = lambda *L: '<nav class="crumb">' + " › ".join(f'<a href="{u}">{e(t)}</a>' if u else f"<span>{e(t)}</span>" for u, t in L) + "</nav>"
    bc = lambda *L: {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(L, 1)]}

    # ---------- कवि ----------
    def rishte(k):
        L = [(KV[i], x) for i, x in k.get("रिश्ते", [])]; have = {q["id"] for q, _ in L}
        for q in KV.values():  # दूसरी तरफ़ से लिखा रिश्ता भी दिखे
            for i, x in q.get("रिश्ते", []):
                if i == k["id"] and q["id"] not in have: L.append((q, ULTA.get(x, "जुड़े कवि"))); have.add(q["id"])
        return "".join(krow(q, x) for q, x in L) + purkhe.kavi_parivar(k, {q["id"] for q, _ in L})

    own_ = lambda k: [r for r in K if r["p"] in {k["नाम"], *k.get("कोश", [])} and r["v"] != "जीवनी" and nahi(r)]
    def tukde(k):
        """कवि-पेज के जुड़ाव वाले हिस्से (पुराने संत-पेज पर भी यही)"""
        rx, names = k.get("कोश_खोज"), {k["नाम"], *k.get("कोश", [])}
        own = own_(k); ou = {r["u"] for r in own}
        about = [r for r in K if r["u"] not in ou and nahi(r) and (r.get("b") in names or r["p"] in names or (rx and re.search(rx, r["t"])))]
        vs = Counter(v for r in KRC[k["id"]] for v in r["विषय"]); ms = [sl for sl in dict.fromkeys(sl for r in KRC[k["id"]] for sl in r["माँ"]) if sl in MAA]
        sm = [q for q in log() if q["सदी"] == k["सदी"] and q["id"] != k["id"]] if not k.get("संकलन") else []; x = rishte(k)
        jud = ((f'<h2 class="sec">परिवार, गुरु और साथी</h2>{x}' if x else "") + (f'<h2 class="sec">इनकी रचनाओं के विषय</h2><div class="chips wrapc">{"".join(map(mchip, ms))}{"".join(map(vchip, vs))}</div>' if vs or ms else "")
               + jod.zikr(kbase(k["id"]), "जिन रचनाओं में इनका नाम आया", {LOC[r["u"].replace(kosh.SRC, "")] for r in own + about}) + shodh.patti(k["id"]) + kavi_kosh.saathi(kbase(k["id"])))
        return (("" if k.get("पेज") else KR.kosh_rachna(own, kosh, not KRC[k["id"]] and k["id"] not in PEHLE))
                + KR.panne([r for r in about if r["v"] in KR.PADYA], "इनके सम्मान में लिखा काव्य", kosh, 4, True) + KR.lekhan([r for r in about if r["v"] not in KR.PADYA], "इन पर लेख", kosh, 6, True)
                + vpatti(kbase(k["id"])) + purani.patti(kbase(k["id"])) + purkhe.kavi_foto(k) + KR.dibba("अन्य जानकारी: परिवार, विषय, उल्लेख", jud)
                + (f'<h2 class="sec">{SADI[k["सदी"]]} के दूसरे कवि</h2><div class="hs kvs">{"".join(map(kgol, sm))}</div>' if sm else ""))

    for k in KV.values():
        TUK[k["id"]] = tukde(k)
        if k["id"] in PEHLE: continue
        if k.get("पेज") == "kag": kag.load(ROOT); ENT.append(kag.build(put, crumbs, bc, sys.modules[__name__], suno, k, TUK[k["id"]], own_(k))); continue
        L = KRC[k["id"]]; w = (k.get("शाखा") or " ").split()[:1]
        sh = next((s for s in SH if s["नाम"].split()[:1] == w), None)
        tathy = [("काल", e(k["काल"])), ("शाखा", (f'<a href="/samaj/shakha/#{sid(sh)}">{e(k["शाखा"])}</a>' if sh else e(k["शाखा"])) if k.get("शाखा") else ""),
                 ("गाँव", (lambda t, i: f'<a href="{gaon_pej.pata(i[0])}">{t}</a>' if len(i) == 1 else t)(e(", ".join(dict.fromkeys(x for x in (k.get("गाँव"), k.get("जिला")) if x))), GKI.get(k["id"], []))),
                 ("परिवार", ", ".join(f'<a href="{u}">{e(n)}</a>' for n, u in k.get("परिवार", [])))]
        put(kbase(k["id"]), f'{k["नाम"]} — परिचय और रचनाएँ | साहित्य', f'{k["नाम"]} ({k["काल"]}): {k["परिचय"][:130]}',
            crumbs(("/sahitya/", "साहित्य"), (None, k["नाम"])) +
            KR.patta(k["नाम"], chehra(k, "sp big"), k["id"], " · ".join(x for x in (k["काल"], k.get("गाँव") or "") if x), f'{len(L)} {"रचनाएँ" if len(L) > 1 else "रचना"}', pata=kbase(k["id"]), kaam=[r["शीर्षक"] for r in sorted(L, key=lambda r: -(r.get("छंद") or 0))]) +
            KR.dibba("पूरा परिचय", f'<div class="kprc"><p>{e(k["परिचय"])}</p><dl>' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in tathy if b) + '</dl>' + (f'<p class="gsrc">{e(k["जानकारी"])}</p>' if k.get("जानकारी") else "") + '</div>') +
            jhalak.patte([(f'{k["id"]}/{r["id"]}', r["शीर्षक"], base(r), "") for r in L][:12] if len(L) > 1 else [], "एक झलक") +
            (khula.kavi(L[0], e, KR, sys.modules[__name__]) if len(L) == 1 else KR.almari([po(r, False, True) for r in L], "इनकी पोथियाँ")) +
            TUK[k["id"]], "/sahitya/#kavi", k["नाम"], ld=[bc(("साहित्य", "/sahitya/"), (k["नाम"], kbase(k["id"])))])
        ENT.append(["sant", kbase(k["id"]), k["नाम"], " · ".join(x for x in (kal(k), k.get("शाखा", ""), ginr(len(L))) if x), " ".join(["कवि", *k.get("कोश", []), k.get("गाँव", "")])])

    # ---------- रचना ----------
    for r in RC.values():
        k = KV[r["कवि"]]; b = base(r); M = r["खंड"]; bahu = len(M) > 1
        ENT.append(["book", b, r["शीर्षक"], f'{k["नाम"]} · {r["विधा"]}', " ".join([r.get("उपशीर्षक", ""), k["छोटा"], "ग्रंथ" if r["छंद"] > 60 else ""])])
        arthk = r.get("अर्थकार") or ARTHK.get((r["कवि"], r["id"]), "")
        srot = abhar(r) + f'<p class="gsrc">मूल पाठ: {e(k["नाम"])}.' + (f' अर्थ और टिप्पणी: {e(arthk)}.' if arthk else "") + (' हर छंद के नीचे का सरल भावार्थ, कठिन शब्द और प्रसंग इस साइट के लिए तैयार किए गए हैं, कवि के नहीं हैं; गलती दिखे तो बताएँ.' if (r["कवि"], r["id"]) in SARAL else "") + (kitab(r["पुस्तक"]) if r.get("पुस्तक") else ' पहले प्रकाशित: charans.org.') + (f' {e(r["श्रेय"])}.' if r.get("श्रेय") else f' भेजने वाले: {e(", ".join(r["भेजा"][:2]))}.' if r.get("भेजा") else "")
        bhai = [x for x in KRC[k["id"]] if x is not r]; dusre = lambda L: [x for x in L if x["कवि"] != k["id"]]
        saath = dusre(x for sl in r["माँ"] if sl != "mataji" for x in maa_rachna(sl)) or dusre(x for v in r["विषय"] if v != "shakti-stuti" for x in vrachna(v)) or dusre(x for v in r["विषय"] for x in vrachna(v))
        saath = list({id(x): x for x in saath}.values())[:10]
        A = defaultdict(list)
        upar = {x[0] for x in suno.KAAM.get(f'{r["कवि"]}/{r["id"]}', [])}  # v75: ये वीडियो पेज के ऊपर वाली पट्टी में हैं, टिप्पणी में दोबारा नहीं
        for k_, j_, b_ in ARTH.get((r["कवि"], r["id"]), []):
            if b_.get("y") not in upar and b_.get("y") not in band.BAND: A[k_].append((j_, b_))
        su_ = {u.split("#")[0] for u, _ in r["स्रोत"]}; gn_ = {x["g"] for x in K if x["u"] in su_ and x["g"]}  # इसी ग्रंथ का परिचय, सूची, दूसरे भाग
        saathi = [x for x in K if x["g"] in gn_ and x["u"] not in su_] + [x for x in K if x["u"] in su_ and nahi(x)] + sorted((x for x in K if x["id"] in r.get("लेख", [])), key=lambda x: r["लेख"].index(x["id"]))  # v77: "लेख" = इसी रचना का अर्थ या प्रसंग बताने वाले लेख
        niche = (kosh.hissa(saathi, "इस रचना पर और", 6) + f'<h2 class="sec">इसी से जुड़ा</h2><div class="chips wrapc vjd">{"".join(mchip(sl) for sl in r["माँ"] if sl in MAA)}{"".join(map(vchip, r["विषय"]))}</div>' + (jod.html_naam(b, [f"/mata/{x}/" for x in r["माँ"]] + [f"/vishay/{x}/" for x in r["विषय"]]) if not bahu else "")
                 + (f'<h2 class="sec">{e(k["छोटा"])} की और रचनाएँ</h2><div class="hs hbk">{"".join(map(hb, bhai))}</div>' if bhai else "")
                 + (f'<h2 class="sec">दूसरे कवियों की ऐसी ही रचनाएँ</h2><div class="hs hbk">{"".join(map(hb, saath))}</div>' if saath else "")
                 + krow(k, "परिचय और सभी रचनाएँ")); srot += ' पाठ में सुधार हो, या कवि का परिवार कुछ कहना चाहे, तो नीचे के नंबर पर बताएँ।</p>'; prc, jch = parichay(r, srot)
        sbt, sk = ("", {}) if bahu else kpaath.saath(ROOT, OUT, f'{r["कवि"]}/{r["id"]}', r["शीर्षक"], b)  # v170: साथ-साथ पाठ
        def lagao(b, u, m, i):
            """भूमिका + पाठ + अर्थ का बटन"""
            pg = []; (bh, nb), h, na = paath(m, pg, A[i - 1], "पुस्तक" in r, sk, bool(r.get("लिपि"))); JA.append((u, pg)); tt = r["शीर्षक"] + (f' — {m["t"]}' if bahu else "")
            kpaath.KHOJ.append((u, tt, k["छोटा"], "\n".join([tt, k["नाम"], *(m.get(x, "") for x in ("g", "h")), *(l for _, l in pg), *arth_paath(r, i)])))
            bh = "" if not bh else f'<details class="kdx bhd"><summary>भूमिका और प्रसंग <small>{kpaath.samay(nb)}</small></summary><section class="gr lyr pth bhm">{bh}</section></details>'
            return kpaath.chitra_naam(f'{sbt}<div class="ptx"{" data-lp=d" if r.get("लिपि") else ""}>{bh}' + (f'<div class="artg noprint">{ui.arpt().replace("</i>अर्थ<", "</i>हिंदी<")}</div>{seedha(m)}' if r.get("लिपि") else f'<div class="artg noprint">{ui.arpt()}</div>' if na or 'class="mtl' in h else "") + f'<article class="gr lyr{" pth" if A[i - 1] else ""}">{h}</article></div>', tt)
        vh = "".join(x for x in map(vcard, r.get("वीडियो", [])) if x) + suno.kaam(f'{k["id"]}/{r["id"]}', r.get("वीडियो", []))  # v75: साहित्य के वीडियो भी
        vh = f'<h2 class="sec" id="sunie">इसी पाठ को सुनें</h2><div class="hs gvs">{vh}</div>' if vh else ""
        vh += suno.inhi_par(f'{k["id"]}/{r["id"]}')
        ck = f'{k["id"]}/{r["id"]}'; jb, jp = jhalak.ab(ck); sx = f' data-sx="{e(chr(10).join([jb, *([""] + jp if jp else [])]))}"' if jb else ""  # v143: भेजते समय झलक साथ जाए
        def sir(h2, sub, su, st, bhag_=None, m=None):
            if m and k.get("संकलन") and m.get("कवि"):  # v202: संकलन में ऊपर उसी गीत के कवि का नाम
                mk_ = mkavi(m); u_ = re.search(r'href="([^"]+)"', mk_); kd_ = '<div class="kbyk">' + "".join(f'<a class="kby" href="{x}"><span>{y}</span></a>' for x, y in re.findall(r'<a href="([^"]+)">(.*?)</a>', mk_)) + "</div>" if m.get("kn_aur") else f'<a class="kby" href="{u_[1]}"><span>{e(m["कवि"])}</span></a>' if u_ else f'<span class="kby"><span>{e(m["कवि"])}</span></span>'
            else: kd_ = f'<a class="kby" href="{kbase(k["id"])}">{chehra(k, "sp xs")}<span>{e(k["नाम"])}<small>{e(kal(k))}</small></span></a>'
            return KR.mukh(h2, e(sub), f"{bhag_} {'अनुच्छेद' if r.get('गद्य') else 'खंड' if r.get('लिपि') else 'छंद'}" if bhag_ else e(r["विधा"]) + " · " + ginti(r) + " · " + samay(r),
                           kd_, f'<div class="shr noprint" data-su="{su}" data-st="{e(st)}"{sx if not bhag_ else ""}></div>', bool(vh) and not bhag_, jh="" if bhag_ else jhalak.dabba(ck))
        ld = lambda u, nm: [{"@context": "https://schema.org", "@type": "Book" if u == b else "Chapter", "name": nm, "inLanguage": "gu" if r.get("लिपि") or re.search("[\u0a80-\u0aff]{3}", r["शीर्षक"]) else "raj", "author": {"@type": "Person", "name": k["नाम"]}, "url": SITE + u, "isAccessibleForFree": True, **({"isBasedOn": {"@type": "Book", "name": r["पुस्तक"]["नाम"].strip("“”"), **({"editor": {"@type": "Person", "name": r["पुस्तक"]["संपादक"]}} if r["पुस्तक"].get("संपादक") else {}), **({"publisher": {"@type": "Organization", "name": r["पुस्तक"]["प्रकाशक"]}} if r["पुस्तक"].get("प्रकाशक") else {})}} if r.get("पुस्तक") and r["पुस्तक"].get("नाम") else {})}, bc(("साहित्य", "/sahitya/"), (k["नाम"], kbase(k["id"])), (r["शीर्षक"], b))]
        desc = f'{r["शीर्षक"]} — {k["नाम"]}: ' + (jb + " " + " ".join(jp) if jb else " ".join(lp(r, l) for x in M[0]["p"] for l in x.get("l", [])))[:180]
        crm = crumbs(("/sahitya/", "साहित्य"), (kbase(k["id"]), k["नाम"]), (None, r["शीर्षक"])); st0 = f'{r["शीर्षक"]} — {k["नाम"]}'
        if not bahu:
            put(b, f'{st0} | {"पाठ और अर्थ" if A[0] and not r.get("पुस्तक") else "मूल पाठ"}', desc, f'{crm}{sir(r["शीर्षक"], r.get("उपशीर्षक", ""), b, st0, None, M[0])}{"" if k.get("संकलन") else mkavi(M[0])}{jch}{lagao(b, b, M[0], 1)}{jankari.dibba(k["id"] + "__" + r["id"])}{prc}{vh}{niche}', kbase(k["id"]), r["शीर्षक"], k["छोटा"], ld(b, r["शीर्षक"]))
            continue
        def bhag(i, m):
            c = sum("l" in x for x in m["p"]); return f'<li><a href="{b}k/{i}/"><span class="n">{i}</span><span><span class="t">{e(m["t"])}</span><span class="tags">{e(m["कवि"]) + " · " if m.get("कवि") else ""}{c} {"अनुच्छेद" if r.get("गद्य") else "छंद"}</span></span><i class="cv">›</i></a></li>'
        if r.get("लिपि"): kag.pothi(put, b, r, k, M, dict(st0=st0, desc=desc, crm=crm, sir=sir(r["शीर्षक"], r.get("उपशीर्षक", ""), b, st0), parichay=prc, vh=vh, niche=niche, ld=ld(b, r["शीर्षक"]), back=kbase(k["id"])))
        else: put(b, f'{st0} | ' + ("मूल पाठ" if r.get("किस्त") else "पूरा ग्रंथ"), desc, f'{crm}{sir(r["शीर्षक"], r.get("उपशीर्षक", ""), b, st0)}<details class="kdx skl" id="suchi"><summary>विषय-सूची <small>{len(M)} भाग</small></summary><ul class="list card">'
            + "".join(bhag(i, m) for i, m in enumerate(M, 1)) + f'</ul></details><h2 class="sec skb1">{e(M[0]["t"])} <small class="cnt">भाग 1/{len(M)}</small></h2>{khula.jagah(f"{b}k/1/", e(r["शीर्षक"]), e(k["नाम"]))}<div class="nav"><a href="#suchi">सूची</a><a href="{b}k/2/">अगला भाग →</a></div>{jankari.dibba(k["id"] + "__" + r["id"])}{prc}{vh}{niche}', kbase(k["id"]), r["शीर्षक"], k["छोटा"], ld(b, r["शीर्षक"]))
        for i, m in enumerate(M, 1):
            u = f"{b}k/{i}/"; L_ = bool(r.get("लिपि")); nx = ("← पिछली", "अगली →", "रचना") if L_ else ("← पिछला भाग", "अगला भाग →", "भाग")
            if L_: ENT.append(["book", u, m["t"], f'{r["शीर्षक"]} · {k["छोटा"]}', nagari(m["g"]) + " " + m["h"] if nagari(m["g"]) != m["t"] else m["h"]])  # v178: नाम से खोज; गुजराती में लिखें तब भी (khoj गुजराती को देवनागरी में बदलती है)
            nav = '<div class="nav">' + (f'<a href="{b}k/{i-1}/">{nx[0]}</a>' if i > 1 else "") + f'<a href="{b}">सूची</a>' + (f'<a href="{b}k/{i+1}/">{nx[1]}</a>' if i < len(M) else "") + '</div>'
            put(u, f'{m["t"]} — {r["शीर्षक"]} | {k["छोटा"]}', f'{r["शीर्षक"]}, {m["t"]}: ' + " ".join(lp(r, l) for x in m["p"] if "l" in x and len(x["l"][0]) < 120 for l in x["l"])[:130],
                crumbs(("/sahitya/", "साहित्य"), (kbase(k["id"]), k["छोटा"]), (b, r["शीर्षक"]), (None, m["t"])) + sir(m["g"] if L_ else m["t"], (m["h"] + " · " if m.get("h") else "") + f'{r["शीर्षक"]} · {nx[2]} {i}/{len(M)}', u, f'{m["t"]} — {m["कवि"] if k.get("संकलन") and m.get("कवि") else r["शीर्षक"]}', sum("l" in x for x in m["p"]), m) + ("" if k.get("संकलन") else mkavi(m)) + (kag.sir(r, m) if L_ else "")
                + f'{lagao(b, u, m, i)}{kag.niche(r, m, suno, kosh, K) if L_ else ""}{nav}{jod.html_naam(u)}{jankari.dibba(k["id"] + "__" + r["id"], i, "इस भाग की हर छोटी जानकारी")}{KR.dibba("अन्य जानकारी: कहाँ से, श्रेय और संदर्भ", sandarbh.pankti(r, m) + srot)}', b, m["t"], r["शीर्षक"], ld(u, f'{r["शीर्षक"]} — {m["t"]}'))

    jankari.build(OUT, put, crumbs, RC); ENT.append(["page", jankari.U, "छोटी-छोटी जानकारी", "शब्द, पाठ-भेद, किस्से, पोथियाँ", "जानकारी शब्द अर्थ पाठ भेद पोथी किस्सा"])  # v221
    sandarbh.pej(put, RC, KV, base, {"isardas-ji/hariras": ("हरिरस", "/sahitya/isardas-ji/hariras/")})  # v199
    ENT.append(["page", sandarbh.U, "संदर्भ ग्रंथ", "कौन-सी रचना कहाँ से ली गई", "संदर्भ स्रोत पुस्तक सूची bibliography source reference"])
    # ---------- विषय ----------
    vk = {v: [r for r in K if v in tags(r) and nahi(r)] for v in VS if v != "समूह"}; vr = {v: vrachna(v) for v in vk}
    vgol = lambda v: f'<a href="/vishay/{v}/">{ring(VS[v]["चिह्न"])}<b>{e(VS[v]["नाम"])}</b><small>{len(vk[v]) + len(vr[v])}</small></a>'
    for v, L in vk.items():
        V = VS[v]; R_ = vr[v]; ms = [(sl, len(maa_rachna(sl))) for sl in MAA if maa_rachna(sl)] if v == "shakti-stuti" else []; n = len(L) + len(R_)
        put(f"/vishay/{v}/", f'{V["नाम"]} — लोक साहित्य में', f'{V["नाम"]}: {V["पंक्ति"]} {n} रचनाएँ और लेख, सब पूरे पाठ के साथ।',
            f'<div class="santhero vhr">{ring(V["चिह्न"], "bd")}<div><h2>{e(V["नाम"])}</h2><p>{e(V["पंक्ति"])}</p></div></div>'
            + (f'<h2 class="sec">माँ के पेज पर पढ़ें और सुनें</h2><div class="chips wrapc">{"".join(mchip(*x) for x in ms)}</div>' if ms else "")
            + suno.vishay(v) + (f'<h2 class="sec">पुराने कवियों की <small class="cnt">{len(R_)}</small></h2>{cards(R_, 6)}' if R_ else "")
            + kosh.by_vidha(L, True, 8) + jod.zikr(f"/vishay/{v}/", "जिन और रचनाओं में नाम आया", {LOC[r["u"].replace(kosh.SRC, "")] for r in L} | {x for r in R_ for x in [base(r), *(murl(r, i) for i in range(1, len(r["खंड"]) + 1))]})
            + f'<h2 class="sec">साथ में देखें</h2><div class="prr vsr">{"".join(map(vgol, V["साथी"]))}</div>', "/vishay/", V["नाम"], f"{n} रचनाएँ", ld=[bc(("विषय", "/vishay/"), (V["नाम"], f"/vishay/{v}/"))])
        ENT.append(["page", f"/vishay/{v}/", V["नाम"], f"विषय · {n} रचनाएँ", "विषय " + V["पंक्ति"]])
    put("/vishay/", "विषय — प्राचीन लोक साहित्य किस-किस पर", "पाबूजी, महाराणा प्रताप, आऊवा का धरणा, जमर, नीति, बेटी, बरसात: हर विषय की रचनाएँ एक जगह।",
        '<p class="intro">जिस बात पर पढ़ना हो, वही दबाइए। हर विषय में पुराने कवियों की रचनाएँ पहले, फिर आज के कवि और लेख।</p>'
        + "".join(f'<h2 class="sec">{e(g)}</h2><div class="prr vsr">' + "".join(vgol(v) for v in vk if VS[v]["समूह"] == g) + '</div>' for g in VS["समूह"]), "/sahitya/", "विषय", f"{len(vk)} विषय")
    VSTRIP = '<div class="prr vsr">' + "".join(map(vgol, ("pabuji", "maharana-pratap", "aauwa-dharna", "jamar", "krantikari", "niti", "nari", "ritu"))) + f'</div><p><a class="btn go" href="/vishay/">सभी {len(vk)} विषय</a></p>'
    kosh.VISHAY = VSTRIP

    samaj(put, crumbs, K); kavi_kosh.build(put, crumbs, bc); __import__("gaon_pej").build(put, crumbs, bc); gujarat.build(put, crumbs, bc, sys.modules[__name__]); shodh.build(put, crumbs, bc, sys.modules[__name__])
    purkhe.build(__import__("sys").modules[__name__], put, crumbs, bc, K, SITE)
    jaanch(OUT, JA)
    # पाठ के अंदर की खोज: P = [पता, रचना, कवि], X = [पेज, छंद, पाठ]
    P, X = [], []
    for r in KRAM():
        for i, m in enumerate(r["खंड"], 1):
            P.append([murl(r, i), r["शीर्षक"] + (f' — {m["t"]}' if len(r["खंड"]) > 1 else ""), KV[r["कवि"]]["छोटा"]]); n = 0
            for x in m["p"]:
                if "l" in x: n += 1; X.append([len(P) - 1, n, " / ".join(lp(r, l) for l in x["l"])])
    import khoj; khoj.pothi(OUT, "chh", [[*P[a], n, l[:110]] for a, n, l in X], [l for _, _, l in X])  # v74: छंद-छंद की खोज टुकड़ों में (पहले 431 KB की एक फ़ाइल)
    gk = defaultdict(list)
    for k in KV.values():
        for i in GKI.get(k["id"], []): gk[i].append([k["id"], k["छोटा"]])  # पंक्ति-संख्या से: एक नाम के कई गाँव हैं
    gj = _j(ROOT, "data/gaon-jode.json"); gg = GN["गाँव"] + [[*x, ""] for x in gj["नए"]]; gu = []  # v156: नए गाँव और लोगों की वर्तनी (खाते के फ़ॉर्म और खोज में)
    for x in gj["दूसरे_नाम"]:
        z = [i for i, g in enumerate(gg) if [unicodedata.normalize("NFC", y) for y in (g[0], g[2])] == [unicodedata.normalize("NFC", y) for y in x[1:3]]]; assert len(z) == 1, f"data/gaon-jode.json: {x} निर्देशिका में {len(z)} बार"; gu.append([x[0], z[0]] + ([1] if x[3:] else []))
    (OUT / "gaon.json").write_text(json.dumps({"j": GN["जिले"], "g": gg, "u": gu, "k": kavi_kosh.gaon_k(gk), "p": {i: gaon_pej.PATA[gaon_pej.kunji(gaon_pej.G[i])] for i in gaon_pej.KH}}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); kavi_kosh.khoj_likho(OUT)
    return urls


def kginti(k): return ginr(len(KRC[k["id"]]) or sum(r["p"] in k.get("कोश", []) and r["v"] != "जीवनी" for r in kosh.load(None)["rows"]))  # जिनका मूल पाठ संग्रह में नहीं, उनकी ज्ञान-कोश वाली रचनाएँ
def ginr(n): return f"{n} रचनाएँ" if n > 1 else "1 रचना"
def sid(s): return "s-" + "".join(f"{ord(c):x}" for c in s["नाम"].split()[0] if "\u0900" <= c <= "\u097f")[:24]


def kosh_chehra(n):
    """ज्ञान-कोश के कवि: जिनकी अपनी आवाज़ का पेज है, उनका चेहरा उन्हीं के वीडियो से; नहीं तो चिह्न"""
    x = next((s[2] for s in suno.AAWAZ if s[3] == n and s[2]), None); return chitra.kata(x, "sp big") if x else chehra(kavi_dict(n), "sp big")
def kavi_sec(pahle=""):
    """/sahitya/ पर: सदी के क्रम में कवि"""
    o = []
    for s, nm in SADI.items():
        L = [k for k in log() if k["सदी"] == s and k["id"] not in PEHLE]
        if L: o.append(f'<h3 class="sdh">{nm} <small>{len(L)} कवि</small></h3><div class="kpl">' + "".join(KR.kard(kbase(k["id"]), chehra(k), k["नाम"], k["id"], kginti(k), [(r["शीर्षक"], base(r)) for r in sorted(KRC[k["id"]], key=lambda r: -(r.get("छंद") or 0))]) for k in L) + '</div>')
    for k in KV.values():  # v82: कई कवियों का संग्रह
        if k.get("संकलन"): o.append(f'<h3 class="sdh">कई कवियों के संग्रह</h3>{cards(KRC[k["id"]], 5, False)}')
    return "".join(o) + kavi_kosh.door() + shodh.door()


# v99: विषय से पोथियाँ (मुख्य पेज और /sahitya/)। नई बड़ी रचना आए तो उसका id यहीं जोड़ें
PATTI = [("कृष्ण, राम और महाभारत", "krishna", ["nagdaman", "veli", "pandav-yashendu-chandrika", "draupadi-vinay", "raghunath-rupak", "raghuvar-jas-prakas", "jhamal-radhika-sikh-nakh"]),
         ("माँ की स्तुतियाँ", "shakti-stuti", ["durga-bahattari", "mehai-mahima", "devi-charit", "salgirah-shatak", "karniji-chhand", "chalkanechi-raas", "chalkanechi-jogan", "birwadi-chhand", "avataran-pravada", "chalkanechi-chamunda", "aashapura-mahima"]),
         ("वीर रस", "veer-ras", ["veer-satsai", "hala-jhala", "virud-chhihattari", "jaitsi-chhand", "ratansingh-vachanika", "achaldas-vachanika", "gaj-gun-rupak", "lavarasa", "indrasingh-jhamal", "dingal-geet", "gora-hat-ja", "prachin-geet-mewar", "gogade-rupak"]),
         ("नीति और भक्ति", "niti", ["rajiya-ra-duha", "chetavani-ra-chungatya", "santosh-bavani", "moh-mardan", "gangalahari", "kripan-darpan", "vilap-bavani", "bhajan-mahima", "charan-vani-geet", "chhapna-ro-chhand"])]
def po(r, kavi=True, bibran=False): return f'<a class="po" href="{base(r)}"><span class="pn ch"><b>{e(r["शीर्षक"])}</b></span>' + (f'<small>{e(KV[r["कवि"]]["छोटा"])}</small>' if kavi else f'<small>{e(r["विधा"])} · {ginti(r)}</small>' if bibran else "") + '</a>'
SAATH = {"krishna": {"krishna", "ram", "mahabharat"}, "shakti-stuti": {"shakti-stuti", "raksha-kavach", "raas"}, "veer-ras": {"veer-ras", "maharana-pratap", "durgadas", "charan-veer"}, "niti": {"niti", "bhakti"}}
def po_kosh(chahiye, n):
    """ज्ञान-कोश की रचनाएँ सुनहरी पोथी के रूप में: कविता ही (लेख, जीवनी नहीं), कम से कम 16 पंक्तियाँ; जिनका अर्थ लिखा है वे पहले, फिर पुराने कवि. एक कवि की चार से ज़्यादा नहीं, ताकि पट्टी में सब दिखें"""
    L, G = [], {}
    for r in kosh.load(None)["rows"]:
        t = TAG.get(r["u"].replace(kosh.SRC, ""), ([], 0, 0))
        if r["p"] and r["v"] not in ("जीवनी", "लेख", "अन्य", "बात", "वीडियो", "ग्रंथ-सूची") and t[1] >= 16 and r["id"] not in BAHAR_PO and nahi(r) and chahiye(r): L.append(r)
    L.sort(key=lambda r: (r["id"] not in kosh.ARTH, r["id"])); o = []
    for r in L:
        G[r["p"]] = G.get(r["p"], 0) + 1
        if G[r["p"]] <= 4 or len({x["p"] for x in L}) * 4 < n: o.append(r)
    return "".join(f'<a class="po" href="/kosh/r/{r["id"]}/"><span class="pn ch{" lm" if len(kosh.sir(r["t"])) > 22 else ""}"><b>{e(chhoti(kosh.sir(r["t"])))}</b></span><small>{e(r["p"].split(" “")[0])}</small></a>' for r in o[:max(0, n)])
BAHAR_PO = set()
def chhoti(t, n=44): t = t.strip(" –-:।"); return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"
def pattiyan(n=99):
    R = {r["id"]: r for r in RC.values()}; o = ""
    for t, v, L in PATTI:
        assert all(i in R for i in L), [i for i in L if i not in R]
        S = SAATH[v]; L = L + [r["id"] for r in KRAM() if r["id"] not in L and r["कवि"] != "isardas-ji" and set(r.get("विषय", [])) & S]  # v140: उसी विषय की बाकी मूल रचनाएँ, फिर ज्ञान-कोश की
        o += f'<div class="ptt"><h3>{t}</h3><a href="/vishay/{v}/">सब ›</a></div><div class="hs hbk2">' + "".join(po(R[i]) for i in L[:n]) + (po_kosh(lambda r: set(tags(r)) & S, 40 - len(L)) if len(L) < 40 else "") + '</div>'
    return o
DWAR = [("lal", "shakti-stuti", "माँ की स्तुतियाँ"), ("hara", "veer-ras", "वीर रस"), ("kesar", "kisan-gaon", "किसान और गाँव"), ("ped", "paryavaran", "पेड़, पानी, जीव"), ("neel", "niti", "नीति के दोहे")]
def dwar():
    """v176: साहित्य के पाँच दरवाज़े, विक्रम जी की दी डिज़ाइन पैक से (tools/roop.py)"""
    assert all(v in VS for _, v, _ in DWAR)
    return '<div class="hs dwr">' + "".join(f'<a href="/vishay/{v}/" class="dw-{c}"><b>{t}</b></a>' for c, v, t in DWAR) + '</div>'
def shelf(L=SHELF): return '<div class="hs hbk shf">' + "".join(hb(r) for i in L for r in RC.values() if r["id"] == i) + '</div>'


SHB = [("बारहठ", "द्वार पर हठ करके रक्षा करने वाला। संस्कृत के ‘द्वारहठ’ से बना शब्द।", "samman"), ("पोळपात", "किले की पोळ, यानी मुख्य द्वार, का रक्षक और राजा का आदरणीय कवि।", "samman"),
       ("सांसण", "राजा का दिया गाँव, जो हर तरह के कर से मुक्त रहता था।", "samman"), ("लाख पसाव", "कवि को मिलने वाला बड़ा सम्मान, जिसमें हाथी, घोड़े, नकद और गाँव तक दिए जाते थे।", "samman"),
       ("धरणा", "अन्याय के सामने मिलकर बैठ जाना और डटे रहना। आऊवा का धरणा इतिहास में सबसे प्रसिद्ध है।", "aauwa-dharna"), ("जमर", "अन्याय के विरोध में अपने को अग्नि को सौंप देने वाली चारण देवियों का इतिहास।", "jamar"),
       ("डिंगल", "चारण कवियों की ओजस्वी राजस्थानी काव्य-भाषा।", "chhand-shastra"), ("चिरजा", "माँ को पुकारने का गीत, जो जागरण में गाया जाता है।", "shakti-stuti"), ("मरसिया", "किसी के जाने पर लिखा शोक-गीत।", "marsiya")]


def samaj(put, crumbs, K):
    ngaon, njila = len(GN["गाँव"]), len(GN["जिले"])
    dwar = lambda u, ic, t, x: f'<a class="kt" href="{u}"><span class="ki">{ic}</span><b>{t}</b><small>{x}</small></a>'
    IT = sorted((r for r in K if "itihas" in tags(r) and nahi(r)), key=lambda r: ("जिज्ञासु" not in r["p"], r["d"]))
    put("/samaj/", "चारण समाज — शाखाएँ, गाँव, कवि और इतिहास", "चारण समाज की पहचान: शाखाएँ, 1,500 से ज़्यादा गाँव, सदियों के कवि, पुरानी तस्वीरें और इतिहास के लेख।",
        '<div class="box kprc"><p>चारण राजस्थान, गुजरात, मालवा और सिंध में बसा वह समाज है, जिसकी पहचान उसकी वाणी से है। श्रीमद्भागवत, वाल्मीकि रामायण और महाभारत में चारणों का नाम आता है। मध्यकाल में चारण कवि, इतिहासकार और राजाओं के सलाहकार रहे।</p>'
        '<p>उनकी भाषा डिंगल में सैकड़ों साल का इतिहास, वीरता और भक्ति सँभली हुई है। शक्ति की उपासना इस समाज की सबसे गहरी पहचान है: माँ हिंगलाज, माँ आवड़ और माँ करणी।</p></div>'
        '<div class="ktiles">' + dwar("/samaj/shakha/", ui.ic("group"), "शाखाएँ", f"{len(SH)} शाखाएँ और कवि") + dwar("/samaj/gaon/", ikon("gaon"), "अपना गाँव", f"{ngaon:,} गाँव, {njila} जिले") + dwar(kavi_kosh.B, ui.ic("pen"), "कवि कोश", kavi_kosh.tile())
        + dwar("/samaj/tasveer/", ikon("foto"), "पुरखों की तस्वीरें", f"{purkhe.ginti()[1]} तस्वीरें और पोथियाँ") + dwar("/vishay/", ui.ic("list"), "विषय", f"{len(VS) - 1} विषय") + dwar("/mata/", ui.ic("temple"), "माँ का गुणगान", f"{len(MAA)} शक्तियाँ") + dwar(gujarat.B, ui.ic("group"), "गुजरात और कच्छ", f"{gujarat.kavi_n()} चारण कवि") + dwar(gujarat.BH, ui.ic("book"), "भुज की पाठशाला", "जहाँ कविता सिखाई गई") + '</div>'
        '<div class="sech"><h2>पुरखों की तस्वीरें</h2><a href="/samaj/tasveer/">सभी ›</a></div>' + purkhe.patti() +
        '<h2 class="sec">समाज के अपने शब्द</h2><div class="box shbd"><dl>' + "".join(f'<div><dt><a href="/vishay/{v}/">{e(a)}</a></dt><dd>{e(b)}</dd></div>' for a, b, v in SHB) + '</dl></div>'
        + kosh.hissa(IT, "इतिहास के लेख", 8), "/sahitya/", "चारण समाज", "शाखाएँ, गाँव, कवि और इतिहास")
    ENT.append(["page", "/samaj/", "चारण समाज", "शाखाएँ, गाँव, कवि, इतिहास", "charan samaj जाति गोत्र बारहठ इतिहास"])

    def sk(s):
        w = s["नाम"].split()[0]; L = [kgol(k) for k in KV.values() if _nk(k.get("शाखा") or "").split()[:1] == [_nk(w)]]
        L += purkhe.shakha(w, _nk)
        if w == "सिंहढायच": L.append(kgol(dict(id="sohandan-ji", नाम="सोहनदान जी सिंहढायच", छोटा="सोहनदान जी", काल="शक्ति लीला सागर")))
        return (f'<div class="box shk" id="{sid(s)}"><h3>{e(s["नाम"])} <small>{s["गाँव"]} गाँवों में</small></h3>' + (f'<p>{e(s["पंक्ति"])}</p>' if s.get("पंक्ति") else "")
                + f'<p class="jl">सबसे ज़्यादा: {e(", ".join(s["जिले"]))}</p>' + (f'<div class="hs kvs">{"".join(L)}</div>' if L else "") + ('<a class="chip" href="/mata/karni/charitra/">करणी माँ का जीवन और परचे ›</a>' if w == "किनिया" else "") + kavi_kosh.shakha_chips(w) + '</div>')
    gotra = next(LOC[r["u"].replace(kosh.SRC, "")] for r in K if "१२० शाखाएं" in r["t"]); parichay = next((LOC[r["u"].replace(kosh.SRC, "")] for r in K if "शाखाओं का संक्षिप्त परिचय" in r["t"]), "")
    put("/samaj/shakha/", "चारणों की शाखाएँ — गाँव और कवि", "रोहड़िया, रतनू, देथा, कविया, आसिया, बीठू, सिंहढायच और दूसरी शाखाएँ: कितने गाँवों में, और किस शाखा से कौन कवि हुए।",
        crumbs(("/samaj/", "चारण समाज"), (None, "शाखाएँ")) + '<p class="intro">गाँवों की गिनती हमारी <a href="/samaj/gaon/">गाँव-निर्देशिका</a> से है। एक गाँव में कई शाखाएँ बसती हैं।</p><div class="chips wrapc">' + "".join(f'<a class="chip" href="#{sid(s)}">{e(s["नाम"].split(" (")[0])} <small>{s["गाँव"]}</small></a>' for s in SH) + '</div>'
        + "".join(map(sk, SH)) + f'<p><a class="btn go" href="{gotra}">पर्याय-नाम और 120 शाखाओं की पूरी सूची</a></p>' + (f'<p><a class="btn go" href="{parichay}">हर शाखा का संक्षिप्त परिचय</a></p>' if parichay else ""), "/samaj/", "शाखाएँ", f"{len(SH)} शाखाएँ")
    ENT.append(["page", "/samaj/shakha/", "चारणों की शाखाएँ", f"{len(SH)} शाखाएँ, गाँव और कवि", "गोत्र शाखा " + " ".join(s["नाम"] for s in SH)])

    KJ, st = defaultdict(list), defaultdict(list)
    for k in KV.values():
        for z in dict.fromkeys([GN["गाँव"][i][2] for i in GKI.get(k["id"], [])] + ([_nk(k["जिला"])] if k.get("जिला") else [])): KJ[z].append(k["छोटा"])
    for j in GN["जिले"]: st[j[1]].append(j)
    GJ = defaultdict(list); GIX = {id(g): i for i, g in enumerate(GN["गाँव"])}
    for g in GN["गाँव"]: GJ[g[2]].append(g)
    def jl(j):  # v72: जिला दबाते ही उसके गाँव यहीं, तहसील के हिसाब से; v73: हर गाँव की शाखा, और जहाँ इतिहास लिखा है वह भी
        T = defaultdict(list); tip = []
        for g in GJ[j[0]]:
            T[g[1] if g[1] != g[2] else ""].append((g[0], g[3], GIX[id(g)])); l = g[5] if len(g) > 5 else ""
            if len(g) > 4:
                lk = f' <a href="{kpaath.link(f"""<a href="{l}">x</a>""").split(chr(34))[1]}">पूरा लेख ›</a>' if l.startswith("k:") else ""
                tip.append(f'<p class="gtp"><b>{e(g[0])}</b> {e(g[4]) if g[4] not in ("इतिहास",) else "का इतिहास:"}{lk}</p>' + (f'<a class="gbd" href="/img/kosh/{l[2:]}.webp" data-bada="{e(g[0])} का ताम्रपत्र"><img src="/img/kosh/{l[2:]}.webp" alt="{e(g[0])} का ताम्रपत्र" loading="lazy"></a>' if l.startswith("i:") else ""))
        return (f'<details class="kdx jld" id="j{j[3]}"><summary>{e(j[0])} <small>{j[2]} गाँव</small></summary>' + (f'<p class="jl">कवि: {e(", ".join(KJ[j[0]]))}</p>' if KJ.get(j[0]) else "")
                + "".join(f'<p>' + (f'<b>{e(t)}</b> ' if t else "") + ", ".join((f'<a href="{gaon_pej.pata(i)}">{e(g)}</a>' if gaon_pej.pej(i) else e(g)) + (f' <i>{e(s)}</i>' if s else "") for g, s, i in sorted(L)) + '</p>' for t, L in sorted(T.items())) + "".join(tip) + (f'<p><a href="{kavi_kosh.B}?q={e(j[0])}">इस जिले के कवि ›</a></p>' if j[0] in kavi_kosh.jile() else "") + '</details>')
    def rajya(s, L):
        L = sorted(L, key=lambda j: -j[2]); return (f'<h2 class="sec">{e(s)} <small class="cnt">{sum(j[2] for j in L)} गाँव</small></h2><div class="box kbx">{"".join(map(jl, L[:10]))}'
            + (f'<details class="kdx"><summary>बाकी {len(L) - 10} जिले</summary>{"".join(map(jl, L[10:]))}</details>' if len(L) > 10 else "") + '</div>')
    put("/samaj/gaon/", "चारणों के गाँव — अपना गाँव खोजें", f"{ngaon:,} चारण गाँव, {njila} जिलों में: राजस्थान, गुजरात, मध्य प्रदेश, हरियाणा और सिंध। नाम लिखते ही जिला, तहसील और शाखा मिले।",
        crumbs(("/samaj/", "चारण समाज"), (None, "गाँव")) + '<div id="gaonr" aria-live="polite"></div>'
        '<p class="intro">गाँव का नाम खोजना हो तो सबसे ऊपर "खोजें" दबाइए। जिला दबाइए तो उसके सब गाँव तहसील के हिसाब से खुलेंगे। गाँव के साथ वहाँ की शाखा लिखी है।</p>' + suno.kaam_patti("g/gaon", h="मोतीसर की ज़ुबानी: चारणों के गाँव")
        + "".join(rajya(s, L) for s, L in sorted(st.items(), key=lambda x: -sum(j[2] for j in x[1])))
        + '<h2 class="sec">कवियों के गाँव</h2><div class="chips wrapc">' + "".join(f'<a class="chip" href="{gaon_pej.pata(i)}">{e(gaon_pej.naam(i))} <small>{len(gaon_pej.KH[i]["कवि"])} कवि</small></a>' for i in sorted((i for i in gaon_pej.KH if gaon_pej.KH[i]["कवि"]), key=lambda i: -len(gaon_pej.KH[i]["कवि"]))) + '</div><p class="gsrc">गाँवों की सूची पहले charans.org पर छपी थी। किसी गाँव की शाखा या जानकारी में सुधार हो तो नीचे के नंबर पर बताएँ।</p>', "/samaj/", "गाँव", f"{ngaon:,} गाँव, {njila} जिले")
    ENT.append(["page", "/samaj/gaon/", "अपना गाँव खोजें", f"{ngaon:,} चारण गाँव", "गांव गाव village जिला तहसील"])


def jaanch(OUT, JA):
    """अक्षरशः जाँच: मूल पाठ की हर पंक्ति अपने पेज में, उसी क्रम में; और अर्थ-टिप्पणी समेत सब कुछ पोस्ट वाले क्रम में"""
    bad = n = na = ak = 0
    for u, L in JA:
        d = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"); d = d[d.find('<div class="ptx"'):d.find("</article>")]; x = re.sub(r'</?span[^>]*>', "", d); p = 0
        s = kpaath._nz(html.unescape(kpaath._tag.sub("", d))); q = 0
        for kind, l in L:
            if kind == "m":
                n += 1; i = x.find(e(l), p)
                if i < 0: bad += 1; print("  ✗ संग्रह: पाठ नहीं मिला", u, repr(l[:60]))
                else: p = i + len(e(l))
            else: na += 1; ak += len(l)
            z = kpaath._nz(l); i = s.find(z, q)
            if i < 0: bad += 1; print("  ✗ संग्रह: क्रम या अर्थ नहीं मिला", u, repr(l[:60]))
            else: q = i + len(z)
    if bad: raise SystemExit(f"संग्रह की जाँच फेल: {bad} पंक्तियाँ. build रोका गया.")
    print(f"  ✓ संग्रह: {len(log())} कवि, {len(RC)} रचनाएँ, मूल पाठ की {n:,} पंक्तियाँ अक्षरशः; अर्थ और टिप्पणी की {na:,} पंक्तियाँ ({ak:,} अक्षर); {len(LOC)} पते साइट के अंदर, {len(VID)} वीडियो पाठ से")
