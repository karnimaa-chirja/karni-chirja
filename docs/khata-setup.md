# 👤 खाते चालू करने के कदम (एक बार) — विक्रम जी के लिए
फ़ोन के Chrome में, उसी Google खाते (karnimaachirja@gmail.com) से:

1. **लॉगिन के तरीके चालू:** https://console.firebase.google.com/project/karni-chirja/authentication/providers
   - "Get started" (पहली बार) → **Email/Password** → Enable → Save।
   - **Google** → Enable → support email में अपना ईमेल → Save।
2. **डेटाबेस बनाएँ:** https://console.firebase.google.com/project/karni-chirja/firestore
   - "Create database" → Standard → जगह **asia-south1 (Mumbai)** → **Production mode** → Create।
3. **ताला (नियम) लगाएँ:** https://console.firebase.google.com/project/karni-chirja/firestore/rules
   - पुराना सब मिटाकर रिपो की `firestore.rules` फ़ाइल का पूरा पाठ चिपकाएँ → **Publish**।
4. **वेब-ऐप config:** https://console.firebase.google.com/project/karni-chirja/settings/general
   - "Your apps" में वेब ऐप (</>)। न हो तो </> दबाकर नाम "karni-chirja web" → Register (Hosting वाला डिब्बा नहीं)।
   - वहाँ `const firebaseConfig = { apiKey: ..., authDomain: ..., projectId: ..., storageBucket: ..., messagingSenderId: ..., appId: ..., measurementId: "G-..." }` — यह पूरा हिस्सा Claude को भेजें (यह गुप्त नहीं है; असली ताला नियमों में है)।
5. Claude: `data/site.json` में `"firebase": {...}` और `"ga4": "G-..."` डालकर build + push।

**PIN भूलने पर:** https://console.firebase.google.com/project/karni-chirja/authentication/users → उस नंबर (`<मोबाइल>@u.karni-chirja.web.app`) की पंक्ति → ⋮ → Delete account। व्यक्ति उसी नंबर से "नया खाता" बनाए — पुरानी पसंद वापस मिल जाती है।
**मालिक का पेज:** https://karni-chirja.web.app/sankalankarta/ (किसी को न बताएँ; फिर भी असली ताला नियमों में है — सिर्फ़ आपका Google खाता खोल सकता है)।

## v38 — संकलनकर्ता रिपोर्ट
- लॉगिन: परिचय पेज → "संकलनकर्ता" शीर्षक → Google (karnimaachirja@gmail.com)। यह अलग Firebase instance ("owner") में होता है, इसलिए अपना मोबाइल-खाता भी साथ चालू रहता है।
- उसके बाद उसी फ़ोन पर 👤 खाता पेज के नीचे "🔐 संकलनकर्ता रिपोर्ट" दिखती है (गिनती, 7 दिन का ग्राफ़, गाँव-वार, पसंद, सभी खाते, CSV, Analytics लिंक, ताज़ा, लॉगआउट)। डेटा Firestore नियम (isOwner) से ही आता है।
