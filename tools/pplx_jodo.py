"""Perplexity की भरी Excel (भाग, नंबर, …, फ़ैसला, माँ, गायक, कारण) → आयात वाली CSV.
python3 tools/pplx_jodo.py भरी.xlsx बाहर.csv ; फ़ैसले data/gherav/pplx-jawab.json में (कोई भी Claude दोबारा न पूछे)"""
import csv, glob, json, re, sys, collections
from pathlib import Path
from openpyxl import load_workbook
R_ = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R_ / "tools"))
from gali_prep import canon
K = json.load(open(R_ / "data/bhajan.json", encoding="utf-8"))["कलाकार"]
N = {"आवड़ दान जुडिया": "aavaddanjudiya", "आवड़दान जुढ़िया": "aavaddanjudiya", "किन्नू बन्ना": "drkarnipratapsinghaadhakinnubanna", "सुरजीत कुमार": "surjeetkumar", "कंचन वर्षा": "kanchanvarshabithu",
     "कंचनवर्षा बीठू": "kanchanvarshabithu", "जयेश चारण": "k95928", "जयेश रतनू": "jayeshdanratnughodaran", "निशा भूरा": "nishabhura", "राजेंद्र कविया": "rajendrakaviya", "शंकर दान बीठू": "shankardanbithu", "शंकर दान वीठू": "shankardanbithu",
     "रतन दान बारहठ": "ratandan", "सोम कविया": "k28709", "मोहन दान वीठू": "mohandanvithujhanakli", "अर्जुन दान चारण": "arjundancharan", "खेतदान भादरेश": "khetdanbarhathbhadresh", "रमा कुमारी": "ramakumari", "सतपाल सिंह सांदू": "satyapalsandu",
     "गुलाबदान झांपली": "k31553", "मलेश दान": "k6159", "मलेश दान चारण": "k6159", "रिड़मलदान भियाड़": "k60400", "रामदान बीठू": "ramdanvithusagar", "सलीम बीकानेरी": "k20681", "लीला रतनू": "leelaratnu", "प्रवीण सांगड़": "praveendansangad",
     "कैलाश दान झीबा": "kailashdanjheenajhamphlikhurd", "गजादान चारण": "drgajadancharanshaktisut", "कालू सिंह गंगासरा": "kalusinghgangasara", "आयुष चारण": "k28715", "गिरधारी दान रतनू": "k38266", "उगम दान सांगड़": "k1393", "गणपतदान सांगड़": "ganpatdansangad",
     "जीवनदान चारण": "k44193", "सेणीदान देथा": "shrenidandetha", "श्रेणीदान देथा": "shrenidandetha", "दीपसिंह भाटी": "k33420", "नवरत्न सिंह रावल": "k65640", "सीताराम पंचारिया": "k8641", "आदित्य गढ़वी": "adityagadhvi2", "अमृत राजस्थानी": "amritrajasthani",
     "मनोज कंवर मालावत": "k9642", "नेहा अमरावत": "nehaamarawat", "नारायणदान रतनू": "narayandan", "कल्याण सिंह पालावत": "kalyansinghpalawat", "विशाल सिंह कविया": "", "विशाल कविया": "विशाल सिंह कविया जी"}
DEVI = {"लक्ष्मी बाईसा": "लक्ष्मी बाईसा", "-": "माताजी"}
src, out = sys.argv[1:3]; T = {}
for f in glob.glob(str(R_ / "data/gherav/api/*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8")): T.setdefault(r["youtube_link"][-11:], r)
W = load_workbook(src)["सूची"]; J = {}; O = []; naye = collections.Counter()
SUDHAR = {(1, 11): ("रखो", "माताजी"), (1, 20): ("रखो", "माताजी")}  # शीर्षक में "चिरजा" + चारण गायक: माताजी में रखी (Claude, v46)
for row in W.iter_rows(min_row=2, values_only=True):
    b, i, t, ch, l, _, f, m, g, k = row[:10]
    if not b: continue
    v = l[-11:]
    if (b, i) in SUDHAR: f, m = SUDHAR[(b, i)]
    J[v] = [f, m or "", g or "", k or ""]
    if f != "रखो": continue
    ps = []
    for x in re.split(r",\s*", (g or "").strip(" -")):
        if not x: continue
        c = N.get(x) or canon(x, {"वीडियो_शीर्षक": "", "नोट": "", "चैनल": ""}); c = K[c]["नाम"] if c in K else c
        ps.append(c)
    if (b, i) == (1, 11): ps = ["राजवीर चारण जी"]
    if (b, i) == (1, 20): ps = [K["govinddan"]["नाम"]]
    if ps and ps[0] not in {x["नाम"] for x in K.values()}: naye[ps[0]] += 1
    r = T[v]; gr = ""
    if re.search(r"हरिरस|hariras", t, re.I): gr = "हरिरस"
    elif re.search(r"देवियांण|देवीयांण|deviy", t, re.I) and re.search(r"ईसर|ईशर|ishar|isardas|सामुहिक|Deviyaan|देवीयांण", t + r["विवरण"], re.I) and not re.search(r"दूजी|duji|दोहे", t, re.I): gr = "देवियांण"
    O.append(dict(वीडियो_शीर्षक=r["वीडियो_शीर्षक"], youtube_link=l, चैनल=r["चैनल"], कलाकार=" व ".join([ps[0], ps[1].replace(" जी", "") + " जी"]) if len(ps) > 1 and (b, i) != (1, 14) else (ps or [""])[0], artist_english="", views=r["views"], likes=r["likes"],
                  अपलोड_तारीख=r["अपलोड_तारीख"], अवधि=r["अवधि"], देवी=DEVI.get(m, m or "माताजी"), पहली_पंक्ति="", ग्रंथ=gr, रचनाकार="", नोट="Perplexity: " + (k or "")))
json.dump(J, open(R_ / "data/gherav/pplx-jawab.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
w = csv.DictWriter(open(out, "w", encoding="utf-8", newline=""), fieldnames=list(O[0])); w.writeheader(); w.writerows(O)
print(len(O), "ग्रंथ", collections.Counter(o["ग्रंथ"] for o in O), "नए गायक", dict(naye)); print([(o["ग्रंथ"], o["वीडियो_शीर्षक"][:50]) for o in O if o["ग्रंथ"]])
