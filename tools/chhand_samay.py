"""v142: डिंगल छंद, गीत और दोहों के वीडियो में कौन-सी पंक्ति कब बोली गई (★ स्पेशल का "छंद" और "लोकगीत" हिस्सा). तरीका और कसौटी वही जो चिरजा की: chirja_samay.py.
Action "छंद का समय" (`chhand` branch पर push). key सिर्फ़ GitHub Secret. लिखता: data/chhand-samay/kacha/<वीडियो>.json
python3 tools/chhand_samay.py suchi          → कौन-से वीडियो (बिना key)
python3 tools/chhand_samay.py bharo [कितने]  → Gemini से, हर वीडियो दो अलग मॉडल
python3 tools/chhand_samay.py milao          → जहाँ दोनों एक जैसे: data/chhand-samay/samay.json (बिना key)"""
import json, re, sys
import chirja_samay as CS
ROOT = CS.ROOT; K = ROOT / "data/chhand-samay/kacha"; OUT = ROOT / "data/chhand-samay/samay.json"
J = lambda p: json.loads(p.read_text(encoding="utf-8")); sada = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()
KISM = ("छंद", "गीत", "कविता", "दूहा")
def panktiyan(i):
    """काम (k/8426 या कवि/रचना) → [(टुकड़ा-पंक्ति, पाठ)], सिर्फ़ पद्य"""
    if i.startswith("k/"): P = J(ROOT / f"data/kosh/paath/{i[2:]}.json")["p"] if (ROOT / f"data/kosh/paath/{i[2:]}.json").exists() else []
    else:
        f = ROOT / f"data/sangrah/rachna/{i}.json"; Z = J(f)["खंड"] if f.exists() else []; P = Z[0]["p"] if len(Z) == 1 else []
    o, n = [], 0
    for b in P:
        if "l" not in b: continue
        n += 1; o += [(f"{n}-{j}", sada(l)) for j, l in enumerate(b["l"]) if len(re.sub(r"[\W\d_०-९]", "", sada(l))) > 5 and max(map(len, map(sada, b["l"]))) < 130]
    return o
def suchi():
    """[(क्रम, काम, वीडियो, अवधि)]: एक ही रचना वाला वीडियो, 1 से 12 मिनट, 8 से 160 पंक्ति; हर रचना का ज़्यादा सुना पहले"""
    B = {}
    for r in J(ROOT / "data/sahitya-video.json"):
        if r[1] and len(r[6]) == 1 and r[5] in KISM and 60 <= CS.sec(r[3]) <= 720 and not r[6][0].startswith("g/"): B.setdefault(r[6][0], []).append((-r[4], r[0], int(CS.sec(r[3]))))
    APP = {"ZhZ2Bbg7lvU", "B-0AZQt7yEg", "r_pqp6Md9Pg"}  # v170: फ़ोन के Gemini ऐप से (tools/app_samay.py); गुजराती खाने के, लंबे भी
    ap = [(-1, r[6][0], r[0], int(CS.sec(r[3]))) for r in J(ROOT / "data/sahitya-video.json") if r[0] in APP]
    return sorted(ap) + sorted((k, i, v, d) for i, L in B.items() if 8 <= len(panktiyan(i)) <= 160 for k, (_, v, d) in enumerate(sorted(L)[:2]))
def dhancha(i): return f"{len(panktiyan(i))}:{sum(len(l) for _, l in panktiyan(i))}"
def load(v): f = K / f"{v}.json"; return J(f) if f.exists() else {"bar": []}
# चिरजा वाला पूरा काम (पुकार, सीमा, सहेजना) वही; सिर्फ़ सूची, पाठ और घर बदले
CS.K, CS.panktiyan, CS.suchi, CS.load, CS.dhancha = K, panktiyan, suchi, load, dhancha
def sahej():
    import os, subprocess as sp
    if os.environ.get("GITHUB_ACTIONS"): sp.run("""git config user.name "Gemini जाँच बॉट"; git config user.email noreply@github.com; git add -A data/chhand-samay
git diff --cached --quiet || git commit -qm "छंद का समय: Gemini के जवाब [skip ci]"; git push -q origin HEAD:${GITHUB_REF_NAME:-chhand}""", shell=True)
CS.sahej = sahej
def milao():
    S, nahi = {}, []; S0 = {v: (i, d) for _, i, v, d in suchi()}
    for f in sorted(K.glob("*.json")):
        x = J(f)
        if f.stem not in S0 or len(x["bar"]) < 2: continue
        i, d = S0[f.stem]; P = {a for a, _ in panktiyan(i)}; best = None
        for a, p in enumerate(x["bar"]):
            for q in x["bar"][a + 1:]:
                saman = re.sub("-preview|^app-", "", p["m"]) == re.sub("-preview|^app-", "", q["m"])
                if saman and "hydrogen" not in p["m"]: continue  # एक ही मॉडल दो बार = दो गवाह नहीं; Hydrogen (v170) की दो अलग सुनवाई चलेगी, पर कड़ी कसौटी पर
                m, h, T = CS.jodi(p["L"], q["L"], d); T = [t for t in T if t[1] in P]; c = len({t[1] for t in T}) / len(P); ok = m >= (.9 if saman else .8) and h >= (.8 if saman else .55) and c >= .6
                if best is None or (ok, m * h) > (best[0], best[1] * best[2]): best = (ok, m, h, c, T)
        if best and best[0]: S[f.stem] = {"i": i, "p": dhancha(i), "T": best[4]}
        elif best: nahi.append((i, f.stem, *(round(y, 2) for y in best[1:4])))
    OUT.write_text(json.dumps(S, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); print("पक्के:", len(S), "; सहमत नहीं:", len(nahi)); print(*nahi, sep="\n")
if __name__ == "__main__":
    c = sys.argv[1:] or ["suchi"]
    if c[0] == "milao": milao()
    elif c[0] == "bharo": CS.bharo(int(c[1]) if c[1:] else 120, "gemini-4-hydrogen,gemini-flash-lite-latest,gemini-3.1-flash-lite,bade".split(",")); sahej()
    else: S = suchi(); print(len(S), "वीडियो,", len({x[1] for x in S}), "रचनाएँ,", round(sum(x[3] for x in S) / 3600, 1), "घंटे"); print(*S[:8], sep="\n")
