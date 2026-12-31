#!/usr/bin/env python3
"""रघुनाथ रूपक (v194): पहली पढ़ाई (raghunath-nNNN-nNNN.txt) → साफ़ मसौदा. मूल छंद नहीं छूता, सिर्फ़ संपादक की टीका में छपाई की घिसावट ठीक करता है:
ब की घिसी रेखा (वहुत → बहुत), उड़ी बिंदी (रामचद्र → रामचंद्र), ष/प (दोप → दोष). शर्त: छपा रूप हमारी हिंदी में कहीं न हो और सुधरा रूप कई बार हो.
  python3 raghunath_saf.py <पहली-पढ़ाई.txt> <मसौदा.txt>     बदले शब्दों की सूची छापता है; उसे पढ़ना ज़रूरी."""
import collections, itertools, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[3]; G = collections.Counter(); W = re.compile(r"[ऀ-ॣॱ-ॿ]+")
for f in [*(R / "data/kosh/bhav").glob("*.txt"), *(R / "data/sangrah/bhav").glob("*/*.txt")]:
    for l in f.read_text(encoding="utf-8").splitlines():
        q = l.split("|")
        if l[:1] != "@" and len(q) > 1: G.update(W.findall(" ".join([q[1], *(x.split("=")[-1] for x in (q[2].split(";") if len(q) > 2 else [])), *q[3:]])))
HATH = json.loads((Path(__file__).parent / "raghunath-hath.json").read_text(encoding="utf-8")) if (Path(__file__).parent / "raghunath-hath.json").exists() else {}


def roop(w):
    """छपे शब्द के मुमकिन सही रूप"""
    P = [i for i, c in enumerate(w) if c in "वपॅॉ"]; o = {w}
    if len(P) < 6:
        for m in itertools.product(*[{"व": "वब", "प": "पष", "ॅ": "ँं", "ॉ": ("ाँ", "ां")}[w[i]] for i in P]):
            t = list(w)
            for i, c in zip(P, m): t[i] = c
            o.add("".join(t))
    for x in list(o):
        o |= {x[:i] + b + x[i:] for i in range(1, len(x) + 1) if x[i - 1] not in "्ंँः" and (i == len(x) or x[i] not in "ािीुूृेैोौ्ंँः़") for b in "ंँ"}
        o |= {x[:i + 1] + "़" + x[i + 1:] for i, c in enumerate(x) if c in "डढ" and x[i + 1:i + 2] != "़"}
    return o


def saf(w, B):
    if w in HATH: B[w, HATH[w]] += 1; return HATH[w]
    if G[w] > 1 and not re.search("[ॅॉ]", w): return w
    c = max(roop(w), key=lambda x: (G[x], x == w))
    if G[c] >= max(3, 4 * G[w]) and c != w: B[w, c] += 1; return c
    return w


if __name__ == "__main__":
    B, NA, o = collections.Counter(), collections.Counter(), []
    for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if l.startswith("##रिपोर्ट"): break
        if l.startswith("!") or not l.strip(): continue
        if l[0] == ">":
            l = l.replace("{?}", "").replace("।ग", "ग").replace(" ,", ","); F = lambda t: W.sub(lambda m: saf(m[0], B), t)
            if l.startswith(">शब्द|"): l = ">शब्द|" + "; ".join(HATH.get(a.strip(), a.strip()) + "=" + F(b).strip() for a, _, b in (x.partition("=") for x in l[6:].split(";")))  # "=" के पहले कवि का शब्द है: अपने-आप नहीं बदलता
            else: k, t = l.split("|", 1); l = k + "|" + F(t)
            NA.update(x for x in W.findall(l.split("|", 1)[1]) if not G[x])
            for a, b in ((r"(त|ल|य|रह)े है(?= |,|$)", r"\1े हैं"), (r"\bवन (सकते|जाते|जाता|गये|गया)", r"बन \1"), (r"\bअत में", "अंत में"), (r"\bभग\b", "भंग"), (r"वश (का )?विनाश", r"वंश \1विनाश")): l = re.sub(a, b, l)
        o.append(l)
    Path(sys.argv[2]).write_text("\n".join(o) + "\n", encoding="utf-8")
    print("बदले:", " · ".join(f"{a}→{b}" for (a, b), n in B.most_common())); print("\nअनजान:", " ".join(NA))
