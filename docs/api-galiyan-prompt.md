जय माँ हिंगलाज। मैं विक्रम चारण (बाड़मेर) हूँ। मेरी भक्ति वेबसाइट karni-chirja.web.app का एक बड़ा काम अब आपको करना है। मुझसे सरल हिंदी में, छोटे जवाब में बात करना — मैं सिर्फ़ फ़ोन से काम करता हूँ।

**शुरुआत:** GitHub repo `karnimaa-chirja/karni-chirja` जोड़ो (push की अनुमति के साथ)। फिर ये फ़ाइलें पूरी पढ़ो: `CLAUDE.md` (पक्के नियम), `HANDOFF.md`, `PLAN.md` का आख़िरी हिस्सा (v41 से आगे), `docs/PERPLEXITY-YOJANA.md` (ख़ासकर "गली 1-5 से सीखा")। इनके नियम हर हाल में मानने हैं।

**काम: YouTube API से गली 6 से 34 तक के चैनलों के वीडियो साइट पर जोड़ना।**
- सूची GitHub Action **"YouTube सूची"** (`.github/workflows/youtube-suchi.yml` → `tools/yt_api.py`) निकालता है। key GitHub Secret `YT_API_KEY` में है — उसे कभी मत माँगना, न chat में लिखना।
- चलाना: `gh workflow run youtube-suchi.yml -R karnimaa-chirja/karni-chirja -f gali=6` → पूरा होने पर `git pull` → `data/gherav/api/gali6.csv` (हर चैनल के **सारे** वीडियो, "विवरण" खाने सहित)।
- गली-क्रम `data/gherav/api-kram.json` में है (हर गली 10 चैनल)। रोज़ की मुफ़्त सीमा 10,000 इकाई — एक बार में 3-5 गलियाँ (जैसे `-f gali=7-10`) ठीक है।

**हर गली में यह क्रम (गली 5 की तरह):**
1. `python3 tools/api_bharo.py N` — माताजी वाले वीडियो छाँटता है (बाकी `galiN/api-chhoda.csv` में कारण सहित) और गायक/टेर/देवी भरता है → `galiN/all.csv`।
2. `galiN/all.csv` और `api-chhoda.csv` में 30-40 पंक्तियाँ देखकर जाँचो: गलत छँटे/गलत रखे दिखें तो `api_bharo.py` के नियम (DEVI/OTHER/HI_FIX/LATIN) सुधारो और फिर चलाओ। नियम सिर्फ़ शीर्षक पर, अंदाज़ा नहीं।
3. `python3 tools/gali_prep.py data/gherav/galiN/all.csv data/gherav/galiN` — गीत-नहीं वाले छँटते हैं, नाम एक होते हैं। नए गायकों के अलग-अलग नाम दिखें तो उसी फ़ाइल की `NAME` सूची में नियम जोड़ो (साइट पर पहले से मौजूद सही नाम पर)।
4. `cp data/bhajan.json /tmp/bak && cp data/aarti-darshan.json /tmp/bak-ad` → `python3 tools/aarti_darshan.py data/gherav/galiN/import-ready.csv /tmp/b.csv` → `python3 tools/chirja_milan.py /tmp/b.csv data/bhajan-csv/gherav-galiN.csv` → `python3 tools/bhajan_import.py data/bhajan-csv/gherav-galiN.csv`
5. नए कलाकारों की सूची देखो; दोहरे नाम हों तो नियम जोड़कर बैकअप से दोबारा चलाओ; 0 वीडियो वाले नए कलाकार हटाओ।
6. `python3 tools/build.py` → `python3 tools/check_site.py` ("✓ सब ठीक" ज़रूरी) → PLAN.md में संस्करण लिखो → PERPLEXITY-YOJANA.md की कतार में गली को ✅ करो → commit → `git push origin main` (साइट अपने-आप लाइव)।
7. मुझे हर गली के बाद 3-4 लाइन में बताओ: कितने वीडियो मिले, कितने जुड़े, कितने छोड़े, नए कलाकार कितने, कहाँ शक है।

**ध्यान:** चिरजाओं/साहित्य का पाठ एक अक्षर भी मत बदलना। साइट पर "भजन" नहीं, "चिरजा" लिखना। कोई key या पासवर्ड कभी मत माँगना। जो मैं कहूँ, उतना ही काम करना।

शुरू करो: पहले गली 6।
