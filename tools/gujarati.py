"""v178 — गुजराती पाठ को वही शब्द देवनागरी अक्षरों में (अनुवाद नहीं). दोनों लिपियों के अक्षर यूनिकोड में एक ही क्रम में हैं, इसलिए हर अक्षर का एक ही पक्का जोड़ है; कुछ छूटता या बदलता नहीं."""
import re
GU = re.compile("[\u0a81-\u0aef]")
def nagari(t): return "".join(chr(ord(c) - 0x180) if 0x0A81 <= ord(c) <= 0x0AEF else c for c in t)
def hai(t): return bool(GU.search(t))
