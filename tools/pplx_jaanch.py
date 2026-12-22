"""शक वाले वीडियो में से सबसे काम के चुनकर Perplexity के छोटे प्रॉम्प्ट (30-30 वीडियो) बनाना.
python3 tools/pplx_jaanch.py [कितने भाग=10]  → docs/pplx-jaanch/bhag-01.txt … और data/gherav/pplx-jaanch.json (भाग → नंबर → वीडियो)
गुजराती/दूसरे देव/कथा/मेला यहाँ नहीं — वे Gemini की मुफ़्त जाँच में."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import api_bharo as A, gemini_jaanch as J
ROOT = J.ROOT; N = int(sys.argv[1]) if sys.argv[1:] else 10; PER = 30
GUJ = re.compile(r"[\u0a80-\u0aff]|gadh?a?vi|garb[ao]|dayr[ao]|gujarat|ahir|chauhan|\bni\b|\bna\b|\bno\b|kutch|khodal|khodiyar|mogal|sonal|गरबा|डायरो|सोनल|मोगल|खोडियार|खोडल", re.I)
CHIR = re.compile(r"चिरजा|चीरजा|चिरज|chirja|chiraj|chirza", re.I)
RAJ = re.compile(r"दान\b|दान जी|चारण|कविया|रतनू|बारहठ|देपावत|बिठू|बीठू|सांदू|पालावत|पलावत|charan|kaviya|ratnu|barhath|depawat|bithu|palawat|बाईसा|baisa|देशनोक|देशाण|deshnok|सुरराय|डाढाळ|डाढाल|मावड़ी|जोगण|भगवती|जगदम्ब|जगदंब|अम्ब|अंब|ambe|jagdamb|सगत|मढ", re.I)
NAHI = re.compile(r"कथा|katha|प्रवचन|किर्तन|कीर्तन|kirtan|संवाद|भाषण|news|न्यूज|बातपोश|वार्ता|varta|comedy|कॉमेडी|मेळ|मेला|vlog|dance|डांस|घूमर|ghoomer|ghumar|बन्न|बना|banna(?! )|विवाह|शादी|vivah|wedding|फागण|फागुन|fagan|fagun|holi|होली|लाइव है|is live|माजीसा|majisa|भटियाणी|bhatiyani|जसोल|jasol|भैरव|भैरू|भेरू|भेरु|bheru|bhairav|रामदेव|ramdev|जीण|jeen|काली|कालका|kali|kalka|चामुंडा|चामुण्डा|chamund|नागणेच|nagnech|दुर्गा|durga|वैष्णो|शेरा|shera|गणेश|ganesh|गणपति|शिव|shiv|महादेव|mahadev|श्याम|shyam|कृष्ण|krishn|राम\b|हनुमान|बालाजी|balaji|गुरु|guru|सती|sati |शीतला|sheetla|बाण माता|baan|आशापुरा|ashapura|संतोषी|सरस्वती|लक्ष्मी माता|brahm|ब्रह्म|ब्राह्म|जोगणिया|jogniya|आई माता|aai mata|aai mataji|खिमज|सुंधा|sundha|मेलडी|meldi|दशा|dasha|राणी|rani|सेना|sena|पार्ट|part ?-? ?\d|भाग ?-? ?\d|फिल्म|film|trailer|mashup|dj|karaoke|ringtone|whatsapp|status|मम्मी|मदर|mother|माँ बाप|मां बाप|maa baap|सास|बेटी|beti", re.I)
C = []
for g, v, gl, vid, t, d, ch in J.shak():
    t2 = re.sub(r"[#@]\s?\S+", " ", t)
    if g or GUJ.search(t2 + " " + ch) or (NAHI.search(t2) and not CHIR.search(t2)) or not (RAJ.search(t2) or CHIR.search(t2)): continue
    if re.search(r"भैर|भैंर|भेर|भेंर|bher|bhair", t2, re.I) or re.search(r"शारीरिक|सूचना|परिचय|ट्रेवल्स|समारोह|कहानी|दादोसा|भोमिया|कृष्ण|krishn|हनुमान|गवरजा|gavarja|गोरल|गणेश|shiva|ram banna|भाषण|comedy|प्रताप सिंह बार|lok ?geet|लोकगीत|शहीद|मात पिता|माता पिता|दर्शनीय|@Shree|राजस्थानी भाषा|झुरावा|मामा भांजा|मंगलवार", t2, re.I): continue
    sc = (4 if CHIR.search(t2) else 0) + (2 if A.SPEC.search(t2) else 0) + min(3, len(str(-v)) - 2) + (2 if re.search(r"दान|चारण|कविया|रतनू|dan |charan|kaviya|ratnu|पलावत|पालावत", t2 + ch, re.I) else 0)
    C.append((-sc, v, vid, t2, ch, gl))
C.sort(); print("चुने जा सकते:", len(C))
if __name__ == "__main__":
    TOP = open(ROOT / "docs/pplx-jaanch/prompt.txt", encoding="utf-8").read(); mp = ROOT / "data/gherav/pplx-jaanch.json"
    M = json.load(open(mp, encoding="utf-8")) if mp.exists() else {}  # बने हुए भाग कभी नहीं बदलते; सिर्फ़ नए जुड़ते हैं
    de = {x[0] for b in M.values() for x in b.values()}; C = [x for x in C if x[2] not in de]
    b0 = max(map(int, M), default=0)
    for b in range(b0 + 1, N + 1):
        P = C[(b - b0 - 1) * PER:(b - b0) * PER]
        if not P: break
        M[str(b)] = {str(i): [x[2], x[5]] for i, x in enumerate(P, 1)}
        L = "\n".join(f"{i}. {re.sub(r'\s+', ' ', x[3]).strip()[:85]} — {x[4][:22].strip()} — youtu.be/{x[2]}" for i, x in enumerate(P, 1))
        (ROOT / f"docs/pplx-jaanch/bhag-{b:02d}.txt").write_text(TOP.replace("{N}", str(b)).replace("{K}", str(len(P))) + L + "\n", encoding="utf-8")
    json.dump(M, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
    for x in C[:N * PER]: print(-x[0], x[3][:100], "<", x[4][:15])
