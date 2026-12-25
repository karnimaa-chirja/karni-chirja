# भीड़ बढ़े तो आवाज़ कहाँ से जाए

**क्यों:** साइट Firebase के मुफ़्त खाते पर है। वहाँ से महीने में 10 GB ही जा सकता है; ऊपर गया तो थोड़ी मोहलत के बाद साइट अगला महीना लगने तक बंद हो जाती है (firebase.google.com/docs/hosting/usage-quotas-pricing, 25-12-2026 को देखा)।
- साइट देखने वाला पहली बार में लगभग 0.7 MB लेता है, इसके बाद बहुत कम (फ़ोन में रखा रहता है)। यानी महीने के 10,000 से ज़्यादा नए लोग आराम से।
- हरिरस की पूरी आवाज़ 18 MB है। सिर्फ़ 500 लोग पूरी सुन लें तो 9 GB। इसलिए सबसे पहले यही हटानी चाहिए।
- YouTube वाले सब वीडियो YouTube से ही चलते हैं, उनका बोझ हम पर नहीं।

**तरीका (एक बार का काम):**
1. विक्रम जी: GitHub → repo `karni-chirja` → Settings → Pages → "Build and deployment" में Source = **GitHub Actions**।
2. Claude: Actions → "हमारी आवाज़ GitHub Pages पर" → Run workflow (`gh workflow run awaz.yml`)।
3. Claude: `https://karnimaa-chirja.github.io/karni-chirja/audio/hariras-devalmata.webm` खुलता हो तो `data/site.json` में यह पंक्ति जोड़ें और build करें:
   `"awaz": "https://karnimaa-chirja.github.io/karni-chirja"`

इसके बाद आवाज़ पहले वहाँ से आएगी; न खुले तो अपने-आप साइट की अपनी फ़ाइल से (app.js `saAwaz`)। CSP में यह पता पहले से खुला है (`firebase.json`)।
आवाज़ की फ़ाइल बदले तो workflow दोबारा चलाना है।

**v73 — पूरी साइट के बंडल:** "पूरी साइट फ़ोन में रखें" दबाने पर एक आदमी क़रीब 10 MB लेता है। 1,000 लोग दबाएँ तो 10 GB, यानी Firebase का महीने भर का हिस्सा। ऊपर वाला तरीका चलाने पर ये बंडल भी अपने-आप GitHub Pages से जाएँगे (वही `"awaz"` वाला पता; वहाँ न मिले तो अपनी साइट से)। साइट का पाठ बदले तो workflow दोबारा चलाएँ, वरना बदले हुए बंडल Firebase से ही जाएँगे।
