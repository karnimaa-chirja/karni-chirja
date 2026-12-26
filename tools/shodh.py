"""v83 — चारण साहित्य पर शोध-प्रबंध: /sahitya/shodh/. डेटा data/shodh.json (शोधगंगा); शोध का पाठ यहाँ नहीं, सिर्फ़ सूची और उनका लिंक.
patti(कवि-id): उस कवि के पेज पर "इन पर शोध". sangrah.py बुलाता है."""
import html, json
import kavi_kosh as KK, ui

e = html.escape
B, G = "/sahitya/shodh/", []


def load(ROOT):
    if not G: G.extend(json.loads((ROOT / "data/shodh.json").read_text(encoding="utf-8"))["समूह"]); KK.DWAR.append(door())
def n(): return sum(len(L) for _, L in G)
def door(): return f'<a class="card srow" href="{B}"><span class="n">{ui.ic("book")}</span><span class="ax"><b>चारण साहित्य पर शोध</b><small>{n()} शोध-प्रबंध, विश्वविद्यालयों से</small></span><i class="cv">›</i></a>'
def pata(i):
    """S:id = कवि का पेज; K:/n: = कवि कोश की प्रविष्टि"""
    if i.startswith("S:"): return f"/sahitya/{i[2:]}/"
    return KK.spata(next(o for o in KK.L if o.get("पता") == i or f'n:{o["n"]}' == i))
def ek(x, k=True):
    u = pata(x[6]) if k and x[6] else ""
    return (f'<div class="kvk"><h3>{e(x[1])}</h3><p>{e(x[2])} · {e(x[3])}, {x[4]}</p><div class="kgx"><a class="kvl" href="{x[5]}" target="_blank" rel="noopener">शोधगंगा पर पढ़ें ›</a>'
            + (f'<a class="kvl" href="{u}">इन कवि का पेज ›</a>' if u else "") + "</div></div>")
def patti(k):
    L = [x for _, M in G for x in M if x[6] == "S:" + k]
    return f'<h2 class="sec">इन पर शोध</h2><div class="box kkb kgr">{"".join(ek(x, False) for x in L)}</div>' if L else ""


def build(put, crumbs, bc, S):
    h = "".join(f'<details class="kdx kgd"><summary>{e(g)} <small class="cnt">{len(L)}</small></summary><div class="box kkb kgr">{"".join(map(ek, L))}</div></details>' if len(L) > 10 else
                f'<h2 class="sec">{e(g)} <small class="cnt">{len(L)}</small></h2><div class="box kkb kgr">{"".join(map(ek, L))}</div>' for g, L in G)
    put(B, f"चारण साहित्य पर शोध-प्रबंध — {n()} पीएच.डी.", "करणी माता की चिरजाओं, डिंगल काव्य, बांकीदास, शक्तिदान कविया और विजयदान देथा पर विश्वविद्यालयों में हुए शोध, हिंदी में सूची और लिंक।",
        crumbs(("/sahitya/", "साहित्य"), (None, "शोध-प्रबंध")) + '<p class="intro">विश्वविद्यालयों में चारण साहित्य, देवियों और समाज पर हुए शोध। पूरा शोध शोधगंगा की सरकारी साइट पर मुफ़्त पढ़ा जा सकता है।</p>' + h
        + '<p class="gsrc"><b>स्रोत:</b> <a href="https://shodhganga.inflibnet.ac.in/" target="_blank" rel="noopener">शोधगंगा, INFLIBNET</a>। विषय हमने हिंदी में लिखे हैं। कोई शोध छूटा हो तो बताइए।</p>',
        "/sahitya/", "शोध-प्रबंध", f"{n()} शोध", ld=[bc(("साहित्य", "/sahitya/"), ("शोध-प्रबंध", B))])
    S.ENT.append(["page", B, "चारण साहित्य पर शोध-प्रबंध", f"{n()} पीएच.डी. · शोधगंगा", "shodhganga shodh phd thesis research पीएचडी शोधगंगा विजयदान देथा"])
