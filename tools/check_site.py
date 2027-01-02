"""टूट-जाँच (v40): python3 tools/check_site.py [--quick]
public/ के हर पेज के अंदरूनी लिंक, 65 /c/N/ पते, चिरजा-पाठ, और हर तरह के पेज पर 360/390 px में JS error व बाहर निकलता हिस्सा.
v43: build का बना चिरजा-पेज = app.js का बनाया पेज; नेट बंद करके मुख्य पेज, चिरजाएँ, हरिरस; /c/6 (बिना "/"); फ़ोन का "वापस" बटन."""
import functools, html, http.server, json, re, sys, threading, unicodedata
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "public"; bad = []
def exists(u):
    u = unquote(re.split(r"[?#]", u)[0]).lstrip("/"); p = OUT / u
    return p.is_file() or (p / "index.html").is_file() or u.startswith("sahitya/isardas-ji/hariras-kh/")
seen = {}; pages = list(OUT.rglob("index.html")); more = list((OUT / "more").glob("*.json"))
for f in pages + more:
    t = f.read_text(encoding="utf-8").replace('\\"', '"')
    ids = set(re.findall(r'\bid="([^"]+)"', t))
    t = re.sub(r'data-more="([^"]+-p)" data-np="(\d+)"', lambda m: " ".join(f'data-more="{m.group(1)}{i}.json"' for i in range(int(m.group(2)))), t)  # v39: टुकड़े
    for u in set(re.findall(r'(?:href|src|data-more|data-flow)="([^"]+)"', t)):
        u = html.unescape(u)
        if u.startswith("#"):
            if f.suffix == ".html" and u[1:] and unquote(u[1:]) not in ids: bad.append(f"टूटा # {u} — {f.relative_to(OUT)}")
        elif u.startswith("/") and not u.startswith("//"):
            if u not in seen: seen[u] = exists(u)
            if not seen[u]: bad.append(f"टूटा लिंक {u} — {f.relative_to(OUT)}")
D = json.load(open(ROOT / "data/chirja.json", encoding="utf-8"))
lines = {c["n"]: [l for s in c["s"] for l in s["l"]] for c in D}
if sorted(lines) != list(range(1, len(D) + 1)) or len(D) < 165: bad.append("चिरजाओं के नंबर ठीक नहीं")
# v52: पुस्तक का पाठ ऊपर, पहले वाला पाठ (chirja.json) नीचे — दोनों अक्षरशः मिलाओ
_re_nb = lambda x: re.sub(r'<span class="nb">(.*?)</span>$', r"\1", x + ("</span>" if 'class="nb"' in x and not x.rstrip().endswith("</span>") else ""))
# v54: टेर सिर्फ़ एक, और सही जगह; ईसरदास जी सबसे ऊपर, चंद बरदाई दूसरे
import re as _r54
_mk = _r54.compile(r"[॥।|]\s*\.?\s*(?:टेर|टरे)|(?:टेर|टरे)\s*[॥।|.]")
for _c in json.load(open(ROOT / "data/chirja.json", encoding="utf-8")):
    _t = [i for i, s_ in enumerate(_c["s"]) if s_["k"] == "टेर"]; _m = [i for i, s_ in enumerate(_c["s"]) if any(_mk.search(l) for l in s_["l"])]
    assert len(_t) <= 1 and (_c["n"] < 66 or not _m or _t == _m[:1]), ("टेर ग़लत", _c["n"], _t, _m)
_sh = (ROOT / "public/sahitya/index.html").read_text(encoding="utf-8"); _sh = _sh[_sh.index("संत और कवि"):]
assert _sh.index("/sahitya/isardas-ji/") < _sh.index("/sahitya/chand-bardai/") < _sh.index("/sahitya/sohandan-ji/"), "संतों का क्रम"
_dv = (ROOT / "public/mata/deval/index.html").read_text(encoding="utf-8")
assert not _r54.search(r"(ऊँचो|ऊंचो|उंचो|उचो|थारे|थारो) देवल|/c/18/", _dv), "देवल माँ के पेज पर मंदिर वाला 'देवल'"
_rp = ROOT / "data/pustak/roop.json"
RP = {int(k): [l for s in v["s"] for l in s["l"]] for k, v in json.load(open(_rp, encoding="utf-8"))["पाठ"].items()} if _rp.exists() else {}
purana = {n: lines[n] for n in RP}
lines.update(RP)
for n, L in purana.items():
    _h = (OUT / f"c/{n}/index.html").read_text(encoding="utf-8").split('<details class="roop">')[1].split("</details>")[0]
    if [html.unescape(_re_nb(x)) for x in re.findall(r'<div class="ln"><span>(.*?)</span></div>', _h, re.S)] != L: bad.append(f"चिरजा {n}: पहले वाला पाठ अलग")
for n, L in lines.items():
    p = OUT / f"c/{n}/index.html"
    got = [html.unescape(_re_nb(x)) for x in re.findall(r'<div class="ln[^"]*" data-l="\d+-\d+"><span>(.*?)</span></div>', p.read_text(encoding="utf-8"), re.S)] if p.exists() else None
    if got != L: bad.append(f"चिरजा {n}: पाठ अलग या पेज नहीं")
print(f"लिंक: {len(pages)} पेज, {len(seen)} अलग पते; {len(D)} चिरजा-पाठ जाँचे; गड़बड़ {len(bad)}")
# v41: जुड़ाव-नाप — मुख्य पेज से हर पेज तक रास्ता, और किस प्रकार के पेज से किस तक
import collections
KIND = {"c": "चिरजा", "chirja": "चिरजा", "mata": "माँ", "kalakar": "कलाकार", "sahitya": "साहित्य", "kosh": "कोश"}
kind = lambda u: KIND.get(u.strip("/").split("/")[0], "अन्य")
G = {}
for f in pages:
    t = f.read_text(encoding="utf-8")
    if '<nav class="tabbar' not in t: continue
    b = t[t.index('<div id="app">'):t.index('<nav class="tabbar')]
    for m, np_ in re.findall(r'data-more="([^"?]+)"(?: data-np="(\d+)")?', b):
        for f_ in ([f"{m}{i}.json" for i in range(int(np_))] if np_ else [m]): b += (OUT / f_.strip("/")).read_text(encoding="utf-8").replace('\\"', '"')
    for m in re.findall(r'data-flow="([^"?]+)', b): b += "".join(f'href="{x["u"]}"' for x in json.load(open(OUT / m.strip("/"), encoding="utf-8"))["items"])
    u = "/" if f.parent == OUT else "/" + f.parent.relative_to(OUT).as_posix() + "/"
    G[u] = {unquote(re.split("[?#]", html.unescape(x))[0]) for x in re.findall(r'href="(/[^"]*)"', b)}
dist = {"/": 0}; q = ["/"]
for u in q:
    for v in G.get(u, ()):
        if v in G and v not in dist: dist[v] = dist[u] + 1; q.append(v)
OKL = {"/khata/", "/sankalankarta/", "/offline/"}  # नीचे की पट्टी से / जान-बूझकर छिपा
for u in G:
    if u not in dist and u not in OKL: bad.append(f"अकेला पेज (कोई रास्ता नहीं): {u}")
print(f"जुड़ाव: {len(dist)} पेज, सबसे दूर {max(dist.values())} टैप")
K5 = ["चिरजा", "माँ", "कलाकार", "साहित्य", "कोश"]
for a in K5:
    us = [u for u in G if kind(u) == a]
    print(f"  {a} ({len(us)}): " + " · ".join(f"{b} {sum(any(kind(v) == b and v != u for v in G[u]) for u in us)}" for b in K5))
# v70: वीडियो किस माँ का — नाम की हर वर्तनी पहचानी जाए, गायक/गाँव/स्टूडियो के नाम से नहीं (tools/maa.py)
sys.path.insert(0, str(ROOT / "tools"))
import maa
for t_, m_ in (("जय जय आव\u095c रूप जयो", "aavad"), ("जय जय आवड़ रूप जयो", "aavad"), ("आवङ मां री चिरजा", "aavad"), ("श्री ईन्द्र बाईसा चिरजा", "indra-baisa"), ("indar baisa ki chirja", "indra-baisa"),
               ("करणादे बेगा आवो", "karni"), ("दुबारै छकी आज्यो जी डाढाळ", "karni"), ("सैणल माता चिरजा", "saini"), ("जगाऊँ मढ़ जोत बेगा आव चालराय", "chalkanechi"), ("हिगलाज माता", "hinglaj"), ("खोड़ीयार माता जी का छंद", "khodiyar"),
               ("दुगाय मां चिरजा | कल्याण सिंह पालावत | Karni Music", None), ("भगती रा मार्ग और है, स्वर: आवड़ दान जुडिया", None), ("हिंगलाज दान बारहठ की याद में", None), ("अरज सुन किंकर की | रतन बारहठ करणीसर", None),
               ("शेणी दान नेड़ान | मन मे बसो चालराय", "chalkanechi"), ("मां रा दर्शन | आवड़दान जी, इन्दर बाईसा री चिरजा", "indra-baisa")):
    if (maa.prim_of(t_) or (0, None))[1] != m_: bad.append(f"माँ की पहचान गलत: {t_} → {maa.prim_of(t_)}, चाहिए {m_}")
# v70: संग्रह — सिर्फ़ उन पुराने कवियों का पाठ जिनका देहांत 1965 से पहले; हर पेज पर स्रोत; विषय, समाज और पुराने पते सही
_S = ROOT / "data/sangrah"; _K = {k["id"]: k for k in json.load(open(_S / "kavi.json", encoding="utf-8"))["कवि"]}; _RN = [json.load(open(f, encoding="utf-8")) for f in sorted((_S / "rachna").glob("*/*.json"))]
_V = {v["id"] for v in json.load(open(_S / "vishay.json", encoding="utf-8"))["विषय"]}
_GJ = {html.unescape(j): c for j, c in re.findall(r'<summary>([^<]+) <small>[^<]*</small></summary><p class="jl">कवि: ([^<]+)</p>', (OUT / "samaj/gaon/index.html").read_text(encoding="utf-8"))}
for k in _K.values():
    y = [int(x) for x in re.findall(r"(?<!\d)1\d{3}(?!\d)", k["काल"])]
    if not k.get("अनुमति") and not k.get("पेज") and (y and max(y) >= 1965 or not (y or k["सदी"] <= 19)): bad.append(f'संग्रह: {k["नाम"]} का काल 1965 से पहले का पक्का नहीं — पूरा पाठ नहीं लग सकता ({k["काल"]})')
    if not exists(f'/sahitya/{k["id"]}/'): bad.append(f'संग्रह: कवि-पेज नहीं {k["id"]}')
    if k.get("जिला") and k["छोटा"] not in _GJ.get(unicodedata.normalize("NFC", k["जिला"]), ""): bad.append(f'संग्रह: गाँव-पेज पर {k["जिला"]} में {k["छोटा"]} नहीं')
# कवि का मूल पाठ ही: अर्थ, टिप्पणी, भेजने वाले की पंक्ति या आज की हिंदी का वाक्य न आ जाए
_AAJ = re.compile(r"^[(\s—–*•-]*(भावार्थ|टिप्पणी|शब्दार्थ|प्रेषक|प्रेषित|संकलन|साभार|सन्दर्भ|संदर्भ|टंकण|प्रकाशक|संपादक|सम्पादन)|(कहते हैं|जाते हैं|जाता है|होता है|करना चाहिए|किया गया|गए हैं|गया है|रहा हूं|रहे हैं|किया है|कहलाता है|बनते हैं)[।\s]*$")
for r in _RN:
    if r.get("गद्य"): continue  # v91: कवि का अपना गद्य लेख आज की हिंदी में ही है
    for l in (l for k in r["खंड"] for x in k["p"] for l in x.get("l", [])):
        if _AAJ.search(l.strip()): bad.append(f'संग्रह: {r["कवि"]}/{r["id"]} में मूल पाठ के बाहर की पंक्ति: {l[:70]}')
for r in _RN:
    u = f'/sahitya/{r["कवि"]}/{r["id"]}/'; f = OUT / u.strip("/") / "index.html"
    if r["कवि"] not in _K: bad.append(f"संग्रह: अनजान कवि {u}"); continue
    if set(r["विषय"]) - _V: bad.append(f'संग्रह: अनजान विषय {set(r["विषय"]) - _V} — {u}')
    t = f.read_text(encoding="utf-8") if f.exists() else ""
    if _K[r["कवि"]].get("अनुमति") and not r.get("आभार"): bad.append(f"आभार नहीं लिखा: {u}")  # v92
    for _p in ([f, *f.parent.glob("k/*/index.html")] if r.get("आभार") else []):
        if not all(x in _p.read_text(encoding="utf-8") for x in ("<b>आभार:</b>", 'href="tel:+919509553600"')): bad.append(f"आभार या फ़ोन नहीं दिखता: {_p.relative_to(OUT)}")
    for nd in ('class="gsrc"', f'इस पुस्तक से पढ़कर लिखा है: “{html.escape(r["पुस्तक"]["नाम"])}”' if r.get("पुस्तक") else 'पहले प्रकाशित: charans.org', f'href="/sahitya/{r["कवि"]}/"', 'data-su="'):
        if nd not in t: bad.append(f"संग्रह: {u} में {nd} नहीं")
import khula; khula.jaanch(OUT, bad)
import sandarbh; sandarbh.jaanch(OUT, bad)  # v199: हर रचना कहाँ से ली गई
_gh = (OUT / "samaj/gaon/index.html").read_text(encoding="utf-8")  # v72: गाँव-पेज किसी को बाहर न भेजे, हर गाँव यहीं हो; समूह-फ़ोटो अपनी जगह
if "charans.org/villages" in _gh: bad.append("गाँव-पेज से बाहर का लिंक")
for g in json.load(open(ROOT / "data/kosh/gaon.json", encoding="utf-8"))["गाँव"]:
    if g[0] != "—" and html.escape(unicodedata.normalize("NFC", g[0])) not in _gh: bad.append(f"गाँव-पेज पर नहीं: {g[0]}")
if "/img/samuh/indra-baisa.webp" not in (OUT / "mata/indra-baisa/index.html").read_text(encoding="utf-8"): bad.append("इंद्र बाईसा की समूह-फ़ोटो नहीं")
for f in OUT.rglob("*.html"):  # v86: बाहर के शोध/पुस्तकालय के लिंक पाठकों को नहीं, सामग्री साइट के अंदर
    if "shodhganga.inflibnet" in (_x := f.read_text(encoding="utf-8")) or "/sahitya/shodh/" in _x: bad.append(f"शोध का बाहरी लिंक: {f.relative_to(OUT)}")
_fb = json.load(open(ROOT / "firebase.json", encoding="utf-8"))["hosting"]["redirects"]
for x in _fb:
    if x.get("source", "").startswith("/kosh/kavi/"):
        if not exists(x["destination"]): bad.append(f'पुराना पता {x["source"]} → {x["destination"]} खाली है')
        if exists(x["source"]): bad.append(f'पुराना पता {x["source"]} का पेज भी बना है')
for x in [*ROOT.glob("data/sangrah/**/*"), *ROOT.glob("data/kosh/**/*"), *ROOT.glob("assets/**/*"), *ROOT.glob("tools/**/*")]:
    if x.suffix.lower() in (".docx", ".doc", ".zip"): bad.append(f"मूल प्रति repo में आ गई: {x.relative_to(ROOT)}")
# v71: पुरखों की तस्वीरें — बड़ी मूल से छोटी न हो, बहुत भारी न हो, सिर्फ़ अपने पेज पर उतरे; काल 1958 से पहले का
_NP = json.load(open(ROOT / "assets/purani/naap.json", encoding="utf-8")); _TS = json.load(open(_S / "tasveer.json", encoding="utf-8"))["तस्वीर"]
for t in _TS:
    u = f'/samaj/tasveer/{t["id"]}/'; h = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8") if exists(u) else ""
    y = [int(x) for x in re.findall(r"(?<!\d)1[5-9]\d\d(?!\d)", t["काल"].split("(")[0]) if "संवत " + x not in t["काल"]]
    if t["वर्ग"] != "panna" and y and max(y) >= 1958 and not t.get("अनुमति"): bad.append(f'तस्वीर: {t["नाम"]} का काल 1958 से पहले का नहीं')
    for j in [t["id"]] + [a["id"] for a in t.get("और", [])]:
        w, hh, _, mw, mh = _NP[j]; kb = (OUT / f"img/purani/{j}.webp").stat().st_size // 1024
        if w < 740 or w * hh < .75 * mw * mh or kb > 420: bad.append(f"तस्वीर {j}: {w}×{hh}, मूल {mw}×{mh}, {kb} KB")
        if f'data-bada="' not in h or f'src="/img/purani/{j}.webp?v=' not in h: bad.append(f"तस्वीर {j} अपने पेज {u} पर नहीं")
for f in OUT.rglob("index.html"):  # बड़ी तस्वीर सूची, कवि, शाखा या मुख्य पेज पर न चढ़े
    if f.parent.parent != OUT / "samaj/tasveer" and re.search(r'src="/img/purani/(?![^"]*-(?:s|chehra)\.webp)', f.read_text(encoding="utf-8")): bad.append(f"बड़ी तस्वीर ग़लत पेज पर: {f.parent.relative_to(OUT)}")
print(f"संग्रह: {len(_K)} कवि, {len(_RN)} रचनाएँ, {len(_V)} विषय, {len(_TS)} पुरखों की {len(_NP)} तस्वीरें जाँची")
# v73: पूरा संग्रह साइट के अंदर — हर पंक्ति अपने पेज पर, कोई सूची बाहर नहीं भेजती, किसी का फ़ोन नंबर नहीं
_sd = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)); _nz = lambda s: re.sub(r"[\s\u200b-\u200f\u202a-\u202e\ufeff]+", "", s)
def _pn(P):  # डेटा के खंड → सादी पंक्तियाँ (paath.py से अलग, अपनी तरह से)
    for b in P:
        for h in [b.get("x", "")] + b.get("l", []) + [q[2] for q in b.get("u", [])] + [c[0] for r in b.get("t", []) for c in r]:
            for l in h.split("<br>"):
                if _nz(_sd(l)): yield _nz(_sd(l))
def _hai(us, L, nm):  # सब पंक्तियाँ इन पेजों पर इसी क्रम में?
    s = "".join(_nz(_sd(re.sub(r"<(script|style|svg).*?</\1>", "", (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8"), flags=re.S))) for u in us); p = k = 0
    for l in L:
        i = s.find(l, p)
        if i < 0: bad.append(f"कोश {nm}: पंक्ति नहीं मिली या क्रम टूटा: {l[:60]}"); return
        p = i + len(l); k += 1
    return k
import auzar as _AZ; _az = (ROOT / "docs/AUZAR.md").read_text(encoding="utf-8")  # v118: हर औज़ार किताब में हो, ताकि दूसरा खाता उसे पाए
bad += [f"औज़ार किताब में नहीं: {a} (python3 tools/auzar.py चलाओ)" for _, L in _AZ.suchi() for a, _ in L if f"`{a}`" not in _az]
_KR = json.load(open(ROOT / "data/kosh/charans-org.json", encoding="utf-8"))["rows"]; _NY = json.load(open(ROOT / "data/kosh/paath-niyam.json", encoding="utf-8")); _HT = json.load(open(ROOT / "data/kosh/hatao.json", encoding="utf-8")); _np = 0
_KJ = json.load(open(OUT / "kosh-pata.json", encoding="utf-8"))  # {पुराना पता: हमारा पेज}
for r in _KR:
    i = str(r["id"]); hata = i in _HT["पोस्ट"] or r["p"] in _HT["लेखक"]; f = ROOT / f"data/kosh/paath/{i}.json"; u = r["u"].replace("https://charans.org", "")
    if i in _NY["छोड़ी_पोस्ट"] or i in _NY["और_पेज"] or hata:
        if exists(f"/kosh/r/{i}/"): bad.append(f"कोश: {i} हटनी थी, पेज बना है")
        continue
    if not _KJ.get(u, "").startswith("/") or not exists(_KJ[u]): bad.append(f"कोश: {i} का अपना पेज नहीं ({_KJ.get(u)})"); continue
    if f.exists():
        d = OUT / f"kosh/r/{i}"; us = [f"/kosh/r/{i}/"] + [f"/kosh/r/{i}/{n}/" for n in range(2, 40) if (d / str(n)).is_dir()]; _P0 = json.load(open(f, encoding="utf-8"))["p"]; _z = {"2417": 11}.get(i, 0); _np += _hai(us, _pn(_P0[_z:] + _P0[:_z]), i) or 0  # v156: 2417 में देवनागरी वाला रूप ऊपर
for f in sorted((_S / "arth").glob("*/*.json")):  # पुरानी रचनाओं के अर्थ और टिप्पणी
    A = json.load(open(f, encoding="utf-8"))["p"]; u = f"/sahitya/{f.parent.name}/{f.stem}/"; n = len(json.load(open(_S / "rachna" / f.parent.name / f.name, encoding="utf-8"))["खंड"])
    for k in range(n): _np += _hai([f"{u}k/{k + 1}/" if n > 1 else u], list(_pn([b for x, _, b in sorted((a for a in A if a[0] == k), key=lambda a: a[1])])), f"{f.stem} खंड {k + 1}") or 0
import saral  # v96: सरल अर्थ पेज पर हैं, और कोई नई रचना बिना अर्थ के न जाए
for f in sorted((_S / "bhav").glob("*/*.txt")):
    B = saral.padho(f.parent.name, f.stem); u = f"/sahitya/{f.parent.name}/{f.stem}/"; n = len(json.load(open(_S / "rachna" / f.parent.name / (f.stem + ".json"), encoding="utf-8"))["खंड"])
    for k in range(n): _np += _hai([f"{u}k/{k + 1}/" if n > 1 else u], list(_pn([b for x, _, b in sorted((a for a in B if a[0] == k), key=lambda a: a[1])])), f"{f.stem} सरल अर्थ {k + 1}") or 0
_PB = set(json.load(open(_S / "bhav/purani-baki.json", encoding="utf-8")))
for k, _, a, b in saral.ginti():
    if b < a and k not in _PB: bad.append(f"बिना अर्थ की नई रचना: {k} ({b}/{a})")
_FN = re.compile(r"(?<![\d./=_-])(?:\+?91[\s-]?|0)?([6-9]\d{4}[\s-]?\d{5})(?![\d])"); _DM = re.compile(r'<a[^>]+href="https?://(?:www\.)?([^/"]+)'); _OK = tuple(_NY["बाहर_रहे"]) + ("wa.me", "facebook.com", "karni-chirja.web.app")
for f in [*(OUT / "kosh").rglob("index.html"), *(OUT / "sahitya").rglob("index.html"), *(OUT / "vishay").rglob("index.html"), *(OUT / "samaj").rglob("index.html"), *(OUT / "mata").rglob("index.html")]:
    h = f.read_text(encoding="utf-8"); b = h[h.find('<div id="app">'):h.rfind('<nav class="tabbar')]; w = f.parent.relative_to(OUT)
    if w.as_posix().startswith(("sahitya/isardas-ji/isardas-battisi/", "sahitya/isardas-ji/karan-battisi/")): continue  # पुस्तिका में छपा संपर्क, v73 से पहले से
    for m in _FN.findall(_sd(re.sub(r"<(script|style|svg).*?</\1>", "", b, flags=re.S))):
        if re.sub(r"\D", "", m) != "9509553600": bad.append(f"फ़ोन नंबर दिख रहा है: {w} {m[:4]}…")
    for d in _DM.findall(b):
        if "charans.org" in d or (w.parts[0] == "kosh" and not d.endswith(_OK) and "youtube" not in d): bad.append(f"बाहर का लिंक {d} — {w}")
for f in [*(OUT / "kosh").rglob("index.html"), *(OUT / "sahitya").rglob("index.html"), OUT / "samaj/gaon/index.html"]:  # हर चित्र छूने पर बड़ा खुले, और उसका नाम हो
    h = f.read_text(encoding="utf-8")
    if "/img/kosh/" not in h: continue
    n = h.count('<img src="/img/kosh/'); L = re.findall(r'<a class="gbd" href="(/img/kosh/[^"]+)" data-bada="[^"]+"><img src="/img/kosh/', h)
    if len(L) != n: bad.append(f"चित्र बड़ा नहीं खुलता या बिना नाम: {f.parent.relative_to(OUT)} ({len(L)}/{n})")
    bad.extend(f"चित्र की फ़ाइल नहीं: {x}" for x in L if not exists(x))
for f in (OUT / "app.js", OUT / "kosh-rel.json"):
    if re.search(r"https://charans\.org(?!\\)", f.read_text(encoding="utf-8")): bad.append(f"{f.name} में charans.org का लिंक")
# v140: थोक में कुछ न उतरे; मूल पाठ की मुहर; पट्टियाँ; Google की नज़र
def _pr(f):  # पेज और उसकी पट्टियों के बाकी कार्ड (v140)
    h = f.read_text(encoding="utf-8"); return h + "".join((OUT / "patti" / f"{k}.json").read_text(encoding="utf-8") for k in re.findall(r'data-pt="(\w{10})"', h))
import suraksha as _sr6; bad += _sr6.jaanch(OUT)  # v156
import share as _sh8; bad += _sh8.jaanch(OUT)  # v158
bad += [f"एडमिन का लिंक सिर्फ़ परिचय पर हो (v157): {f.relative_to(OUT)}" for f in OUT.rglob("*.html") if 'href="/sankalankarta/"' in f.read_text(encoding="utf-8") and f.parent.name != "about"][:3]
if 'href="/sankalankarta/"' not in (OUT / "about/index.html").read_text(encoding="utf-8"): bad.append("परिचय पर एडमिन लॉगिन नहीं")
if "sankalankarta" in "".join(f.read_text(encoding="utf-8") for f in [*OUT.glob("sitemap*.xml"), *OUT.glob("llms.txt")]): bad.append("sitemap में एडमिन का पेज")
_gj = __import__("subprocess").run(["node", str(ROOT / "tools/gaon_jaanch.js")], capture_output=True, text=True); print(_gj.stdout.strip()[-300:]); bad += ["गाँव के नाम का मिलान बिगड़ा (node tools/gaon_jaanch.js)"] if _gj.returncode else []
import mohar as _mo, pahunch_jaanch as _pj, patti as _pt
for x in ("pack", "karni-chirja.pdf"):
    if (OUT / x).exists(): bad.append(f"पूरी साइट या पूरी पुस्तक एक साथ उतर सकती है: /{x}")
if re.search(r"data-pack|kc-pack", (OUT / "app.js").read_text(encoding="utf-8") + (OUT / "sw.js").read_text(encoding="utf-8")): bad.append("पुराना 'पूरी साइट फ़ोन में' कोड बचा है")
_mb, _mn, _mg, _ma = _mo.milao()
if _mb: bad.append(f"मूल पाठ बदल गया (सोचकर किया हो तो tools/mohar.py badla): {_mb[:8]}")
import contextlib as _khcl, io as _khio, pari as _khp  # v216: Perplexity के नतीजे जैसे आए वैसे ही रहें
with _khcl.redirect_stdout(_khio.StringIO()): _khm = _khp.muhar()
if _khm: bad.append(f"ख़ज़ाना (tools/pari.py muhar): {_khm[:8]}")
if _mn: bad.append(f"नई रचना पर मुहर नहीं (tools/mohar.py naya): {_mn[:8]}")
if _mg: bad.append(f"मुहर वाली रचना ग़ायब: {_mg[:8]}")
_pb, _pn, _pg, _ = _pj.jaanch(); bad += _pb[:20]
_kul = [int(x) for x in re.findall(r'data-pt="\w+" data-kul="(\d+)"', (OUT / "index.html").read_text(encoding="utf-8"))]
for k in set(re.findall(r'data-pt="(\w+)"', "".join(f.read_text(encoding="utf-8") for f in (OUT / "index.html", OUT / "sahitya/index.html", OUT / "mata/karni/index.html")))):
    if not (OUT / "patti" / f"{k}.json").exists(): bad.append(f"पट्टी की फ़ाइल नहीं: {k}")
if sum(x >= 30 for x in _kul) < 6: bad.append(f"मुख्य पेज की पट्टियों में 30 से कम: {_kul}")
print(f"मुहर: {len(_ma)} मूल रचनाएँ, बदली 0; Google: {_pn} पते, {dict((k, v) for k, v in _pg.items() if v and not k.startswith('schema'))}; मुख्य पेज की पट्टियाँ {_kul}")
# v74: मुहरें, खोज की पोथियाँ, आवाज़ की विषय-सूची, देर से उतरने वाले चित्र
import hashlib as _hl, khoj as _kj, webm_suchi as _ws
_VJ = json.load(open(OUT / "version.json", encoding="utf-8")); _h8 = lambda b: _hl.sha1(b).hexdigest()[:8]; _SWT = (OUT / "sw.js").read_text(encoding="utf-8"); _H0 = (OUT / "index.html").read_text(encoding="utf-8")
if "__" in re.sub(r"/__gh|id=\W*app", "", _SWT): bad.append("sw.js में कोई जगह भरी नहीं गई")
for f, v in {**{k[1:]: v for k, v in _VJ["j"].items() if not k.endswith("/")}, "app.js": _VJ["v"], "app.css": _VJ["c"]}.items():
    if _h8((OUT / f).read_bytes()) != v: bad.append(f"version.json: {f} की मुहर अलग")
if f'/app.js?v={_VJ["v"]}"' not in _H0 or f'/app.css?v={_VJ["c"]}"' not in _H0 or "data-dv" in _H0: bad.append("पेज में app.js/app.css की मुहर version.json से अलग")
for f in ("data.json", "kosh.json", "kalakar.json", "gaon-khoj.json", "search-ent.json"):
    if f"/{f}" not in _VJ["j"]: bad.append(f"version.json में {f} नहीं")
for f in [*(OUT / "vid").glob("*"), *(OUT / "chh").glob("*"), *(OUT / "sah").glob("*"), *(OUT / "khoj").glob("*")]:
    if not re.fullmatch(r"[a-z0-9]+\.json", f.name): bad.append(f"खोज के टुकड़े का नाम अजीब: {f.relative_to(OUT)}")
def _pothi(nm, want, khoje):
    T = [r for i in range(9999) if (OUT / nm / f"t{i}.json").exists() for r in json.load(open(OUT / nm / f"t{i}.json", encoding="utf-8"))]; S = {}
    if len(T) != want: bad.append(f"/{nm}/: {len(T)} पंक्तियाँ, चाहिए {want}")
    for i in range(0, len(T), 97):  # हर 97वीं पंक्ति अपने हर शब्द से मिले
        for k in {k for k in _kj.shabd(khoje(T[i])) if len(k) > 2}:
            if k[:2] not in S: S[k[:2]] = json.load(open(OUT / nm / f"{k[:2]}.json", encoding="utf-8"))
            n, ids = 0, set()
            for x in S[k[:2]].get(k, "").split("."): n += int(x or "0", 36); ids.add(n)
            if i not in ids: bad.append(f"/{nm}/: पंक्ति {i} शब्द {k} से नहीं मिलती"); break
    return len(T)
import band, suno  # v76: जो वीडियो साइट के अंदर नहीं चलते; माँ की कथाएँ
_SV = [r for r in json.load(open(ROOT / "data/sahitya-video.json", encoding="utf-8")) if r[0] not in band.BAND]; _NAY = {r[0] for r in _SV if r[1] and len(r) < 11}  # v75: साहित्य के वीडियो (11वाँ खाना = कथा जो चिरजाओं में पहले से है)
suno.maa_load(ROOT)
_nv = _pothi("vid", sum(x[3] for x in json.load(open(OUT / "kalakar.json", encoding="utf-8"))) + len(_NAY) + len(suno.MALA), lambda r: r[1])
import gaon_pej, kosh, sangrah, kavi_kosh, purani; kosh.load(ROOT); sangrah.load(ROOT); kosh.pate(ROOT); kavi_kosh.load(ROOT, sangrah); sangrah.kag.load(ROOT); bad += kavi_kosh.jaanch(OUT) + sangrah.gujarat.jaanch(OUT) + purani.jaanch(OUT) + sangrah.kag.jaanch(OUT) + gaon_pej.jaanch(OUT)  # v79, v80, v197
for r in _RN:  # v81: मूल रचना का कोई छंद नहीं रुका, और तीखी रचना पर संदर्भ की पंक्ति है (विक्रम जी, 26-12-2026)
    t = (OUT / f'sahitya/{r["कवि"]}/{r["id"]}/index.html').read_text(encoding="utf-8")
    if sangrah.mool(r) and sangrah.MOOL not in t: bad.append(f'मूल विचार की पंक्ति नहीं: {r["कवि"]}/{r["id"]}')
    if "अभी नहीं लगा" in t: bad.append(f'रुका हुआ छंद: {r["कवि"]}/{r["id"]}')
_nsah = _pothi("sah", 1001, lambda r: r[3])  # v197: हरिरस, देवियांण जैसे ग्रंथों के छंद
if "/*__SANJHA__*/" in (_kw := (OUT / "khojw.js").read_text(encoding="utf-8")) or "function rkD" not in _kw: bad.append("khojw.js में app.js का साझा हिस्सा नहीं")
_nk79 = _pothi("kvk", len(kavi_kosh.L), lambda r: r[1])
_nc = _pothi("chh", sum("l" in x for f in (_S / "rachna").glob("*/*.json") for m in json.load(open(f, encoding="utf-8"))["खंड"] for x in m["p"]), lambda r: r[4][:100].rsplit(" ", 1)[0])
for f in ("hariras", "deviyaan"):
    J = json.load(open(OUT / f"samay/{f}.json", encoding="utf-8")); w = OUT / J["srcs"][0][0].split("?")[0].strip("/")
    if J.get("tk") != _ws.suchi(w) or J["tk"][1] != w.stat().st_size or w.read_bytes()[J["tk"][3][5]:J["tk"][3][5] + 4] != b"\x1fC\xb6u": bad.append(f"{f}: आवाज़ की विषय-सूची फ़ाइल से नहीं मिलती")
for x in re.findall(r'data-lz="([^"]+)"', _H0):
    if not exists(x): bad.append(f"मुख्य पेज का चित्र नहीं: {x}")
_IH = {}; _IR = re.compile(r"""["'(](/img/[\w./-]+\.(?:webp|png|jpe?g))(\?v=([0-9a-f]{8}))?["')\\]""")  # हर चित्र के पते में उसी फ़ाइल की मुहर
for f in [*OUT.rglob("*.html"), *OUT.rglob("*.json")]:
    for p, q, v in _IR.findall(f.read_text(encoding="utf-8")):
        if p not in _IH: _IH[p] = _h8((OUT / p[1:]).read_bytes()) if (OUT / p[1:]).exists() else "?"
        if (v or q) if p.startswith("/img/j/") else v != _IH[p]: bad.append(f"चित्र की मुहर ग़लत या नहीं: {p}{q} — {f.relative_to(OUT)}")
if not re.fullmatch("[0-9a-f]{8}", _VJ.get("m", "")): bad.append("version.json में m (चित्र, आवाज़, PDF की मुहर) नहीं")
print(f"मुहरें {len(_VJ['j']) + 2}; वीडियो-खोज {_nv:,} नाम, छंद-खोज {_nc:,} छंद; आवाज़ के टुकड़े ठीक")
# v75: साहित्य के वीडियो — हर जोड़ सही पेज पर दिखे, कोई दोहरा नहीं, चिरजा/माँ/कलाकार/मुख्य पेज पर नहीं, नाम और आवाज़ खाली नहीं, मना किए हुए नहीं
_SN = json.load(open(ROOT / "data/gherav/sahitya-niyam.json", encoding="utf-8")); _BH = {b["यूट्यूब"][-11:] for b in json.load(open(ROOT / "data/bhajan.json", encoding="utf-8"))["भजन"]}; _KU = {f"k/{r['id']}": r["u"].replace("https://charans.org", "") for r in _KR}
if len({r[0] for r in _SV}) != len(_SV): bad.append("sahitya-video.json: एक वीडियो दो बार")
for v in sorted(_NAY & _BH): bad.append(f"sahitya-video.json: {v} पहले से चिरजाओं में है")
for v in sorted(_NAY & set(_SN["हटाओ"])): bad.append(f"sahitya-video.json: {v} हटाया हुआ है")
_VID = re.compile(r'data-v="([\w-]{11})"'); _jd = 0
for r in _SV:
    if r[1] and (not r[2] or r[5] not in {t[1] for t in suno.TARAH}): bad.append(f"साहित्य वीडियो {r[0]}: आवाज़ या प्रकार नहीं")
    for i in r[6]:
        u = {"g/hariras": "/sahitya/isardas-ji/hariras/", "g/deviyaan": "/sahitya/isardas-ji/deviyaan/", "g/gaon": "/samaj/gaon/"}.get(i) or (_KJ.get(_KU.get(i, ""), "") if i.startswith("k/") else f"/sahitya/{i}/"); f = OUT / u.strip("/") / "index.html"; _jd += 1
        if not u or not f.exists() or r[0] not in f.read_text(encoding="utf-8") + "".join((OUT / "patti" / f"{k}.json").read_text(encoding="utf-8") for k in re.findall(r'data-pt="(\w{10})"', f.read_text(encoding="utf-8"))): bad.append(f"साहित्य वीडियो {r[0]} अपने पाठ पर नहीं दिखता: {i} → {u or 'पेज नहीं'}")
_MV = [d[1] for x in suno.MALA for d in x[4]]; _KAT = (_NAY | set(_MV)) - _BH  # _BH वाली कथाएँ कलाकार के पेज पर अपनी जगह रहती हैं
if len(set(_MV)) != len(_MV) or set(_MV) & {r[0] for r in _SV}: bad.append("maa-katha.json: एक वीडियो दो जगह")
for f in [*OUT.rglob("index.html")]:
    w = f.parent.relative_to(OUT).as_posix(); L = _VID.findall(f.read_text(encoding="utf-8"))
    if set(L) & band.BAND: bad.append(f"बंद वीडियो पेज पर: /{w}/ {sorted(set(L) & band.BAND)[:2]}")
    _go = _KAT & set(L) - {r[0] for r in suno.maa_chhand_suchi(_SV, w.split("/")[1])} if w.startswith("mata/") else _KAT & set(L)  # v142: माँ के पेज पर उसी माँ के छंद-वीडियो आते हैं
    if w.split("/")[0] in ("", ".", "mata", "c", "chirja", "kalakar", "special", "aarti-darshan") and _go: bad.append(f"साहित्य का वीडियो ग़लत पेज पर: /{w}/ {sorted(_go)[:2]}")
    if w.startswith(("sahitya", "kosh", "vishay", "samaj")) and w != "sahitya/suno":
        L = _VID.findall(re.sub(r'<button class="yt bj kgs[^"]*".*?</button>', "", f.read_text(encoding="utf-8"))) if w.startswith("sahitya/dula-kag") else L  # v80: नाम के नीचे का "यहीं सुनिए" ऊपर की पट्टी का ही इशारा है
        d = [v for v in set(L) if L.count(v) > 1 and v in _NAY]
        if d: bad.append(f"एक पेज पर वही वीडियो दो बार: /{w}/ {d[:2]}")
if not all((OUT / f"sahitya/suno/{x}index.html").exists() for x in ("", "maa/", "batan/", "chhand/", "geet/", "duha/", "kavita/", "gujarati/", "seekho/")): bad.append("/sahitya/suno/ के पेज पूरे नहीं")
# v76: हर कथा अपनी माँ के पेज पर, कई दिन की कथा के सब दिन क्रम से; माँ के पेज से दरवाज़ा; बंद वीडियो किसी सूची, खोज या डेटा में नहीं
for sl, _ in suno.MAA:
    if not suno.maa_n(sl): continue
    if sl == "jamar": T = _pr(OUT / "vishay/jamar/index.html") + "".join(f.read_text(encoding="utf-8") for f in sorted((OUT / "more").glob("suno-v-jamar-p*.json")))
    else: T = _pr(OUT / f"sahitya/suno/maa-{sl}/index.html") + "".join(f.read_text(encoding="utf-8") for f in sorted((OUT / "more").glob(f"suno-maa-{sl}-*.json")))
    x = [r[0] for r in suno.MAAG[sl][1] if r[0] not in T]
    if x: bad.append(f"कथा अपनी माँ के पेज पर नहीं: {sl} {x[:3]}")
    T = T.replace('\\"', '"')
    for m in suno.MAAG[sl][0]:
        if '<div class="kmd">' + "".join(f'<button class="bj bjs" type="button" data-v="{d[1]}"' + T.split(f'<button class="bj bjs" type="button" data-v="{d[1]}"', 1)[-1].split("</button>", 1)[0] + "</button>" for d in m[4]) + "</div>" not in T: bad.append(f"कथा-माला के दिन क्रम से नहीं: {m[1]} {m[2]}")
    if sl not in ("aur", "jamar") and f'href="/sahitya/suno/maa-{sl}/"' not in (OUT / f"mata/{sl}/index.html").read_text(encoding="utf-8"): bad.append(f"/mata/{sl}/ पर कथाओं का दरवाज़ा नहीं")
for f in [*OUT.rglob("*.json"), OUT / "app.js"]:
    x = set(re.findall(r'"([\w-]{11})\\?"', f.read_text(encoding="utf-8"))) & band.BAND
    if x: bad.append(f"बंद वीडियो डेटा में: {f.relative_to(OUT)} {sorted(x)[:3]}")
print(f"माँ की कथाएँ: {suno.tn(suno.TARAH[0]) if suno.PRAK else sum(suno.maa_n(sl) for sl, _ in suno.MAA):,} वीडियो, {len(suno.MALA)} कथा-मालाएँ; बंद वीडियो {len(band.BAND)}, साइट पर एक भी नहीं")
_gz = lambda x: len(__import__("gzip").compress((OUT / x).read_bytes(), 9)) / 1024  # मुख्य पेज और चिरजा-पेज पर साहित्य का बोझ न आए
# v202: 19 → 20 (Google वाली सूची साथ); v179: साहित्य 16 → 19, क्योंकि हर कवि के नीचे उनकी रचनाओं के सीधे रास्ते हैं (विक्रम जी, निर्देश 18)
for x, m in (("index.html", 20), ("chirja/index.html", 18), ("c/1/index.html", 10), ("app.js", 87), ("app.css", 44), ("kavi.css", 8), ("ghar.css", 4), ("sahitya/suno/index.html", 18), ("sahitya/index.html", 20)):
    if _gz(x) > m: bad.append(f"वज़न बढ़ा: /{x} {_gz(x):.0f} KB (हद {m})")
print(f"साहित्य सुनिए: {len(_NAY):,} वीडियो, {_jd} जोड़ अपने पाठ पर जाँचे")
for a, z in (("आवड़", {"vd", "vr"}), ("करणी", {"krni"}), ("karni", {"krni"}), ("કરણી", {"krni"}), ("हिंगलाज", {"inglj", "hinglj"}), ("६", {"6"}), ("liveआरती", {"live", "liv", "rti"})):  # app.js rk() जैसी ही चाबी
    if not set(_kj.shabd(a)) & z: bad.append(f"खोज की चाबी अलग: {a} → {set(_kj.shabd(a))}")
print(f"कोश: {_np:,} पंक्तियाँ अपने पेज पर उसी क्रम में; {len(_KJ)} रचनाएँ साइट के अंदर")
if "--quick" not in sys.argv:
    from playwright.sync_api import sync_playwright
    class H(http.server.SimpleHTTPRequestHandler):  # फ़ोल्डर के पते पर "/" न हो तो 301 — Firebase जैसा
        def log_message(self, *a): pass
        def do_GET(self):
            if getattr(self.server, "band", False): self.send_error(503); return  # लिमिट पार होने की नकल
            super().do_GET()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(OUT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{srv.server_port}"
    P = ["/sahitya/dula-kag/", "/samaj/kavi/", "/samaj/kavi/barhath/", "/samaj/kavi/aur/", "/samaj/kavi/?q=बिराई", "/samaj/gaon/?q=भांडियावास", "/samaj/shakha/", "/samaj/", "/sahitya/suno/purani/", "/sahitya/suno/maa/", "/sahitya/suno/maa-karni/", "/sahitya/suno/maa-aur/", "/sahitya/suno/maa-indra-baisa/", "/vishay/jamar/", "/sahitya/suno/", "/sahitya/suno/batan/", "/sahitya/suno/gujarati/", "/sahitya/suno/dula-kag/", "/sahitya/suno/girdhardan-dasodi/", "/sahitya/kriparam-khidiya/rajiya-ra-duha/", "/kosh/r/2148/", "/sahitya/hinglajdan-kaviya/", "/sahitya/hinglajdan-kaviya/mehai-mahima/", "/sahitya/prithviraj-rathore/veli/", "/sahitya/swarupdas-swami/pandav-yashendu-chandrika/k/2/", "/sahitya/kisnaji-adha/raghuvar-jas-prakas/k/1/", "/sahitya/meghani-zaverchand/charan-kanya/", "/vishay/", "/vishay/pabuji/", "/samaj/", "/samaj/shakha/", "/samaj/gaon/", "/samaj/tasveer/", "/kosh/kavi/", "/kosh/kavi/1/",
         "/kosh/r/580/", "/kosh/r/4428/", "/kosh/r/11121/", "/kosh/r/11121/3/", "/kosh/r/9687/", "/kosh/r/14685/", "/kosh/r/2528/", "/kosh/r/6689/", "/kosh/r/1786/", "/kosh/r/13195/", "/kosh/r/12494/", "/kosh/r/14259/", "/kosh/r/7/", "/kosh/r/1029/", "/kosh/granth/", "/kosh/video/", "/sahitya/hinglajdan-kaviya/salgirah-shatak/", "/sahitya/kisnaji-adha/raghuvar-jas-prakas/k/2/",
         "/", "/chirja/", "/chirja/?d=करणी", "/sahitya/", "/sahitya/isardas-ji/", "/sahitya/isardas-ji/hariras/", "/sahitya/isardas-ji/deviyaan/", "/sahitya/isardas-ji/hariras/9/", "/sahitya/mahadan-ji/isardas-vani/", "/sahitya/mahadan-ji/isardas-aarti/",
         "/mata/karni/charitra/", "/sahitya/sohandan-ji/", "/sahitya/sohandan-ji/shakti-leela-sagar/", "/sahitya/chand-bardai/bhagwati-stuti/", "/kosh/", "/kalakar/", "/kalakar/narayandan/", "/khata/", "/pasand/", "/about/", "/mata/", "/sankalankarta/"] + [f"/mata/{x.name}/" for x in sorted((OUT / "mata").iterdir()) if x.is_dir()] + [f"/c/{n}/" for n in list(range(1, 66)) + list(range(66, len(D) + 1, 6))]
    JS = """()=>{const W=innerWidth,o=[];for(const x of document.querySelectorAll('#app *,.tabbar *')){const r=x.getBoundingClientRect();if(!r.width||r.right<=W+1)continue;let c=0;for(let q=x.parentElement;q;q=q.parentElement)if(getComputedStyle(q).overflowX!='visible'){c=1;break}if(!c)o.push(x.className||x.tagName)}return [document.documentElement.scrollWidth-W,o.slice(0,3)]}"""
    def _tak(g, js, sec):  # wait_for_function Promise का इंतज़ार नहीं करता, इसलिए खुद पूछते रहो
        for _ in range(sec * 4):
            if g.evaluate("async()=>!!(await (" + js + "))"): return
            g.wait_for_timeout(250)
        bad.append(f"{sec} सेकंड में नहीं हुआ: {js[:70]}")
    with sync_playwright() as p:
        b = p.chromium.launch()
        DHK = """()=>{const o=[];document.querySelectorAll('.vfh').forEach(h=>{const a=h.getBoundingClientRect(),w=document.createTreeWalker(h.parentElement,4);let n;if(a.width)while(n=w.nextNode()){if(h.contains(n)||!n.data.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const b of r.getClientRects())if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>6){o.push(n.data.trim().slice(0,30));break}}});return o.slice(0,3)}"""
        for w in (360, 390):
            c = b.new_context(viewport={"width": w, "height": 780}, is_mobile=True, has_touch=True, service_workers="block")
            c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            for u in P:
                g = c.new_page(); er = []; g.on("pageerror", lambda x: er.append(str(x)[:120]))
                g.goto(base + u, wait_until="load"); g.wait_for_timeout(250)
                if not u.startswith("/?"):  # v89: खोज वाला शीर्षक app.js के चलने के बाद भी वही (Google यही देखता है)
                    m_ = re.search(r"<title>(.*?)</title>", (OUT / u.split("?")[0].split("#")[0].strip("/") / "index.html").read_text(encoding="utf-8")) if (OUT / u.split("?")[0].split("#")[0].strip("/") / "index.html").exists() else None
                    if m_ and "?" not in u and " ".join(__import__("html").unescape(m_[1]).split()) != " ".join(g.title().split()): bad.append(f"शीर्षक बदल गया: {u} → {g.title()}")
                m = re.match(r"/c/(\d+)/", u)
                if m:
                    try:
                        g.wait_for_selector("#flow article", timeout=4000)
                        L = g.evaluate("n=>[...document.querySelectorAll('#flow article[data-n=\"'+n+'\"] .ln>span')].map(x=>x.textContent)", m.group(1))
                        if L != lines[int(m.group(1))] + purana.get(int(m.group(1)), []): bad.append(f"{u} {w}px: स्क्रीन पर पाठ अलग")
                    except Exception as x: bad.append(f"{u} {w}px: पाठ नहीं खुला {str(x)[:60]}")
                sw, off = g.evaluate(JS)
                if sw > 0 or off: bad.append(f"{u} {w}px: बाहर निकला {sw}px {off}")
                if w == 390 and g.query_selector("nav.hub"):  # v75: "इस पेज पर" के बटन से शीर्षक ऊपर की पट्टी के नीचे न छिपे
                    for x in g.evaluate("""()=>{const o=[],n=document.querySelector('nav.hub');document.querySelectorAll('nav.hub a[href^="#"]').forEach(a=>{const h=document.querySelector(a.getAttribute('href'));if(!h)return;h.scrollIntoView();if(scrollY+innerHeight<document.documentElement.scrollHeight-2&&h.getBoundingClientRect().top<n.getBoundingClientRect().bottom-1)o.push(a.getAttribute('href'))});scrollTo(0,0);return o}"""): bad.append(f"{u}: {x} दबाने पर शीर्षक छिपता है")
                dh = g.evaluate(DHK)
                if dh: bad.append(f"{u} {w}px: ♡ ने अक्षर ढके {dh}")
                if er: bad.append(f"{u} {w}px: JS {er}")
                g.close()
            c.close()
        # build वाला चिरजा-पेज और app.js वाला एक जैसे (65 के 65)
        c = b.new_context(viewport={"width": 360, "height": 780}, service_workers="block"); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
        g = c.new_page(); g.goto(base + "/chirja/", wait_until="load")
        NZ = """async n=>{const P=(h,s)=>new DOMParser().parseFromString(h,'text/html').querySelector(s);
          const f=x=>{x=x.cloneNode(true);['data-i','style'].forEach(k=>x.removeAttribute(k));x.classList.remove('fl','lnow');if(!x.className)x.removeAttribute('class');x.querySelectorAll('.vfh,.inst,.sgb').forEach(e=>e.remove());x.querySelectorAll('.sgl').forEach(e=>e.classList.remove('sgl'));x.querySelectorAll('img').forEach(e=>e.removeAttribute('src'));x.querySelectorAll('.gone').forEach(e=>e.classList.remove('gone'));x.querySelectorAll('[aria-pressed]').forEach(e=>e.removeAttribute('aria-pressed'));x.querySelectorAll('[href*=".pdf"]').forEach(e=>e.setAttribute('href',e.getAttribute('href').split('?')[0]));x.querySelectorAll('[class]').forEach(e=>e.setAttribute('class',e.getAttribute('class').trim()));return x.outerHTML};
          const s=f(P(await (await fetch('/c/'+n+'/')).text(),'#flow article'));
          document.querySelector('#res a[href="/c/'+n+'/"]').click();let j=null;for(let i=0;i<40&&!j;i++){await new Promise(r=>setTimeout(r,50));j=document.querySelector('#flow article[data-n="'+n+'"]')}
          if(!j)return 'नहीं खुला';j=f(P(j.outerHTML,'article'));if(s===j)return '';let i=0;while(s[i]===j[i])i++;return s.slice(Math.max(0,i-40),i+60)+' ≠ '+j.slice(Math.max(0,i-40),i+60)}"""
        for n in range(1, len(D) + 1):
            g.evaluate("async()=>{const q=document.getElementById('q'),r=document.getElementById('res'),f=r.firstElementChild;q.dispatchEvent(new Event('input'));for(let i=0;i<100&&r.firstElementChild===f;i++)await new Promise(z=>setTimeout(z,30))}")  # v74: सब चिरजाओं का पाठ अब माँगने पर उतरता है
            d = g.evaluate(NZ, n)
            if d: bad.append(f"चिरजा {n}: build और app.js का पेज अलग: {d}")
            g.goto(base + "/chirja/", wait_until="load"); g.wait_for_timeout(60)
        c.close()
        # बिना नेट: पहली बार सिर्फ़ मुख्य पेज खुला, फिर नेट बंद
        c = b.new_context(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True); c.route(re.compile(r"^https://"), lambda r: r.abort()); g = c.new_page(); g.goto(base + "/")
        _tak(g, "navigator.serviceWorker.controller&&caches.keys().then(async K=>{const k=K.find(x=>/^kc-[0-9a-f]{10}$/.test(x));return !!k&&!!(await (await caches.open(k)).match('/chirja/'))})", 40)  # v74: 15 सेकंड रुकने पर
        # v140: ग्रंथ अपने-आप नहीं उतरते; जो खोला वही रहता है
        g.goto(base + "/sahitya/isardas-ji/hariras/"); g.wait_for_timeout(1200)
        g.goto(base + "/c/6"); g.wait_for_timeout(500)
        if not g.url.endswith("/c/6/") or not g.query_selector(".ln"): bad.append(f"/c/6 (बिना /) नहीं खुला: {g.url}")
        c.set_offline(True)
        for u, js, need in (("/", "document.querySelectorAll('.doors a, .hub a, a').length", 20), ("/c/12/", "document.querySelectorAll('#flow article[data-n=\"12\"] .ln').length", len(lines[12])), ("/c/165/", "document.querySelectorAll('#flow article[data-n=\"165\"] .ln').length", len(lines[165])),
                            ("/chirja/", "document.querySelectorAll('#res li').length", len(D)), ("/sahitya/isardas-ji/hariras/", "document.querySelectorAll('.rread .ln, .rread p, .rd .ln, .ln').length", 100), ("/kalakar/", "document.querySelectorAll('[data-offline]').length", 1)):
            g = c.new_page(); er = []; g.on("pageerror", lambda x: er.append(str(x)[:120]))
            try: g.goto(base + u, timeout=9000); g.wait_for_timeout(900); k = g.evaluate(js)
            except Exception as x: k = -1; er.append(str(x)[:80])
            if k < need or er: bad.append(f"बिना नेट {u}: {k} (चाहिए {need}) {er}")
            g.close()
        c.close()
        # v140: बिना नेट सिर्फ़ वही खुले जो पहले खोला; भंडार 40 पेज से ऊपर न जाए
        c = b.new_context(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True); c.route(re.compile(r"^https://"), lambda r: r.abort()); g = c.new_page()
        try:
            g.goto(base + "/kosh/r/580/"); g.wait_for_function("navigator.serviceWorker.ready.then(()=>1)", timeout=30000); g.wait_for_timeout(1500)
            for i in range(1, 48): g.evaluate("u=>fetch(u)", f"/c/{i}/")
            for u in ("/kosh/r/580/", "/kosh/r/687/"): g.goto(base + u); g.wait_for_timeout(700)
            n = g.evaluate("caches.open('kc-pages').then(c=>c.keys()).then(k=>k.length)")
            if n > 41: bad.append(f"फ़ोन में {n} पेज जमा, हद 40")
            c.set_offline(True); g.goto(base + "/kosh/r/580/"); g.wait_for_timeout(400)
            if "दासोड़ी" not in g.evaluate("document.body.textContent"): bad.append("खोला हुआ पेज बिना नेट नहीं खुला")
        except Exception as x: bad.append(f"सीमित भंडार की जाँच: {str(x)[:140]}")
        # v180: बटन के पीछे छिपी पट्टी पहले बटन दबाकर खोलो
        # v140: पट्टी खिसकाओ तो बाकी कार्ड आएँ; अर्थ के तीनों बटन और छंद वाला बटन काम करे
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, service_workers="block"); c.route(re.compile(r"^https://"), lambda r: r.abort()); g = c.new_page()
        try:
            g.goto(base + "/"); g.wait_for_timeout(500)
            n = g.evaluate("async()=>{const o=[];for(const p of document.querySelectorAll('[data-pt][data-kul]')){const k=+p.dataset.kul,h=p.closest('[data-chp][hidden]');if(h)[...document.querySelectorAll('[data-chn]')].find(x=>x.dataset.chn===h.dataset.chp).click();p.scrollIntoView({block:'center'});await new Promise(r=>setTimeout(r,120));p.scrollLeft=260;for(let i=0;i<40&&p.children.length<k;i++)await new Promise(r=>setTimeout(r,60));o.push([k,p.children.length])}return o}")
            if len(n) < 8 or any(x != y for x, y in n): bad.append(f"पट्टी पूरी नहीं भरी: {n}")
            g.goto(base + "/kosh/r/2053/"); g.wait_for_timeout(500); DK = "()=>{const v=s=>[...document.querySelectorAll('.gr .mtl'+s)].filter(e=>e.offsetHeight).length;return [v(':not(.sr-s):not(.sr-v):not(.sr-p)'),v('.sr-s')]}"; AP = {}
            AP["b0"] = g.evaluate(DK)  # v202: शुरू में सिर्फ़ अर्थ
            if not AP["b0"][0] or AP["b0"][1]: bad.append(f"शुरू में सिर्फ़ अर्थ नहीं दिखता: {AP}")
            for x, d in (("1", "1"), ("b", "1"), ("0", "b")): g.evaluate("x=>document.querySelector('.arp [data-arth=\"'+x+'\"]').click()", d); g.wait_for_timeout(200); AP[x] = g.evaluate(DK)  # दोनों चालू → "शब्द व कथा" बंद → "अर्थ" बंद
            if AP["0"] != [0, 0] or not AP["b"][0] or AP["b"][1] or not (AP["1"][0] and AP["1"][1]): bad.append(f"अर्थ के बटन: {AP}")
            kx = g.evaluate("()=>{const k=document.querySelectorAll('.gr .kw')[2];k.scrollIntoView({block:'center'});const r=k.getClientRects()[0];return [r.x+r.width/2,r.y+r.height/2,document.documentElement.scrollWidth]}"); g.touchscreen.tap(kx[0], kx[1]); g.wait_for_timeout(250)
            if kx[2] > 390: bad.append(f"लंबे नाम वाले कवि की रचना {kx[2]}px चौड़ी")
            kb = g.evaluate("(document.getElementById('kwb')||{}).innerText||''")
            if "\n" not in kb: bad.append(f"शब्द दबाने पर अर्थ नहीं खुला: {kb!r}")
            g.evaluate("document.querySelector('.gr .arx').click()"); g.wait_for_timeout(150); z = g.evaluate(DK)
            if not z[0] or z[0] > 2: bad.append(f"एक छंद का अर्थ वाला बटन: {z}")
            g.reload(); g.wait_for_timeout(500)
            if g.evaluate(DK) != [0, 0]: bad.append("अर्थ की पसंद याद नहीं रही")
        except Exception as x: bad.append(f"पट्टी/अर्थ की जाँच: {str(x)[:160]}")
        c.close()
        c.close()
        # v74: खोज में वीडियो और छंद टुकड़ों से; Firebase बंद हो (हर जवाब 503) तो लौटने वाले को साइट फिर भी मिले
        c = b.new_context(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True); c.route(re.compile(r"^https://"), lambda r: r.abort()); g = c.new_page(); er = []; g.on("pageerror", lambda x: er.append(str(x)[:120]))
        try:
            g.goto(base + "/kosh/"); g.wait_for_timeout(300); g.goto(base + "/c/6/"); g.wait_for_function("navigator.serviceWorker.controller", timeout=20000); g.wait_for_timeout(1500)
            g.click(".usb"); g.fill("#uq", "नारायणदान रतनू"); g.wait_for_selector("#us2", timeout=15000); n = g.evaluate("[+document.querySelector('#us2 small').textContent, document.querySelectorAll('#us2 + div > ul .bjl').length]")
            if n[0] < 200 or n[1] != 6: bad.append(f"वीडियो-खोज: {n}")
            g.evaluate("document.querySelector('details[data-aur=v]').open=true"); g.wait_for_timeout(1500)
            if g.evaluate("document.querySelectorAll('details[data-aur=v] .bjl').length") < 30: bad.append("वीडियो-खोज: 'और वीडियो' नहीं खुले")
            g.fill("#uq", "परमेसर प्रणवि प्रणवि सरसति"); g.wait_for_timeout(900); g.click("[data-gkh]"); g.wait_for_selector("#us5", timeout=15000)
            if not g.query_selector('#us5 + ul a[href="/sahitya/prithviraj-rathore/veli/k/1/#c1"]'): bad.append("छंद-खोज: वेलि का पहला छंद नहीं मिला")
            srv.band = True
            for u, js, need in (("/c/6/", "document.querySelectorAll('.ln').length", 10), ("/c/140/", "document.querySelectorAll('.ln').length", len(lines[140])), ("/", "document.querySelectorAll('a').length", 20)):
                g.goto(base + u, timeout=15000); g.wait_for_timeout(1200); k = g.evaluate(js)
                if k < need or g.evaluate("getComputedStyle(document.querySelector('.top')).backgroundColor") == "rgba(0, 0, 0, 0)": bad.append(f"Firebase बंद, {u}: {k} (चाहिए {need})")
        except Exception as x: bad.append(f"v74 जाँच: {str(x)[:140]}")
        srv.band = False
        if er: bad.append(f"v74 जाँच: JS {er[:2]}")
        c.close()
        # फ़ोन का "वापस" बटन: खुली खिड़की बंद हो, पेज वही रहे
        c = b.new_context(viewport={"width": 360, "height": 780}, is_mobile=True, has_touch=True, service_workers="block"); c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
        g = c.new_page(); g.goto(base + "/kosh/r/12787/"); g.wait_for_timeout(400); x = g.locator(".gbd").first; x.scroll_into_view_if_needed(); x.tap(); g.wait_for_timeout(900)  # लेख का चित्र बड़े पर्दे में, पूरे नाप में
        if g.evaluate("(document.querySelector('.ptz img')||{}).naturalHeight||0") < 1200: bad.append("लेख का चित्र छूने पर पूरे नाप में नहीं खुला")
        g.go_back(); g.wait_for_timeout(300)
        if g.query_selector(".ptz") or not g.url.endswith("/kosh/r/12787/"): bad.append("वापस बटन: बड़ा चित्र बंद नहीं हुआ")
        g.close()
        for u in ("/", "/c/6/", "/kosh/", "/samaj/", "/about/", "/jagran/", "/sahitya/sanyaji-jhula/nagdaman/"):  # v99: ऊपर के बटन हर पेज पर, पट्टी के अंदर, दबाने लायक
            if not (OUT / u.strip("/") / "index.html").exists(): continue
            g = c.new_page(); g.goto(base + u); g.wait_for_timeout(300)
            x = g.evaluate("""()=>{const h=document.querySelector('.top').getBoundingClientRect(),o=[];for(const q of ['.hacc','.happ','.aab','.usb']){const n=document.querySelectorAll('.top '+q),r=n[0]&&n[0].getBoundingClientRect();if(n.length!==1||r.width<40||r.height<40||r.right>innerWidth||r.bottom>h.bottom)o.push(q+n.length)}return o}""")
            if x: bad.append(f"ऊपर के बटन {u}: {x}")
            if u == "/" and g.evaluate("[...document.querySelectorAll('.isr a')].some(a=>!a.pathname.startsWith('/sahitya/isardas-ji/')&&!/ईसरदास/.test((a.querySelector('small')||{}).textContent))"): bad.append("मुख्य पेज: ईसरदास जी की पट्टी में दूसरे कवि की रचना")
            g.close()
        for u in ("/", "/c/6/", "/kalakar/narayandan/", "/sahitya/isardas-ji/hariras/"):
            g = c.new_page(); g.goto(base + u); g.wait_for_timeout(500)
            for bt, sel in ((".usbig" if u == "/" else ".usb", ".usx"), (".tabbar .tsh", "#shs"), (".aab", "#aap")):
                g.click(bt); g.wait_for_selector(sel, timeout=3000); g.wait_for_timeout(120); g.go_back(); g.wait_for_timeout(250)
                if g.query_selector(sel) or not g.url.endswith(u): bad.append(f"वापस बटन {u} {bt}: खिड़की खुली या पेज बदला {g.url}")
            g.close()
        c.close()
        b.close()
    print(f"स्क्रीन: {len(P)} पेज × 360/390 px जाँचे")
# v127: कोई रचना बिना जोड़ के न रहे; जोड़ दोनों ओर से
import jod as _jod
for f in sorted((OUT / "kosh/r").glob("*/index.html")):
    _t = f.read_text("utf-8")
    if "भाग →" in _t: continue  # लंबे लेख का जोड़ आख़िरी भाग पर है
    if "इसी से जुड़ा" not in _t: bad.append(f"रचना बिना विषय और बिना माँ के: {f.parent.relative_to(OUT)} (data/kosh/vishay-jodo.json में लिखें)")
for _u, _n, _ in _jod.NAAM:
    if not (OUT / _u.strip("/") / "index.html").exists(): bad.append(f"नाम का जोड़ टूटा: {_n} {_u}")
for _a, _b in (("/kosh/r/1421/", "/sahitya/isardas-ji/"), ("/kosh/r/1419/", "/kosh/r/1526/"), ("/kosh/r/1526/", "/kosh/r/1419/"), ("/kosh/r/1508/", "/vishay/gogaji/")):
    if f'href="{_b}"' not in (OUT / _a.strip("/") / "index.html").read_text("utf-8"): bad.append(f"जोड़ नहीं मिला: {_a} → {_b}")
if 'href="/kosh/r/1421/"' not in (OUT / "sahitya/isardas-ji/index.html").read_text("utf-8"): bad.append("वापसी का जोड़ नहीं: ईसरदास जी → /kosh/r/1421/")
# पेज पर "Claude"/"एआई" शब्द नहीं (विक्रम जी, 27-12-2026, 20:03); YouTube के शीर्षक में आया "AI" अलग बात है
for f in OUT.rglob("*.html"):
    _t = f.read_text("utf-8")
    if re.search("Claude|एआई(?!आर)", _t): bad.append(f"पेज पर Claude/एआई लिखा है: {f.relative_to(OUT)}")
import kosh_jhalak as _KJH  # v144: ज्ञान-कोश की कोई रचना बिना झलक चुपचाप न छूटे
_o = json.loads(_KJH.OUT.read_text(encoding="utf-8")); _hk = {l.split("|")[0] for l in _KJH.HATH.read_text(encoding="utf-8").splitlines() if "||" in l}
_ch = [i for i in _KJH.rows() if str(i) not in _o and str(i) not in _hk]
if _ch: bad.append(f"ज्ञान-कोश की झलक छूटी (कारण jhalak-hath.txt में लिखो): {_ch[:8]}")
_ch = [i for i, (b, _) in _o.items() if (OUT / f"kosh/r/{i}/index.html").exists() and html.escape(b) not in (OUT / f"kosh/r/{i}/index.html").read_text(encoding="utf-8")]
if _ch: bad.append(f"झलक पेज पर नहीं: {_ch[:8]}")
print("\n".join(bad[:40]) or "✓ सब ठीक"); sys.exit(1 if bad else 0)
