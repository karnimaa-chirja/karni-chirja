# Google पर पहुँच: हालत (28-12-2026, 14:50)

विक्रम जी: "गूगल पर कोई सर्च करेगा… उस काम की थोड़ी जांच करो… वो वाले काम भी गिटहब को बता दो ताकि उसको पता रहे।" पूरा प्रॉम्प्ट और नियम `docs/pahunch-prompt.md` में; यह फ़ाइल सिर्फ़ हालत है, हर जाँच के बाद ताज़ा करो।

## नापा हुआ (28-12, 14:45)
- Google में `site:karni-chirja.web.app` → **एक भी पेज नहीं**। "करणी माता चिरजा" पर दूसरे ब्लॉग (chirjalyrics.blogspot.com आदि) और हमारा GitHub वाला कोड-पेज आता है, साइट नहीं।
- वजह रुकावट नहीं मिली: robots.txt Google को नहीं रोकता, पेजों पर noindex नहीं, canonical सही, sitemap.xml खुलता है (5 भाग, 5,291 पते)।
- साइट बहुत नई है (17-12 से), Search Console 27-12 को जुड़ा, और बाहर से लिंक लगभग नहीं। नई साइट को Google में आने में दिनों से हफ़्तों तक लगते हैं।
- Bing की जाँच का नतीजा ख़ाली पन्ना आया, यानी पता नहीं चला।

## हो चुका
- खोज वाले शीर्षक (`tools/khojnam.py`), sitemap पाँच भागों में (`tools/sitemap.py`), IndexNow (`tools/suchna.py`: 27 और 28-12 को कई बार जवाब 200), Google Analytics।
- Search Console विक्रम जी ने जोड़ा (karnimaachirja@gmail.com), sitemap.xml जमा; तब "Couldn't fetch" दिखा था।

## बाकी
**विक्रम जी से:** (1) Search Console → Sitemaps में हालत देखना; (2) URL inspection → "Request indexing", मुख्य पेजों पर; (3) गायकों, मंदिरों और समाज की वेबसाइट से लिंक लगवाना (`docs/pahunch-sandesh.txt`); (4) डोमेन का फ़ैसला।
**Claude से (अर्थ की किस्त के बीच में नहीं, अगले मौक़े पर):**
1. ✅ `tools/suchna.py` की कमी ठीक (v136, 28-12, 15:20): sitemap में हर पते के साथ पेज के पाठ की छाप भी रहती है, और मिलान उसी से होता है; एक दिन में दो बार deploy हो तब भी बदले पेज जाएँगे। पहली बार, जब लाइव नक़्शे में छाप नहीं होगी, पिछले deploy के दिन और उसके बाद के सब पेज भेजेगा। **असर `main` पर जाने के बाद ही**; तब Action के लॉग में "IndexNow: … जवाब 200" देखकर यहाँ लिखो।
2. हर हफ़्ते, या विक्रम जी पूछें तब: `site:` वाली खोज और Search Console के आँकड़े यहाँ लिखो।

## कभी नहीं
"पहले नंबर की गारंटी", ख़रीदे हुए लिंक, छुपे शब्द, नकली पेज।

## Search Console में किया (विक्रम जी, 28-12, 14:47 से 14:51)
- karnimaachirja@gmail.com में साइट जुड़ी नहीं दिखी, इसलिए वहीं दोबारा जोड़ी; मालिकाना मान लिया गया। (27-12 वाला जोड़ शायद किसी और Gmail में है, पक्का नहीं।) **अब से यही खाता।**
- `sitemap.xml` जमा: "submitted successfully", हालत "Couldn't fetch", Last read ख़ाली, यानी Google ने अभी पढ़ा नहीं। दोबारा जमा नहीं करना।
- मुख्य पेज: "URL is unknown to Google", sitemap और referring page दोनों "None detected"। Request indexing पर "Quota exceeded" (रोज़ की सीमा)।
- `/chirja/` का Live test: **"URL is available to Google", "Page can be indexed", Breadcrumbs ठीक।** यानी साइट में कोई रुकावट नहीं।

## अगला कदम (विक्रम जी के हाथ से, 29-12 दोपहर 3 बजे के बाद)
ऊपर "Inspect any URL" में एक-एक पता → Enter → REQUEST INDEXING। "Quota exceeded" आए तो बाकी अगले दिन। हो जाए तो यहाँ [x] लगाओ:
- [x] https://karni-chirja.web.app/
- [ ] https://karni-chirja.web.app/chirja/
- [ ] https://karni-chirja.web.app/mata/karni/
- [ ] https://karni-chirja.web.app/mata/aavad/
- [ ] https://karni-chirja.web.app/kalakar/
- [ ] https://karni-chirja.web.app/sahitya/isardas-ji/hariras/
- [ ] https://karni-chirja.web.app/sahitya/isardas-ji/deviyaan/

साथ में: गायकों को YouTube में लिंक लगाने का संदेश (दिया जा चुका), charans.org से लिंक। 3-4 दिन बाद `site:karni-chirja.web.app` से देखना।
**Claude के लिए:** विक्रम जी पूछें "Google वाला काम कहाँ है", तो यही फ़ाइल पढ़कर बताओ। अपने-आप याद मत दिलाओ।

- **28-12-2026, 15:57:** v136 लाइव; `suchna.py` का नया तरीका (पाठ की छाप) पहली बार चला: IndexNow को 1,707 पेज, जवाब 200।
- **28-12-2026, v140 (प्रीव्यू):** 165 चिरजा-पेजों पर वीडियो की जानकारी, 1,311 गायकों के अपने परिचय-कार्ड और अलग-अलग विवरण (पहले 42 दोहराए हुए थे), रचनाओं पर विषय, नई रचनाओं की `/feed.xml`; हर build में जाँच `tools/pahunch_jaanch.py`।

## नापा हुआ (29-12-2026, 08:02)
- Google में `site:karni-chirja.web.app` → **"did not match any documents"**, यानी अब भी एक भी पेज नहीं। "करणी माता चिरजा लिरिक्स" पर दूसरे ब्लॉग; हमारा सिर्फ़ GitHub वाला पेज। Bing का पन्ना ख़ाली आया, पता नहीं चला।
- हमारी तरफ़ रुकावट नहीं: sitemap.xml और पाँचों भाग ठीक (5,380 पते), noindex नहीं, robots.txt Google को नहीं रोकता, `pahunch_jaanch.py` पास। v159 के बाद IndexNow: 2,175 पेज, जवाब 200।
- Analytics (22 से 28-12): 356 लोग, 5,180 पेज; Google में न होने से ये लिंक और शेयर से आए माने जाते हैं।
- गायकों के संदेश उनके अपने लिंक के साथ विक्रम जी को दिए। अगला कदम वही: 29-12 दोपहर 3 बजे के बाद REQUEST INDEXING।

## नापा हुआ (30-12-2026, 14:36, विक्रम जी के फ़ोन से)
- **मुख्य पेज Google में आ गया** (`site:` में 1 पेज)। बाकी पेज अभी नहीं। नतीजे में साइट का नाम "Google" दिख रहा है (web.app का)। अगला: बाकी 6 पतों पर REQUEST INDEXING।
- 30-12, 14:40: /chirja/ पर REQUEST INDEXING → फिर "Quota exceeded" (दूसरी बार, 28-12 के बाद)। पेज "unknown to Google", sitemap "No referring sitemaps detected"। अगला: Sitemaps पेज की हालत देखना; बटन पर निर्भर न रहना।
- 30-12, 14:41: Sitemaps में sitemap.xml: Type Unknown, Last read ख़ाली, "Couldn't fetch"। live फ़ाइल browser में खुलती है, छहों XML सही (5,606 पते)। यह नई साइटों की आम हालत है; विक्रम जी को एक बार `sitemap-chirja.xml` अलग से जमा करने को कहा।

## नापा हुआ (31-12-2026, 14:51, विक्रम जी के फ़ोन से)
- पता "karni-chirja.web.app" खोजने पर मुख्य पेज **पहला नतीजा**, चित्र और विवरण के साथ, और Google का AI Overview साइट का सही परिचय देता है (165+ चिरजाएँ, 13,700+ वीडियो, 215+ रचनाएँ, गायक, ईसरदास जी)। यह पते की खोज है; आम खोज ("करणी माता चिरजा") में जगह अभी नहीं नापी।
- साइट का नाम अब भी "Google" दिखता है। WebSite में `name` और `og:site_name` पहले से सही; अब `alternateName` जोड़ा (build.py, अगले लाइव में)। लाइव के बाद मुख्य पेज पर एक बार REQUEST INDEXING।
