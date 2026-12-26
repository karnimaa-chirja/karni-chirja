"""v82 — गुजरात और कच्छ: /samaj/kavi/gujarat/ (वहाँ के चारण कवि, कंठ और कहनी वाले, वीडियो) और /samaj/bhuj/ (भुज की पाठशाला).

डेटा data/kavi-kosh/gujarat.json और bhuj.json; कवि kavi.json के नंबर से, लेख ज्ञान-कोश से, आवाज़ data/sahitya-video.json से. sangrah.py बुलाता है."""
import html, json, re
import kavi_kosh as KK, kosh, suno, ui

e = html.escape
B, BH = KK.B + "gujarat/", "/samaj/bhuj/"
G, D, RI = {}, {}, {}
KANTH = [("k:મેઘાણંદ ગઢવી", "मेघाणंद गढवी", "छत्रावा के कथाकार; रात-रात भर लोकवार्ता"), ("k:મેરૂભા ગઢવી", "मेरुभा गढवी", "उनके बेटे; काग बापू के गीत गाँव-गाँव पहुँचाए"), ("k:રાજભા ગઢવી", "राजभा गढवी", "गीर के लोक-कलाकार")]


def load(ROOT):
    if G: return
    G.update(json.loads((ROOT / "data/kavi-kosh/gujarat.json").read_text(encoding="utf-8"))); D.update(json.loads((ROOT / "data/kavi-kosh/bhuj.json").read_text(encoding="utf-8")))
    KK.GUJ.update(G["कवि"]); KK.DWAR.append(door())
def kavi_n(): return len(G["कवि"])
def door(): return f'<a class="card srow" href="{B}"><span class="n">{ui.ic("group")}</span><span class="ax"><b>गुजरात और कच्छ के चारण कवि</b><small>{kavi_n()} कवि, उनके पद और डायरो</small></span><i class="cv">›</i></a>'
def bdoor(): return f'<a class="card srow" href="{BH}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>भुज की पाठशाला</b><small>जहाँ दो सौ साल तक कविता सिखाई गई</small></span><i class="cv">›</i></a>'
def row(u, a, b, i="pen"): return f'<a class="card srow" href="{u}"><span class="n">{ui.ic(i)}</span><span class="ax"><b>{e(a)}</b><small>{e(b)}</small></span><i class="cv">›</i></a>'
def lekh(i):
    r = next(r for r in kosh.load(None)["rows"] if r["id"] == i); return row(f"/kosh/r/{i}/", r["t"], r["p"] or r["v"], "book")


def build(put, crumbs, bc, S):
    N = {o["n"]: o for o in KK.L}; M = [N[n] for n in G["कवि"]]; RI.update({r[0]: r for r in suno.R})
    pg = [o for o in M if o["u"]]; pg.sort(key=lambda o: (KK.kram(o), o["दौर"] or 9, o["n"])); n = len(M)
    dn = {k: [o for o in M if o["दौर"] == d and not o["u"]] for d, k in KK.DAUR}
    vp = "".join(f'<h3 class="sdh">{e(x["नाम"])}</h3><p class="intro">{e(x["परिचय"])}</p><div class="hs gvs">{"".join(suno.card(RI[v]) for v in x["v"] if v in RI)}</div>' for x in G["पट्टियाँ"] if any(v in RI for v in x["v"]))
    ginti = lambda o: f'{o["ginti"]} रचनाएँ' if o.get("ginti", 0) > 1 else "1 रचना" if o.get("ginti") else "इनका पेज"
    kanth = "".join(row(kosh.LINK[k[2:]], a, b, "mic") for k, a, b in KANTH if k[2:] in kosh.LINK)
    put(B, f"गुजरात और कच्छ के चारण कवि — {n} कवि", f"महात्मा ईसरदास से दुला भाया काग, कवि दाद और दान अलगारी तक: गुजरात, कच्छ और सौराष्ट्र के {n} चारण कवि, उनकी रचनाएँ और वीडियो।",
        crumbs(("/samaj/", "चारण समाज"), (KK.B, "कवि कोश"), (None, "गुजरात और कच्छ")) + f'<p class="intro">जामनगर, भावनगर, भुज और मोरबी के दरबारों से लेकर आज के डायरो तक। जिनकी रचनाएँ साइट पर हैं, उनका नाम दबाइए।</p>'
        '<nav class="hub" aria-label="इस पेज पर"><a href="#padho">रचनाएँ</a><a href="#suno">सुनिए</a><a href="#kavi">बाकी कवि</a></nav>'
        f'<h2 class="sec" id="padho">जिनकी रचनाएँ यहीं पढ़ सकते हैं <small class="cnt">{len(pg)}</small></h2><div class="kkg">' + "".join(f'<a class="card kkc" href="{o["u"]}"><b>{e(o["नाम"])}</b><small>{e(ginti(o))}</small><em>{e(" · ".join(x for x in (o.get("गाँव", ""), o["काल"]) if x))}</em></a>' for o in pg) + "</div>"
        + bdoor() + (f'<h2 class="sec">कंठ और कहनी</h2>{kanth}' if kanth else "") + f'<h2 class="sec" id="suno">सुनिए</h2>{vp}<p class="sbk"><a class="btn go" href="{suno.B}gujarati/">गुजराती चारणी साहित्य के सब वीडियो</a></p>'
        + f'<h2 class="sec" id="kavi">कवि कोश में और नाम <small class="cnt">{sum(map(len, dn.values()))}</small></h2>' + "".join(f'<h3 class="sdh">{k} <small>{len(Q)}</small></h3><div class="box kkb">{"".join(f"""<div class="kvk"><h3><a href="{KK.spata(o)}">{e(o["नाम"])}</a>{f" <small>{e(o['काल'])}</small>" if o["काल"] else ""}</h3>{f"<p class=kvp>{e(o['रचना'].replace('; ', ', '))}</p>" if o.get("रचना") else ""}</div>""" for o in Q)}</div>' for k, Q in dn.items() if Q)
        + f'<p>{KK.bhul("छूटा हुआ नाम भेजिए", "गुजरात का यह नाम छूट गया है")}</p>', KK.B, "गुजरात और कच्छ के कवि", f"{n} कवि", ld=[bc(("चारण समाज", "/samaj/"), ("कवि कोश", KK.B), ("गुजरात और कच्छ", B))])
    S.ENT.append(["page", B, "गुजरात और कच्छ के चारण कवि", f"{n} कवि · कवि कोश", "gujarat kutch saurashtra kathiyawad charan kavi गुजराती सौराष्ट्र काठियावाड़ डायरो " + " ".join(x["नाम"] for x in G["पट्टियाँ"])])
    # भुज की पाठशाला
    def vid(k, nm, x):
        t, _, v = k.partition(":"); u = S.kbase(v) if t == "S" else KK.spata(N[int(v)]) if t == "n" else f"/kosh/r/{v}/" if t == "k" else ""
        return row(u, nm, x, "pen") if u else f'<div class="card srow"><span class="n">{ui.ic("pen")}</span><span class="ax"><b>{e(nm)}</b><small>{e(x)}</small></span></div>'
    P = lambda L: "".join(f"<p>{e(x)}</p>" for x in L); LI = lambda L: f'<div class="box kprc">{P(L)}</div>'
    ach = "".join(f'<h3 class="sdh">{e(h)}</h3><div class="chips wrapc">' + "".join(f'<a class="chip" href="{KK.spata(N[x[1]])}">{e(x[0])}</a>' if isinstance(x, list) else f'<span class="chip">{e(x)}</span>' for x in L) + "</div>" for h, L in D["आचार्य"])
    kv = "".join(f'<p><b><a href="{KK.B}{i}/">{e(s)}</a>:</b> {e(", ".join(L))}</p>' for s, i, L in D["कवि"]); film = "".join(suno.card(RI[v]) for v in G["भुज_वीडियो"] if v in RI)
    put(BH, "भुज की पाठशाला — कच्छ में कविता की पढ़ाई, 1749 से 1948", "कच्छ के महाराव लखपतजी की खोली वह पाठशाला, जहाँ दो सौ साल तक चारण और दूसरे कवि छंद, डिंगल और पिंगल सीखते रहे: आचार्य, पढ़ाई, परीक्षा और कवि।",
        crumbs(("/samaj/", "चारण समाज"), (None, "भुज की पाठशाला")) + f'<div class="box kprc">{P(D["परिचय"])}</div><div class="box kprc"><dl class="bht">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in D["तथ्य"]) + "</dl></div>"
        + (f'<h2 class="sec">देखिए</h2><div class="kgal">{film}</div>' if film else "") + f'<h2 class="sec">कैसी पढ़ाई थी</h2>{LI(D["पढ़ाई"])}<h2 class="sec">परीक्षा और कवि की पदवी</h2>{LI(D["परीक्षा"])}<h2 class="sec">किसने पढ़ाया</h2>{ach}'
        f'<h2 class="sec">यहाँ पढ़े हुए</h2>{"".join(vid(*x) for x in D["विद्यार्थी"])}<h2 class="sec">पाठशाला के चारण कवि</h2><p class="intro">पाठशाला की ग्रंथ-सूची से, शाखा के हिसाब से। वहाँ 325 ग्रंथों के नाम हैं।</p><div class="box kprc">{kv}</div><p class="sbk"><a class="btn go" href="/kosh/r/12494/">पूरी ग्रंथ-सूची पढ़िए</a></p>'
        f'<h2 class="sec">कहाँ चली, कैसे बंद हुई</h2><div class="box kprc"><p>{e(D["जगहें"])}</p>{P(D["अंत"])}</div><h2 class="sec">पूरे लेख</h2>{"".join(map(lekh, D["लेख"]))}{door()}'
        f'<h2 class="sec">स्रोत</h2><div class="box kprc">{P(D["स्रोत"])}</div>', "/samaj/", "भुज की पाठशाला", "जहाँ कवि बनाए जाते थे", ld=[bc(("चारण समाज", "/samaj/"), ("भुज की पाठशाला", BH))])
    S.ENT.append(["page", BH, "भुज की पाठशाला", "कच्छ में कविता की पढ़ाई", "bhuj kutch pathshala lakhpat brajbhasha व्रजभाषा ब्रजभाषा काव्यशाला कनककुशल शंभुदान लखपत पोशाळ"])


def jaanch(OUT):
    bad = []
    for u in (B, BH):
        t = (OUT / u.strip("/") / "index.html").read_text(encoding="utf-8")
        for h in set(re.findall(r'href="(/[^"#?]*)', t)):
            if not (OUT / h.strip("/")).exists(): bad.append(f"गुजरात: {u} से टूटा लिंक {h}")
        if re.search(r"(?<!\d)[6-9]\d{9}(?!\d)", re.sub(r"9195\d+|9509553600", "", re.sub(r"<script.*?</script>", "", t, flags=re.S))): bad.append(f"गुजरात: फ़ोन नंबर {u}")
    return bad
