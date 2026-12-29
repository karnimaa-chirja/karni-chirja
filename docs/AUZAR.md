# औज़ारों की किताब: कौन-सा काम, किस औज़ार से, किस क्रम में

विक्रम जी, 28-12-2026: "जो टूल आपने बनाए हैं उनको गिटहब पर भी रखना… ऐसा नहीं हो वो अलग से अपना दिमाग लगाए।"
**हर खाते के लिए नियम: नया तरीका बनाने से पहले यहाँ देखो। काम का औज़ार बना हुआ है तो वही चलाओ।** ढूँढना हो: `python3 tools/auzar.py <शब्द>`। नया औज़ार बनाओ तो पहली पंक्ति में लिखो कि क्या करता है, फिर `python3 tools/auzar.py`; जो सूची में न हो, उस पर `check_site.py` रुकता है।


## रचनाओं का आपसी जोड़ (v127): हर नई किस्त पर अपने-आप
- `tools/jod.py`: पाठ **और अर्थ** में जिस कवि, माँ, लोकदेवता या वीर का नाम साफ़ आया, उसका पेज नीचे "इसमें जिनका नाम आया" में, और उनके पेज पर वापस। नया नाम जोड़ना हो तो `NAAM` में एक पंक्ति; रूप ऐसा ही लिखें जिससे पहचान पक्की हो।
- एक जैसे छंद वाली रचनाएँ "यही छंद इनमें भी हैं" में अपने-आप।
- जिस पोस्ट पर विषय न हो: `data/kosh/vishay-jodo.json` में पोस्ट-नंबर → विषय, रचना पढ़कर। बिना विषय वाली रचना पर `check_site.py` रुकता है।
- दोहे की दो पंक्तियाँ अलग पैरा में छपी हों और अर्थ की गिनती से छूटें: `paath-niyam.json` का `गद्य_बने_दोहे`।
- सूची में "अर्थ सहित" और खोज में अर्थ के शब्द भी अपने-आप आते हैं।

## कवि और रचना का रूप, छंद का समय (v142)
- **`tools/kavi_rup.py` एक ही जगह:** सम्मान-पट्ट (`patta`), सूची का छोटा पट्ट (`patt`), पोथियाँ (`almari`), पाण्डुलिपि (`panne`), लेख (`lekhan`), रचना का मुखपृष्ठ (`mukh`)। कवि-पेज का क्रम वहीं ऊपर लिखा है। रूप `src/kavi.css` में (सिर्फ़ साहित्य के पेज उतारते हैं)।
- **ख्याति के सुनहरे अक्षर** `data/sangrah/khyati.json`: नया कवि आए तो एक पंक्ति ख्याति, एक पंक्ति योगदान, सिर्फ़ साइट पर मौजूद पक्की जानकारी से।
- **शब्द दबाओ, अर्थ पाओ:** `app.js kwSab()`। "कठिन शब्द" ठीक वैसे लिखो जैसे छंद में छपे हैं, तभी रेखा लगती है।
- `tools/chhand_samay.py`: छंद के वीडियो में पंक्ति का समय; चलाना `git push origin HEAD:refs/heads/chhand`।
- माँ के पेज पर छंद-वीडियो अपने-आप (`suno.maa_chhand`)।

## मूल पाठ की मुहर, पट्टियाँ, Google की जाँच (v140)
- **नई रचना जुड़े या ZIP से आए तो** `python3 tools/mohar.py naya`; पाठ सोचकर सुधारा हो तो `mohar.py badla <चाबी> <कारण>`। `kist.py` से लगे अर्थ मुहर नहीं छूते।
- `tools/patti.py` ख़ुद चलता है: पट्टी में पूरी सूची लिखो (30 या ज़्यादा), वज़न वह सँभालता है। लेख की तस्वीरों वाली पट्टी (`fpt`) पूरी पेज में।
- `python3 tools/pahunch_jaanch.py`: शीर्षक, विवरण, canonical, schema; `tools/feed.py` नई रचनाओं की `/feed.xml`।
- **सीखा:** नया `data-…` नाम या छोटी class (`kh`, `data-ar`) रखने से पहले `grep` करो; v140 में दोनों पुराने कोड से टकराए थे। build बीच में रुके तो `git checkout -- public/pdf`।

## Perplexity का जवाब आए तो: सहेजो, मिलाओ, ख़ुद जाँचो (v153)
1. `pplx_kaam.py natija <सवाल> <फ़ाइल…>` → `pplx_kaam.py jaanch <सवाल>`: कौन-सी माँगी चीज़ का जवाब नहीं आया, रिपोर्ट और CSV पूरी हैं या नहीं, किस पंक्ति का लिंक या चित्र नंबर नहीं बैठता। जो छूटा वह विक्रम जी को नाम से बताओ।
2. **वीडियो पर उसका "पक्का" हमारा पक्का नहीं।** id `data/gherav/yt-pakka.txt` में → `git push origin HEAD:refs/heads/jaanch` → `yt-pakka.csv` में असली शीर्षक और विवरण → टेर और बोल से मिलाओ। लेखक दूसरा लिखा हो तो वह दूसरी चिरजा है।
3. **पहले अपने घर में देखो:** `chirja_apne.py bol` (1.4 लाख विवरणों के बोल से) और `chirja_apne.py` (शीर्षक से)। v153 में 24 चिरजाओं के वीडियो साइट पर पहले से पड़े मिले, जिनमें एक 9.78 लाख बार देखा हुआ था। नया संग्रह जुड़े तो यह उसी दिन चलाओ।
4. `chirja_apne.py lagao <फ़ैसले.json>` → build → check।
5. JAGDAMBA STUDIO के विवरण में `FROM "नाम" ALBUM` = गायक का नाम।

## दूसरे खाते की ZIP से मूल रचनाओं के अर्थ: `tools/granth_jodo.py` (v151)
1. ZIP अपने अलग खाली फ़ोल्डर में खोलो। `parakh <फ़ोल्डर>`: छूटे, दोहराए, खिसके हुए छंद, शब्द जो छंद में नहीं, बाहर के अंक।
2. `naam <फ़ोल्डर>`: अर्थ में आया वह नाम या गाँव जो रचना में नहीं। `kosh <फ़ोल्डर>`: "(पक्का नहीं)" शब्द जिनका पक्का अर्थ हमारे कोश में है; छंद पढ़कर सुधारो, आँख मूँदकर नहीं।
3. "इस किस्त में", "मेरी गिनती", क्रम-अंक वाले हवाले ("छंद 88") खोजो: लिखने वाले के काम की बातें पाठक के पेज पर नहीं जातीं, और क्रम-अंक छपे अंक से अलग होता है।
4. `lagao <फ़ोल्डर>`: भूल हो तो कुछ नहीं लगता। फिर `saral.py`, build, `check_site.py`।

## सबसे पहले: ज्ञान-कोश के अर्थ का सारा काम `tools/kist.py` से (v124)

1. `python3 tools/shuru.py` (हालत) → `python3 tools/kist.py lao 150` (रचनाएँ, नाम लिखना, लंबी का बँटवारा, पहला पन्ना) → `kist.py panna 2` …
2. फ़ाइल लिखो (`=== पोस्ट`, `छंद|भावार्थ|शब्द=अर्थ; …|विचार|प्रसंग`)। आम शब्द (धर, रसना, अरि जैसे) लिखने की ज़रूरत नहीं, औज़ार अपने कोश से जोड़ता है। पन्ने में `~` = दोहराई टेर।
3. `kist.py lagao <फ़ाइल>`: एक भी भूल हो तो कुछ नहीं लगता। भूल ठीक करके फिर वही।
4. `kist.py pakka "v125: …" "/kosh/r/827/|पाठ"`: अलग प्रति में build, जाँच, चित्र (`kaam/kist.jpg`), और सब ठीक हो तभी `redesign`। **इंतज़ार मत करो, अगली किस्त लिखो।** `kist.py haal ruko` से नतीजा।
   - v134: `lao` रचना के अभी के विषय और आस-पास का गद्य भी दिखाता है; पूरा गद्य `kist.py gadya <पोस्ट> 9000`। विषय ग़लत हो तो फ़ाइल में `=== पोस्ट` के नीचे `विषय: id id` लिखो, `lagao` ख़ुद बदलता है (`gahrai.py lagao` में भी)।
5. प्रसंग से अर्थ बदलने वाले शब्द `kist.py` के `DO_ARTH` में: नया मिले तो वहीं जोड़ो।

नीचे के औज़ार इसी के भीतर चलते हैं; अलग से तब चलाओ जब यह कुछ बताए।

## 1. शुरुआत और हाथ बदलना
| कब | कमांड |
|---|---|
| बातचीत की पहली कमांड | `python3 tools/shuru.py` (पुरानी प्रति हो तो `shuru.py taaza`) |
| अधूरा काम उठाना | `shuru.py uthao` |
| काम पर अपना नाम | `shuru.py lo "<काम>" <पोस्ट…>` |
| बीच में सहेजना (15-20 मिनट) | `shuru.py rakho "<क्या>"` |
| पूरा हुआ | `shuru.py ho-gaya "<क्या>"` |
| विक्रम जी से सवाल / जवाब | `shuru.py saval "…"` / `shuru.py jawab <नंबर>` |

## 2. ज्ञान-कोश (समाज की वेबसाइट) के अर्थ: रोज़ का मुख्य काम
1. `karkhana.py katar 12`: आगे कौन-सी रचना।
2. `shuru.py lo "…" <पोस्ट…>`: अपना नाम।
3. `karkhana.py paket <पोस्ट…> | grep -v "^मिले\|^अनजान"`: छंद, टेर हटाकर। लंबी रचना एक-एक करके, नहीं तो बीच से कट जाती है।
4. धुंधला शब्द: `karkhana.py roopantar <पोस्ट>` (वही रचना दूसरे रूप में) → नहीं तो लाळस जी का सबदकोस (WebFetch, पता `karkhana.py kachche` देता है) → तब भी नहीं तो "(पक्का नहीं)"।
5. एक फ़ाइल में 40-100 छंद लिखो (ढाँचा नीचे)।
6. `karkhana.py lo <फ़ाइल> | grep -v ⇄`: लगाना, जाँच, गिनती और GitHub पर सहेजना, सब एक साथ। "शब्द छंद में नहीं" या "अर्थ छोटा" आए तो वहीं ठीक करो।
7. तीन-चार किस्तों पर एक बार build और check (हिस्सा 5)।

**फ़ाइल का ढाँचा** (नमूना):
```
=== 1244
5|भावार्थ दो-तीन छोटे वाक्य।|शब्द=अर्थ; शब्द=अर्थ|विचार (ख़ाली भी चलेगा)|प्रसंग (ख़ाली भी चलेगा)
=== 10005
1.46|एक साथ छपे दोहों में 46वाँ दोहा।|लीमड़ी=नीम, और लींमड़ी नगर|…
```
- `छंद.दोहा` (जैसे `1.46`): मूल में कई दोहे एक ही टुकड़े में छपे हों तो हर दोहे के नीचे उसका अर्थ (v118)। `paket` ख़ुद यही अंक देता है। **ऐसे टुकड़े पर इकट्ठा अर्थ मत लिखो**; 6 या ज़्यादा दोहों पर इकट्ठा अर्थ अब "बाकी" गिना जाता है। पहले से इकट्ठा लिखा हो और उसमें (1) (2) हों: `karkhana.py todo <पोस्ट>`।
- मूल में दोहे एक साथ छपे हों और अंक भी न हों: पोस्ट का नंबर `paath-niyam.json` के `दोहे_बिना_अंक` में कारण के साथ लिखो, फिर `1.1|…` चलेगा। गीत के दोहलों पर नहीं (वे चार पंक्ति के होते हैं)। जो टुकड़ा छंद ही नहीं, वह `अर्थ_नहीं` में `"पोस्ट:छंद"`।
- **लंबी कविता (14 से ज़्यादा पंक्ति एक टुकड़े में):** `paket` ख़ुद "⚠" और पंक्ति का अंक दिखाता है। पहले `karkhana.py baanto <पोस्ट> <छंद> 9,17,25` (या `4-28/2`), फिर हर हिस्से का अर्थ `1.1|…`, `1.2|…`। हिस्सा वहीं तोड़ो जहाँ भाव या तुक पूरी हो। `karkhana.py lambe` बताता है कहाँ अब भी इकट्ठा है।
- **किस्त के बाद `karkhana.py parakh`:** सारे लिखे अर्थों की परख (कठिन शब्द ग़लत छंद में, दो बार, अर्थ की जगह वही शब्द, पुरानी टिप्पणी)। जुड़े हुए शब्द (जैसे "ब्रह्मजाया" में "जाया") पर आने वाली चेतावनी देखकर छोड़ दो।
- किस्तों में लिख सकते हो: `lo` पहले लिखे छंद नहीं मिटाता।
- लंबी लकीर "—" नहीं, अर्थ में `=` `;` `|` नहीं, शब्द ठीक वैसा जैसा छंद में छपा है (गुजराती लिपि में हो तो गुजराती में)।
- वही रचना दो लिपियों में हो (जैसे 2417) तो अर्थ एक बार लिखो, छोटी Python से दोनों जगह लगाओ।

## 3. अच्छा अर्थ कैसा होता है
**पूरा मापदंड और नमूने: `docs/arth-gahrai.md` (v128)। पहले वही पढ़ो।** हल्के अर्थ ढूँढना: `kist.py halke`; सुधारना: `kist.py gahra <पोस्ट>`। **अब पूरा काम `python3 tools/gahrai.py` से (v130):** `lao 90` → लिखना → `lagao <फ़ाइल>` → `ginti`। हर सूखे छंद पर फ़ैसला: बदला, या `ठीक: 2 5`। देखे हुए छंद `data/kosh/gahrai.json` में, वे दोबारा नहीं आते। v131 से `lagao` लगाने से पहले "बाहर के शब्द" दिखाता है (`parakho`): जो शब्द न पाठ में है न पुराने अर्थ में, उसे आँख से देखो, नई बात जुड़ी हो तो हटाओ। और एक ही छंद दो रचनाओं में हो तो गहरा अर्थ दूसरी में ख़ुद पहुँचता है (`milao`)।
- **भावार्थ:** भाषा सरल, बात गहरी; पंक्ति-पंक्ति का उल्था नहीं। कवि की हर बात आए, कोई पंक्ति चुपचाप न छूटे।
- **कठिन शब्द:** 2 से 8। दो अर्थ वाला शब्द (यमक, श्लेष) हो तो दोनों अर्थ।
- **विचार:** चार-पाँच छंद में एक पर ही, एक-दो वाक्य, और बात छंद की कारीगरी की हो। नमूना (सांगो गौड़ 1.15): "मरते समय अपनी नहीं, अपने वचन की चिंता: यही इस कथा का हृदय है।"
- **प्रसंग:** कथा, इतिहास, कौन-सी माँ का परचा, शब्दों में छिपा संवत् (उलटी ओर से अंक)। लोक-कथा को "कथा है कि…" कहो, पक्का इतिहास अलग।
- सिर्फ़ ताल के बोल वाले छंद में अर्थ गढ़ो मत; लिखो कि ये मृदंग या टाप की आवाज़ हैं।
- तीखे ताने, सती या उस काल की सोच: पाठ पूरा, अर्थ सच्चा, और पोस्ट का नंबर `data/kosh/paath-niyam.json` के `मूल_विचार` में।
- जान देने वाला प्रसंग हो तो एक वाक्य कि यह उस काल की कथा है, आज के लिए सीख नहीं। पेज पर "AI" कहीं नहीं।

## 4. मूल रचनाओं (पुराने कवि) के अर्थ
`arth_madad.py paket / bharo / jaanch` (छपी टीका हो तो `pehle`, `sudharo`), शब्द और दूसरे रूप के लिए `bhandar.py`, पहले पढ़े पन्नों से टीका `purani_padhai.py`, गिनती `saral.py`। नियम `docs/arth-niyam.md`। छपी टीका सबसे सस्ती archive.org की `_djvu.txt` से, cloud browser में।

## 5. बनाना, जाँचना, लगाना
1. `python3 tools/build.py` (8-9 मिनट, पीछे चलाओ) → `python3 tools/check_site.py` → "✓ सब ठीक" ज़रूरी।
2. `python3 tools/phone_chitra.py <नाम> "<पता>|<पाठ>" …`: फ़ोन जैसे चित्र; ख़ुद देखो, फिर विक्रम जी को।
3. PLAN.md, docs/YOJANA.md → commit → `git push origin HEAD:redesign` → `shuru.py ho-gaya`।
4. `main` सिर्फ़ CLAUDE.md के "लाइव पर रोक" वाले हिस्से के हिसाब से।

## 6. ग्रंथ के पन्नों से नया पाठ
तरीका `docs/gherav-sahitya.md`। पन्ने बड़े करो `docs/dingal-granth/auzar/badal.py` → पाठ `path/` में → उसी ग्रंथ का औज़ार JSON बनाता है → दो पढ़ाइयों का मिलान `milao.py`, `patre.py`, `tools/purane/lava_milan.py` → मात्रा और अक्षर `tools/purane/akshar.py`, `varna.py` → शक वाला शब्द `tools/purane/shabd.py`। फिर भी आख़िरी फ़ैसला पन्ना देखकर।

## 7. बाकी काम
| काम | औज़ार |
|---|---|
| YouTube की सूची लाना | GitHub Action "YouTube सूची" (`yt_api.py`, `yt_sahitya.py`, `yt_geet.py`) |
| चिरजाओं के वीडियो जोड़ना | `bhajan_import.py`; गली के लिए `gali_prep.py`, `api_bharo.py` |
| साहित्य और कथाओं के वीडियो | `sahitya_milan.py` (फ़ैसले `data/gherav/sahitya-niyam.json`, `maa-katha.json`) |
| बंद वीडियो | Action `gali=jaanch`, छँटाई `band.py` |
| आवाज़ के साथ पाठ | `docs/audio-milan.md`, `tools/saath-samay/README.md`, `webm_suchi.py` |
| तस्वीर | `add_img.py`; पुरखों की `tools/sangrah-nikalo/tasveer.py` |
| charans.org से मिलान | `samagam_jaanch.py` (Action, `samagam` branch) |
| गूगल ड्राइव का पोथीघर | `pothighar.py`, सूची `docs/pothighar.md` |
| Google की पहुँच | `khojnam.py`, `sitemap.py`, `suchna.py`; एक नज़र में `tools/purane/shirsh.py` |
| Firebase की जगह | `firebase_jagah.py` |

## 8. गलतियाँ जो हो चुकीं (दोबारा नहीं)
- **गिनती ने धोखा दिया, दो बार:** पहले कोश ही गिनती में नहीं था (28-12 सुबह); फिर एक साथ छपे 110 दोहे "1 छंद" गिने जा रहे थे, इसलिए 6,790 बाकी दिखते थे जबकि सच्ची गिनती 10,390 थी (v118)। नई गिनती बनाओ तो सबसे बड़ी चीज़ खोलकर देखो कि गिनती उससे मेल खाती है।
- इकट्ठा या सार वाला अर्थ "पूरा" नहीं है। जाँच "अर्थ छोटा" कहे तो सच में छोटा है।
- शब्द का धुंधला मेल ("पाळणे=पालने") ग़लत अर्थ सुझाता है; सिर्फ़ सीधा मेल मानो।
- दूसरे खाते का "ठीक है" लिखा पाठ भी पन्ने से मिलाओ (एक ग्रंथ में 142 सुधार निकले)।
- खुले repo में फ़ोन, ईमेल, पत्रिका के पन्ने या charans.org की ZIP कभी नहीं; `rakho` पहरा देता है, पर भरोसा उसी पर मत छोड़ो।
- लिमिट अचानक ख़त्म होती है: हर किस्त `lo` से, आख़िर का इंतज़ार नहीं।
- दूसरे खाते या सहायक को काम बाँटना महँगा पड़ा; एक समय में एक खाता।
- एक ही रचना संग्रह में दो बार हो सकती है; लिखने से पहले `roopantar`।

<!-- यहाँ से नीचे अपने-आप: python3 tools/auzar.py -->

## 9. हर औज़ार की पूरी सूची

### मुख्य औज़ार

- `tools/aarti_darshan.py`: v39.2/v39.4: "लाइव आरती दर्शन" (देशनोक सबसे ऊपर, फिर दूसरे धाम) — रोज़ की लाइव आरती/सत्संग वाले वीडियो चिरजाओं से अलग (विक्रम जी, 21-12-2026).
- `tools/add_img.py`: Gemini/ChatGPT की तस्वीर साइट में जोड़ें: कोने का ✦ निशान साफ़, 1920×1080, हल्की JPG।
- `tools/api_bharo.py`: YouTube API की गली-सूची (data/gherav/api/galiN.csv) से माताजी वाले वीडियो छाँटकर खाने भरना.
- `tools/app_samay.py`: फ़ोन के Gemini ऐप से "कौन-सी पंक्ति कब बोली गई" (v170): विक्रम जी पेस्ट करते हैं, जवाब यहाँ जुड़ता है. तरीका और कसौटी chhand_samay.py वाली.
- `tools/arth_madad.py`: अर्थ लिखने का मददगार (v105).
- `tools/asli_jodo.py`: पहले से लगी असली फ़ोटो में नई जोड़ना (पुरानी नहीं बदलतीं). स्रोत: photo-lao branch का फ़ोल्डर.
- `tools/asli_photo.py`: असली (खुले लाइसेंस वाली) फ़ोटो को साइट के नाप में काटना. स्रोत: data/photo/chunav.json / photo-khoj branch.
- `tools/audio_milan.py`: 🎙 कवि/गायक की आवाज़ को पाठ से मिलाने का स्थायी तरीका (v31 से) — docs/audio-milan.md देखें.
- `tools/auzar.py`: औज़ारों की सूची (v118): docs/AUZAR.md के आख़िर की पूरी सूची अपने-आप बनाता है, ताकि कोई औज़ार किसी खाते से छिपा न रहे.
- `tools/band.py`: जो वीडियो साइट के अंदर नहीं चलते (मालिक ने रोक रखा है, हट चुके, निजी या भारत में बंद), वे साइट पर कहीं नहीं (v76, विक्रम जी 26-12-2026: "फालतू का नहीं रखता है").
- `tools/bhajan_import.py`: Perplexity से आई CSV फ़ाइलों को data/bhajan.json में जोड़ता है।
- `tools/bhandar.py`: भंडार (v110): बड़ी लैब/आर्काइव वाला तरीका, अपने ही 1,600 रचनाओं के भंडार पर.
- `tools/bhav.py`: v69: "भाव से चुनें" — हर चिरजा की टेर पढ़कर किस भाव की है (24-12-2026). पाठ नहीं बदलता, सिर्फ़ चुनने का रास्ता है।
- `tools/build.py`: Build public/ from data/chirja.json. Usage: python3 tools/build.py [SITE_URL]
- `tools/chauki.py`: v171: "समय की चौकी" — विक्रम जी का पेज (artifact), जहाँ एक-एक वीडियो की पंक्तियों का समय दो तरह से भरता है: AI Studio में पेस्ट करके, या कान से सुनकर दबाते हुए.
- `tools/check_site.py`: टूट-जाँच (v40): python3 tools/check_site.py [--quick]
- `tools/chhand_samay.py`: v142: डिंगल छंद, गीत और दोहों के वीडियो में कौन-सी पंक्ति कब बोली गई (★ स्पेशल का "छंद" और "लोकगीत" हिस्सा). तरीका और कसौटी वही जो चिरजा की: chirja_samay.py.
- `tools/chirja_apne.py`: अपने ही वीडियो में छूटी चिरजाएँ (v153): साइट पर पहले से रखे वीडियो के शीर्षक (देवनागरी और अंग्रेज़ी, दोनों अक्षर) उन चिरजाओं से मिलाना जिन पर पक्का वीडियो नहीं है.
- `tools/chirja_milan.py`: घेराव योजना, चरण 2 का साथी: Perplexity से आई "चैनल/गायक की पूरी सूची" (बिना चिरजा-नंबर) को
- `tools/chirja_samay.py`: v65: चिरजा के वीडियो में कौन-सी पंक्ति कब गाई गई — Gemini सार्वजनिक YouTube लिंक सुनकर बताता है (Action "चिरजा का समय").
- `tools/chitra.py`: v69: किस चीज़ पर कौन-सी तस्वीर — हाथ से देखकर चुनी हुई (24-12-2026).
- `tools/css_bekar.py`: v176: CSS का वज़न हद पार करे तो: वे नियम ढूँढता और हटाता है जिनकी class न किसी बने पेज में है, न app.js आदि में.
- `tools/darshan.py`: v143: माँ के झरोखे की फ़ोटो, हाथ से चुना चौकोर हिस्सा (माँ का मुख, मुकुट और छत्र पूरा) → assets/img/darshan/<माँ>-<i>.jpg.
- `tools/doosri_raay.py`: दूसरी राय (v175): एक ही छंदों पर दो खातों ने अलग-अलग अर्थ लिखे हों, तो दूसरा बेकार नहीं: उससे लगे हुए अर्थ की जाँच और भराई.
- `tools/duet_thaila.py`: दूसरे खाते (Duet) के लिए ज्ञान-कोश के अर्थ का थैला (v164): बचे छंद क्रम से, हर फ़ाइल में पूरी रचनाएँ, मापदंड और जाँच साथ.
- `tools/feed.py`: /feed.xml (v140): जिन पेजों का पाठ हाल में बदला या जुड़ा, उनकी फ़ीड. Google और दूसरे खोजने वाले इसे पढ़कर नए पेज जल्दी पाते हैं; पाठ नहीं, सिर्फ़ नाम, कवि, पता और तारीख़.
- `tools/firebase_jagah.py`: Firebase Hosting की जगह: कितने पुराने संस्करण पड़े हैं, और सिर्फ़ आख़िरी N रखने की सीमा.
- `tools/firebase_naap.py`: v159: एक नए आदमी के आने पर Firebase से कितना उतरता है और GitHub वाली प्रति से कितना (gzip, service worker समेत).
- `tools/font_bindu.py`: v69: Yatra One में "ं" के ठीक बाद "ि" आए (मंदिर, पंक्ति, शांति) तो बिंदी मात्रा की टोपी में दब जाती है।
- `tools/gahrai.py`: गहराई (v130): हल्के अर्थ गहरे करने का पूरा काम एक जगह. भीतर kist (halke, lagao, samaan), jod (नाम) और vishay-jodo जुड़े हैं.
- `tools/gahrai_thaila.py`: दूसरे खाते के लिए "सूखे अर्थ गहरे करो" का थैला (v167): पूरी रचना, अभी का अर्थ, नियम, जाँच.
- `tools/gali_prep.py`: गली की पूरी सूची को आयात के लिए तैयार करना (गली 5 में बना, आगे की गलियों में भी).
- `tools/gemini_bharo.py`: Gemini API से API-सूची के वीडियो "पढ़वाना": माताजी का है या नहीं, गायक, टेर, मुख्य माँ.
- `tools/gemini_jaanch.py`: Gemini रोज़ाना जाँच (Action "Gemini रोज़ाना जाँच"): पहले 'शायद' मिलान, फिर शक वाले वीडियो — मुफ़्त सीमा तक.
- `tools/gemini_shayad.py`: 'शायद' वाले मिलान Gemini से जाँचना: वीडियो का शीर्षक 65 चिरजाओं में से किसकी टेर है?
- `tools/granth_jodo.py`: ग्रंथ जोड़ो (v151): दूसरे खाते से लिखवाए मूल रचनाओं के अर्थ (ZIP की .txt) जाँचकर data/sangrah/bhav/ में मिलाना. मूल पाठ कभी नहीं छूता.
- `tools/gujarat.py`: v82 — गुजरात और कच्छ: /samaj/kavi/gujarat/ (वहाँ के चारण कवि, कंठ और कहनी वाले, वीडियो) और /samaj/bhuj/ (भुज की पाठशाला).
- `tools/hisab.py`: पूरा हिसाब (v154): हर काम तीन में से एक खाने में: हो गया / हमारे पास काम / Perplexity से पूछना. कुछ छूटे नहीं, इसकी जाँच भी यहीं
- `tools/jhalak.py`: v143: हर रचना की झलक: एक ठोस बात और उसी की एक असरदार पंक्ति (data/sangrah/jhalak.txt), ताकि खोलने से पहले ही मन बने.
- `tools/jharokha_rekha.py`: v176: माँ का झरोखा और चिह्नों का कमल-घेरा, रेखा (SVG) में: कोई चित्र नहीं, हर फ़ोन पर बिलकुल साफ़, 2-3 KB.
- `tools/jod.py`: v127: रचनाओं का आपसी जोड़, पुरानी और नई सब पर एक ही नियम से. हाथ से लिंक नहीं लगते.
- `tools/kag.py`: v80 — भगत बापू दुला भाया काग का कोश: /sahitya/dula-kag/ (v83 से एक ही पेज: सुनने वाला पेज और रिकॉर्डिंग की सूची भी यहीं).
- `tools/karkhana.py`: कारख़ाना (v115): ज्ञान-कोश की कविताओं का अर्थ, एक ही औज़ार से शुरू से अंत तक.
- `tools/kavi_kosh.py`: v79 — चारण कवि कोश: /samaj/kavi/ और हर शाखा का पेज /samaj/kavi/<शाखा>/. sangrah.py बुलाता है.
- `tools/kavi_rup.py`: v142 — कवि का सम्मान: हर कवि और हर रचना का रूप एक ही जगह (sangrah.py, sahitya.py, kosh.py, paath.py, kag.py, suno.py सब यहीं से लेते हैं).
- `tools/khoj.py`: v73 — पूरे पाठ की खोज और "बिना नेट" वाले बंडल (build.py के अंत में चलता है).
- `tools/khojnam.py`: v89 — खोज वाला शीर्षक: लोग Google पर जो शब्द लिखते हैं ("करणी माता चिरजा लिरिक्स", "karni mata chirja") वे <title> में, पहले " / " के बाद.
- `tools/kist.py`: किस्त (v124): ज्ञान-कोश के अर्थ का पूरा काम एक ही औज़ार से. भीतर वही पुराने औज़ार (karkhana, kosh_kist, kosh_arth, shuru, phone_chitra) चलते हैं.
- `tools/kosh.py`: ज्ञान-कोश: data/kosh/charans-org.json से /kosh/ की सूचियाँ बनाता है (कवि, ग्रंथ, विधा, भाग, माँ, वीडियो)।
- `tools/kosh_arth.py`: v114 — ज्ञान-कोश (charans.org वाला संग्रह) की कविताओं के अर्थ.
- `tools/kosh_import.py`: charans.org कैटलॉग (final2.json, poetmap.json, oembed.json) से data/kosh/charans-org.json बनाता है।
- `tools/kosh_jhalak.py`: v144: ज्ञान-कोश की हर पोस्ट की झलक: एक ठोस बात और (कविता हो तो) उसी की सबसे असरदार पंक्ति.
- `tools/kosh_kist.py`: v114 — एक फ़ाइल में लिखी कई रचनाओं के अर्थ (=== पोस्ट, फिर "छंद/भावार्थ/शब्द/विचार/प्रसंग"; एक साथ छपे दोहे "3.12/…") को data/kosh/bhav/ में बाँटता है; पहरा अपने-आप लगता है.
- `tools/maa.py`: वीडियो या रचना किस माँ की है — नाम से, अंदाज़े से नहीं.
- `tools/mandana.py`: v69 "झरोखा": गेरू की दीवार पर खड़िया का मांडणा — साइट की अपनी रेखा-चित्र पहचान (सब गणित से बनता है, कोई बाहर की फ़ाइल नहीं).
- `tools/mohar.py`: मूल पाठ की मुहर (v140): हर रचना के मूल पाठ की SHA-256 छाप data/mohar.json में. एक अक्षर, मात्रा या विराम भी बदले तो छाप अलग.
- `tools/naam.py`: v43: पेज पर नाम साफ़ दिखाना. data/ नहीं बदलता (वह रोज़ के काम वाले खाते का है) — सिर्फ़ दिखाते समय
- `tools/naam_gali.py`: गली-आयात के समय गायकों के नाम एक करने के नियम (गली 2 में बने) — उपयोग: बदलें P फिर चलाएँ
- `tools/naksha.py`: v39: घेराव चरण 1 का YouTube नक्शा (data/gherav/channels.csv, singers.csv — Perplexity) साइट पर दिखाना.
- `tools/natija_parakh.py`: दूसरे खाते से आए अर्थ (natija-*.txt) की परख, लगाने से पहले. kist.py lagao ढाँचा जाँचता है; यह बात जाँचता है.
- `tools/paath.py`: v73 — पूरा संग्रह साइट के अंदर: data/kosh/paath/<पोस्ट>.json → /kosh/r/<पोस्ट>/ (लंबा लेख भागों में /kosh/r/<पोस्ट>/2/ …).
- `tools/pahunch_jaanch.py`: Google के नज़रिए से पूरी बनी साइट की जाँच (v140). check_site.py हर build में चलाता है; अलग से: python3 tools/pahunch_jaanch.py
- `tools/parche.py`: v54: परचों के गोल चिह्न — साइट के अपने रेखा-चित्र (माँ की कोई बनाई हुई तस्वीर नहीं).
- `tools/parse.py`: docx (pandoc plain text) -> data/chirja.json. Text is kept exactly as in the source.
- `tools/patra.py`: v145: विक्रम जी के दिए स्क्रॉल के चित्रों से तीन टुकड़े (ऊपर का बेलन, दोहरने वाला काग़ज़, नीचे का बेलन), ताकि लंबाई बढ़े तो बेलन न खिंचे.
- `tools/patti.py`: खिसकने वाली पट्टियाँ (v140): पूरी सूची लिखो, पेज का वज़न यह संभालता है.
- `tools/phone_chitra.py`: v116: फ़ोन के चित्र. python3 tools/phone_chitra.py <नाम> "<पता>/<पाठ या y=नंबर>" … → ../kaam/<नाम>.jpg (फ़ोन-आकार, साथ-साथ)
- `tools/photo_khoj.py`: Wikimedia Commons से माँ के मंदिर/मूर्ति की खुले लाइसेंस वाली फ़ोटो खोजना (Action "असली फ़ोटो खोज").
- `tools/photo_khoj_api.py`: photo_khoj.py / photo_lao.py के साझा औज़ार
- `tools/photo_lao.py`: CSV (Perplexity) की दर्जा A वाली Wikimedia फ़ोटो: लाइसेंस Commons API से खुद लेकर मिलाना, फिर डाउनलोड → photo-lao/<n>.jpg, list.json
- `tools/poster.py`: Temple QR poster (A4 PDF). Usage: python3 tools/poster.py [SITE_URL]
- `tools/pothighar.py`: पोथीघर (v106): सारी सामग्री को ZIP में बाँधना, ताकि विक्रम जी के गूगल ड्राइव में रहे.
- `tools/pplx_jaanch.py`: शक वाले वीडियो में से सबसे काम के चुनकर Perplexity के छोटे प्रॉम्प्ट (30-30 वीडियो) बनाना.
- `tools/pplx_jodo.py`: Perplexity की भरी Excel (भाग, नंबर, …, फ़ैसला, माँ, गायक, कारण) → आयात वाली CSV.
- `tools/pplx_kaam.py`: Perplexity का खाता (v152): क्या माँगा, क्या मिला, क्या बाकी. हर माँगी चीज़ एक काम है; पूरा हो तो बाकी की सूची से अपने-आप हट जाता है, पर हिसाब बना रहता है.
- `tools/pplx_naye.py`: v177: साइट के अपने डेटा से Perplexity के नए सवाल 30, 31, 32 बनाना और बही में जोड़ना (एक बार; जो सवाल बही में है उसे छोड़ देता है).
- `tools/pplx_thaila.py`: Perplexity का थैला: जितने काम का जवाब नहीं आया, पाँच-पाँच चरणों के झोलों में (विक्रम जी, 30-12-2026, 00:02: "5-5 काम साथ में दो").
- `tools/purani.py`: v79 — पुरानी रिकॉर्डिंग: /sahitya/suno/purani/. रूपायन संस्थान (जोधपुर) के संग्रह से, archive.org का player पेज के अंदर, दबाने पर ही.
- `tools/purani_padhai.py`: पहले देखे हुए पन्नों के चित्रों से छपी टीका निकालना (v105).
- `tools/purkhe.py`: v71 — पुरखों की तस्वीरें: /samaj/tasveer/ (सूची, सिर्फ़ छोटी तस्वीरें) और /samaj/tasveer/<id>/ (हर एक का अपना पेज, बड़ी तस्वीर वहीं).
- `tools/pustak_sls.py`: शक्ति लीला सागर (सोहनदान जी सिंहढायच, देशनोक) — विक्रम जी की Word फ़ाइल से साइट का डेटा.
- `tools/roop.py`: v176: विक्रम जी की दी डिज़ाइन पैक (पोथीघर में भी) की दो चादरों से साफ़ कटे टुकड़े, पीछे का काग़ज़ हटाकर.
- `tools/sahitya.py`: साहित्य हिस्सा: data/sahitya/<संत>/<ग्रंथ>/<ग्रंथ>.json से public/sahitya/ बनाता है.
- `tools/sahitya_milan.py`: साहित्य के वीडियो छाँटना और जोड़ना (v75): YouTube API से आई कच्ची सूचियाँ → data/sahitya-video.json, और माँ की कथाएँ (v76) → data/maa-katha.json
- `tools/sajavat.py`: सजावट की खुली फ़ोटो (Action "चुनी फ़ोटो लाओ" से) → assets/img/page/<पेज>.jpg (2:1) और श्रेय data/photo/sajavat.json
- `tools/samagam_jaanch.py`: v114 — charans.org का आज का पाठ हमारे डेटा से मिलाओ (GitHub Action से चलता है; .github/workflows/samagam.yml).
- `tools/sangrah.py`: v70 — संग्रह: पुराने कवियों का मूल पाठ, विषय, चारण समाज, और सबका आपसी जुड़ाव.
- `tools/saral.py`: सरल अर्थ और कठिन शब्द (v96): data/sangrah/bhav/<कवि>/<रचना>.txt → हर छंद के ठीक नीचे, खुले हुए.
- `tools/share.py`: v158: शेयर की बात (data/share.txt) और शेयर की जाँच. नियम docs/share-prompt.md; संदेश और फ़ोटो src/share.js बनाता है.
- `tools/shodh.py`: v83 — चारण साहित्य पर शोध-प्रबंध: /sahitya/shodh/. डेटा data/shodh.json (शोधगंगा); शोध का पाठ यहाँ नहीं, सिर्फ़ सूची और उनका लिंक.
- `tools/shuru.py`: शुरू (v116): किसी भी Claude खाते के लिए पहली कमांड. लिमिट ख़त्म हो जाए तो दूसरा खाता ठीक वहीं से उठाता है.
- `tools/sitemap.py`: v89 — sitemap भागों में. तारीख़ तभी बदले जब पेज का पढ़ने वाला पाठ बदले (data/naksha-tarikh.json: पता → [पाठ की छाप, तारीख़]).
- `tools/suchna.py`: v89 — IndexNow: बदले हुए पेज Bing और साथी खोज-इंजनों को बताना. GitHub Action (deploy.yml) चलाता है.
- `tools/suno.py`: v75 — साहित्य, आवाज़ में: data/sahitya-video.json (tools/sahitya_milan.py बनाता है) →
- `tools/suraksha.py`: साइट की सुरक्षा के header (v156): firebase.json में. build ख़ुद चलाता है; अकेले: python3 tools/suraksha.py (जाँच, ग़लत हो तो exit 1)
- `tools/ui.py`: v43: पूरी साइट के एक जैसे रेखा-चिह्न, और JS/CSS को हल्का करना.
- `tools/webm_suchi.py`: v74 — आवाज़ (webm) की विषय-सूची: किस सेकंड का टुकड़ा फ़ाइल में कहाँ है.
- `tools/yt_api.py`: YouTube Data API v3 से चैनल के सारे वीडियो (गली-वार) — GitHub Action "YouTube सूची" से चलता है.
- `tools/yt_chirja.py`: v162: जिन चिरजाओं का पक्का वीडियो नहीं, उन्हें YouTube की API से खोजना (एक सवाल = 100 इकाई, रोज़ की सीमा 10,000).
- `tools/yt_geet.py`: किसी एक रचना के सारे वीडियो YouTube पर खोजना (v61). Action "YouTube सूची" में gali=geet देने पर.
- `tools/yt_jaanch.py`: साइट के वीडियो आज भी साइट के अंदर चलते हैं या नहीं (v75). Action "YouTube सूची" में gali=jaanch (साहित्य और माँ की कथाएँ), gali=jaanch-chirja (चिरजाएँ) या gali=jaanch-aur (आरती-दर्शन और कोश) देने पर; 50 वीडियो = 1 इकाई.
- `tools/yt_khoj.py`: YouTube API की खोज से नए चैनल ढूँढना (जो हमारी 320 चैनल वाली सूची में नहीं हैं).
- `tools/yt_pakka.py`: वीडियो का असली शीर्षक, चैनल और विवरण YouTube से (v153), ताकि किसी के बताए "पक्का" को हम ख़ुद टेर से मिला सकें. key सिर्फ़ Action में.
- `tools/yt_sahitya.py`: साहित्य के वीडियो YouTube की आधिकारिक API से (v75). Action "YouTube सूची" में gali=sahitya देने पर.

### ग्रंथ के पन्नों से पाठ

- `docs/dingal-granth/auzar/badal.py`: python3 badal.py <बाहर.jpg> "<चित्र के नाम का टुकड़ा>/x0/x1/<लेबल>/y0/y1" …
- `docs/dingal-granth/auzar/charan_patrika.py`: "चारण" त्रैमासिक (1938-39): path/charan-1938-*.txt → data/sangrah/rachna/… और arth/…
- `docs/dingal-granth/auzar/devicharit.py`: देवी चरित (कविराजा बुधसिंह सिंढायच): path/devi-charit-1-n066-n085.txt → data/sangrah/rachna/budhsingh-sindhayach/ और arth/
- `docs/dingal-granth/auzar/gajgun.py`: गज गुण रूपक-बंध, पहली किस्त, और "राजस्थान-भारती" 1950 के गीत: path/ → data/sangrah/rachna/… (v94)
- `docs/dingal-granth/auzar/geet.py`: डिंगळ गीत (1960): path/dingal-geet.txt (पन्ने से पढ़ा पाठ) → data/sangrah/rachna/… और arth/…
- `docs/dingal-granth/auzar/geet_mewar.py`: प्राचीन राजस्थानी गीत, भाग 1 (1956): path/prachin-geet-1.txt → data/sangrah/rachna/anek-kavi/prachin-geet-mewar.json
- `docs/dingal-granth/auzar/hamir.py`: हमीर नांम-माला: path/hamir-nammala-*.txt → data/sangrah/rachna/hamirdan-ratnu/hamir-nammala.json और arth/
- `docs/dingal-granth/auzar/jaitsi.py`: छन्द राउ जइतसी रउ (वीठू सूजा): path/jaitsi-chhand.txt → data/sangrah/rachna/suja-vithu/jaitsi-chhand.json और arth/
- `docs/dingal-granth/auzar/jhamal.py`: राव इंद्रसिंह री झमाळ (सबळजी सांदू): path/indrasingh-jhamal.txt → data/sangrah/rachna/sabalji-sandu/indrasingh-jhamal.json और arth/…
- `docs/dingal-granth/auzar/jhamal_sudhar.py`: राव इंद्रसिंह री झमाळ: दूसरे खाते की पढ़ाई पर पन्नों से मिलाकर किए सुधार (26-12-2026)
- `docs/dingal-granth/auzar/lavarasa.py`: लावारासा (कविया गोपालदान): path/lavarasa.txt → data/sangrah/rachna/gopaldan-kaviya/lavarasa.json और arth/
- `docs/dingal-granth/auzar/milan_ocr.py`: पन्ने के चित्र से पंक्तियाँ और शब्दों की जगह (Tesseract), JSON में
- `docs/dingal-granth/auzar/milao.py`: मिलान-पत्र: छपी पंक्ति के ठीक नीचे मेरा लिखा पाठ, शब्द के नीचे शब्द
- `docs/dingal-granth/auzar/motiya.py`: मोतिया रा सोरठा (रायसिंह सांदू): path/motiya-sortha.txt → data/sangrah/rachna/raysingh-sandu/motiya-sortha.json
- `docs/dingal-granth/auzar/patre.py`: सब पन्नों की पंक्तियाँ लगातार पत्रों में (हर पत्र में ~34 पंक्ति)
- `docs/dingal-granth/auzar/ratansingh.py`: वचनिका राठौड़ रतनसिंघजी री (खिड़िया जगा): path/ratansingh-vachanika.txt और ratansingh-ra-geet.txt → data/sangrah/rachna/jaga-khidiya/ और arth/
- `docs/dingal-granth/auzar/vachanika.py`: अचळदास खीची री वचनिका (शिवदास गाडण): path/achaldas-vachanika.txt → data/sangrah/rachna/shivdas-gadan/achaldas-vachanika.json और arth/…

### संग्रह की Word फ़ाइलों से पाठ

- `tools/sangrah-nikalo/arth_lao.py`: v73 — पुरानी रचनाओं में v70 में छूटे अर्थ, शब्दार्थ, टिप्पणी, भूमिका, चित्र और तालिकाएँ वापस लाना.
- `tools/sangrah-nikalo/banao.py`: चुनी हुई पुरानी रचनाएँ → repo/data/sangrah/rachna/<कवि>/<रचना>.json (सिर्फ़ कवि का मूल पाठ)
- `tools/sangrah-nikalo/chitra_lao.py`: v73 — संग्रह के चित्र: Word फ़ाइल या मूल फ़ोल्डर (जो बड़ा हो) से assets/kosh/*.webp, और उनकी सूची assets/kosh/chitra.json.
- `tools/sangrah-nikalo/kag_lao.py`: v80 (एक बार का औज़ार): दूसरे खाते की दी काग-सामग्री data/gherav/natija-kag/ → साइट का डेटा
- `tools/sangrah-nikalo/kavi_kosh_lao.py`: v79: दूसरे खाते की जाँची सूची (data/gherav/natija-1/kavi-pakke.csv, kavi-shak.csv) → data/kavi-kosh/kavi.json और chhode.json
- `tools/sangrah-nikalo/mool.py`: पुराने कवियों का मूल पाठ संग्रह से निकालना: कवि का पाठ रखो, आज के लेखक का अर्थ/भूमिका छोड़ो, हर पंक्ति अक्षरशः मिलाओ.
- `tools/sangrah-nikalo/naam.py`: (विवरण फ़ाइल के भीतर)
- `tools/sangrah-nikalo/nikalo.py`: (विवरण फ़ाइल के भीतर)
- `tools/sangrah-nikalo/paath_lao.py`: v73 — संग्रह की हर Word फ़ाइल का पूरा पाठ, अर्थ समेत, साइट के डेटा में.
- `tools/sangrah-nikalo/paath_milan.py`: v73 — आयात की स्वतंत्र जाँच: Word फ़ाइल की हर पंक्ति, उसी क्रम में, data/kosh/paath/ या पुरानी रचना (data/sangrah) में है?
- `tools/sangrah-nikalo/padho.py`: (विवरण फ़ाइल के भीतर)
- `tools/sangrah-nikalo/saaf.py`: मूल पाठ से वह सब हटाना जो कवि का नहीं: भावार्थ, टिप्पणी, शब्दार्थ, प्रेषक/संकलन की पंक्ति. साथ में छंद के बीच आए शीर्षक अलग करना.
- `tools/sangrah-nikalo/shirshak.py`: छंदों में मिले शीर्षक अलग करना: पाठ नहीं बदलता, सिर्फ़ पंक्ति का काम ("s" = शीर्षक) बदलता है
- `tools/sangrah-nikalo/suchi.py`: हर रचना के विषय, लंबाई और जुड़ाव: पाठ पढ़कर सिर्फ़ तथ्य (टैग, गिनती) निकालना; पाठ repo में नहीं जाता
- `tools/sangrah-nikalo/tasveer.py`: v71 — पुरखों की तस्वीरें बड़ी और साफ़. चलाना: python3 -I tools/sangrah-nikalo/tasveer.py <संग्रह का फ़ोल्डर> [id,id…]

### साथ-साथ पाठ का समय

- `tools/saath-samay/cls.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/emit4.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/emit5.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/fin.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/go.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/t.py`: (विवरण फ़ाइल के भीतर)
- `tools/saath-samay/txt.py`: (विवरण फ़ाइल के भीतर)

### एक बार के, नमूने के लिए

- `tools/purane/akshar.py`: कवित्त: हर आधी पंक्ति के अक्षर गिनो (16 / 15). python3 akshar.py फ़ाइल [छंद का टुकड़ा] 16,15
- `tools/purane/bada.py`: शक वाली पंक्तियाँ बड़ी करके एक चित्र में: python3 bada.py out.jpg vir:7.2 vir:13.1 ...
- `tools/purane/gaon_mil.py`: गाँव के नाम का मेल: कवि कोश ↔ गाँव निर्देशिका, थोड़े फ़र्क़ से
- `tools/purane/jod.py`: हर पेज पर कितने दूसरे पेजों से दरवाज़ा है
- `tools/purane/lava_milan.py`: दो पढ़ाइयों का मिलान (लावारासा में बना): दोनों पाठ पंक्ति-दर-पंक्ति, सिर्फ़ फ़र्क़ दिखाओ
- `tools/purane/milao2.py`: मेरी उतारी हर पंक्ति ↔ पन्ने की पंक्ति (मशीन की पढ़त + उसी पंक्ति का चित्र)
- `tools/purane/pass2.py`: दूसरी और तीसरी मशीनी पढ़त: हर पंक्ति का कटा चित्र, 3 गुना, शब्दकोश बंद
- `tools/purane/shabd.py`: शब्द-भंडार से जाँच: जो शब्द कहीं और नहीं मिलता, पर एक अक्षर बदलने पर बहुत जगह मिलता है, वह दिखाओ
- `tools/purane/shirsh.py`: हर पेज के शीर्षक, विवरण और h1 एक नज़र में (Google की पहुँच वाले काम के लिए)
- `tools/purane/varna.py`: वर्णिक छंद की जाँच: लघु-गुरु का साँचा। शिखरिणी = यमनसभलग
