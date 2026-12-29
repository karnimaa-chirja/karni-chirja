"""फ़ोन के Gemini ऐप से "कौन-सी पंक्ति कब बोली गई" (v170): विक्रम जी पेस्ट करते हैं, जवाब यहाँ जुड़ता है. तरीका और कसौटी chhand_samay.py वाली.
  python3 tools/app_samay.py banao                     → /home/claude/kaam/gemini-app/ में हर वीडियो का पूरा संदेश
  python3 tools/app_samay.py lo <वीडियो> <मॉडल> <फ़ाइल>  → जवाब जमा (data/chhand-samay/kacha); दो अलग मॉडल के जवाब हों तो मेल दिखाता है
फिर: python3 tools/chhand_samay.py milao"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import json, chhand_samay as C
GHAR = Path("/home/claude/kaam/gemini-app")
SUCHI = [("S5VoqMQXN2U", "ghanshyam-ashtak"), ("ZhZ2Bbg7lvU", "rasashtak-charchari"), ("B-0AZQt7yEg", "radha-raman-stuti"), ("r_pqp6Md9Pg", "siddheshwar-stuti")]
SANDESH = """यह YouTube वीडियो पूरा, शुरू से अंत तक, आवाज़ के साथ सुनो: https://www.youtube.com/watch?v={v}

गायक: जीतूदाद गढवी। रचना: "{naam}", कवि ब्रह्मानंद स्वामी। वीडियो की लंबाई: {d}।
काम: नीचे रचना की {n} पंक्तियाँ हैं, हर एक के आगे उसका नंबर है। बताओ कि कौन-सी पंक्ति वीडियो में किस समय गाना या बोलना शुरू हुई।

नियम:
1. समय आवाज़ सुनकर लिखो, उस पल का जब पंक्ति का पहला शब्द सुनाई दे। ढाँचा मिनट:सेकंड.दशमलव, जैसे 3:07.4
2. गाने के असली क्रम में लिखो। पंक्ति दोहराई जाए तो हर बार अलग से लिखो, उसी नंबर के साथ।
3. हर छंद के अंत वाली पंक्ति (टेक) एक जैसी है। उसका नंबर उसी छंद का लिखो जो अभी चल रहा है।
4. सिर्फ़ संगीत, आलाप या बातचीत शुरू हो तो उस समय पर नंबर 0 लिखो।
5. कोई दूसरा दूहा या छंद गाया जाए जो नीचे नहीं है, तो नंबर X लिखो।
6. जो पंक्ति नहीं गाई गई, उसे मत लिखो।
7. समय अंदाज़े से या बराबर-बराबर बाँटकर कभी मत लिखो। शीर्षक, विवरण या सबटाइटल देखकर भी नहीं। अगर तुम इस वीडियो की आवाज़ नहीं सुन सकते, तो सिर्फ़ इतना लिखो: "आवाज़ नहीं सुन सकता"।

जवाब ऐसे दो, हर पंक्ति अलग, सब एक ही कोड-ब्लॉक में, और कुछ नहीं:
0:00.0 | 0
0:21.4 | 1-0
0:25.9 | 1-1

पहली पंक्ति 0:00.0 से शुरू हो और आख़िरी गाई गई पंक्ति तक सब हो। बीच में रुकना पड़े तो "आगे बाकी है" लिखो; मैं "आगे" लिखूँगा, तब वहीं से जारी रखना।

पाठ:
{paath}
"""


def rows(): return {r[0]: r for r in C.J(C.ROOT / "data/sahitya-video.json")}


def banao():
    GHAR.mkdir(parents=True, exist_ok=True); R = rows()
    for k, (v, i) in enumerate(SUCHI, 1):
        i = "brahmanand-swami/" + i; P = C.panktiyan(i); naam = C.J(C.ROOT / f"data/sangrah/rachna/{i}.json")["शीर्षक"]
        t = SANDESH.format(v=v, naam=naam, d=R[v][3], n=len(P), paath="\n".join(f"{a}  {l}" for a, l in P))
        f = GHAR / f"gemini-{k}-{i.split('/')[1]}.txt"; f.write_text(t, encoding="utf-8"); print(f, len(t), "अक्षर", len(P), "पंक्ति", R[v][3])


def lo(v, m, f):
    i = "brahmanand-swami/" + dict(SUCHI)[v]; P = {a for a, _ in C.panktiyan(i)}; d = int(C.CS.sec(rows()[v][3])); L, bh = [], []
    for l in Path(f).read_text(encoding="utf-8").splitlines():
        x = re.match(r"\W*((?:\d+:)?\d{1,2}:\d{2}(?:\.\d+)?)\W+(\d+-\d+|0|X|x)\W*$", l.strip())
        if not x: continue
        s = round(C.CS.sec(x[1]), 2); n = 0 if x[2] == "0" else -1 if x[2] in "Xx" else x[2]
        if isinstance(n, str) and n not in P: bh.append(f"ऐसी पंक्ति नहीं: {n}"); continue
        if s > d + 2: bh.append(f"वीडियो से बाहर का समय: {x[1]}"); continue
        if L and s < L[-1][0]: bh.append(f"समय पीछे गया: {x[1]}")
        L.append([s, n])
    g = [b[0] - a[0] for a, b in zip(L, L[1:]) if isinstance(a[1], str) and isinstance(b[1], str)]
    if len(g) > 15 and max(map(g.count, set(g))) / len(g) > .5: bh.append("शक: आधे से ज़्यादा पंक्तियाँ ठीक बराबर दूरी पर, यानी अंदाज़े से बाँटी हुई")
    print(f"{i}: {len(L)} समय, {len({n for _, n in L if isinstance(n, str)})}/{len(P)} पंक्तियाँ, आख़िरी {L[-1][0] if L else 0:.0f}/{d}"); print(*bh[:15], sep="\n")
    if not L or any(b.startswith("शक") for b in bh): return print("✗ जमा नहीं किया")
    J = C.load(v); J.update(n=i, d=d, x=1); J["bar"] = [b for b in J["bar"] if b["m"] != "app-" + m] + [{"t": "app", "m": "app-" + m, "L": L}]
    C.K.mkdir(parents=True, exist_ok=True); (C.K / f"{v}.json").write_text(json.dumps(J, ensure_ascii=False), encoding="utf-8")
    B = J["bar"]
    for a in range(len(B)):
        for b in B[a + 1:]:
            q, h, T = C.CS.jodi(B[a]["L"], b["L"], d); print(f"मेल {B[a]['m']} / {b['m']}: सहमति {q:.2f} (चाहिए .8), हिस्सा {h:.2f} (.55), पंक्तियाँ {len({t[1] for t in T})}/{len(P)}")


if __name__ == "__main__":
    c = sys.argv[1:]
    if c[:1] == ["banao"]: banao()
    elif c[:1] == ["lo"] and len(c) == 4: lo(*c[1:])
    else: sys.exit(__doc__)
