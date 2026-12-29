#!/usr/bin/env python3
"""Perplexity का खाता (v152): क्या माँगा, क्या मिला, क्या बाकी. हर माँगी चीज़ एक काम है; पूरा हो तो बाकी की सूची से अपने-आप हट जाता है, पर हिसाब बना रहता है.
  python3 tools/pplx_kaam.py haal                               → हर सवाल की गिनती
  python3 tools/pplx_kaam.py soochi [सवाल] [स्थिति]               → काम एक-एक करके (जैसे: soochi 17 नहीं_मिला)
  python3 tools/pplx_kaam.py natija <सवाल> <फ़ाइल> …             → आई रिपोर्ट/CSV data/gherav/natija-perplexity-<सवाल>/ में रखना, और जो पंक्ति किसी काम से साफ़ मिले उस पर निशान
  python3 tools/pplx_kaam.py tay <स्थिति> <काम-id,…> <बात>       → फ़ैसला लिखना (हर बार तारीख़ के साथ इतिहास में जुड़ता है)
  python3 tools/pplx_kaam.py jodo <काम-id> <काम का नाम> [पूछना]   → नया काम
  python3 tools/pplx_kaam.py agla <सवाल> [कितने]                 → जो नहीं मिला सिर्फ़ उसकी सूची, पहले कहाँ देखा उसके साथ: अगले सवाल में डालने के लिए
  python3 tools/pplx_kaam.py jaanch [सवाल …]                     → मिलान: सवाल की हर माँगी चीज़ का जवाब आया या नहीं, रिपोर्ट/CSV पूरी आई या नहीं, और जवाब की हर पंक्ति के लिंक, चित्र नंबर, "पक्का" का दावा सही बैठता है या नहीं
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


CSVN = {"15": 2}  # जिस सवाल में एक से ज़्यादा CSV माँगी थी; बाकी में एक. रिपोर्ट हर सवाल में माँगी थी
def pankti(p):
    for f in sorted((G / f"natija-perplexity-{p}").glob("*.csv")):
        for n, r in enumerate(csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig"))), 2): yield f.name, n, r
def chitra13(D, r):
    """सवाल 13: जिस चित्र पर कवि का नाम मिला था, वह गीत के शुरू और अंत के चित्र के बीच आए"""
    b = re.search(r"भाग (\d+)", r.get("भाग") or ""); a, z = ((r.get(k) or "").strip() for k in ("शुरू का चित्र (n)", "अंत का चित्र (n)"))
    if not b or not (a or z).isdigit() or "प्राचीन" not in r["पुस्तक या अंक"]: return []
    a, z = int(a or z), int(z or a); return [i for i in D["काम"] if (m := re.fullmatch(rf"13\.2\.{b[1]}\.(\d+)", i)) and a <= int(m[1]) <= z]


def jaanch(*P):
    D = lo(); kharab = 0
    for p in P or D["सवाल"]:
        d = G / f"natija-perplexity-{p}"; K = {i: x for i, x in D["काम"].items() if i.split(".")[0] == p}; L = list(pankti(p)) if d.exists() else []
        if not D["सवाल"][p].get("फ़ाइल"): continue
        c = len(list(d.glob("*.csv"))) if d.exists() else 0; rp = d.exists() and any(d.glob("report*"))
        print(f"\n== सवाल {p}: {D['सवाल'][p]['नाम']} | CSV {c}/{CSVN.get(p, 1)} | रिपोर्ट {'है' if rp else 'नहीं आई'} | पंक्तियाँ {len(L)}")
        if b := [i for i, x in K.items() if x["स्थिति"] == "माँगा"]: print(f"  जवाब नहीं: {len(b)} काम", *(f"     {i} {K[i]['नाम'][:90]}" for i in b[:12]), sep="\n")
        dekha = {}
        for f, n, r in L:
            G_ = []; tx = " ".join(str(x) for x in r.values()); u = r.get("सीधा लिंक") or r.get("youtube_link") or ""; a = (r.get("शुरू का चित्र (n)") or r.get("चित्र (n)") or "").strip(); z = (r.get("अंत का चित्र (n)") or "").strip(); pk = (r.get("पक्का या शायद") or r.get("मिलान") or "").startswith("पक्का")
            if None in r or None in r.values(): G_.append("खाने टेढ़े")
            if m := re.search(r"/page/n(\d+)", u): G_ += ["लिंक का चित्र अलग"] if a.isdigit() and int(m[1]) != int(a) else []
            if a.isdigit() and z.isdigit() and int(a) > int(z): G_.append("अंत शुरू से पहले")
            if u and "youtu" in u and not re.fullmatch(r"https://(www\.youtube\.com/watch\?v=|youtu\.be/)[\w-]{11}", u): G_.append("वीडियो का लिंक टूटा")
            if pk and not u and "नहीं मिल" not in tx: G_.append("पक्का लिखा, लिंक नहीं")
            if pk and "पहली पंक्ति (जैसी छपी है)" in r and u and "/page/" in u and not (r["पहली पंक्ति (जैसी छपी है)"] or "").strip(" —"): G_.append("पक्का लिखा, पहली पंक्ति नहीं")
            k = (u, r.get("टेर (जैसी छपी है)") or r.get("पहली पंक्ति (जैसी छपी है)") or r.get("ग्रंथ"), r.get("चिरजा_नंबर"))
            if u and k[1] and k in dekha: G_.append(f"दोहराई (पंक्ति {dekha[k]})")
            dekha[k] = n
            if G_: kharab += 1; print(f"  ? {f}:{n} {'; '.join(G_)} | {tx[:80]}")
    print("\nशक वाली पंक्तियाँ:", kharab)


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
            C = [i for i in D["काम"] if i == f"{p}.{k}" or i.startswith(f"{p}.{k}.")] if p in D["क्रम_से"] else chitra13(D, r) if p == "13" else []
            if p == "13" and C:
                for i in C: M[i].append(("आया" if (r.get("पक्का या शायद") or "").startswith("पक्का") else "शायद", tx))
                continue
            if len(C) > 1: C = [i for i in C if sada(D["काम"][i]["नाम"].split(": ")[-1])[:7] in sada(r.get("ग्रंथ") or r.get("रचना") or "")]
            if len(C) != 1: anjaan.append(f"{f.name} पंक्ति {n + 1}: {tx[:90]}"); continue
            s = "नहीं_मिला" if re.search(r"नहीं मिल", tx) and not link else "शायद" if "शायद" in tx else "आया" if link else "शायद"; M[C[0]].append((s, tx))
    for i, L in M.items():
        s = min((x[0] for x in L), key=lambda x: ["आया", "शायद", "नहीं_मिला"].index(x)); lagao(D, s, i, f"{len(L)} पंक्ति, natija-perplexity-{p}" + (f": {L[0][1][-160:]}" if s == "नहीं_मिला" else ""))
    D["सवाल"][p].setdefault("जवाब", []).append([ab(), [re.sub(r"^[0-9a-f]{8}-", "", Path(f).name) for f in FL]]); rakho(D)
    print(f"{n} पंक्तियाँ, {len(M)} काम पर निशान."); print(*(["हाथ से तय करने हैं (tay):"] + anjaan if anjaan else []), sep="\n  ")
    if b := [i for i, x in D["काम"].items() if i.split(".")[0] == p and x["स्थिति"] == "माँगा"]: print("इन पर जवाब में कुछ नहीं:", " ".join(b))


def natija_sab(*FL):
    """थैले (tools/pplx_thaila.py) के चरणों की CSV: पहला खाना काम_नंबर सीधे बही का id है; एक फ़ाइल में कई सवाल चलेंगे"""
    D = lo(); d = G / "natija-thaila"; d.mkdir(exist_ok=True); M = collections.defaultdict(list); anjaan = []
    for f in map(Path, FL):
        t = f.read_text(encoding="utf-8-sig")
        if re.search(r"(?<![\d./=_-])(?:\+91[ -]?)?[6-9]\d{9}(?!\d)", re.sub(r"https?://\S+", "", t)): sys.exit(f"{f.name}: फ़ोन नंबर जैसे अंक हैं. खुले repo में नहीं")
        g = d / re.sub(r"^[0-9a-f]{8}-", "", f.name)
        if g.exists() and g.read_text(encoding="utf-8-sig") != t: sys.exit(f"{g.name} पहले से है और अलग है; नया नाम दो")
        shutil.copyfile(f, g)
        if f.suffix != ".csv": continue
        for r in csv.DictReader(io.StringIO(t)):
            tx = " ".join(map(str, r.values())); I = [i.strip(" []") for i in (r.get("काम_नंबर") or "").split("/")]
            if not all(i in D["काम"] for i in I): anjaan.append(tx[:90]); continue
            m = (r.get("मिलान") or r.get("पक्का_या_शायद") or "").strip()
            for i in I: M[i].append(("नहीं_मिला" if "नहीं मिल" in tx and "http" not in tx else "आया" if m.startswith("पक्का") else "शायद", tx))
    for i, L in M.items(): s = min((x[0] for x in L), key=["आया", "शायद", "नहीं_मिला"].index); lagao(D, s, i, f"{len(L)} पंक्ति, natija-thaila" + (f": {L[0][1][-160:]}" if s == "नहीं_मिला" else ""))
    rakho(D); print(f"{len(M)} काम पर निशान.", *(["हाथ से तय करने हैं:"] + anjaan if anjaan else []), sep="\n  ")


def agla(p, k=27):
    for i, x in [(i, x) for i, x in lo()["काम"].items() if i.split(".")[0] == p and x["स्थिति"] in ("नहीं_मिला", "शायद")][:int(k)]: print(f"{x['नाम']}" + (f"\n   पहले देखा: {x['इतिहास'][-1][2]}" if x.get("इतिहास") else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("haal", "soochi", "natija", "natija_sab", "tay", "jodo", "agla", "jaanch"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
