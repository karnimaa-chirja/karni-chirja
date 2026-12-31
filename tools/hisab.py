#!/usr/bin/env python3
"""पूरा हिसाब (v154): हर काम तीन में से एक खाने में: हो गया / हमारे पास काम / Perplexity से पूछना. कुछ छूटे नहीं, इसकी जाँच भी यहीं
  python3 tools/hisab.py                       → गिनती छापना और docs/HISAB.md बनाना
  python3 tools/hisab.py ho <id> "<क्या हुआ>"    → हाथ की सूची का काम पूरा (तारीख़ के साथ; मिटता नहीं, "हो गया" में जाता है)
  python3 tools/hisab.py naya "<काम>" "<कहाँ, पन्ने>" → हाथ की सूची में नया काम; चौथा शब्द "अनुमति" या "अड़चन" हो तो उस सूची में
  python3 tools/hisab.py jaanch                → कुछ छूटा तो नाम लेकर बताना, और exit 1
गिनतियाँ डेटा से निकलती हैं (रचनाएँ, अर्थ, वीडियो, गीत-सूची, Perplexity का खाता); बाकी ग्रंथों का काम data/hisab.json में."""
import collections, csv, datetime as dt, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; F = R / "data/hisab.json"; MD = R / "docs/HISAB.md"; G = R / "data/gherav"
ab = lambda: dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%d-%m-%Y")
KH = ("काम", "अनुमति", "अड़चन")  # हमारे पास काम, जिसमें अनुमति चाहिए, जो हमसे नहीं हो पा रहा
lo = lambda: json.loads(F.read_text(encoding="utf-8"))
def rakho(D): F.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
def saada(s): return re.sub(r"[^\u0915-\u0939]", "", s.replace("ळ", "ल").replace("ण", "न").replace("श", "स").replace("ष", "स"))


def geet():
    """12 और 13 की गीत-सूची: पहली पंक्ति साइट के पाठ में है या नहीं (सिर्फ़ व्यंजन मिलाकर)"""
    P = saada(" ".join(f.read_text(encoding="utf-8") for f in (R / "data/sangrah/rachna").glob("*/*.json"))) + saada(" ".join(f.read_text(encoding="utf-8") for f in (R / "data/kosh/paath").glob("*.json")))
    hai, nahi = [], []
    for q in ("12", "13"):
        for f in sorted((G / f"natija-perplexity-{q}").glob("*.csv")):
            for i, r in enumerate(csv.DictReader(open(f, encoding="utf-8-sig")), 1):
                k = next((x for x in r if "पहली पंक्ति" in x), None); s = saada(r.get(k) or "")[:12] if k else ""
                if len(s) >= 9: (hai if s in P else nahi).append(f"{q}, पंक्ति {i}: " + " · ".join(str(r.get(x) or "")[:60] for x in ("कवि (जैसा छपा है)", k, "भाग", next((y for y in r if "चित्र" in y), "")) if r.get(x)))
    return hai, nahi


def jod():
    B = json.loads((R / "data/bhajan.json").read_text(encoding="utf-8"))["भजन"]; C = json.loads((R / "data/chirja.json").read_text(encoding="utf-8"))
    pakka = {x["चिरजा"] for x in B if x.get("चिरजा") and not x.get("शायद")}; koi = {x["चिरजा"] for x in B if x.get("चिरजा")} | {x["शायद"] for x in B if isinstance(x.get("शायद"), int)}
    n = {c["n"] for c in C}; k = re.search(r"कुल (\d+) रचनाएँ, (\d+) छंद\. ?|कुल (\d+) रचनाएँ, (\d+) छंद", (R / "docs/arth-suchi.md").read_text(encoding="utf-8")); s = lambda f: re.search(r"कुल.*", (R / f).read_text(encoding="utf-8"))[0].replace("**", "").split(" नियम")[0]
    kac = sum(l.count("पक्का नहीं") for d in ("data/sangrah/bhav", "data/kosh/bhav") for f in (R / d).rglob("*.txt") for l in open(f, encoding="utf-8"))
    return {"मूल रचनाओं के अर्थ": s("docs/arth-suchi.md"), "ज्ञान-कोश के अर्थ": s("docs/arth-kosh-suchi.md"), "चिरजाओं के वीडियो": f"{len(n)} में से {len(pakka & n)} का पक्का वीडियो है, {len(n - pakka)} बाकी", "“(पक्का नहीं)” वाले शब्द": f"{kac}"}


def chhuta():
    """पढ़ा हुआ पाठ जो किसी औज़ार से साइट तक नहीं पहुँचता, और नतीजे के फ़ोल्डर जिनका कहीं ज़िक्र नहीं"""
    A = " ".join(f.read_text(encoding="utf-8") for f in [*(R / "docs/dingal-granth/auzar").glob("*.py"), *(R / "tools").glob("*.py")] if f.name != "hisab.py"); o = []
    o += [f"पाठ पढ़ा है पर साइट पर नहीं: {f.name}" for f in (R / "docs/dingal-granth/path").glob("*.txt") if f.stem not in A and not (f.stem.startswith("raghunath-rupak-") and "raghunath-rupak-*.txt" in A)]
    K = set(lo()["नतीजे"]); SW = sorted(set(re.findall(r"perplexity-(\d+)-", " ".join(f.name for f in (G / "sawal").iterdir()))))
    o += [f"इस नतीजे का हिसाब नहीं लिखा: {d.name}" for d in sorted(G.glob("natija-*")) if d.name not in K]
    X = json.loads((G / "pplx-khata.json").read_text(encoding="utf-8")); o += [f"सवाल {q} की फ़ाइल खाते में नहीं" for q in SW if q not in X["सवाल"]]
    return o


def banao():
    D = lo(); X = json.loads((G / "pplx-khata.json").read_text(encoding="utf-8")); hai, nahi = geet(); J = jod(); C = chhuta()
    baaki = [x for x in D["काम"] if not x.get("हुआ")]; hua = [x for k in KH for x in D[k] if x.get("हुआ")]
    W = collections.defaultdict(list)
    for i, x in X["काम"].items(): W[x["स्थिति"]].append((i, x))
    o = ["# पूरा हिसाब: क्या हो गया, हमारे पास क्या है, Perplexity से क्या चाहिए", "", f"अपने-आप बनती है: `python3 tools/hisab.py` ({ab()}). हाथ से न बदलें.", "", "## 1. गिनती", ""] + [f"- **{a}:** {b}" for a, b in J.items()]
    o += [f"- **पुराने गीतों की सूची (सवाल 12, 13):** {len(hai)} साइट पर हैं, {len(nahi)} पढ़कर लगाने हैं", f"- **Perplexity के काम:** कुल {len(X['काम'])}; पूरे {len(W['हो_गया'])}, मिले और पढ़ने हैं {len(W['आया'])}, शायद {len(W['शायद'])}, नहीं मिले {len(W['नहीं_मिला'])}, जवाब बाकी {len(W['माँगा'])}"]
    o += ["", f"## 2. कुछ छूटा तो नहीं", ""] + ([f"- ⚠ {x}" for x in C] or ["- कुछ नहीं छूटा: पढ़ा हुआ हर पाठ साइट से जुड़ा है, और हर नतीजे का हिसाब नीचे है."])
    o += ["", f"## 3. हमारे पास काम ({len(baaki)})", ""] + [f"- [ ] **{x['id']}** {x['काम']} · {x['कहाँ']}" for x in baaki]
    o += ["", f"### Perplexity ने बता दिया, हमें पन्ने पढ़ने हैं ({len(W['आया'])})", ""] + [f"- [ ] {i} {x['नाम']}" for i, x in W["आया"]]
    o += ["", f"### पुराने गीत जो अभी साइट पर नहीं ({len(nahi)})", ""] + [f"- [ ] {x}" for x in nahi]
    for k, h in (("अनुमति", "जिसमें अनुमति चाहिए"), ("अड़चन", "जो अभी हमसे नहीं हो पा रहा, और कैसे होगा")): L = [x for x in D[k] if not x.get("हुआ")]; o += ["", f"## {h} ({len(L)})", ""] + [f"- [ ] **{x['id']}** {x['काम']} · {x['कहाँ']}" for x in L]
    o += ["", f"## 4. Perplexity से चाहिए", "", "सवाल पूरे के पूरे `data/gherav/sawal/` में, एक साथ `perplexity-nayi-suchi.txt`.", ""] + [f"- सवाल {q}: {s['नाम']}, {sum(1 for i, x in W['माँगा'] if i.split('.')[0] == q)} चीज़ें" for q, s in X["सवाल"].items() if any(i.split(".")[0] == q for i, x in W["माँगा"])]
    o += ["", "## 5. हर पुराने नतीजे का क्या हुआ", ""] + [f"- **{a}:** {b}" for a, b in D["नतीजे"].items()]
    o += ["", f"## 6. हो गया ({len(hua)} ग्रंथ-काम, {len(W['हो_गया'])} Perplexity के)", ""] + [f"- [x] {x['id']} {x['काम']} · {x['हुआ']}" for x in hua] + [f"- [x] {i} {x['नाम']}" for i, x in W["हो_गया"]]
    MD.write_text("\n".join(o) + "\n", encoding="utf-8"); return o, C, baaki, W, nahi


def malik():
    """मालिक के पेज की सूचियाँ (build.py इसे /malik.json में रखता है): [नाम, [[काम, बात]…]]. सार्वजनिक फ़ाइल: फ़ोन, ईमेल कभी नहीं"""
    D = lo(); X = json.loads((G / "pplx-khata.json").read_text(encoding="utf-8")); J = jod(); _, nahi = geet(); kh = lambda k: [[x["काम"], x["कहाँ"]] for x in D[k] if not x.get("हुआ")]; g = lambda q: sum(1 for i, x in X["काम"].items() if i.split(".")[0] == q and x["स्थिति"] == "माँगा")
    aaya = sum(1 for x in X["काम"].values() if x["स्थिति"] == "आया")
    A = [["⏳ हमारे पास काम", [[f"{J['ज्ञान-कोश के अर्थ'].split(', ')[-1].split(' ')[0]} छंदों के अर्थ", "समाज की वेबसाइट वाली कविताओं में"], [f"{len(nahi)} पुराने गीत", "पन्ने मिल गए, पढ़कर लगाने हैं"], [f"{aaya} चीज़ें", "Perplexity ने पता बता दिया, पन्ना पढ़ना है"]] + kh("काम")],
         ["✍️ जिसमें अनुमति चाहिए", kh("अनुमति")], ["🚧 जो अभी नहीं हो पा रहा, और कैसे होगा", kh("अड़चन")],
         ["🔎 Perplexity से पूछना है", [[f"सवाल {q}: {s['नाम']}", f"{g(q)} चीज़ें"] for q, s in X["सवाल"].items() if g(q)]],
         ["✅ हो गया", [[x["काम"], x["हुआ"]] for k in KH for x in D[k] if x.get("हुआ")][::-1]]]
    assert not re.search(r"\d{10}|@", json.dumps(A, ensure_ascii=False)), "मालिक की सूची में फ़ोन या ईमेल नहीं"; return A


def main():
    a = sys.argv[1:]
    if a[:1] == ["ho"]:
        D = lo(); x = next(x for k in KH for x in D[k] if x["id"] == a[1]); x["हुआ"] = f"{ab()}: {a[2]}"; rakho(D)
    elif a[:1] == ["naya"] and len(a) > 3:
        D = lo(); k = {"अनुमति": "a", "अड़चन": "r"}[a[3]]; D[a[3]].append({"id": f"{k}{max([int(x['id'][1:]) for x in D[a[3]]] + [0]) + 1}", "काम": a[1], "कहाँ": a[2]}); rakho(D)
    elif a[:1] == ["naya"]:
        D = lo(); D["काम"].append({"id": f"h{max([int(x['id'][1:]) for x in D['काम']] + [0]) + 1}", "काम": a[1], "कहाँ": a[2]}); rakho(D)
    o, C, b, W, nahi = banao()
    print("\n".join(x for x in o[4:14] if x)); print(f"हमारे पास: ग्रंथ-काम {len(b)}, बताए पन्ने {len(W['आया'])}, गीत {len(nahi)} | पूरा ब्योरा docs/HISAB.md"); print("\n".join("⚠ " + x for x in C) or "✓ कुछ छूटा नहीं")
    if a[:1] == ["jaanch"] and C: sys.exit(1)


if __name__ == "__main__": main()
