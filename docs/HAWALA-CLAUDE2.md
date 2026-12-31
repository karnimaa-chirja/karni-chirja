# 👉 ताज़ा हवाला (31-12-2026, v188 के बाद): अगला Claude खाता यहीं से

मुख्य खाते का कोटा ख़त्म होने वाला है। नियम `CLAUDE.md`, औज़ार `docs/AUZAR.md`। नीचे वाले पुराने हिस्सों में जहाँ फ़र्क़ हो, यह हिस्सा सही है।

**हालत**
- लाइव (`main`): v186, 31-12-2026 को 00:01 पर। 31-12 का लाइव हो चुका।
- प्रीव्यू (`redesign`): v187 (16 पुराने शब्द), v188 (Gemini की दूसरी खेप, 323 गीत)। लाइव तभी, जब विक्रम जी उसी खाते में साफ़ "लाइव कर दो" कहें; दिन में एक ही बार। v186 तक की हाँ ख़त्म।
- कोई काम अधूरा नहीं, सब push है।

**करना है, इसी क्रम में (एक बार में एक काम):**
1. **Perplexity का चौथा दौर** (`data/gherav/sawal/SANDESH-4.txt`, 21 शब्द) विक्रम जी भेजेंगे। CSV आए तो: `pplx_kaam.py natija_sab <csv>` → `shabd_faisla.py dekho <csv>` → फ़ैसला-फ़ाइल `shabd-faisla-4.txt` (नमूना `-3.txt`) → `lagao` → `pplx_kaam.py tay`। अर्थ पंक्ति में बैठे तभी; शक हो तो "(पक्का नहीं)"।
2. ✓ **Gemini की दूसरी खेप पूरी (v188)।** अगली तब, जब `main` पर बॉट के नए जवाब हों: पहले `git merge origin/main`, `chirja_samay.py milao`, फिर `docs/api-haalat.md` का क्रम।
3. **एक गायक के दो खाते जोड़ना:** kirtidangadhvi + kirtidangadhvi2, pareshdangadhvi + pareshdangadhvi2, devrajgadhvi + devrajgadhvi2, adityagadhvi2 और ऐसे दूसरे (हिंदी और अंग्रेज़ी नाम)। दोनों सच में एक ही व्यक्ति हैं, यह चैनल और वीडियो से देखकर। नाम हिंदी वाला रहे, पुराना पता नए पर जाए, `bhajan_import.py` के ALIAS में भी लिखो। **अगला काम यही।** 31-12 को नाम मिलाकर ऐसी करीब 60 जोड़ियाँ दिखीं (सब सच में एक नहीं)। `jigneshbarot` का नाम ग़लती से सागरदान लिखा है: उसके 9 वीडियो शीर्षक देखकर जिग्नेश और सागरदान में बाँटो।
4. नीचे के काम क, ख, ग, ङ (घ और च पूरे), फिर ऊपर की सूची वाले 4 (परचों के दोहे) और 5 (गहरे गुजराती अर्थ, कागवाणी 3 और 4 पहले)।
5. Gemini के दो काम बाकी: झलक की 469 जाँच (`jhalak` branch) और छंद के 16 वीडियो (`chhand` branch)। मुफ़्त सीमा में ही।

**विक्रम जी के जवाब पर रुका:** बस्सी का पेज (परिवार की हाँ; आए तो `python3 tools/ruki.py kholo bassi-tamrapatra`)। बाकी सूची `shuru.py` में। ये बातें बार-बार न पूछो।

**brotli न हो और pip बंद हो:** `brotli` नाम की छोटी Python फ़ाइल repo के बाहर, जो node के `zlib` से खोले, और `PYTHONPATH` में उसका फ़ोल्डर; build और जाँच इसी से पास हुए।

**छापने का तरीका:** `kist.py pakka "v…: …" "/पता/|शब्द"` → `kist.py haal ruko` (करीब 13 मिनट)।

---

# दूसरे Claude खाते का काम (30-12-2026, 10:19)
मुख्य खाते की हफ़्ते की लिमिट ख़त्म है (शनिवार 02-01, 20:30 पर लौटेगी)। तब तक यह खाता काम करे। नियम `CLAUDE.md`।
1. `python3 tools/shuru.py`, फिर `docs/AUZAR.md`। काम सिर्फ़ `redesign` पर; `main` पर विक्रम जी की साफ़ "लाइव कर दो" के बिना कुछ नहीं (v181, v182 लाइव बाकी)।
2. **Perplexity के आए नतीजे (`python3 tools/pplx_kaam.py haal`, `docs/PERPLEXITY-BAKI.md`) और `python3 tools/hisab.py` की बही में "हमारे पास काम":** एक-एक जाँचकर लगाओ, `tay`/`ho` से दर्ज करो।
3. **पुस्तकें:** `docs/gherav-sahitya.md`, `data/shodh.json`। पहले पोथीघर (Drive) देखो। अनुमति के नियम `data/kosh/permissions.md`।
4. **परचों के दोहे:** करणी माँ के 34 परचों (`data/pustak/charitra.json`) के लिए अपने ही संग्रह से मिलता दोहा और अर्थ। इंटरनेट से नहीं; न मिले तो नाम लिखकर बताओ।
5. **गुजराती गहरे अर्थ:** पहले कागवाणी 3 और 4, फिर बाकी; किस्तों में। छपी पुस्तक के शब्दार्थ ज्यों के त्यों।
हर किस्त के बाद push, और `docs/KAAM-BAANT.md` में एक पंक्ति।

## 30-12-2026, 15:00: Perplexity का विशाल भंडार आ गया (v184)
CSV `data/gherav/natija-thaila/bhandar-*.csv`, रिपोर्ट `data/gherav/natija-bhandar/report.txt`। **मुख्य खाते ने किया:** 30 शब्द, 4 वीडियो, बही। **सीखा:** उसका "पक्का" भी जाँचो: 27.3 में पूछा था कि टीका किसकी है, उसने रचयिता बताया; 33.69 का वीडियो असल में चिरजा 83 का है; कई शब्दों में मिलते-जुलते शब्द का अर्थ दे दिया। कवियों के साल छपे पन्ने के बिना न बदलें।

**बाकी, इसी क्रम में (एक बार में एक काम):**
- **क. "शायद" वाले करीब 125 शब्द:** `python3 tools/shabd_faisla.py dekho data/gherav/natija-thaila/bhandar-4-kathin-shabd.csv | less`। कोश का अर्थ उसी पंक्ति में बैठे और शब्द वही हो (मिलता-जुलता नहीं) तभी `shabd-faisla-2.txt` में लिखो, फिर `lagao`, `pplx_kaam.py tay`। शक हो तो छोड़ो। मूल पाठ नहीं छूना।
- **ख. देवी चरित:** भाग 1 छंद 237 से (h7), फिर भाग 2 (archive.org `devi-charit-of-kaviraja-thakur-budh-singh-part-ii-series-no.-113-rajasthan-puratan-granthmala`, स्कंध 5-10)। तरीका `docs/gherav-sahitya.md`, औज़ार `docs/dingal-granth/auzar/devicharit.py`। एक बार में 20 पन्ने।
- **ग. "मिला, पढ़ना बाकी" वाले 58 गीत** (`docs/PERPLEXITY-BAKI.md`)।
- **घ. Perplexity का दूसरा दौर** (`data/gherav/sawal/SANDESH-2.txt`, 48 काम) लौटे तो `pplx_kaam.py natija_sab`, फिर क वाला तरीका।
- `sahitya_milan.py` अब कागवाणी के पाठ से 16 नए वीडियो भी जोड़ता है, जिनमें कुछ ग़लत हैं (जैसे अखा भगत की आरती): हर एक देखकर ही रखो, नहीं तो `यह_जोड़_नहीं` में। v184 में सिर्फ़ 4 हाथ से रखे।

## 30-12-2026, 16:20: दूसरा दौर लग गया (v185), काम घ पूरा
- लगे: 11 शब्द (`shabd-faisla-2.txt`), सांयाजी झूला के साल (1575–1646)। काम करने का यही तरीका रहे: एक दौर में 35-40 शब्द, सिर्फ़ उन छपे ग्रंथों के जिनकी पंक्तियाँ लालस के कोश में उदाहरण हैं।
- **ङ. पन्ने पढ़ने हैं (छोटे और पक्के):** वीरभाण रतनू की एकाक्षरी नाममाला, 34 छंद (jycy_ekakshara-nama-kosha-sangraha-by-vividha-vidvat-editor-muni-ramanika-vijaya, n190-192); दूदा आसिया के दो गीत (429310, n77-78)। `docs/gherav-sahitya.md` का दो बार पढ़ने वाला नियम।
- **च. तीसरा दौर** (`data/gherav/sawal/SANDESH-3.txt`, 37 शब्द, 34.1-34.37) लौटे तो: `pplx_kaam.py natija_sab <csv>` → `shabd_faisla.py dekho <csv>` → फ़ैसला-फ़ाइल → `lagao` → `tay`। चौथे दौर के शब्द: `shabd_faisla.py agle suja-vithu/jaitsi-chhand`।
