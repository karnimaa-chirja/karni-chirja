#!/usr/bin/env python3
"""सरल अर्थ और कठिन शब्द (v96): data/sangrah/bhav/<कवि>/<रचना>.txt → हर छंद के ठीक नीचे, खुले हुए.
नियम docs/arth-niyam.md में. यह फ़ाइल चलाने पर: गिनती, docs/arth-suchi.md (क्या बाकी है)."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; S = ROOT / "data/sangrah"
# विचार: विक्रम जी, 27-12-2026: 16:17 पर पुराने छिपवाए ("लो लेवल"), 20:03 पर नए लिखने को कहा। जिस फ़ाइल में "!विचार" पंक्ति हो, उसी के दिखते हैं। पेज पर "AI" कहीं नहीं।
_D = str.maketrans("०१२३४५६७८९", "0123456789"); ank = lambda n: str(n or "").translate(_D).strip()
def padho(k, i):
    """→ [[खंड, टुकड़ा, {"x": …}]], उसी ढाँचे में जो arth/ का है. गलत अंक मिले तो रुक जाता है."""
    f = S / f"bhav/{k}/{i}.txt"
    if not f.exists(): return []
    RJ = json.loads((S / f"rachna/{k}/{i}.json").read_text(encoding="utf-8")); M = RJ["खंड"]; PN = "(पक्का नहीं)" if RJ.get("लिपि") else "(इस हिस्से का अर्थ पक्का नहीं)"; z = 0; R = []; dekha = set(); shrey = ""; VICHAR = False
    for no, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not l.strip() or re.match(r"#(?!\d)", l): continue
        if l.strip() == "!विचार": VICHAR = True; continue
        if l[0] == "@": z = int(l[1:]) - 1; continue
        if l[0] == "%": shrey = l[1:].strip(); continue  # आगे के अर्थ किस संपादक/टीकाकार के अर्थ पर हैं; "%" अकेला = हमारा अपना
        n, bh, *sh = l.split("|"); C = [j for j, x in enumerate(M[z]["p"]) if "l" in x]; J = [C[int(n[1:]) - 1]] if n[:1] == "#" else [j for j in C if ank(M[z]["p"][j].get("n")) == ank(n)]  # "#5" = भाग का पाँचवाँ छंद (जहाँ अंक दोहराए हों)
        assert len(J) == 1 and (z, n) not in dekha and (bh.strip() or (sh and sh[0].strip())), f"{f.name} पंक्ति {no}: अंक {n} के {len(J)} छंद"
        dekha.add((z, n))
        if bh.strip(): R.append([z, J[0], {"sr": "a", "x": (f"भावार्थ ({shrey} के अर्थ के आधार पर): " if shrey else "भावार्थ: ") + bh.strip().replace("(पक्का नहीं)", PN)}])  # भावार्थ ख़ाली = टीकाकार का अर्थ पहले से है, हम सिर्फ़ कठिन शब्द जोड़ रहे हैं (v101)
        if sh and sh[0].strip():
            W = [w.strip().split("=", 1) for w in sh[0].split(";")]; assert all(len(w) == 2 for w in W), f"{f.name} पंक्ति {no}: शब्द=अर्थ"
            R.append([z, J[0], {"sr": "s", "x": "कठिन शब्द: " + " · ".join(f"{a.strip()} = {b.strip()}" for a, b in W)}])
        if len(sh) > 2 and sh[2].strip(): R.append([z, J[0], {"sr": "p", "x": "प्रसंग: " + sh[2].strip()}])
        if VICHAR and len(sh) > 1 and sh[1].strip(): R.append([z, J[0], {"sr": "v", "x": "विचार: " + sh[1].strip()}])
    return R
def ginti():
    """[(कवि/रचना, शीर्षक, छंद, अर्थ वाले छंद)] — किताब वाली रचना में हमारे छोटे नोट अर्थ नहीं गिने जाते; पर "छपा_भावार्थ": true हो तो arth/ में हर छंद का छपा भावार्थ है, वही गिना जाता है (v107)"""
    L = []
    for f in sorted((S / "rachna").glob("*/*.json")):
        d = json.loads(f.read_text(encoding="utf-8")); k = f.parent.name, f.stem
        if d.get("गद्य"): continue
        T = {(z, j) for z, x in enumerate(d["खंड"]) for j, y in enumerate(x["p"]) if "l" in y}; H = {(a, b) for a, b, x in padho(*k) if x["sr"] == "a"}
        a = S / f"arth/{k[0]}/{k[1]}.json"
        if a.exists() and (not d.get("पुस्तक") or d.get("छपा_भावार्थ")): H |= {(q[0], q[1]) for q in json.loads(a.read_text(encoding="utf-8"))["p"] if set(q[2]) & {"x", "l"}}
        L.append(("/".join(k), d["शीर्षक"], len(T), len(T & H)))
    return L
if __name__ == "__main__":
    L = ginti(); n = sum(x[2] for x in L); h = sum(x[3] for x in L); B = [x for x in L if x[3] < x[2]]
    o = [f"# किस रचना में अर्थ बाकी है (अपने-आप बनती है: python3 tools/saral.py)", "", f"कुल {len(L)} रचनाएँ, {n} छंद। अर्थ {h} छंदों के नीचे है, **{n - h} में बाकी**। नियम: docs/arth-niyam.md", "", "| रचना | फ़ाइल | छंद | अर्थ है | बाकी |", "|---|---|---|---|---|"]
    o += [f"| {t} | {k} | {a} | {b} | {a - b} |" for k, t, a, b in sorted(B, key=lambda x: x[3] - x[2])]
    (ROOT / "docs/arth-suchi.md").write_text("\n".join(o) + "\n", encoding="utf-8")
    if "--purani" in sys.argv: (S / "bhav/purani-baki.json").write_text(json.dumps(sorted(x[0] for x in B), ensure_ascii=False, indent=0), encoding="utf-8")
    print(o[2], len(B), "रचनाएँ अधूरी")
