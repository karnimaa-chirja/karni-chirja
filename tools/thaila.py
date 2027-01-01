#!/usr/bin/env python3
"""अगला थैला (v212): कोई भी Duet खाता ख़ाली हो, एक आदेश से उसका पूरा काम, एक ZIP और एक छोटा संदेश. नक्शाघर (tools/nakshaghar.py) से जुड़ा हुआ.
  python3 tools/thaila.py katar                   → कतार: कौन-सा काम किस क्रम में, किसके पास
  python3 tools/thaila.py bana [नाम] [फ़ोल्डर]       → अगला (या बताया हुआ) थैला: <फ़ोल्डर>/<नाम>-Duet-ko.zip, भीतर SANDESH.txt (और मिलान हो तो साइट का पाठ); साथ में विक्रम जी के भेजने का संदेश
  python3 tools/thaila.py diya <नाम> "<किसे>"      → दे दिया (नक्शाघर की किस्त भी "दी")
  python3 tools/thaila.py aayi <नाम> "<क्या मिला>"  → लौट आया
कतार data/gherav/thaila.json. किस्म: "पढ़ो" = नया पाठ नक्शाघर से (चाबी, पन्ने); "मिलान" = साइट की रचना को छपी पुस्तक से मिलाना (रचना, स्कैन, n, छपा).
नतीजा: पढ़ो → docs/dingal-granth/pari/; मिलान → tools/chhapa.py. एक खाते को एक समय में एक ही थैला."""
import contextlib, io, json, re, sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "tools")); import nakshaghar as ng, pari
F = R / "data/gherav/thaila.json"; J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def rakho(D): F.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
MS = """जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।
यह नया काम है, नाम "{nm}"। शुरू करने की मेरी पूरी हाँ है। इस बातचीत का कोई पुराना काम मत उठाना।

काम: "{sh}" ({kv}) मेरी वेबसाइट पर है, पर इंटरनेट के एक लेख से लिया हुआ। अब इसकी छपी पुस्तक मिल गई है। पुस्तक के पन्ने से पूरा पाठ पढ़कर लिखना है, ताकि लोगों को वही दिखे जो किताब में छपा है।
पुस्तक: {ch}
पन्ने: चित्र n{a} से n{b} ({g} पन्ने), छपे {c}
चित्र, cloud browser में: https://archive.org/download/{s}/page/n{a}_w1600.jpg (n का नंबर एक-एक बढ़ाते जाओ)
साथ की फ़ाइल site-ka-path.txt में वह पाठ है जो आज साइट पर है ({k} छंद)। **पहले पन्ना पढ़ो और लिखो, उसके बाद ही इस फ़ाइल से मिलाओ।** इससे अक्षर मत लो।
{kh}
पढ़ने के नियम:
1. हर पन्ना बड़ा करके देखो। जैसा छपा है वैसा ही लिखो, छपाई की भूल भी मत सुधारो, नीचे "~" में लिखो। सिर्फ़ ल़ → ळ और अै → ऐ।
2. इन पर धोखा होता है: प/ष/य, ब/व, घ/ध, भ/म, म/स, त्र/व, झ/भ, ी/ो, ल/ळ, अनुस्वार।
3. अक्षर पक्का न हो तो {{?}}। अंदाज़ा कभी नहीं।
4. हर 5 पन्ने पर वे ही पन्ने फिर खोलकर पंक्ति-पंक्ति मिलाओ।
5. पन्ने पर छपी टीका, अर्थ, शब्दार्थ और पाद-टिप्पणी पूरी लिखो, ज्यों की त्यों। कुछ मत छोड़ो।

फ़ाइल {nm}.txt का रूप:
[n{a} = छपा नंबर]
1|पहली पंक्ति|दूसरी पंक्ति|…
%छपी टीका या शब्दार्थ
^पाद-टिप्पणी या पाठ-भेद
~छपाई की भूल या कोई बात
=साइट का कौन-सा छंद (नंबर), या "साइट पर नहीं"; बड़ा फ़र्क़ हो तो एक पंक्ति में

एक समय में एक पन्ना, सहायक नहीं, दो काम साथ नहीं। हर 5 पन्ने पर अब तक की फ़ाइल दे दो, फिर बिना पूछे आगे चलो।
पूरा होने पर {nm}-natija.zip में {nm}.txt और 5 पंक्ति की रिपोर्ट (कितने पन्ने, कितने छंद, कहाँ {{?}}, साइट पर कितने छंद नहीं थे, क्या छूटा), और रुक जाओ।
GitHub, वेबसाइट या मेरे किसी ऐप को मत छूना।
"""
def site_path(p):
    d = J(R / f"data/sangrah/rachna/{p}.json"); o = [f"# {d['शीर्षक']}: साइट पर आज का पाठ"]; n = 0
    for z in d["खंड"]:
        if z.get("t"): o.append("= " + z["t"])
        for c in z["p"]:
            if c.get("s"): o.append(": " + c["s"])
            elif c.get("l"): n += 1; o.append(f"{n}|" + "|".join(re.sub("<[^>]*>", "", x) for x in c["l"]))
    return d, n, "\n".join(o) + "\n"
def bana(nm="", kahan="/home/claude/kaam/dena"):
    D = J(F); K = D["कतार"]; x = next(k for k in K if (k["नाम"] == nm if nm else k["हालत"] == "बाकी")); nm = x["नाम"]; A = {}; H = ng.hath()
    if x["किस्म"] == "पढ़ो":
        L = [k for k in H["किस्त"] if k in x.get("किस्त", [])]; T = []
        if not L:
            for g in x["पन्ने"]:
                before = set(H["किस्त"])
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): ng.kist(x["चाबी"], g)
                H = ng.hath(); L += sorted(set(H["किस्त"]) - before)
            x["किस्त"] = L
        for i, k in enumerate(L): t = (ng.KD / f"{k}.txt").read_text(encoding="utf-8"); A["SANDESH.txt" if len(L) == 1 else f"hissa-{i + 1}-{k}.txt"] = t
        if len(L) > 1: A["SANDESH.txt"] = f"जय माँ हिंगलाज, जय माँ करणी, जय माँ आवड़।\nइस ZIP में एक ही काम के {len(L)} हिस्से हैं: " + ", ".join(f"hissa-{i + 1}-{k}.txt" for i, k in enumerate(L)) + f"।\nहिस्सा 1 की फ़ाइल पूरी पढ़ो और वह काम करो। पूरा होते ही उसकी .txt दे दो और बिना पूछे हिस्सा 2 शुरू करो।\nहर हिस्से में लिखा \"रुक जाओ\" सिर्फ़ आख़िरी हिस्से के बाद मानना। सब पूरे होने पर एक ही {nm}-natija.zip दो, रिपोर्ट समेत। सीमा आ जाए तो जितना हुआ उतना दे दो।\n"
    else:
        d, n, t = site_path(x["रचना"]); g = ng.lo_()["ग्रंथ"].get(x["स्कैन"], {}); Z = {k["id"]: k["नाम"] for k in J(R / "data/sangrah/kavi.json")["कवि"]}; A = {"site-ka-path.txt": t, "SANDESH.txt": MS.format(nm=nm, sh=d["शीर्षक"], kv=Z.get(d["कवि"], d["कवि"]), ch=x.get("पुस्तक") or g.get("छापा", ""), a=x["n"][0], b=x["n"][1], g=x["n"][1] - x["n"][0] + 1, c=x["छपा"], s=x["स्कैन"], k=n, kh=("\nख़ास बात: " + x["बात"] + "\n") if x.get("बात") else "")}
    p = Path(kahan); p.mkdir(parents=True, exist_ok=True); f = p / f"{nm}-Duet-ko.zip"
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z: [z.writestr(k, v) for k, v in sorted(A.items())]
    x["हालत"] = x["हालत"] if x["हालत"] != "बाकी" else "तैयार"; rakho(D); print(f"→ {f} ({', '.join(sorted(A))})\n\nसंदेश:\nइस ZIP में SANDESH.txt है, उसे पूरा पढ़ो और वही काम करो। यह नया काम है, पुराना कुछ मत उठाना। शुरू करने की मेरी पूरी हाँ है; पूरा होने पर {nm}-natija.zip दो और रुक जाओ।")
def nishan(nm, h, k, t):
    D = J(F); x = next(y for y in D["कतार"] if y["नाम"] == nm); x.update({"हालत": h, k: t, ("दिया" if h == "दी" else "आया"): pari.ab()}); rakho(D); [getattr(ng, "diya" if h == "दी" else "aayi")(y, t) for y in x.get("किस्त", [])]
def diya(nm, t): nishan(nm, "दी", "किसे", t)
def aayi(nm, t): nishan(nm, "आई", "क्या", t)
def katar():
    for x in J(F)["कतार"]: print(f"{x['हालत']:6} {x['नाम']:22} {x['क्या']}" + (f" · {x['किसे']}" if x.get("किसे") else ""))
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("katar", "bana", "diya", "aayi"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
