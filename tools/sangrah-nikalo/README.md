# संग्रह से मूल पाठ निकालने का औज़ार (v70)

`CHARANS_ORG_COMPLETE_OFFLINE_ARCHIVE.zip` (विक्रम जी का निजी संग्रह) से रचनाएँ निकालकर `data/sangrah/rachna/` बनाता है।
**ZIP, docx और निकला हुआ पूरा पाठ (`poora.json`) इस खुले repo में कभी नहीं।** यहाँ सिर्फ़ कोड है; वे repo के बाहर `/home/claude/charans-zip/` में रखे जाते हैं (रास्ता हर फ़ाइल के ऊपर लिखा है, बदल सकते हैं)।

क्रम से चलाएँ:

1. `python3 -I padho.py` / `nikalo.py` — हर docx की पंक्तियाँ और उनका रूप पढ़कर `poora.json` (repo के बाहर)।
2. `python3 banao.py` — सूची `W` की हर रचना निकालकर `data/sangrah/rachna/<कवि>/<रचना>.json`। `mool.py` तय करता है कि कौन-सी पंक्ति मूल पाठ है और कौन-सी आज के लेखक की (अर्थ, भूमिका, टिप्पणी छूट जाती है)। अंत में "अक्षर न मिले 0" आना ज़रूरी है।
3. `python3 shirshak.py`, फिर `python3 saaf.py` (कवि का जो नहीं — भावार्थ, टिप्पणी, शब्दार्थ, प्रेषक, आज की हिंदी के वाक्य — वह हटाना; हटी हर पंक्ति छपती है, आँख से जाँचें)।
   `shirshak.py` — छंद में मिले शीर्षक ("वारता", "अथ … लछण") अलग करता है और टाइप करने वाले के हस्ताक्षर (`~~…`) हटाता है। `-n` लगाने से सिर्फ़ दिखाता है।
4. `python3 naam.py` — कोश में एक कवि के कई नाम एक करना, पक्के नंबर (`data/kosh/kavi-id.json`)।
5. `python3 suchi.py -l` — हर रचना के विषय (`data/kosh/vishay-tag.json`)।

हाथ से किए गए सुधार, जो दोबारा चलाने पर फिर करने होंगे: `nagdaman` के ऊपर के चार शीर्षक, `charan-kanya` के बंद (और दूसरे लेखक का गद्य हटाना), `veli` का विषय `shringar`, तीन रचनाओं का `"श्रेय"`। इसलिए पूरा न चलाएँ; सिर्फ़ नई रचना जोड़ें।

## अनुमति आने पर नई रचना जोड़ना
1. `data/kosh/permissions.md` में दर्ज करें (किसने, कब, किस माध्यम से, किन रचनाओं के लिए)।
2. कवि को `data/sangrah/kavi.json` में जोड़ें। जीवित कवि हो तो `"अनुमति": "तारीख"` भी लिखें, नहीं तो `check_site.py` रोकेगा।
3. `banao.py` की सूची `W` में रचनाएँ जोड़ें, चलाएँ, फिर `python3 tools/build.py`। पेज, विषय, माँ, कोश और खोज के जोड़ अपने-आप बनते हैं।

## v73: पूरा संग्रह, अर्थ और चित्र समेत
ZIP को repo के बाहर खोलें (मान लें `Z=/home/claude/sangrah-zip/CHARANS_ORG_COMPLETE_ARCHIVE`), फिर इसी क्रम से:

1. `python3 -I tools/sangrah-nikalo/paath_lao.py $Z` — 1,537 Word फ़ाइलों का पूरा पाठ → `data/kosh/paath/`
2. `python3 tools/sangrah-nikalo/arth_lao.py --pakka` — पुरानी 108 रचनाओं के अर्थ और टिप्पणी → `data/sangrah/arth/` (और उन 129 पोस्ट की paath फ़ाइल हटाता है, ताकि पाठ दो जगह न रहे)
3. `python3 -I tools/sangrah-nikalo/paath_milan.py $Z` — **स्वतंत्र जाँच**: Word की हर पंक्ति साइट के डेटा में? अंत में "बिना कारण: 0" आना ज़रूरी
4. `python3 -I tools/sangrah-nikalo/chitra_lao.py $Z <dhako.json>` — चित्र → `assets/kosh/`। `dhako.json` repo के बाहर: किस चित्र में किस जगह फ़ोन नंबर ढकना है

क्या छोड़ना है और क्यों, सब `data/kosh/paath-niyam.json` में।

