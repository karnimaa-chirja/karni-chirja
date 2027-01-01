#!/usr/bin/env python3
"""संदर्भ (v199): हर रचना कहाँ से ली गई, सब पेजों पर एक ही ढाँचे में. नियम docs/SANDARBH.md
  python3 tools/sandarbh.py ginti    → कितनी रचनाओं का पन्ना, संपादक, प्रकाशक, साल लिखा है और कितना बाकी
  python3 tools/sandarbh.py suchi    → किस रचना में क्या भरना है
build इसी से बनाता है: रचना के ऊपर एक पंक्ति "कहाँ से", डिब्बे में पूरा "संदर्भ" और कॉपी का बटन, ज्ञान-कोश के पेज पर छपी पुस्तक का पन्ना, और /sahitya/sandarbh/.
डेटा: रचना का "पुस्तक", खंड का "पन्ना", data/sandarbh/pratiyan.json (और प्रतियाँ), पारी की बही (data/gherav/pari-katar.json + natija-thaila)."""
import functools, html, json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; e = html.escape
PRATI = json.loads((ROOT / "data/sandarbh/pratiyan.json").read_text(encoding="utf-8"))["और_प्रतियाँ"]; SITE = "https://karni-chirja.web.app"; U = "/sahitya/sandarbh/"
PANNE = json.loads((ROOT / "data/sandarbh/panne.json").read_text(encoding="utf-8"))
JIG = "चारण साहित्य का इतिहास, भाग 2"
def panna(r, m=None):
    """छपा पन्ना: खंड का अपना, नहीं तो पुस्तक का, नहीं तो नोट में लिखा"""
    p = r.get("पुस्तक") or {}; k = f'{r["कवि"]}/{r["id"]}'; x = (m or {}).get("पन्ना") or PANNE["गीत"].get(k, {}).get(str((m or {}).get("गीत_अंक"))) or p.get("पन्ना", "") or PANNE["रचना"].get(k, "") or ("हर गीत के साथ लिखे हैं" if k in PANNE["गीत"] else "")
    if not x and (z := re.search(r"पन्न(?:ा|े) ((?:अंक |गुजराती )?[^।]*?\d[^।]*)।", p.get("नोट", ""))) and "इस प्रति में नह" not in z[1]: x = z[1]
    return x.replace(" से हैं", "").strip()
def prpn(x): return x if "हर गीत" in x else f"पृ. {x}"
def darja(r):
    """भरोसा, तीन दर्जे (docs/SANDARBH.md): डेटा से निकलता है, हाथ से नहीं"""
    p = r.get("पुस्तक")
    if r.get("घेराव"): return "छपे पन्ने से दो बार मिलाया"
    if p: return "छपी पुस्तक से पढ़ा; पन्ना साथ लिखा है" if panna(r) else "छपी पुस्तक से पढ़ा; पन्ने का नंबर जोड़ना बाकी"
    return "संग्रह से लिया; छपी पुस्तक से मिलाना बाकी"
def pustak(p, pn=""): return ", ".join(x for x in (f'“{p["नाम"].strip("“”")}”' if "“" not in p["नाम"] else p["नाम"], f'सं. {p["संपादक"]}' if p.get("संपादक") else "", p.get("प्रकाशक", ""), str(p["साल"]), prpn(pn) if pn else "") if x)
def gin(n): return f"{n} रचना{'एँ' if n > 1 else ''}"
def bhejne(r): return ", ".join(r.get("भेजा", [])[:2])
def pankti(r, m=None):
    """रचना के नाम के नीचे, हमेशा दिखने वाली एक पंक्ति"""
    p = r.get("पुस्तक"); pn = panna(r, m)
    t = (f'{p["नाम"].split(" (")[0]}' + (f', सं. {p["संपादक"].split(",")[0]}' if p.get("संपादक") else "") + f', {p["साल"]}' + (f', {prpn(pn)}' if pn and len(pn) < 24 else "")) if p else "charans.org का संग्रह" + (f' ({bhejne(r)})' if bhejne(r) else "")
    if p and not pn and (m or {}).get("गीत"): t += f', गीत {m["गीत"]}'
    return f'<p class="skr ndr"><b>कहाँ से:</b> {e(t)}</p>'
def uddharan(kavi, naam, p, pn, u): return f'{kavi}, “{naam}”. ' + (pustak(p, pn) if p else "charans.org का संग्रह") + f'. करणी माँ की चिरजाएँ, {SITE}{u}'
def dibba(r, kavi, u):
    """"अन्य जानकारी" वाले डिब्बे के भीतर पूरा संदर्भ"""
    p = r.get("पुस्तक"); pn = panna(r); L = [("मूल पाठ", pustak(p, pn) if p else "charans.org का संग्रह" + (f'; भेजने वाले {bhejne(r)}' if bhejne(r) else "")), ("भरोसा", darja(r))]
    if p and not pn: L.append(("पन्ना", "अभी नहीं लिखा"))
    return ('<h3 class="ndh">संदर्भ</h3><dl class="box shry">' + "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in L) + "</dl>" + pratiyan(f'{r["कवि"]}/{r["id"]}')
            + f'<p class="ndb noprint"><button type="button" class="chip" data-ndr="{e(uddharan(kavi, r["शीर्षक"], p, pn, u))}">संदर्भ कॉपी करें</button> <a class="chip" href="{U}">सभी संदर्भ ग्रंथ ›</a></p>')
@functools.cache
def chhapi():
    """नक्शाघर (v206): साइट का जो गीत या ग्रंथ किसी और छपी किताब में भी मिला. सिर्फ़ वे किताबें, जिनका पन्ना ख़ुद खोलकर देखा है {पाठ: [(छपा नाम, पन्ना, नाम, कवि)]}"""
    import nakshaghar as ng
    O, D = ng.lo_(), ng.hath(); o = defaultdict(list); R = {f'{r["कवि"]}/{r["id"]}': (r.get("पुस्तक") or {}).get("नाम", "") for r in sab()}
    for x in O["गीत"] + [{**y, "स्कैन": s, "कवि": g["कवि"]} for s, g in O["ग्रंथ"].items() for y in g["टुकड़े"] if isinstance(y, dict)]:
        q = D["ग्रंथ"].get(x["स्कैन"], {}).get("छपा_नाम")
        if not q or x["स्कैन"] not in D["पन्ना_देखा"] or x.get("छपा", [None])[0] is None: continue
        for u in x.get("साइट", {}):
            k = u.replace("sangrah/rachna/", "").replace("kosh/paath/", "")
            if R.get(k, "").split(" (")[0] != q[0]: o[k].append((", ".join(y for y in (f"“{q[0]}”", *q[1:]) if y), "-".join(str(y) for y in dict.fromkeys(x["छपा"])), re.sub(r"^गीत [^:]*: ?(गीत )?|^कोश \d+ |, नायक:.*| \(.*?\)", "", x["नाम"]).strip(), re.sub(r" ?\(.*", "", x["कवि"])))
    return {k: sorted(set(v)) for k, v in o.items()}
def chhapi_li(k): return "".join(f'<li><b>छपी पुस्तक:</b> {e(a)}, पृ. {e(p)}. <small>{e(", ".join(y for y in dict.fromkeys((n, c)) if y))}</small></li>' for a, p, n, c in chhapi().get(k, []))
def pratiyan(k):
    L = PRATI.get(k, []); C = chhapi_li(k)
    return '<h3 class="ndh">यह रचना और कहाँ है</h3><ul class="ndl">' + "".join(f'<li><b>{e(a)}:</b> {e(b)}' + (f', ग्रंथ-संख्या {e(c)}' if c else "") + (f'. {e(d)}' if d else "") + f'. <small>{e(s)}</small></li>' for a, b, c, d, s, _ in L) + C + '</ul>' if L or C else ""
@functools.cache
def kosh():
    """ज्ञान-कोश के जिस लेख में जो रचना आई है, वह जिज्ञासु जी की छपी पुस्तक में किस पन्ने पर है: पारी की बही से अपने-आप"""
    import pari
    K = pari.lo_()["चीज़ें"]; O = defaultdict(list)
    for i, r in pari.sab().items():
        x = K.get(i, {}); m = re.search(r"पृ\. ?(\d+)", r["पन्ने"] or "")
        if "401026" in (r["हस्तप्रति_नंबर_या_अंक"] or "") and m and x.get("श्रेणी") == "hai" and x.get("देखा", [0, "सही"])[1] == "सही":
            for y in [z for z in x.get("साइट", []) if z.startswith("kosh/paath/")][-1:]: O[int(y.split("/")[-1])].append((int(m[1]), re.split(r" \(|;|: नई| - नई", r["रचना_या_ग्रंथ"])[0], re.split(r" \(", r["कवि_या_लेखक"])[0]))
    return {k: sorted(set(v)) for k, v in O.items()}
def kosh_dibba(i):
    L = kosh().get(i, []); C = chhapi_li(str(i))
    return '<h3 class="ndh">छपी पुस्तक में</h3>' + (f'<p class="ndp">“{JIG}”, डॉ. मोहनलाल जिज्ञासु, जैन ब्रदर्स, जोधपुर</p><ul class="ndl">' + "".join(f'<li>पृ. {n}: {e(a)}' + (f', {e(b)}' if b else "") + '</li>' for n, a, b in L) + '</ul>' if L else "") + (f'<p class="ndp">इस पेज की ये रचनाएँ इन पुस्तकों में भी छपी हैं, पहली पंक्ति से मिलाई हुई:</p><ul class="ndl">{C}</ul>' if C else "") + f'<p class="ndb noprint"><a class="chip" href="{U}">सभी संदर्भ ग्रंथ ›</a></p>' if L or C else ""


def pej(put, RC, KV, base, extra=()):
    """/sahitya/sandarbh/: हर पुस्तक, और उससे ली हुई हमारी रचनाएँ. बाहर का कोई लिंक नहीं (v86)"""
    G = defaultdict(list); nahi = []
    for r in RC.values():
        p = r.get("पुस्तक")
        if p: G[p["नाम"].split(" (")[0].split(", वर्ष")[0].split(", अंक")[0]].append(r)
        else: nahi.append(r)
    ek = lambda r: f'<a class="chip" href="{base(r)}">{e(r["शीर्षक"])}' + (f' <small>{e(prpn(panna(r)))}</small>' if panna(r) and len(panna(r)) < 16 else "") + '</a>'
    def kitab(n, L):
        p = L[0]["पुस्तक"]; s = sorted({str(x["पुस्तक"]["साल"]) for x in L})
        return f'<details class="kdx"><summary>{e(re.sub("[“”]", "", n))} <small>{gin(len(L))}</small></summary><p class="ndp">' + e("; ".join(x for x in (f'संपादक {p["संपादक"]}' if p.get("संपादक") else "संपादक का नाम पता नहीं", p.get("प्रकाशक", ""), ", ".join(s)) if x)) + '</p><div class="chips wrapc">' + "".join(map(ek, L)) + '</div></details>'
    H = defaultdict(list)
    for k, L in PRATI.items():
        for a, b, c, d, s, _ in L:
            if a == "हस्तप्रति": H[b, s.split(", पृ.")[0]].append((k, c))
    NM = {f'{r["कवि"]}/{r["id"]}': (r["शीर्षक"], base(r)) for r in RC.values()} | dict(extra)
    hh = "".join(f'<details class="kdx"><summary>{e(b)} <small>{gin(len(L))}</small></summary><p class="ndp">{e(s)}</p><ul class="ndl">' + "".join(f'<li><a href="{NM[k][1]}">{e(NM[k][0])}</a>: ग्रंथ-संख्या {e(c)}</li>' for k, c in L if k in NM) + '</ul></details>' for (b, s), L in H.items())
    n = sum(map(len, G.values())); pn = sum(bool(panna(r)) for L in G.values() for r in L)
    put(U, "संदर्भ ग्रंथ — कौन-सी रचना कहाँ से ली गई", "साइट की हर मूल रचना किस पुस्तक, पत्रिका या हाथ की लिखी पोथी से है: नाम, संपादक, प्रकाशक, साल और पन्ना।",
        f'<p class="intro">यहाँ की हर मूल रचना कहाँ से ली गई, वह यहाँ है। {len(G)} छपी पुस्तकों और पत्रिकाओं से {n} रचनाएँ, जिनमें {pn} पर पन्ने का नंबर भी लिखा है। {len(nahi)} रचनाएँ charans.org के संग्रह से हैं; उन्हें छपी पुस्तक से मिलाना बाकी है।</p>'
        + '<h2 class="sec">छपी पुस्तकें और पत्रिकाएँ</h2>' + "".join(kitab(k, L) for k, L in sorted(G.items(), key=lambda x: (-len(x[1]), x[0]))) + '<h2 class="sec">हाथ की लिखी पोथियाँ</h2><p class="ndp">इन रचनाओं की पुरानी हस्तप्रतियाँ इन भंडारों में हैं। ग्रंथ-संख्या उन्हीं की छपी सूची से है।</p>' + hh
        + f'<h2 class="sec">संग्रह से</h2><details class="kdx"><summary>charans.org का संग्रह <small>{len(nahi)} रचनाएँ</small></summary><div class="chips wrapc">{"".join(map(ek, nahi))}</div></details>', "/sahitya/", "संदर्भ ग्रंथ", "कौन-सी रचना कहाँ से")


def sab():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data/sangrah/rachna").glob("*/*.json"))]
def kami(r):
    p = r.get("पुस्तक"); return ["छपी पुस्तक"] if not p else [x for x in ("संपादक", "प्रकाशक", "साल") if not p.get(x)] + ([] if panna(r) else ["पन्ना"])
def jaanch(OUT, bad):
    """check_site: हर रचना पर "कहाँ से" और संदर्भ; पारी से लगी नई रचना का संदर्भ पूरा हो"""
    for r in sab():
        f = OUT / f'sahitya/{r["कवि"]}/{r["id"]}/index.html'; t = f.read_text(encoding="utf-8") if f.exists() else ""; u = f'{r["कवि"]}/{r["id"]}'
        if 'class="skr ndr"' not in t or "data-ndr=" not in t: bad.append(f"संदर्भ नहीं दिखता: {u}")
        if r.get("घेराव") and kami(r): bad.append(f"नई रचना का संदर्भ अधूरा: {u}: {kami(r)}")
        if (u in PRATI or u in chhapi()) and "यह रचना और कहाँ है" not in t: bad.append(f"और प्रतियाँ नहीं दिखतीं: {u}")
    for i in {*map(str, kosh()), *(k for k in chhapi() if k.isdigit())}:
        if "छपी पुस्तक में</h3>" not in (OUT / f"kosh/r/{i}/index.html").read_text(encoding="utf-8"): bad.append(f"कोश के लेख पर पुस्तक का पन्ना नहीं: {i}")


if __name__ == "__main__":
    a = sys.argv[1:] or ["ginti"]; R = sab()
    if a[0] == "ginti":
        k = [r for r in R if r.get("पुस्तक")]; print(f"मूल रचनाएँ {len(R)}: छपी पुस्तक से {len(k)}, उनमें पन्ना {sum(bool(panna(r)) for r in k)}, संपादक {sum(bool(r['पुस्तक'].get('संपादक')) for r in k)}; सिर्फ़ संग्रह से {len(R) - len(k)}. और प्रतियाँ {len(PRATI)} रचनाओं की, ज्ञान-कोश के {len(kosh())} लेखों पर {sum(map(len, kosh().values()))} रचनाओं के पन्ने")
    else:
        for r in R:
            if kami(r): print(f'{r["कवि"]}/{r["id"]}: {", ".join(kami(r))}')
