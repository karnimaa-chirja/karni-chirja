#!/usr/bin/env python3
"""Perplexity का खाता (v152): क्या माँगा, क्या मिला, क्या बाकी. हर माँगी चीज़ एक काम है; पूरा हो तो बाकी की सूची से अपने-आप हट जाता है, पर हिसाब बना रहता है.
  python3 tools/pplx_kaam.py haal                               → हर सवाल की गिनती
  python3 tools/pplx_kaam.py soochi [सवाल] [स्थिति]               → काम एक-एक करके (जैसे: soochi 17 नहीं_मिला)
  python3 tools/pplx_kaam.py natija <सवाल> <फ़ाइल> …             → आई रिपोर्ट/CSV data/gherav/natija-perplexity-<सवाल>/ में रखना, और जो पंक्ति किसी काम से साफ़ मिले उस पर निशान
  python3 tools/pplx_kaam.py tay <स्थिति> <काम-id,…> <बात>       → फ़ैसला लिखना (हर बार तारीख़ के साथ इतिहास में जुड़ता है)
  python3 tools/pplx_kaam.py jodo <काम-id> <काम का नाम> [पूछना]   → नया काम
  python3 tools/pplx_kaam.py agla <सवाल> [कितने]                 → जो नहीं मिला सिर्फ़ उसकी सूची, पहले कहाँ देखा उसके साथ: अगले सवाल में डालने के लिए
स्थिति: माँगा → (आया, शायद, नहीं_मिला) → हो_गया | छोड़ा. "आया" = Perplexity ने बताया, हमने अभी जाँचा नहीं. "हो_गया" सिर्फ़ तब, जब चीज़ जाँचकर साइट पर लग जाए.
सवाल ज्यों के त्यों data/gherav/sawal/, खाता data/gherav/pplx-khata.json, पढ़ने की सूची docs/PERPLEXITY-BAKI.md (हाथ से नहीं)."""
import collections, csv, datetime as dt, io, json, re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; G = R / "data/gherav"; F = G / "pplx-khata.json"; MD = R / "docs/PERPLEXITY-BAKI.md"
ST = ["माँगा", "आया", "शायद", "नहीं_मिला", "हो_गया", "छोड़ा"]; KHULA = ST[:4]
NAAM = {"माँगा": "जवाब अभी नहीं आया", "आया": "मिला, जाँचकर लगाना है", "शायद": "शायद मिला, पक्का करना है", "नहीं_मिला": "नहीं मिला, और गहरी खोज", "हो_गया": "पूरा, साइट पर", "छोड़ा": "छोड़ा (कारण के साथ)"}
ab = lambda: (dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))).strftime("%d-%m-%Y")


def lo(): return json.loads(F.read_text(encoding="utf-8"))
def kram(i): return [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in i.split(".")]


def rakho(D):
    D["काम"] = dict(sorted(D["काम"].items(), key=lambda x: kram(x[0])))
    F.write_text("{\n\"क्रम_से\": " + json.dumps(D["क्रम_से"]) + ",\n\"सवाल\": " + json.dumps(D["सवाल"], ensure_ascii=False, indent=1) + ",\n\"काम\": {\n" + ",\n".join(f"{json.dumps(i)}: {json.dumps(x, ensure_ascii=False)}" for i, x in D["काम"].items()) + "\n}\n}\n", encoding="utf-8")
    o = ["# Perplexity: क्या बाकी है (अपने-आप बनती है: python3 tools/pplx_kaam.py)", "", "जो पूरा हो गया वह इस सूची से हट जाता है; पूरा हिसाब `data/gherav/pplx-khata.json` में, और भेजे हुए सवाल `data/gherav/sawal/` में ज्यों के त्यों।", ""]
    o += ["| सवाल | किस बारे में | कुल | " + " | ".join(NAAM[s].split(",")[0] for s in ST) + " |", "|" + "---|" * (3 + len(ST))]
    for p, s in D["सवाल"].items(): c = ginti(D, p); o.append(f"| {p} | {s['नाम']} | {sum(c.values())} | " + " | ".join(str(c[x] or "") for x in ST) + " |")
    for p, s in D["सवाल"].items():
        K = [(i, x) for i, x in D["काम"].items() if i.split(".")[0] == p and x["स्थिति"] in KHULA]
        if K: o += ["", f"## सवाल {p}: {s['नाम']} ({len(K)} बाकी)", *([f"सवाल: `data/gherav/sawal/{s['फ़ाइल']}`"] if s.get("फ़ाइल") else []), ""] + [f"- [ ] **{i}** {x['नाम']} · *{NAAM[x['स्थिति']]}*" + (f" · {x['इतिहास'][-1][2]}" if x.get("इतिहास") else "") for i, x in K]
    MD.write_text("\n".join(o) + "\n", encoding="utf-8")


def ginti(D, p): return collections.Counter(x["स्थिति"] for i, x in D["काम"].items() if i.split(".")[0] == p)


def haal():
    D = lo(); T = collections.Counter()
    for p, s in D["सवाल"].items(): c = ginti(D, p); T += c; print(f"{p}. {s['नाम']}: कुल {sum(c.values())} | " + ", ".join(f"{NAAM[x].split(',')[0]} {c[x]}" for x in ST if c[x]))
    print("सब मिलाकर:", sum(T.values()), dict(T))


def soochi(p="", s=""):
    for i, x in lo()["काम"].items():
        if (not p or i.split(".")[0] == p) and (x["स्थिति"] == s if s else x["स्थिति"] in KHULA): print(f"{i} | {x['स्थिति']} | {x['नाम']}" + "".join(f"\n     {t} {a}: {b}" for t, a, b in x.get("इतिहास", [])))


def lagao(D, s, i, baat):
    assert s in ST, f"स्थिति इनमें से: {ST}"; x = D["काम"][i]; x["स्थिति"] = s; x.setdefault("इतिहास", []).append([ab(), s, baat])


def tay(s, I, *baat):
    D = lo(); baat = " ".join(baat); L = [x for x in I.split(",") if x]
    if not baat: sys.exit("बात लिखना ज़रूरी: क्या मिला या कहाँ-कहाँ देखा")
    if n := [i for i in L if i not in D["काम"]]: sys.exit(f"ऐसा काम नहीं: {n}")
    for i in L: lagao(D, s, i, baat)
    rakho(D); print(f"✓ {len(L)} काम → {s}")


def jodo(i, naam):
    D = lo(); assert i not in D["काम"] and i.split(".")[0] in D["सवाल"], "id पहले से है, या वह सवाल नहीं"
    D["काम"][i] = {"नाम": naam, "स्थिति": "नहीं_मिला"}; rakho(D); print("✓ जुड़ा", i)


def natija(p, *FL):
    """फ़ाइलें सहेजो; CSV की पंक्ति पहले खाने (चिरजा_नंबर या क्रम) से उसी काम पर लगे. कवि वाले सवाल में एक कवि के कई ग्रंथ हों तो ग्रंथ का नाम भी मिले, नहीं तो हाथ से tay"""
    D = lo(); d = G / f"natija-perplexity-{p}"; d.mkdir(exist_ok=True); anjaan = []; n = 0; M = collections.defaultdict(list)
    sada = lambda s: re.sub(r"[^\w\u0900-\u097f]|[ािीुूेैोौंँ़्]", "", s or "")
    for f in map(Path, FL):
        t = f.read_text(encoding="utf-8-sig", errors="strict") if f.suffix in (".csv", ".txt", ".md") else ""
        if x := re.findall(r"(?<![\d./=_-])(?:\+91[ -]?)?[6-9]\d{9}(?!\d)", re.sub(r"https?://\S+", "", t)): sys.exit(f"{f.name}: {len(x)} फ़ोन नंबर जैसे अंक हैं. खुले repo में नहीं; पहले हटाओ.")
        g = d / re.sub(r"^[0-9a-f]{8}-", "", f.name)
        if g.exists() and g.read_bytes() != f.read_bytes(): sys.exit(f"{g.name} पहले से है और अलग है; नया नाम दो")
        shutil.copyfile(f, g)
        if f.suffix != ".csv": continue
        for r in csv.DictReader(io.StringIO(t)):
            n += 1; k = (r.get("चिरजा_नंबर") or r.get("क्रम") or "").strip().split(".")[0]; tx = " ".join(map(str, r.values())); link = "http" in tx
            C = [i for i in D["काम"] if i == f"{p}.{k}" or i.startswith(f"{p}.{k}.")] if p in D["क्रम_से"] else []
            if len(C) > 1: C = [i for i in C if sada(D["काम"][i]["नाम"].split(": ")[-1])[:7] in sada(r.get("ग्रंथ") or r.get("रचना") or "")]
            if len(C) != 1: anjaan.append(f"{f.name} पंक्ति {n + 1}: {tx[:90]}"); continue
            s = "नहीं_मिला" if re.search(r"नहीं मिल", tx) and not link else "शायद" if "शायद" in tx else "आया" if link else "शायद"; M[C[0]].append((s, tx))
    for i, L in M.items():
        s = min((x[0] for x in L), key=lambda x: ["आया", "शायद", "नहीं_मिला"].index(x)); lagao(D, s, i, f"{len(L)} पंक्ति, natija-perplexity-{p}" + (f": {L[0][1][-160:]}" if s == "नहीं_मिला" else ""))
    D["सवाल"][p].setdefault("जवाब", []).append([ab(), [re.sub(r"^[0-9a-f]{8}-", "", Path(f).name) for f in FL]]); rakho(D)
    print(f"{n} पंक्तियाँ, {len(M)} काम पर निशान."); print(*(["हाथ से तय करने हैं (tay):"] + anjaan if anjaan else []), sep="\n  ")
    if b := [i for i, x in D["काम"].items() if i.split(".")[0] == p and x["स्थिति"] == "माँगा"]: print("इन पर जवाब में कुछ नहीं:", " ".join(b))


def agla(p, k=27):
    for i, x in [(i, x) for i, x in lo()["काम"].items() if i.split(".")[0] == p and x["स्थिति"] in ("नहीं_मिला", "शायद")][:int(k)]: print(f"{x['नाम']}" + (f"\n   पहले देखा: {x['इतिहास'][-1][2]}" if x.get("इतिहास") else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("haal", "soochi", "natija", "tay", "jodo", "agla"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
