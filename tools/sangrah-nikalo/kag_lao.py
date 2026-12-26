"""v80 (एक बार का औज़ार): दूसरे खाते की दी काग-सामग्री data/gherav/natija-kag/ → साइट का डेटा
  data/gherav/sahitya/kag-chainal.csv  ट्रस्ट के चैनल के चुने हुए वीडियो और काग के दूसरे वीडियो (कच्ची सूची के रूप में; आगे sahitya_milan.py)
  data/gherav/sahitya-niyam.json       नाम, आवाज़, प्रकार, किसका वीडियो
  data/kag/samuh.json                  पेज पर कौन-सा वीडियो किस पट्टी में; छोड़े हुए कारण के साथ
  data/kag/awaz.json                   ट्रस्ट के पास रखी 65 रिकॉर्डिंग; जो YouTube पर भी हैं, उनका पता"""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; N_ = ROOT / "data/gherav/natija-kag"; csv.field_size_limit(10 ** 9)
D = lambda f: list(csv.DictReader(open(N_ / f, encoding="utf-8-sig")))
ginti = lambda s: int(float(re.sub("[KM]", "", s) or 0) * (1000 if "K" in s else 1e6 if "M" in s else 1))
CH = "Kag Sahitya (Kavi Kag)"; KAG = "दुला भाया “काग” (मूल आवाज़)"
KISM = {"मूल आवाज़": "mool", "दूसरे की गाई कागवाणी": "gaai", "रामभाई काग": "rambhai", "पुराना डायरो": "dayro", "भाषण या श्रद्धांजलि": "vandana", "रामकथा": "vandana"}
CHHOD = {**dict.fromkeys(("RBkyRjKb5ew", "TflSLGkpcOw", "-JcFfZMyy98"), "राजनीति के लोगों का भाषण"), **dict.fromkeys(("BoMRBagG1J8", "NOJ4NUkYOAA", "MU22_pQhy3Y"), "दो मिनट से छोटा औपचारिक संदेश"),
         **dict.fromkeys(("u0ccyzRZ6B0", "Y9eX_6qF1oQ", "ZdtMKoBceZY", "kV88ILoGjCc", "BwElQk1bTOU", "hx2jhssYdi8", "HyF_GiRZBGk"), "चारण बोर्डिंग या समाज की बैठक, काग बापू का साहित्य नहीं"),
         **dict.fromkeys(("naA1rrFVHrY", "wzpkei-3hEA", "cK7Q5Ba-Wns"), "कैंप, ऐप का प्रचार या मंदिर का पाटोत्सव"), **dict.fromkeys(("TOuCR5--ZkA", "20t_U-U7_Yw"), "फ़िल्मी ग़ज़ल"),
         "oNPnHMV-AZ0": "सोनल माँ की स्तुति: माँ के पेज के लिए अलग से देखनी है", "Fws7ZUsZIH0": "ट्रस्ट ने इसे छिपा (Unlisted) रखा है"}
AUR = {"GK1bxQVNnys": "vandana", "_lLq5K7e4Fw": "vandana"}  # "अन्य" में से
# साइट पर पहले से चुने हुए, दूसरे चैनलों के
BAHAR = {"mool": "HqFqMlCuElk 6TmZl4RKXVU tjuF76zU90M JmlA92wjP2w okXKfsVRYVs wc0dM1tzIcg RP75WrXM0MU Avaff1bsNa4 8iM-6TPZDUo Qxz3dUFJBqc H-t5pLKxlEg".split()}
NAAM = {"tHB0Q7cvx9M": "लोकसाहित्य की प्रस्तुति", "dBG4Flj0Fig": "हालो हालो मानवीयुं ना मेळे", "ItK8jf8d35M": "भोजा लादित चारण का प्रसंग", "bcQdyazkhgg": "रवींद्रनाथ टैगोर का प्रसंग", "HqFqMlCuElk": "राजपूतानी की भूल", "6TmZl4RKXVU": "लोक रामायण",
        "tjuF76zU90M": "रावण की सभा में अंगद", "JmlA92wjP2w": "रंग मोरला", "okXKfsVRYVs": "जोगीदास खुमाण की वार्ता", "wc0dM1tzIcg": "भरत मिलाप, भाग 2", "RP75WrXM0MU": "नृसिंह अवतार", "Avaff1bsNa4": "भरत मिलाप", "8iM-6TPZDUo": "हनुमान जी का समुद्र लाँघना",
        "Qxz3dUFJBqc": "चारणी छंद", "H-t5pLKxlEg": "देवी महिमा", "EfNG8dYS-Hk": "आदित्य गढवी के पसंद के कागबापू के गीत", "0pvXZ1Ffe5I": "स्विट्ज़रलैंड की कथा में काग की वाणी", "TOuCR5--ZkA": "", "o3Mh62NOExw": "काग वंदना, 1998", "cpi0J_6jcDY": "काग वंदना 2025: पूरा लोक-डायरो"}
AWAZ_YT = {2: "tjuF76zU90M", 10: "Avaff1bsNa4", 13: "8iM-6TPZDUo", 34: "RP75WrXM0MU", 43: "dBG4Flj0Fig", 56: "okXKfsVRYVs", 57: "ItK8jf8d35M", 60: "HqFqMlCuElk"}  # नाम वही और अवधि आधे मिनट के अंदर
HISSA = {"Ramayan Prasango": "रामायण के प्रसंग", "Mahabharat Prasango": "महाभारत और धर्म", "Anya Prasango": "दूसरे प्रसंग और छंद", "Lokgeet": "लोकगीत", "Lokvarta": "लोककथाएँ", "Duha": "दुहे और सवैये"}


def saaf(t):
    t = re.sub(r"\s*\((?:कागधाम डायरो|काग ओच्छव.*?|भाईश्री.*?|कागधाम.*?|फ़ेसबुक लाइव|गीत|वक्तव्य)\)", "", t); t = t.replace("ढ़", "ढ").replace("ओच्छव", "ओछव").replace(" – ", ": ")
    return re.sub(r"\s+", " ", t).strip()


if __name__ == "__main__":
    V = D("kag-video.csv"); S = {k: [] for k in ("mool", "gaai", "rambhai", "dayro", "vandana")}; chh = {}; O = []
    p = ROOT / "data/gherav/sahitya-niyam.json"; N = json.loads(p.read_text(encoding="utf-8"))
    N["चैनल_नाम_और"][CH] = "काग साहित्य चैनल"
    for r in V:
        i, k = r["वीडियो_id"], KISM.get(r["किस्म"]) or AUR.get(r["वीडियो_id"])
        if i in CHHOD or not k: chh[i] = CHHOD.get(i) or "बड़े वीडियो की छोटी क्लिप (शॉर्ट)"; continue
        S[k].append((ginti(r["कितनी बार देखा"]), i)); O.append([i, r["शीर्षक"], CH, "https://www.youtube.com/@KagSahitya", ginti(r["कितनी बार देखा"]), "", r["साल"], r["अवधि"], "True", "ट्रस्ट का चैनल", ""])
        N["जोड़ो"][i] = "dula-kag"; N["साफ़_शीर्षक"][i] = NAAM.get(i) or saaf(r["रचना_या_विषय"]); kaun = r["किसकी_आवाज़"].replace("ढ़", "ढ").replace("; ", ", ")
        N["आवाज़"][i] = KAG if k == "mool" else {"रामभाई दुलाभाई काग": "रामभाई काग"}.get(kaun, kaun) or "काग साहित्य चैनल"
        N["किस्म"][i] = "चर्चा" if k == "vandana" else "बात" if k == "mool" else "गुजराती"
        if i in N["हटाओ"]: N["हटाओ"].remove(i)
    khoj = ROOT / "data/gherav/sahitya/khoj.csv"; pur = {r["id"]: r for f in sorted((ROOT / "data/gherav").glob("**/*.csv")) if "natija" not in str(f) and f.name != "kag-chainal.csv" for r in csv.DictReader(open(f, encoding="utf-8-sig")) if r.get("id") and r.get("शीर्षक")}
    BHV = {b["यूट्यूब"][-11:] for b in json.loads((ROOT / "data/bhajan.json").read_text(encoding="utf-8"))["भजन"]}
    baki = [v for v, k in N["जोड़ो"].items() if k == "dula-kag" and v not in {o[0] for o in O}]
    for i in dict.fromkeys([*BAHAR["mool"], *baki]):
        r = pur.get(i)
        if not r: print("कच्ची सूची में नहीं:", i, "(साइट पर पहले से)" if i in BHV else ""); 
        else: O.append([i, r["शीर्षक"], r["चैनल"], r.get("चैनल_लिंक", ""), r.get("views", ""), r.get("likes", ""), r.get("तारीख", ""), r["अवधि"], r.get("embed", "True"), r.get("सवाल", ""), r.get("विवरण", "")])
        g = "mool" if i in BAHAR["mool"] else "gaai"; S[g].append((int(re.sub(r"\D", "", str((r or {}).get("views") or "")) or 0), i))
        if i in BAHAR["mool"]: N["आवाज़"][i] = KAG; N["साफ़_शीर्षक"][i] = NAAM[i]; N["किस्म"][i] = "बात"; N["जोड़ो"][i] = "dula-kag"
    with open(ROOT / "data/gherav/sahitya/kag-chainal.csv", "w", encoding="utf-8", newline="") as h:
        w = csv.writer(h); w.writerow("id शीर्षक चैनल चैनल_लिंक views likes तारीख अवधि embed सवाल विवरण".split()); w.writerows(O)
    p.write_text(json.dumps(N, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ROOT / "data/kag/samuh.json").write_text(json.dumps({"_": "v80: पेज की पट्टियाँ (tools/sangrah-nikalo/kag_lao.py ने बनाईं). छोड़े = ट्रस्ट के चैनल के वे वीडियो जो साइट पर नहीं लगे, कारण के साथ", **{k: [i for _, i in sorted(L, key=lambda x: -x[0])] for k, L in S.items()}, "छोड़े": chh}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    A = {}
    for r in D("kag-audio.csv"):
        n = int(r["क्रम"]); t = r["नाम हिंदी में"].replace("ढ़", "ढ"); m = re.match(r"(.*?)\s+भाग (\d)$", t); t, bh = (m[1], int(m[2])) if m else (t, 0); x = r["प्रसंग एक पंक्ति में"]
        if n == 17: continue  # वही रिकॉर्डिंग दो बार (नाम और अवधि एक)
        x = "" if "आगे का भाग" in x else re.sub(r"^(?:रामायण|महाभारत): ", "", x); L = A.setdefault(HISSA[r["हिस्सा"]], [])
        e = next((q for q in L if q[0] == t and bh), None)
        if not e: e = [t, x, []]; L.append(e)
        e[2].append([bh, r["अवधि"], AWAZ_YT.get(n, "")])
    (ROOT / "data/kag/awaz.json").write_text(json.dumps({"_": "v80: कवि श्री दुला काग मेमोरियल ट्रस्ट के पास रखी आकाशवाणी की रिकॉर्डिंग (kagsahitya.org/audios, 26-12-2026). [नाम, प्रसंग, [[भाग, अवधि, YouTube पर वही रिकॉर्डिंग]…]]. आवाज़ की नकल साइट पर नहीं", "सूची": A}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: len(v) for k, v in S.items()}, "छोड़े", len(chh), "| रिकॉर्डिंग", sum(len(e[2]) for L in A.values() for e in L), "नाम", sum(map(len, A.values())))
