"""v79 — पुरानी रिकॉर्डिंग: /sahitya/suno/purani/. रूपायन संस्थान (जोधपुर) के संग्रह से, archive.org का player पेज के अंदर, दबाने पर ही.
डेटा data/purani-awaz.json. suno.py पेज बनवाता है; कवि के पेज पर patti(). लाइसेंस CC BY-NC 4.0: संस्थान का नाम हर जगह, कमाई नहीं."""
import html, json
import kosh, ui
e = html.escape
B = "/sahitya/suno/purani/"
KHAND, KAVI = [], {}
def aid(x): return x["id"].split(".")[-1].rsplit("-", 1)[0].lower()


def load(ROOT):
    if KHAND: return
    KHAND.extend(json.loads((ROOT / "data/purani-awaz.json").read_text(encoding="utf-8"))["खंड"])
    N = {str(i): n for n, i in json.loads((ROOT / "data/kosh/kavi-id.json").read_text(encoding="utf-8"))["नंबर"].items()}
    for _, L in KHAND:
        for x in L:
            for k in x.get("कवि", []): KAVI.setdefault(f"/sahitya/{k[2:]}/" if k[0] == "S" else kosh.LINK[N[k[2:]]], []).append(x)


def ginti(): return sum(1 + len(x.get("और", [])) for _, L in KHAND for x in L)
def btn(i, t, v=0, pl=0): return f'<button type="button" class="btn go arb" data-ar="{i}"' + (" data-vd" if v else "") + (" data-pl" if pl else "") + f'>{ui.ic("play")} {t}</button>'
def card(x):
    return (f'<div class="box arc" id="{aid(x)}"><h3>{e(x["t"])}</h3><p class="kvp">{e(" · ".join(y for y in (x["कब"], x["कितना"], "वीडियो" if x.get("v") else "आवाज़") if y))}</p><p><b>{e(x["आवाज़"])}</b></p><p>{e(x["x"])}</p>'
            + btn(x["id"], "देखिए" if x.get("v") else "सुनिए", x.get("v"), x.get("pl")) + "".join(btn(i, e(t)) for i, t in x.get("और", [])) + "</div>")
def patti(u):
    """कवि के पेज पर: उनकी आवाज़ या वाणी की पुरानी रिकॉर्डिंग"""
    return "".join(f'<a class="card srow" href="{B}#{aid(x)}"><span class="n">{ui.ic("play")}</span><span class="ax"><b>पुरानी रिकॉर्डिंग: {e(x["t"])}</b><small>{e(" · ".join(y for y in (x["कब"], x["कितना"]) if y))}, रूपायन संस्थान</small></span><i class="cv">›</i></a>' for x in KAVI.get(u, []))
def kavi_link(a): return f'<a class="kvl" href="{B}#{a}">पुरानी रिकॉर्डिंग सुनिए ›</a>' if a else ""
def door(): return f'<a class="card srow" href="{B}"><span class="n">{ui.ic("mic")}</span><span class="ax"><b>पुरानी रिकॉर्डिंग, 1977 से 2003</b><small>{ginti()} रिकॉर्डिंग: डिंगल कवियों की असली आवाज़</small></span><i class="cv">›</i></a>'
def build(put, crumbs):
    n = ginti(); ids = [f"r{i}" for i in range(1, len(KHAND) + 1)]; chh = ("माँ की स्तुति", "डिंगल छंद", "बातचीत")
    put(B, "पुरानी रिकॉर्डिंग: डिंगल कवियों की असली आवाज़, 1977 से 2003", f"रूपायन संस्थान, जोधपुर के संग्रह की {n} रिकॉर्डिंग: करणी माता और आवड़ माता के गीत, डिंगल छंद, डॉ. शक्तिदान कविया, डॉ. सीताराम लाळस और विजयदान देथा की आवाज़।",
        crumbs(("/sahitya/suno/", "सुनिए"), (None, "पुरानी रिकॉर्डिंग")) + '<nav class="hub" aria-label="इस पेज पर">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in zip(ids, chh)) + "</nav>"
        '<p class="intro">कोमल कोठारी जी और उनके साथियों ने गाँव-गाँव और गोष्ठियों में जो आवाज़ें सँभालीं, उनमें से चारण साहित्य की रिकॉर्डिंग। बटन दबाइए, यहीं चलेगी।</p>'
        + "".join(f'<h2 class="sec" id="{i}">{e(t)} <small class="cnt">{sum(1 + len(x.get("और", [])) for x in L)}</small></h2>{"".join(map(card, L))}' for i, (t, L) in zip(ids, KHAND))
        + '<p class="gsrc"><b>आभार:</b> रूपायन संस्थान, जोधपुर (कोमल कोठारी संग्रह)। ये रिकॉर्डिंग IGNCA के राष्ट्रीय दृश्य-श्रव्य संग्रह से archive.org पर CC BY-NC 4.0 लाइसेंस में खुली हैं और वहीं से चलती हैं।</p>', "/sahitya/suno/", "पुरानी रिकॉर्डिंग", f"{n} रिकॉर्डिंग, रूपायन संस्थान")
def ent(): return [["page", B, "पुरानी रिकॉर्डिंग", f"{ginti()} रिकॉर्डिंग, रूपायन संस्थान", "rupayan komal kothari कोमल कोठारी शक्तिदान कविया सीताराम लाळस विजयदान देथा विशनदान भादरेश"]]
def jaanch(OUT):
    t = (OUT / B.strip("/") / "index.html").read_text(encoding="utf-8"); return [f"पुरानी रिकॉर्डिंग पेज पर नहीं: {x['id']}" for _, L in KHAND for x in L if f'data-ar="{x["id"]}"' not in t]
