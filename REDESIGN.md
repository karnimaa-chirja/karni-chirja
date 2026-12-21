# रीडिज़ाइन — जाँच और योजना (21-12-2026, branch: redesign)
फ़ोन 360 px पर, पहले-बाद की तस्वीरें `docs/redesign/` में। असली साइट (`main`) नहीं बदली।

| पेज | क्या अच्छा था | क्या उलझा था | अब |
|---|---|---|---|
| सब | हल्की, बिना लाइब्रेरी | शीर्षक कटता था ("करणी माँ की चि…"); चार बटन; ऐप-सेव की पट्टी हर पेज पर ऊपर; "शेयर" हमेशा चालू-सा | पूरा शीर्षक; एक "Aa" में अक्षर व रंग; ऐप-सेव मुख्य पेज पर व पाठ के बाद |
| मुख्य | नंबर-डिब्बा, चित्र | नंबर-डिब्बा नीचे; एक ही माँ दो जगह; 2,958 px लंबा | नंबर-डिब्बा चित्र में; छह द्वार; 1,987 px |
| चिरजा | टेर-पट्टी, वीडियो | टेर तीन बार; पाठ से पहले वीडियो-कतार | पाठ ऊपर; "▶ सुनें" एक पंक्ति; वीडियो नीचे; टेर-पट्टी सही समय पर |
| माँ | चित्र, गिनती | पढ़ना और सुनना दो अलग पेजों पर; "1547 चिरजा" बनाम "42 चिरजाएँ" | एक केंद्र: पढ़ें · कलाकार · सुनें · साहित्य; गिनती साफ़ |
| कलाकार सूची | क्रम सही | 40,675 px लंबी, खोज नहीं | नाम से खोज; बंद खाने; क्रम वही |
| कलाकार | माँ-वार बँटा | ♡ बटन के ऊपर चढ़ा था | ठीक |
| साहित्य | हरिरस-देवियांण ऊपर | बड़े कार्ड; ग्रंथ के अंत में रास्ता बंद | दोनों साथ-साथ; अंत में "आगे पढ़ें" |
| छोटा प्लेयर | साथ चलता है | 360 px पर ✕ किनारे से कटता था | पूरा दिखता है |

जुड़ाव: चिरजा → माँ → कलाकार → उनकी दूसरी चिरजाएँ → माँ → साहित्य/ज्ञान-कोश → अगला ग्रंथ।

## बाकी
- विक्रम जी की हाँ → `redesign` पर push → preview लिंक → असली फ़ोन पर YouTube, खाता और लॉगिन की जाँच (यहाँ नेट बंद होने से YouTube और Firebase नहीं जाँचे)।
- मिलाने से पहले: `origin/main` से rebase, build, `python3 tools/check_site.py`।

## जुड़ाव (v41) — कितने पेजों से सीधा रास्ता है, पहले → अब
| कहाँ से | कहाँ | पहले | अब |
|---|---|---|---|
| चिरजा (65) | कलाकार | 0 | 57 (बाकी 8 का कोई वीडियो नहीं) |
| चिरजा (65) | साहित्य | 0 | 65 |
| साहित्य (607) | माँ या चिरजा | 0 | 607 |
| ज्ञान-कोश (253) | माँ, चिरजा, साहित्य | 0 | 253 |
| माँ (14) | दूसरी माँ | 0 | 14 |

साथ में: छोटे प्लेयर से सीधे बोल पर; ‹ बटन वहीं लौटाता है जहाँ से आए; खोज में पहले चिरजाएँ। नाप `python3 tools/check_site.py` हर बार दिखाता है।

## कड़ी जाँच (v43) — खुद ढूँढी कमियाँ, पहले → अब
| क्या | पहले | अब |
|---|---|---|
| नेट बंद होने पर चिरजा | नहीं खुलती थी, मुख्य पेज आ जाता था | 65 चिरजाएँ, हरिरस, देवियांण, आरती-वांणी पहली बार साइट खुलते ही फ़ोन में |
| खाली बैठे पेज का काम (सस्ते फ़ोन की रफ़्तार पर 5 सेकंड में) | कलाकार 877 ms, माँ 1033 ms, मुख्य 2264 ms | 5 ms, 2 ms, करीब 1400 ms (चलती तस्वीरें, नाम) |
| पेज खुलते ही पाठ का कूदना | चिरजा 24 px, सूची 60 px | नहीं |
| खोज में "6", "narayandan", "hariras" | कुछ नहीं | सही नतीजा सबसे ऊपर |
| फ़ोन का वापस बटन | खोज/शेयर खुला हो तो पेज छूट जाता | पहले वही बंद |
| प्लेलिस्ट, चिरजा-माला | दूसरे वीडियो के बाद रुकती थी (असली साइट पर भी) | पूरी चलती है; हटा वीडियो हो तो अगला |
| पढ़ने में हल्के रंग | दिन में 48, रात में 15 जगह | दोनों में ठीक |
| कलाकार और रचनाकार के नाम | मोबाइल नंबर, अधूरे टुकड़े, चिरजा की कटी पंक्तियाँ | साफ़ (नीचे सूची) |

## data/ में सुधारने लायक नाम (main वाले खाते के लिए)
साइट पर ये साफ़ दिखते हैं (`tools/naam.py`), पर असली सुधार `data/bhajan.json` में होना चाहिए। वहाँ नाम सुधरते ही वही दिखेगा।

| पता | data में | साइट पर |
|---|---|---|
| ramavtarmarwadinewchirja | Ramavtar Marwadi New Chirja जी | Ramavtar Marwadi जी |
| k97407 | रणवीर सिंह राठौड़ -जय मां करणी जी | रणवीर सिंह राठौड़ जी |
| prabhatichirja | Prabhati Chirja जी | Jagdamba Studio |
| k46445 | शं... जी | शंकरदान जी |
| k65201 | महेश दान बिठू ( बासनी जी | महेश दान बिठू (बासनी) जी |
| k96302 | महेश दान बिठू ( जसावता बासनी जोध जी | महेश दान बिठू (जसावता बासनी, जोधपुर) जी |
| k10951 | महेश दान बीठू( जसावता री बासनी जी | महेश दान बीठू (जसावता री बासनी) जी |
| k13309 | स्वरूप राणा ( सुवाप जी | स्वरूप राणा (सुवाप) जी |
| karnimatachirja | ): mamta charan जी | Mamta Charan जी |
| k59491 | कलाकार दुर्गा दान सुवाप जी | दुर्गा दान सुवाप जी |
| k87198 | कलाकार :- श्री करणी नवयुवक मण्डल सु जी | श्री करणी नवयुवक मण्डल सुवाप जी |
| k45474 | सुण... जी | Karni Studio Chopasani |
| vishalsinghkaviy | Vishal Singh kaviy जी | Vishal Singh Kaviya जी |
| k9556 | सुणो माँ करणी महाराज जी | Karni Studio Chopasani |
| k85582 | महादान सिंह बारहठ ' मधुकवि' भादरेश जी | महादान सिंह बारहठ 'मधुकवि' भादरेश जी |
| k18374 | राजवीर चारण ने गायी माताजी की बहुत जी | राजवीर चारण जी |
| k61915 | ** SHANKAR DAN JI जी | Shankar Dan जी |
| kavikaranrahitabla | KAVI KARAN RAHI TABLA- KAILASH जी | Kavi Karan Rahi जी |
| kd | KD जी | KD Charan जी |
| k29820 | सज्जन सिंह खिड़िया इंडाली साथ में जी | सज्जन सिंह खिड़िया इंडाली जी |
| k51206 | मोती राणा सुवाप एण्ड पार्टी (सुवाप जी | मोती राणा सुवाप एण्ड पार्टी जी |
| manishsharmavideo | manish sharma video [मोबाइल नंबर] जी | Manish Sharma जी |
| manishsharmallkarnimatale | manish sharma ll karni mata le जी | Manish Sharma जी |
| k51333 | 🌺 Category : Karni Mata Bhajan जी | Anmol Chirja |
| k79846 | Amrit Rajasthani की प्रस्तुति जी | Amrit Rajasthani जी |
| k70040 | करणी दान रतनू की हाइलाइट 29:48 स जी | करणी दान रतनू जी |
| k33035 | / रूपेश कुमावत 【गोविंदसर】 जी | रूपेश कुमावत (गोविंदसर) जी |
| k13956 | 👉🎤 संकर दान सांदू / बासन जी | संकर दान सांदू जी |
| k1333 | सक्ति दान बिठु रावनेरी :- SUPRHIT C जी | सक्ति दान बिठु रावनेरी जी |
| k29742 | & Compose - Hitesh Charan Pura जी | Hitesh Charan Purawa जी |
| k35090 | &Writer : Nandu Kitasar जी | Nandu Kitasar जी |
| kk | Kk जी | Bhakti Ka Caravan |
| k22973 | शंकरदान बीठू / @shankardanchar जी | शंकरदान बीठू जी |
| vi | Vi जी | Karni Mata Deshnoke |
| mdansensidaa | मदन सेन सिडा निवासी [ SUPRHIT CHIRJ जी | मदन सेन सिडा निवासी जी |
| k50435 | »»» शंकर बेंजो वादक/ सूरतग जी | शंकर बेंजो वादक जी |
| k13391 | एक राग उच्चारत चौसठ जी | Jagdamba Studio |
| k93601 | માં JB RECORD HOUSE સમસ્ત ભાનુ जी | Vasant Bhai Bhanushali जी |
| ruchitaprajapati2 | Ruchita Prajapati. This Gujara जी | Ruchita Prajapati जी |
| k54857 | પ્રવીણ દાન બી ગઢવી નિવૃત્ત પી जी | પ્રવીણ દાન બી ગઢવી जी |
| k30467 | सवाई राणा माड़वा[मोबाइल नंबर] Deval जी | सवाई राणा माड़वा जी |
| kailashdanchosathjoganidev | के डी चारण singer kailash dan chosa जी | के डी चारण (कैलाश दान) जी |
| k97977 | कवि रायधन दान वीठू झणकलीरचना पृथ्व जी | कवि रायधन दान वीठू झणकली जी |
| k89738 | प्रभु राम राणा मोटाई कि आवाज में जी | प्रभु राम राणा मोटाई जी |
| k35827 | में ❤️ जी | Gajendra Patawat जी |
| amritrajasthaniharasar | /लेखक जी | Amrit Rajasthani Harasar जी |
| k83225 | "Amrit Rajasthani Harasar" And जी | Amrit Rajasthani Harasar जी |
| k64376 | कुलदीप ओझा की मधुर और भावुक आवाज जी | कुलदीप ओझा जी |
| k60097 | राजेन्द्र कविया सीकर🌷🌷सुपरहिट चीरजा जी | राजेन्द्र कविया सीकर जी |
| k3449 | सवाई राणा माड़वा पोकरण जैसलमेर Mo. जी | सवाई राणा माड़वा, पोकरण जी |
| k30896 | __. भैरू दान सुवाप और श्री करणी जी | भैरू दान सुवाप जी |
| shyampaliwal | Shyam Paliwal ।। बाण माता हंस जी | Shyam Paliwal जी |
| harshvyas2 | Harsh Vyas Music By Harsh Vyas जी | Harsh Vyas जी |
| aasthamali | में सुनिए चित्तौड़गढ़ की बाण माता ज जी | Aastha Mali जी |
| k60028 | s: Aastha Mali & Sumer Mali जी | Aastha Mali & Sumer Mali जी |
| k73486 | ➟ : Lyrics जी | रामावतार मारवाड़ी जी |
| aasthamali2 | Aastha Mali की मधुर आवाज में प जी | Aastha Mali जी |
| k97716 | उत्तम राणा मोटाई की आवाज में जी | उत्तम राणा मोटाई जी |
| k41192 | हर्ष माली बाण माता की सुन्दर आरती ज जी | हर्ष माली जी |
| jagdishmalisamdari | जगदीश माली समदड़ी की मधुर आवाज में जी | जगदीश माली समदड़ी जी |
| k38336 | ચિત जी | Hemlata Payak Gadhavi जी |
| k99779 | પ્રવીણદાન બી ગઢવી prvin dan ga जी | પ્રવીણદાન બી ગઢવી जी |
| actor | Actor : Shitalba Rajput जी | Vipul Music |
| kirtan | / Singer : कीर्तन कोली / kirtan K जी | कीर्तन कोली जी |
| dailydevotionalgujaratisong | daily devotional gujarati song जी | The Divine Tales 6 |
| artificialintelligence | Artificial Intelligence जी | Vitthal Vandana |

**एक ही नाम, अलग-अलग पेज** (मिलाने हैं या नहीं, विक्रम जी तय करें; अभी आपस में लिंक हैं):
- JAGDAMBA STUDIO (`jagdambastudio`, 114) = Jagdamba Studio (`prabhatichirja`, 1) = Jagdamba Studio (`k13391`, 1)
- रामावतार मारवाड़ी जी (`ramavtarmarwadi`, 7) = रामावतार मारवाड़ी जी (`k73486`, 1)
- शंकरदान बीठू जी (`shankardanbithu`, 36) = शंकरदान बीठू जी (`k22973`, 1)
- रणवीर सिंह राठौड़ जी (`ranveersinghrathore`, 3) = रणवीर सिंह राठौड़ जी (`k97407`, 1) = रणवीर सिंह राठौड़ जी (`k11299`, 1)
- आवड़दान जुडिया जी (`aavaddanjudiya`, 68) = आवड़ दान जुडिया जी (`aawaddanjudiya`, 1)
- गणपतदान सांगड़ जी (`ganpatdansangad`, 8) = गणपत दान सांगड जी (`k35590`, 1) = गणपत दान सांगड़ जी (`k8912`, 1)
- Karni Mata Deshnoke (`karnimatadeshnoke`, 9) = Karni Mata Deshnoke (`vi`, 1)
- शंकरदान जी (`k46445`, 1) = शंकरदानजी (`k11469`, 4)
- श्री करणी नवयुवक मण्डल सुवाप जी (`k88391`, 8) = श्री करणी नवयुवक मण्डल सुवाप जी (`k87198`, 1)
- स्वरूप राणा (सुवाप) जी (`k13309`, 1) = स्वरूप राणा सुवाप जी (`k18030`, 1)
- Hitesh Charan Purawa जी (`hiteshcharanpurawa`, 1) = Hitesh Charan Purawa जी (`k29742`, 1)
- Karni Studio Chopasani (`k45474`, 1) = Karni Studio Chopasani (`k9556`, 1)
- मोती राणा जी (`k99074`, 1) = मोती राणा जी (`k29364`, 1)
- राजवीर चारण जी (`k40465`, 5) = राजवीर चारण जी (`k18374`, 1)
- Vishal Singh Kaviya जी (`vishalsinghkaviy`, 1) = Vishal Singh Ji Kaviya जी (`vishalsinghjikaviya`, 1)
- Shankar Dan जी (`shankardan`, 1) = Shankar Dan जी (`k61915`, 1)
- आवड़दानजी (`k75870`, 1) = आवड़दान जी (`avaddan`, 2)
- राजेन्द्र कविया सीकर जी (`k15075`, 1) = राजेन्द्र कविया सीकर जी (`k60097`, 1)
- Amrit Rajasthani जी (`amritrajasthani2`, 1) = Amrit Rajasthani जी (`k79846`, 1)
- KD Charan (`kdcharan`, 13) = KD Charan जी (`kd`, 1)
- करणी दान रतनू जी (`k74379`, 1) = करणी दान रतनू जी (`k70040`, 1)
- Manish Sharma जी (`manishsharma`, 3) = Manish Sharma जी (`manishsharmavideo`, 1) = Manish Sharma जी (`manishsharmallkarnimatale`, 1)
- Anmol Chirja (`k51333`, 1) = Anmol Chirja (`anmolchirja`, 2)
- Harsh Vyas जी (`harshvyas`, 3) = Harsh Vyas जी (`harshvyas2`, 1) = HARSH VYAS (`harshvyas3`, 2)
- Ruchita Prajapati जी (`ruchitaprajapati`, 4) = Ruchita Prajapati जी (`ruchitaprajapati2`, 1)
- પ્રવીણ દાન બી ગઢવી जी (`k54857`, 1) = પ્રવીણદાન બી ગઢવી जी (`k99779`, 2) = પ્રવીણ દાન બી ગઢવી जी (`k17614`, 1)
- तेज भारती गोस्वामीजी (`k51171`, 1) = तेजभारती गोस्वामी जी (`k94786`, 1)
- दीप दान जी (`k13467`, 1) = दीपदान जी (`deepdan`, 1)
- उत्तम राणा मोटाई जी (`k18223`, 1) = उत्तम राणा मोटाई जी (`k97716`, 1)
- Amrit Rajasthani Harasar जी (`amritrajasthaniharasar`, 1) = Amrit Rajasthani Harasar जी (`k83225`, 1)
- Aastha Mali जी (`aasthamali`, 1) = Aastha Mali जी (`aasthamali2`, 1)
- The Divine Tales 6 (`dailydevotionalgujaratisong`, 1) = THE DIVINE TALES 6 (`thedivinetales6`, 1)
