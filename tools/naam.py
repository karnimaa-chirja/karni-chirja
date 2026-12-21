"""v43: पेज पर नाम साफ़ दिखाना. data/ नहीं बदलता (वह रोज़ के काम वाले खाते का है) — सिर्फ़ दिखाते समय
बेतरतीब चिह्न, लोगों के मोबाइल नंबर, अधूरे टुकड़े और चिरजा की कटी पंक्तियाँ हटती हैं.

- SAHI: जो नाम वीडियो के विवरण से टूटा-फूटा उठा था, उसका सही रूप उसी वीडियो के शीर्षक/चैनल से देखकर लिखा है.
  चाबी = data का मौजूदा कच्चा नाम (" जी" और मोबाइल नंबर के बिना). data में नाम सुधर गया तो यह सूची अपने-आप बेअसर, नया नाम ही दिखेगा.
- गायक का नाम कहीं नहीं मिला तो चैनल का नाम (अंदाज़ा नहीं).
"""
import re
import unicodedata

_nf = lambda x: re.sub(r"\s+", " ", unicodedata.normalize("NFC", x)).strip()

SAHI = {
    # चारण
    "सक्ति दान बिठु रावनेरी :- SUPRHIT C": "सक्ति दान बिठु रावनेरी", "मदन सेन सिडा निवासी [ SUPRHIT CHIRJ": "मदन सेन सिडा निवासी",
    "के डी चारण singer kailash dan chosa": "के डी चारण (कैलाश दान)", "राजेन्द्र कविया सीकर🌷🌷सुपरहिट चीरजा": "राजेन्द्र कविया सीकर",
    "महादान सिंह बारहठ ' मधुकवि' भादरेश": "महादान सिंह बारहठ 'मधुकवि' भादरेश", "राजवीर चारण ने गायी माताजी की बहुत": "राजवीर चारण",
    "कवि रायधन दान वीठू झणकलीरचना पृथ्व": "कवि रायधन दान वीठू झणकली", "महेश दान बिठू ( जसावता बासनी जोध": "महेश दान बिठू (जसावता बासनी, जोधपुर)",
    "करणी दान रतनू की हाइलाइट 29:48 स": "करणी दान रतनू", "__. भैरू दान सुवाप और श्री करणी": "भैरू दान सुवाप", "महेश दान बीठू( जसावता री बासनी": "महेश दान बीठू (जसावता री बासनी)",
    "& Compose - Hitesh Charan Pura": "Hitesh Charan Purawa", "शंकरदान बीठू / @shankardanchar": "शंकरदान बीठू", "👉🎤 संकर दान सांदू / बासन": "संकर दान सांदू",
    "कलाकार दुर्गा दान सुवाप": "दुर्गा दान सुवाप", "महेश दान बिठू ( बासनी": "महेश दान बिठू (बासनी)",
    # अन्य
    "कलाकार :- श्री करणी नवयुवक मण्डल सु": "श्री करणी नवयुवक मण्डल सुवाप", "सवाई राणा माड़वा Deval": "सवाई राणा माड़वा", "सवाई राणा माड़वा पोकरण जैसलमेर Mo.": "सवाई राणा माड़वा, पोकरण",
    "में सुनिए चित्तौड़गढ़ की बाण माता ज": "Aastha Mali", "Aastha Mali की मधुर आवाज में प": "Aastha Mali", "s: Aastha Mali & Sumer Mali": "Aastha Mali & Sumer Mali", "हर्ष माली बाण माता की सुन्दर आरती ज": "हर्ष माली",
    "मोती राणा सुवाप एण्ड पार्टी (सुवाप": "मोती राणा सुवाप एण्ड पार्टी", "जगदीश माली समदड़ी की मधुर आवाज में": "जगदीश माली समदड़ी", "सज्जन सिंह खिड़िया इंडाली साथ में": "सज्जन सिंह खिड़िया इंडाली",
    "/ Singer : कीर्तन कोली / kirtan K": "कीर्तन कोली", "प्रभु राम राणा मोटाई कि आवाज में": "प्रभु राम राणा मोटाई", "कुलदीप ओझा की मधुर और भावुक आवाज": "कुलदीप ओझा", "उत्तम राणा मोटाई की आवाज में": "उत्तम राणा मोटाई",
    "रणवीर सिंह राठौड़ -जय मां करणी": "रणवीर सिंह राठौड़", "ranveer singh rathore // भाखरी": "Ranveer Singh Rathore", "KAVI KARAN RAHI TABLA- KAILASH": "Kavi Karan Rahi",
    "manish sharma video": "Manish Sharma", "manish sharma ll karni mata le": "Manish Sharma", "Ruchita Prajapati. This Gujara": "Ruchita Prajapati", '"Amrit Rajasthani Harasar" And': "Amrit Rajasthani Harasar",
    "Amrit Rajasthani की प्रस्तुति": "Amrit Rajasthani", "/लेखक": "Amrit Rajasthani Harasar", "Harsh Vyas Music By Harsh Vyas": "Harsh Vyas", "પ્રવીણદાન બી ગઢવી prvin dan ga": "પ્રવીણદાન બી ગઢવી", "પ્રવીણ દાન બી ગઢવી નિવૃત્ત પી": "પ્રવીણ દાન બી ગઢવી",
    "Shyam Paliwal ।। बाण माता हंस": "Shyam Paliwal", "Ramavtar Marwadi New Chirja": "Ramavtar Marwadi", "»»» शंकर बेंजो वादक/ सूरतग": "शंकर बेंजो वादक", "/ रूपेश कुमावत 【गोविंदसर】": "रूपेश कुमावत (गोविंदसर)",
    "&Writer : Nandu Kitasar": "Nandu Kitasar", "स्वरूप राणा ( सुवाप": "स्वरूप राणा (सुवाप)", "** SHANKAR DAN JI": "Shankar Dan", "): mamta charan": "Mamta Charan", "➟ : Lyrics": "रामावतार मारवाड़ी", "KD": "KD Charan",
    "ચિત": "Hemlata Payak Gadhavi", "માં JB RECORD HOUSE સમસ્ત ભાનુ": "Vasant Bhai Bhanushali", "शं...": "शंकरदान", "Vishal Singh kaviy": "Vishal Singh Kaviya", "में ❤️": "Gajendra Patawat",
    # गायक का नाम वीडियो में नहीं → चैनल का नाम (= : आगे "जी" नहीं)
    "सुण...": "=Karni Studio Chopasani", "सुणो माँ करणी महाराज": "=Karni Studio Chopasani", "🌺 Category : Karni Mata Bhajan": "=Anmol Chirja", "एक राग उच्चारत चौसठ": "=Jagdamba Studio", "Prabhati Chirja": "=Jagdamba Studio",
    "daily devotional gujarati song": "=The Divine Tales 6", "Artificial Intelligence": "=Vitthal Vandana", "Kk": "=Bhakti Ka Caravan", "Vi": "=Karni Mata Deshnoke", "Actor : Shitalba Rajput": "=Vipul Music",
}
SAHI = {_nf(k): v for k, v in SAHI.items()}
PHONE = re.compile(r"(?:\b(?:Mo|Mob|मो)\b\.?\s*)?(?:\+?91[\s-]*)?(?<!\d)[6-9]\d{4}[\s-]?\d{5}(?!\d)")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\u25A0-\u25FF\uFE0F\u200b-\u200f\u202a-\u202e\u00ae]")
_L = r"\w\u0900-\u0963\u0966-\u097f\u0a80-\u0aff"  # बिना दंड (। ॥)


def _title(s):
    """सिर्फ़ रोमन नाम: सब छोटे या सब बड़े अक्षर → Shankar Dan (KD, JB जैसे छोटे वैसे ही)"""
    return " ".join(w[:1].upper() + w[1:].lower() if re.fullmatch(r"[A-Z]{3,}|[a-z]+|JI|SA|RO", w) and w != "RPF" else w for w in s.split())


def gayak(raw, channel=False):
    """कलाकार का नाम. चैनल का नाम जैसा YouTube पर है वैसा ही, सिर्फ़ emoji/@/_ के बिना."""
    if channel:
        s = EMOJI.sub("", raw)
        if re.fullmatch(r"@?[\w.]+", s.strip()):
            s = _title(s.replace("@", "").replace("_", " "))
        return re.sub(r"\s+", " ", s).strip() or raw
    ji = raw.endswith(" जी"); s = _nf(PHONE.sub("", raw[:-3] if ji else raw))
    if s in SAHI:
        s = SAHI[s]
        if s[0] == "=":
            return s[1:]
    s = EMOJI.sub("", s).replace("_", " ")
    s = re.sub(rf"^[^{_L}(]+|[^{_L})'’\"।.]+$", "", re.sub(r"\s+", " ", s)).strip()
    if re.fullmatch(r"[A-Za-z .&'-]+", s):
        s = _title(s)
        if ji: s = re.sub(r" Ji$", "", s)
    return (s + (" जी" if ji and not s.endswith(" जी") else "")) if s else raw


_NAHI = re.compile(r"https?:|youtu|lyrics|bhajan|chirja|label|director|image of|\blive\b|video|\bsong\b|special|navratri|वि?डियो|वीडियो|लाइव|चिरजा|चिरज़ा|भजन|आवाज|सायल|टेर|सुने|वाद्य|//|!|।\s*\d", re.I)
_VYAKTI = re.compile(r"जी|सिंह|दान|बाई|कवि|बारहठ|कंवर|कवंर|शर्मा|dan|singh|baisa|kavi", re.I)
_KSAHI = {"पारस कविया karnimatadeshnoke": "पारस कविया", "कर-आनंद कंवर जाधावत": "आनंद कंवर जाधावत", "कर-पारस जी कविया": "पारस जी कविया", "कार-पारस जी कविया": "पारस जी कविया",
          "व स्वर - दीपसिंह भाटी पनराजपुरा": "दीपसिंह भाटी पनराजपुरा", "श्री कागबापू की रचना": "श्री कागबापू", "हिंगलाज दान कविया कृत": "हिंगलाज दान कविया", "Leela Ratnu Official": "Leela Ratnu",
          'Prahlad sa kaviya"Pranjal"': "Prahlad Sa Kaviya 'Pranjal'", "या प्रांजल भवानीपुरा": "कविया प्रांजल, भवानीपुरा"}


def kavi(raw):
    """रचनाकार का नाम, या "" जब वह नाम है ही नहीं (विवरण में "कविया", "कवियों" जैसे शब्द के बीच से उठा टुकड़ा, चिरजा की पंक्ति, लिंक…)"""
    s = PHONE.sub("", raw or "").strip()
    if s in _KSAHI: return _KSAHI[s]
    if not s or re.match(r"[🎤▶►]|में ", s):
        return ""
    if re.match(r"(?:या|यों|यो|ता|त्त|ist$)(?![\u0900-\u097f])", s):
        return ""
    m = re.search(r"penned by\s*['‘\"]?([^'’\"]+)", s)
    if m: s = m.group(1)
    if re.fullmatch(r"(?:ist\s*:\s*)?(?:Traditi?onal(?: Mantra)?|परंपरागत|पारंपरिक|पारम्परिक)\W*", s, re.I):
        return "पारंपरिक"
    s = re.split(r"\s*-\s*बहुत ", EMOJI.sub("", s))[0].rstrip(" !")
    s = re.sub(r"^[\u0900-\u0903\u093a-\u094f]+\s*", "", s)
    s = re.sub(rf"^[^{_L}]+", "", s)
    s = re.sub(r"^(?:ist|composer|compose|composition|by|एवं स्वर|और गायक|व गायक|व सहयोगी|राज|स्वर)\s*[:=\-–]+\s*", "", s, flags=re.I)
    if _NAHI.search(s) or ("।" in raw.strip(" ।") + ("।" if raw.rstrip().endswith("।") else "") and not _VYAKTI.search(s)):
        return ""
    s = re.sub(rf"^[^{_L}]+|[^{_L})'’\"]+$", "", re.sub(r"\s+", " ", s)).strip()
    s = re.sub(r"\s*\*\s*", ", ", s)
    if re.search(r"(?:^|\s)(?:के|की|का|को|ने|में|से|री|रो|रा)$", s) or len(re.findall(r"[A-Za-z\u0904-\u0939\u0a85-\u0ab9]", s)) < 3:
        return ""
    return _title(s) if re.fullmatch(r"[A-Za-z .,&'\"-]+", s) else s


def chabi(s):
    """एक ही नाम के अलग-अलग लिखे रूप एक चाबी पर: आवड़दान जुडिया जी = आवड़ दान जुडिया जी, KD Charan = kd charan ji"""
    s = unicodedata.normalize("NFD", s.lower()).replace("\u093c", "")
    return re.sub(r"[\s.,'’()-]+", "", re.sub(r"\s*(?:जी|\bji\b)\s*", " ", s))
