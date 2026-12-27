"""v89 — खोज वाला शीर्षक: लोग Google पर जो शब्द लिखते हैं ("करणी माता चिरजा लिरिक्स", "karni mata chirja") वे <title> में, पहले " | " के बाद.
पेज का दिखने वाला नाम, og:title (WhatsApp की झलक) और पाठ नहीं बदलते. नियम: docs/pahunch-prompt.md"""
import re, unicodedata
V = dict(zip("अआइईउऊऋएऐओऔऑऍ", ["a", "aa", "i", "i", "u", "u", "ri", "e", "ai", "o", "au", "o", "e"]))
M = dict(zip("ािीुूृेैोौॉॅ", ["a", "i", "i", "u", "u", "ri", "e", "ai", "o", "au", "o", "e"]))
C = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ", "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split()))
NK = {"क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "d", "ढ़": "dh", "फ़": "f"}
KHAS = {"माँ": "Maa", "मां": "Maa", "श्री": "Shri", "जी": "Ji", "सिंह": "Singh", "ज्ञान": "Gyan", "चारण": "Charan", "रतनू": "Ratnu", "बारहठ": "Barhath", "राव": "Rao", "में": "Me", "और": "Aur", "मात": "Maat", "करनला": "Karnala", "है": "Hai", "ए": "E"}


KHAS_PEJ = {"/sahitya/isardas-ji/hariras/": " | हरिरस पाठ, सुनें और पढ़ें | Hariras Path Isardas Ji", "/sahitya/isardas-ji/deviyaan/": " | देवियांण पाठ, सुनें और पढ़ें | Deviyan Path Isardas Ji"}  # सबसे ज़्यादा पढ़े जाने वाले पाठ


def shabd(w):
    """एक शब्द: करणी → karni, पधारो → padharo (बोलने जैसा, शब्द के अंत और बीच का मौन अ हटाकर)"""
    if w in KHAS: return KHAS[w]
    s, i = [], 0; w = unicodedata.normalize("NFC", w)
    for a, b in (("क़", "क़"), ("ख़", "ख़"), ("ग़", "ग़"), ("ज़", "ज़"), ("ड़", "ड़"), ("ढ़", "ढ़"), ("फ़", "फ़")): w = w.replace(unicodedata.normalize("NFD", a), a).replace(b, a)
    while i < len(w):  # s = [व्यंजन, स्वर] ; स्वर None = मौन अ हो सकता है
        c, two = w[i], w[i:i + 2]
        if two in NK or c in C or c in NK:
            k = NK.get(two) or C.get(c) or NK[c]; i += 2 if two in NK else 1
            if w[i:i + 1] == "्": s.append([k, ""]); i += 1
            elif w[i:i + 1] in M and w[i:i + 1]: s.append([k, M[w[i]]]); i += 1
            else: s.append([k, None])
        elif c in V: s.append(["", V[c]]); i += 1
        elif c in "ंँ": s and s.append(["n", "", 1]); i += 1
        elif c == "ः": i += 1
        else: s.append([c if c.isascii() else "", ""]); i += 1
    n = len(s)
    for j in range(n - 1, -1, -1):  # पीछे से आगे: जगदम्ब → jagdamba, सतसई → satsai
        if s[j][1] is None:
            pich = j and (s[j - 1][1] != "" or len(s[j - 1]) > 2)  # पहले स्वर है (या अनुस्वार)
            s[j][1] = "" if pich and (j == n - 1 or (s[j + 1][0] and s[j + 1][1] and len(s[j + 1]) < 3)) else "a"
    r = "".join(x[0] + x[1] for x in s); r = re.sub(r"n(?=[pbm])", "m", r); r = re.sub(r"nn$", "n", r); r = re.sub(r"aa$", "a", r) if len(r) > 4 else r
    return r[:1].upper() + r[1:]


def roman(t):
    t = re.sub(r"[“”\"'‘’()\[\]!?,।॥|–—:;…★·‍‌]", " ", t); return " ".join(shabd(w) for w in t.split() if re.search(r"[\w]", w))


def maa(n):
    """श्री करणी माँ → करणी माता"""
    n = re.sub(r"^श्री ", "", n); return re.sub(r" माँ$", " माता", n)


def title(path, t, name, desc=""):
    b = t.replace(f" | {name}", ""); p = path.strip("/").split("/"); k = p[0]
    if path == "/": return f"{name}: लिरिक्स, वीडियो और PDF | करणी माता चिरजा | Karni Mata Chirja Lyrics"
    if k == "c": return f'{b} | {desc} चिरजा लिरिक्स | {roman(b.split(" — ", 1)[1])} Lyrics'
    if k == "chirja": return f"{b} | करणी माता चिरजा लिरिक्स | Karni Mata Chirja Lyrics List"
    if k == "mata" and len(p) == 2: m = maa(b.split(" — ")[0]); return f"{b} | {m} चिरजा लिरिक्स | {roman(m)} Chirja"
    if k == "kalakar" and len(p) == 2: m = b.split(" | ")[0].split(" — ")[0]; r = roman(m) if re.search("[\u0900-\u097f]", re.sub(r"\s*जी$", "", m)) else ""; return f'{b.split(" | ")[0]} की चिरजाएँ | करणी माता चिरजा' + (f" | {r} Chirja" if r else "")
    if k == "kalakar": return f"{b} | करणी माता चिरजा गायक | Karni Mata Chirja Singers"
    if path in KHAS_PEJ: return b.split(" | ")[0] + KHAS_PEJ[path]
    if k == "sahitya" and len(p) >= 2 and p[1] != "suno" and re.search("[\u0900-\u097f]", b): return f'{b} | {roman(b.split(" | ")[0].split(" — ")[0])}'
    return t
