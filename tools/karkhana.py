#!/usr/bin/env python3
"""कारख़ाना (v115): ज्ञान-कोश की कविताओं का अर्थ, एक ही औज़ार से शुरू से अंत तक.
बड़े अभिलेखागारों का तरीका: कतार → पैकेट (पाठ + अपना शब्दकोश + अनजान शब्द) → बड़ा कोश → लिखना → कड़ी जाँच → सूची.
  python3 tools/karkhana.py katar [कितनी]            → आगे कौन-सी रचना (पुराने और दिवंगत कवि पहले, data/kosh/bhav-kram.json)
  python3 tools/karkhana.py paket <पोस्ट> …          → छंद (दोहराई टेर हटाकर), मिले शब्द, अनजान शब्द, और कोश के पते
  python3 tools/karkhana.py lo <फ़ाइल>                → लगाना + कड़ी जाँच (नीचे jaanch)
  python3 tools/karkhana.py jaanch <पोस्ट> …         → छूटे छंद, शब्द छंद में नहीं, अर्थ आपस में टकराते, अर्थ बहुत छोटा, सिर्फ़ मूल दोहराया, टेर का अर्थ छूटा
  python3 tools/karkhana.py kachche [पोस्ट …]        → जहाँ "(पक्का नहीं)" है: छंद + सीताराम जी लाळस के सबदकोस में देखने का पता
  python3 tools/karkhana.py roopantar <पोस्ट> …      → वही रचना संग्रह में दूसरे रूप में (धुंधले शब्द का साफ़ पाठ)
  python3 tools/karkhana.py ginti                     → दोनों गिनतियाँ (मूल रचनाएँ और ज्ञान-कोश)
सीताराम जी लाळस का राजस्थानी सबदकोस (dsal.uchicago.edu) सिर्फ़ शब्द देखने के लिए, cloud browser में; उसका पाठ सहेजना या साइट पर लगाना मना है (उनकी शर्त)."""
import collections, json, re, subprocess, sys, unicodedata, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kosh, paath, kosh_arth as K, bhandar as B
ROOT = K.ROOT; BH = ROOT / "data/kosh/bhav"; ALAG = r"[\s।॥,;:.!?/|\-–“”\"'’‘()\[\]\d०-९]+"
nf = lambda s: unicodedata.normalize("NFD", paath._nz(s)); url = lambda w: "https://dsal.uchicago.edu/cgi-bin/app/lalasa-2nd_query.py?matchtype=exact&searchhws=yes&qs=" + urllib.parse.quote(unicodedata.normalize("NFC", w))


def apna():
    """अपने लिखे शब्द: कोश के भाव + मूल रचनाओं के भाव"""
    G = collections.defaultdict(collections.Counter)
    for f in [*BH.glob("*.txt"), *(ROOT / "data/sangrah/bhav").glob("*/*.txt")]:
        for l in f.read_text(encoding="utf-8").splitlines():
            q = l.split("|")
            if l.startswith("#") and len(q) > 2:
                for j in q[2].split(";"):
                    a, _, b = j.partition("=")
                    if b: G[B.N(a.strip())][b.strip()] += 1
    return G


def paket(*W):
    G = apna(); J = B.jod(); S1, S2 = B.suchi(G), B.suchi(J); url_sab = []
    for i in map(int, W):
        r = paath.ROW[i]; C = K.chhand(i); print(f"\n=== {i} {r['t']} | {r['p']} | {r['v']}")
        ter = {l for l, n in collections.Counter(nf(l) for _, L, _ in C for l in set(L)).items() if n > 2}; dekhi = set(); mile, an = {}, collections.Counter()
        for n, L, m in C:
            o = []
            for l in L:
                z = nf(l)
                if z in ter and z in dekhi: o.append("[टेर]"); continue
                dekhi.add(z); o.append(l)
            print(f"{n}{' [अर्थ है]' if m else ''}| " + " / ".join(o))
            for t in re.split(ALAG, " ".join(x for x in o if x != "[टेर]")):
                k = B.N(t)
                if len(k) < 3 or k in mile: continue
                c = G.get(k)  # सिर्फ़ सीधा मेल: मूल-रूप वाला मेल "पाळणे=पालने" जैसे ग़लत सुझाव देता था
                if c: mile[k] = f"{t}=" + "/".join(x[:22] for x, _ in c.most_common(2))
                elif k in S1 or k in J: mile[k] = ""
                else: an[t] += 1
        print("मिले:", "; ".join([x for x in mile.values() if x][:70])); print("अनजान:", " ".join(an))


def jaanch(*W):
    G = apna(); w = lambda x: {B.V(t)[:3] for t in re.split(r"[\s,]+", x) if len(B.V(t)) > 1}; bura = 0
    for i in map(int, W):
        C = {n: (L, m) for n, L, m in K.chhand(i)}; R = {}
        for l in (BH / f"{i}.txt").read_text(encoding="utf-8").splitlines():
            q = (l.split("|") + [""] * 4)[:5]
            if re.match(r"#\d", l): R[int(q[0][1:].split(":")[0])] = q
        E = [f"छूटा छंद {n}" for n, (L, m) in C.items() if n not in R and not m] + [f"फ़ालतू {n}" for n in R if n not in C]
        for n, q in R.items():
            if n not in C: continue
            L = C[n][0]; H = nf("".join(L)); mul = nf(" ".join(L)); b = q[1]
            if len(b) < .45 * len(" ".join(L)): E.append(f"{n}: अर्थ छोटा ({len(b)}/{len(' '.join(L))}), कोई पंक्ति छूटी?")
            if any(len(nf(x)) > 30 and nf(x) in mul for x in re.split("[।,]", b)): E.append(f"{n}: मूल पंक्ति ही दोहरा दी")
            for j in q[2].split(";"):
                a, _, c = j.partition("="); a = a.strip()
                if a and not all(nf(x) in H for x in re.split(r"[\s,]+", a)): E.append(f"{n}: शब्द छंद में नहीं: {a}")
                D = [y for y, z in G.get(B.N(a), {}).items() if y != c.strip() and z > 2]  # तीन जगह वही अर्थ हो तभी टोको
                if a and D and not any(w(c) & w(y) for y in D): E.append(f"{n}: ⇄ {a}={c.strip()} | और जगह: {' / '.join(D[:3])}")
        print(i, paath.ROW[i]["t"][:40], "✓" if not E else ""); [print("   ", x) for x in E]; bura += len(E)
    print(bura, "बातें देखनी हैं")


def kachche(*W):
    for f in sorted(BH.glob("*.txt"), key=lambda f: int(f.stem)):
        if W and f.stem not in W: continue
        C = {n: L for n, L, _ in K.chhand(int(f.stem))}
        for l in f.read_text(encoding="utf-8").splitlines():
            if "पक्का नहीं" in l:
                n = int(l[1:].split(":")[0]); t = re.findall(r'[^।.]*पक्का नहीं', l)[0]; S = re.findall(r'"([^"]+)"', t) or []
                print(f"{f.stem} #{n} {t.strip()}\n    " + " / ".join(C[n])[:300]); [print("    ", x, url(x)) for s in S for x in s.split()[:4]]


def katar(k=25):
    P = json.loads((ROOT / "data/kosh/bhav-kram.json").read_text(encoding="utf-8"))["क्रम"]; o = 0
    try: r = subprocess.run(["git", "show", "origin/chalu:halat.json"], cwd=ROOT, capture_output=True, text=True); band = set((json.loads(r.stdout)["काम"] or {}).get("पोस्ट", [])) if r.returncode == 0 else set()
    except Exception: band = set()
    YH = json.loads((ROOT / "data/kosh/yahan.json").read_text(encoding="utf-8"))["यहाँ"]
    for i in P + [i for i in sorted(paath.HAI) if i not in P and paath.ROW[i]["v"] in K.PADYA and paath.ROW[i]["u"].replace(kosh.SRC, "") not in YH]:  # सूची पूरी हो तो आज के कवि
        if i in band: continue
        C = K.chhand(i); H = paath.bhav_padho(ROOT, i); b = sum(not m and n not in H for n, _, m in C)
        if b: print(i, paath.ROW[i]["t"][:60], "|", paath.ROW[i]["p"], "|", b); o += 1
        if o >= int(k): break


def roopantar(*W):
    """पाठ-मिलान (collation): वही छंद संग्रह में और कहाँ, थोड़े फ़र्क़ से; धुंधला शब्द दूसरे रूप में अक्सर साफ़ मिलता है"""
    I = collections.defaultdict(set); T = {}
    for q in sorted(paath.HAI):
        if paath.ROW[q]["v"] in K.PADYA:
            for n, L, _ in K.chhand(q):
                v = B.V(" ".join(L)); T[(q, n)] = (v, L)
                for k in range(0, len(v) - 8): I[v[k:k + 9]].add((q, n))
    for q in map(int, W):
        G = collections.defaultdict(list)
        for n, L, _ in K.chhand(q):
            v = T[(q, n)][0]; C = collections.Counter(x for k in range(0, len(v) - 8) for x in I[v[k:k + 9]] if x[0] != q)
            for x, m in C.most_common(1):
                if m > .3 * len(v): G[x[0]].append((n, x[1]))
        for p, L in G.items():
            if len(L) > 1 or len(K.chhand(q)) < 3: print(q, "⇄", p, paath.ROW[p]["t"][:50], L[:12])


def ginti():
    K.suchi(); print(subprocess.run([sys.executable, str(ROOT / "tools/saral.py")], capture_output=True, text=True).stdout.strip()[-300:])


if __name__ == "__main__":
    paath.load(ROOT, kosh.LOC); A = sys.argv[2:]; c = sys.argv[1] if len(sys.argv) > 1 else "ginti"
    if c == "lo":
        o = subprocess.run([sys.executable, str(ROOT / "tools/kosh_kist.py"), A[0]], capture_output=True, text=True); print(o.stdout, o.stderr[-600:])
        if o.returncode: sys.exit(1)
        jaanch(*o.stdout.split("छंद")[-1].split()); K.suchi()
        p = subprocess.run([sys.executable, str(ROOT / "tools/shuru.py"), "rakho", o.stdout.split("\n")[0].strip()[:120], A[0]], capture_output=True, text=True); print(p.stdout.strip() or "⚠ GitHub पर सहेजा नहीं: " + p.stderr.strip()[-200:])  # v116
    else: {"katar": katar, "paket": paket, "jaanch": jaanch, "kachche": kachche, "roopantar": roopantar, "ginti": ginti}[c](*A)
