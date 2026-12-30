"""v69: किस चीज़ पर कौन-सी तस्वीर — हाथ से देखकर चुनी हुई (24-12-2026).
YouTube के थंबनेल YouTube से ही दिखते हैं, कॉपी नहीं होते। नई तस्वीर चुननी हो तो यहीं एक पंक्ति बदलें।
(वीडियो, चेहरे या मूरत का केंद्र x, y — 480×360 वाले चित्र में, काटने की चौड़ाई, [क्या दिखता है])"""
KAL = {  # कलाकार का चेहरा (गोल)
    "narayandan": ("Oiq6CFfF74c", 95, 196, 140),
    "govinddan": ("I-K1SEdbx78", 285, 118, 150),
    "kalyansinghpalawat": ("66C0_B9F-VA", 76, 164, 150),
    "ratandan": ("_U-IZBd0adw", 352, 118, 150),
    # v99: बाकी भजन-सम्राट; हर थंबनेल पर गायक का नाम लिखा है या उनका अपना चैनल है
    "vishalsinghkaviya": ("gJBqb6O8l_0", 46, 264, 88),
    "kanchanvarshabithu": ("P_MYpY5pldM", 74, 182, 138),
    "aavaddanjudiya": ("TWO7e1Ad7ZU", 358, 104, 112),
    "shankardanbithu": ("as072dm48Vg", 76, 134, 146),
    "leelaratnu": ("55nsq3jS1cc", 60, 184, 116),
    "shrenicharan": ("gd7o_Af8msk", 378, 142, 156),
    "ramavtarmarwadi": ("9VDFY6-XA4s", 390, 134, 128),
    "amritrajasthani": ("wGPJnBNM1bc", 372, 150, 150),
    "nishabhura": ("WCjuaj0UEhc", 372, 104, 112),
    # v142: "माँ की वंदना करने वाले कलाकार" पट्टी; सिर्फ़ वे थंबनेल, जिन पर गायक का नाम लिखा है या अकेले वही हैं और चैनल उन्हीं का है
    "ganpatdansangad": ("Ilxhy4__VDA", 80, 256, 160),
    # v143: सूची में ऊपर आने वाले; हर थंबनेल पर गायक का नाम लिखा है
    "shankardansandubasani": ("vHfxlfdGACs", 64, 112, 126),
    "rohitratnu": ("jnfLJbb4eQw", 430, 140, 100),
    "pareshdangadhvi": ("9tNwpAgPSac", 390, 118, 134),
    "pareshdangadhvi2": ("xb1_9WcwvOg", 403, 168, 152),
    "kirtidangadhvi2": ("-uVGC556VkM", 387, 154, 164),
    "rajbhagadhvi2": ("KjBBXOe6O68", 368, 150, 184),
    "sagardangadhvi": ("ChynvFD0bkM", 107, 158, 154),
    "rajgadhvi": ("Z2FtYqGom5o", 113, 148, 136),
    "adityagadhvi2": ("tjiHVWNKtZg", 359, 122, 126),
    "govindgadhviji": ("4c7045afuO0", 96, 130, 140),
    "sejalgadhvi": ("fH9GOAohNec", 411, 122, 136),
    "vishalgadhvi": ("_13olT_SoI0", 91, 124, 134),
    "devrajgadhvi": ("gPsK5_kWyuI", 140, 152, 164),
    "praveendansangad": ("mJZ8TzZGADg", 365, 144, 134),
    "ssratnu": ("dJI4nYEp6QU", 305, 133, 132),
    "premdan": ("b5QLatJ0Dbk", 93, 133, 122),
    "rajendrakaviya2": ("qx2X9oW3Avo", 403, 103, 116),
    "shrenidandetha": ("h1sMvWlIOZU", 68, 130, 110),
    "rajendrakaviya": ("5Xs15j-6x0Y", 415, 126, 110),
    "k11469": ("dfVmZ8b_CoQ", 82, 137, 100),
    "anandsinghcharan": ("Qb84P2x1raE", 393, 156, 92),
    "mooldancharan": ("IuXhThccBM8", 234, 137, 112),
    "keshavrajdepawat": ("qylJcKGz_SM", 378, 175, 122),
    "premdanraneribikaner": ("YPQCL0s7dtA", 102, 225, 112),
    "leelaratnuharlaya2": ("dvUbJoTPvyc", 380, 145, 92),
    "k58508": ("EL7XC14-sO8", 403, 145, 110),
    "k40465": ("h-6NxiN1EQo", 60, 133, 92),
    "sumandepawat": ("hLj2SnoN0Mw", 399, 137, 106),
    "k14210": ("cVKZHprApQs", 71, 137, 112),
}
MAA = {  # जिन माँ की अपनी फ़ोटो संग्रह में नहीं: उन्हीं के वीडियो का थंबनेल, जिसमें माँ की मूरत या चित्र हो
    "rajal": ("9GVlHU9SwDU", 214, 118, 190, "मानासी धाम की आरती"),
    "sonal": ("tfQwKIh4zHI", 104, 152, 178, "आई श्री सोनल माँ"),
    "mogal": ("TSYl3_Nj-g4", 240, 178, 236, "मोगल धाम, कबराऊ"),
    "bayan": ("wI4My40LOgQ", 246, 176, 236, "श्री बाण माताजी"),
    "chandu": ("TZ0PF-tjIV0", 238, 212, 200, "चंदू माँ का थान, माड़वा"),
    "saini": ("OkKEItDh7jQ", 392, 170, 176, "श्री सैणल माँ"),
    "chalkanechi": ("vMMIghmbutk", 392, 160, 176, "श्री चाळराय माँ"),
    "indra-baisa": ("u93smVC0YLQ", 122, 160, 186, "श्री इंद्र बाईसा"),
    "gigai": ("UeJky2wLipY", 236, 190, 230, "गीगाई माँ की आरती"),
}
# अपनी फ़ोटो में मूरत कहाँ है (object-position, %): झरोखे और छोटी मेहराब में बीच में आए
NAZAR = {"asli/karni-1": 14, "asli/karni-3": 78, "asli/hinglaj-1": 42, "asli/hinglaj-2": 38, "asli/hinglaj-3": 30, "asli/aavad-7": 22, "asli/khodiyar-1": 50, "asli/karni-5": 48, "asli/khodiyar-3": 62, "asli/aavad-8": 46, "asli/hinglaj-4": 24}
# मुख्य पेज के झरोखे का क्रम: सिर्फ़ असली फ़ोटो
JHAROKHA = ["karni-1", "hinglaj-1", "aavad-1", "karni-2", "aavad-4", "hinglaj-2", "khodiyar-1", "aavad-2", "karni-5", "hinglaj-5", "aavad-5", "karni-4", "khodiyar-3", "aavad-7"]


def yt(v, q="hqdefault"): return f"https://i.ytimg.com/vi/{v}/{q}.jpg"


def shaili(x, aspect=1.0):
    v, cx, cy, w = x[:4]; w = min(w, 270 / aspect); h = w * aspect  # v181: YouTube के चित्र के ऊपर-नीचे 45-45 की काली पट्टी कभी न दिखे
    cy = min(max(cy, 45 + h / 2), 315 - h / 2); cx = min(max(cx, w / 2), 480 - w / 2)
    return f"width:{48000 / w:.1f}%;left:{-(cx - w / 2) / w * 100:.1f}%;top:{-(cy - h / 2) / h * 100:.1f}%"


def kata(x, cls, aspect=1.0):
    """थंबनेल का चुना हिस्सा: <span> के अंदर बड़ी तस्वीर, जितना चाहिए उतना ही दिखे (किसी भी नाप में एक जैसा)"""
    return f'<span class="{cls} kt0"><img src="{yt(x[0])}" style="{shaili(x, aspect)}" alt="" width="480" height="360" loading="lazy" decoding="async"></span>'
