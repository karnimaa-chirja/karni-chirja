# प्राचीन राजस्थानी गीत, भाग 1 (1956): path/prachin-geet-1.txt → data/sangrah/rachna/anek-kavi/prachin-geet-mewar.json
# चलाना: python3 docs/dingal-granth/auzar/geet_mewar.py      पाठ सिर्फ़ path/ में सुधारो. दूसरी पढ़ाई archive.org के छपे-पाठ (OCR) से, शक पर पन्ना (v154).
import json, re
from pathlib import Path
Y = Path(__file__).resolve().parent.parent; D = Y.parent.parent / "data/sangrah"
KN = {"हरी सूर बारहठ": 550, "कृपाराम महड़ू": 2, "पहाड़खान आढ़ा": 683, "तेजराम आशिया": 41, "चंडीदान महियारिया": 131, "रामलाल आढ़ा": 61, "कमजी दधिवाड़िया": 134}
H = next((x["n"] for x in (lambda K: K if isinstance(K, list) else K["कवि"])(json.loads((Y.parent.parent / "data/kavi-kosh/kavi.json").read_text())) if isinstance(x, dict) and re.search("हुक(म|्म)ीचंद", x["नाम"])), 0); KN["हुक्मीचंद खिड़िया"] = H
KH = []; mul = lambda l: l.strip()
for l in (Y / "path/prachin-geet-1.txt").read_text(encoding="utf-8").split("\n"):
    if l[:1] == "=":
        n, t, jati, kv, _ = (l[1:].split("|") + [""] * 5)[:5]; KH.append({"t": t, "कवि": kv, **({"kn": KN[kv]} if KN.get(kv) else {}), "गीत_अंक": int(n), "p": [{"s": f"गीत {jati}".strip()}]})
    elif m := re.match(r"(\d+|\*)\|", l): KH[-1]["p"].append({"l": [mul(x) for x in l[m.end():].split("|")]})
P = [x for k in KH for x in k["p"] if "l" in x]
assert len(KH) == 21 and all(len(x["l"]) in (2, 4) for x in P), [len(x["l"]) for x in P]
d = {"id": "prachin-geet-mewar", "क्रम": 18.95, "कवि": "anek-kavi", "शीर्षक": "मेवाड़ के वीरों के गीत", "उपशीर्षक": f"{len({k['कवि'] for k in KH})} पुराने कवियों के {len(KH)} गीत, राघवदेव की कटारी से आगरा के क़िले तक", "विधा": "गीत", "माँ": [], "विषय": ["veer-ras"],
     "पंक्तियाँ": sum(len(x["l"]) for x in P), "छंद": len(P), "स्रोत": [],
     "पुस्तक": {"नाम": "प्राचीन राजस्थानी गीत, भाग 1", "संपादक": "गिरिधारीलाल शर्मा, सह-संपादक साँवलदान आशिया", "प्रकाशक": "साहित्य संस्थान, राजस्थान विश्व विद्यापीठ, उदयपुर", "साल": "1956", "नोट": "मूल पाठ जैसा छपा है वैसा, दो बार पढ़कर। सिर्फ़ वे गीत लिए हैं, जिनके नीचे चारण कवि का नाम छपा है। अर्थ और कठिन शब्द पुस्तक का भावार्थ और टिप्पणियाँ पढ़कर, सरल हिंदी में।"},
     "अर्थ_आधार": "साँवलदान आशिया और गिरिधारीलाल शर्मा (प्राचीन राजस्थानी गीत, भाग 1, 1956)",
     "परिचय": ["पंद्रहवीं सदी के राघवदेव से 1857 तक, मेवाड़ और उसके पड़ोस के वीरों पर कहे गए गीत। इनमें कोई दाँतों से कटारी निकालता है, किसी का कटा सिर शाबाशी देता है, कोई अंग्रेज़ों की क़ैद से अपने काका को छुड़ा लाता है, और कोई बाग़ी को शरण देकर अमर हो जाता है।",
               "हर गीत के साथ उसकी घटना और कवि का नाम है। ये गीत दरबार और रण में सुनाए जाते थे; इनमें उस समय के लोगों की अपनी आवाज़ और अपना पक्ष है। इतिहास की तारीख़ें पुस्तक की टिप्पणियों से हैं।"],
     "मूल_विचार": True, "खंड": KH}
(D / "rachna/anek-kavi/prachin-geet-mewar.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(len(KH), len(P), H)
