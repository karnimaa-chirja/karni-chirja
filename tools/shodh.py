"""v83 — चारण साहित्य पर शोध-प्रबंध: /sahitya/shodh/. डेटा data/shodh.json (शोधगंगा); शोध का पाठ यहाँ नहीं, सिर्फ़ सूची और उनका लिंक.
patti(कवि-id): उस कवि के पेज पर "इन पर शोध". sangrah.py बुलाता है.
v86: BAND = विक्रम जी को बाहर के लिंक की सूची नहीं चाहिए, मूल साहित्य साइट के अंदर चाहिए. पेज और सब लिंक बंद; data/shodh.json अब सिर्फ़ काम की सूची है (क्या पढ़कर लाना है)."""
import html, json
import kavi_kosh as KK, ui

e = html.escape
BAND = True
B, G, P = "/sahitya/shodh/", [], []  # P = पत्रिकाओं के लेख (v85): [क्रम, नाम, लेखक, पत्रिका, साल, लिंक, [कवि], पन्ना]


def load(ROOT):
    if G or BAND: return
    d = json.loads((ROOT / "data/shodh.json").read_text(encoding="utf-8")); G.extend(d["समूह"]); P.extend(d["पत्रिकाएँ"]); KK.DWAR.append(door())
def n(): return sum(len(L) for _, L in G)
def door(): return "" if BAND else f'<a class="card srow" href="{B}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>चारण साहित्य पर शोध और लेख</b><small>{n()} शोध-प्रबंध, {len(lk())} पत्रिका-लेख</small></span><i class="cv">›</i></a>'
def pata(i):
    """S:id = कवि का पेज; K:/n: = कवि कोश की प्रविष्टि"""
    if i.startswith("S:"): return f"/sahitya/{i[2:]}/"
    return KK.spata(next(o for o in KK.L if o.get("पता") == i or f'n:{o["n"]}' == i))
def ek(x, k=True):
    u = pata(x[6]) if k and x[6] else ""
    return (f'<div class="kvk"><h3>{e(x[1])}</h3><p>{e(x[2])} · {e(x[3])}, {x[4]}</p><div class="kgx"><a class="kvl" href="{x[5]}" target="_blank" rel="noopener">शोधगंगा पर पढ़ें ›</a>'
            + (f'<a class="kvl" href="{u}">इन कवि का पेज ›</a>' if u else "") + "</div></div>")
def lk(): return [x for _, M in P for x in M]
def nm(i): return next((k["नाम"] for k in KK.S.KV.values() if i == "S:" + k["id"]), "") or next(o["नाम"] for o in KK.L if f'n:{o["n"]}' == i)
def lekh(x, k=True):
    p = " · ".join(a for a in (x[2], ", ".join(b for b in (x[3], x[4]) if b), f"पन्ना {x[7]}" if x[7][:1].isdigit() else x[7]) if a)
    return (f'<div class="kvk" id="l{x[0]}"><h3>{e(x[1])}</h3><p>{e(p)}</p><div class="kgx"><a class="kvl" href="{e(x[5])}" target="_blank" rel="noopener">पत्रिका खोलें ›</a>'
            + ("".join(f'<a class="kvl" href="{pata(i)}">{e(nm(i))} ›</a>' for i in x[6]) if k else "") + "</div></div>")
def kosh_link(o):
    """कवि कोश की पंक्ति में: इस कवि पर लेख"""
    L = [x for x in lk() if f'n:{o["n"]}' in x[6] or (o.get("पता") or "-") in x[6]]
    return "".join(f'<a class="kvl" href="{B}#l{x[0]}">{"इनका शब्दकोश" if x[0] == 1 else "इन पर लेख"} ›</a>' for x in L[:1])
def patti(k):
    L = [x for _, M in G for x in M if x[6] == "S:" + k]; M = [x for x in lk() if "S:" + k in x[6]]
    t = "इन पर शोध और लेख" if L and M else "इन पर शोध" if L else "पत्रिकाओं में"
    return f'<h2 class="sec">{t}</h2><div class="box kkb kgr">{"".join(ek(x, False) for x in L)}{"".join(lekh(x, False) for x in M)}</div>' if L or M else ""



def build(put, crumbs, bc, S):
    if BAND: return
    h = "".join(f'<details class="kdx kgd"><summary>{e(g)} <small class="cnt">{len(L)}</small></summary><div class="box kkb kgr">{"".join(map(ek, L))}</div></details>' if len(L) > 10 else
                f'<h2 class="sec">{e(g)} <small class="cnt">{len(L)}</small></h2><div class="box kkb kgr">{"".join(map(ek, L))}</div>' for g, L in G)
    put(B, f"चारण साहित्य पर शोध और लेख — {n()} पीएच.डी., {len(lk())} पत्रिका-लेख", "करणी माता की चिरजाओं, डिंगल काव्य, बांकीदास, शक्तिदान कविया और विजयदान देथा पर विश्वविद्यालयों में हुए शोध, हिंदी में सूची और लिंक।",
        crumbs(("/sahitya/", "साहित्य"), (None, "शोध और लेख")) + '<p class="intro">विश्वविद्यालयों में चारण साहित्य, देवियों और समाज पर हुए शोध, और पुरानी राजस्थानी पत्रिकाओं के लेख। शोध शोधगंगा की सरकारी साइट पर और पत्रिकाएँ archive.org पर मुफ़्त पढ़ी जा सकती हैं।</p>' + h
        + "".join(f'<h2 class="sec">{e(g)} <small class="cnt">{len(M)}</small></h2><div class="box kkb kgr">{"".join(map(lekh, M))}</div>' for g, M in P)
        + '<p class="gsrc"><b>स्रोत:</b> <a href="https://shodhganga.inflibnet.ac.in/" target="_blank" rel="noopener">शोधगंगा, INFLIBNET</a>। विषय हमने हिंदी में लिखे हैं। कोई शोध छूटा हो तो बताइए।</p>',
        "/sahitya/", "शोध और लेख", f"{n()} शोध, {len(lk())} लेख", ld=[bc(("साहित्य", "/sahitya/"), ("शोध और लेख", B))])
    S.ENT.append(["page", B, "चारण साहित्य पर शोध और लेख", f"{n()} पीएच.डी. · {len(lk())} पत्रिका-लेख", "परम्परा जागती जोत मरु भारती शोध पत्रिका राजस्थान भारती डिंगल कोश patrika shodhganga shodh phd thesis research पीएचडी शोधगंगा विजयदान देथा"])
