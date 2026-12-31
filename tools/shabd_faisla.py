"""कोश से पक्के हुए कठिन शब्द हमारे अर्थ में लगाना (v184). मूल पाठ को छूता ही नहीं: सिर्फ़ data/kosh/bhav और data/sangrah/bhav.
  python3 tools/shabd_faisla.py dekho <CSV> [28.1.6 …]   → आई CSV का हर शब्द: कोश का अर्थ, हमारी पूरी पंक्ति और अभी का अर्थ, साथ-साथ (फ़ैसला ख़ुद पढ़कर)
  python3 tools/shabd_faisla.py agle <कवि/रचना> [40]     → Perplexity के अगले दौर के लिए शब्द और पंक्तियाँ (जो पहले पूछे गए वे छोड़कर)
  python3 tools/shabd_faisla.py lagao <फ़ैसला-फ़ाइल>       → फ़ैसले लगाना; एक भी जगह न मिले तो कुछ नहीं लिखता
फ़ैसले की पंक्ति: काम|फ़ाइल|छंद (#6, या * = पूरी फ़ाइल)|पुराना|नया. पुराना "+शब्द=अर्थ" = उस छंद के कठिन शब्दों में जोड़ना. नमूना: data/gherav/natija-bhandar/shabd-faisla.txt
सावधान: कोश में शब्द मिल जाना काफ़ी नहीं. अर्थ उसी पंक्ति में बैठे तभी (सीखा: "मुर-सुत" में मुर = तीन, दैत्य नहीं; "डीकरां" = वंशज, बेटी नहीं)."""
import csv, glob, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R / "data"


def dekho(f, *I):
    S = {}
    for q in ("28", "32", "34"):
        for l in open(glob.glob(str(D / f"gherav/sawal/perplexity-{q}-*.txt"))[0], encoding="utf-8"):
            if m := re.match(r"(1\.\d+) (.+)", l): S[f"{q}.{m[1]}"] = [x.strip() for x in m[2].split(" | ")]
    SG = sorted((D / "sangrah/bhav").rglob("*.txt"))
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        i, w = re.sub(r"^(\d+)\.(\d+)$", r"\1.1.\2", r["काम_नंबर"]), r["शब्द"].strip()  # "34.5" भी चले
        if (I and i not in I) or i not in S or r["पक्का_या_शायद"].startswith("नहीं") or not r["पक्का_या_शायद"].strip(): continue
        print(f"\n== {i} {w} | पंक्ति: {S[i][1]}\n   कोश: {r.get('कोश_का_अर्थ') or r.get('संस्करण_का_अर्थ') or ''} ({r.get('कोश_का_नाम') or r.get('संस्करण (संपादक और साल)') or ''}; {r['पक्का_या_शायद'][:12]}) | नोट: {r['नोट']}")
        for p in [D / f"kosh/bhav/{S[i][-1].split()[-1]}.txt"] if i[:2] == "32" else SG:
            if p.exists():
                for l in p.read_text(encoding="utf-8").split("\n"):
                    if w in l and "पक्का नहीं" in l and (i[:2] == "32" or re.search(rf"[;|]\s*{re.escape(w)}=[^;|]*पक्का नहीं", l)): print(f"   {p.relative_to(D)} | {l[:900]}")


def agle(k, n=40):
    """अगले दौर के लिए: रचना k (कवि/रचना) के "पक्का नहीं" वाले शब्द, उनकी मूल पंक्ति के साथ"""
    J = json.loads((D / f"sangrah/rachna/{k}.json").read_text(encoding="utf-8")); L = [re.sub(r"\s+", " ", l) for kh in J["खंड"] for x in kh["p"] for l in x.get("l", [])]
    pehle = " ".join(p.read_text(encoding="utf-8") for p in (D / "gherav/sawal").glob("perplexity-*kathin*.txt")); m = 0
    for a, b in re.findall(r"[;|]\s*([^\s;|=]+)=([^;|\n]*पक्का नहीं[^;|\n]*)", (D / f"sangrah/bhav/{k}.txt").read_text(encoding="utf-8")):
        l = next((l for l in L if re.search(rf"(?<![\u0900-\u097f]){re.escape(a)}(?![\u0900-\u097f])", l)), None)
        if l and f" {a} | " not in pehle and m < int(n): m += 1; print(f"{a} | {l[:90]} | {b}")


def lagao(f):
    T, bhul, kaam = {}, [], []
    for l in Path(f).read_text(encoding="utf-8").split("\n"):
        if not l.strip() or l.startswith("# "): continue
        i, p, ch, a, b = l.split("|"); p = D / p
        assert "/bhav/" in str(p), f"मूल पाठ की फ़ाइल नहीं छूनी: {p}"
        L = T.setdefault(p, p.read_text(encoding="utf-8").split("\n"))
        N = [k for k, x in enumerate(L) if (ch == "*" and a in x) or re.match(rf"{re.escape(ch)}(?=[|:])", x)]
        if a[0] == "+":
            ok = [k for k in N if L[k].count("|") >= 2]
            if len(ok) != 1: bhul.append(l); continue
            x = L[ok[0]].split("|"); w = a[1:].split("=")[0]
            if re.search(rf"(^|;\s*){re.escape(w)}=", x[2]): bhul.append("पहले से है: " + l); continue
            x[2] = (x[2].rstrip("; ") + "; " if x[2].strip() else "") + a[1:].replace("; ", ", "); L[ok[0]] = "|".join(x)
        else:
            ok = [k for k in N if a in L[k]]
            if not ok or (ch != "*" and len(ok) != 1): bhul.append(l); continue
            for k in ok: L[k] = L[k].replace(a, b)
            if "sangrah" in str(p) and any(";" in b and "=" in b and not all("=" in w for w in b.split(";")) for _ in [0]): bhul.append("अर्थ में ; नहीं, कॉमा: " + l)
        kaam.append(i)
    if bhul: sys.exit("कुछ नहीं लिखा. ये जगह नहीं मिलीं:\n" + "\n".join(bhul))
    for p, L in T.items(): p.write_text("\n".join(L), encoding="utf-8")
    print(f"{len(kaam)} बदलाव, {len(set(kaam))} शब्द, {len(T)} फ़ाइलें\n" + ",".join(dict.fromkeys(kaam)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("dekho", "lagao", "agle"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
