#!/usr/bin/env python3
"""साइट की सुरक्षा के header (v156): firebase.json में. build ख़ुद चलाता है; अकेले: python3 tools/suraksha.py (जाँच, ग़लत हो तो exit 1)
script-src में 'unsafe-inline' नहीं: पेज के अंदर लिखी हर script की sha256 मुहर लगती है, इसलिए बाहर से घुसाई script नहीं चलती. नई बाहरी जगह चाहिए तो BAHAR में सोच-समझकर."""
import base64, hashlib, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
BAHAR = "https://www.googletagmanager.com https://apis.google.com https://www.gstatic.com"
AUR = {"Strict-Transport-Security": "max-age=31536000; includeSubDomains", "X-Frame-Options": "DENY", "Cross-Origin-Opener-Policy": "same-origin-allow-popups",  # popup: एडमिन का Google लॉगिन
       "Permissions-Policy": "camera=(), geolocation=(), payment=(), usb=(), bluetooth=(), midi=(), microphone=(self)"}  # माइक: बोलकर खोज


def muhren(OUT):
    S = set()
    for f in OUT.rglob("*.html"):
        for a, b in re.findall(r"<script([^>]*)>(.*?)</script>", f.read_text(encoding="utf-8"), re.S):
            if " src=" in a or re.search(r'type="application/(ld\+)?json"', a) or not b: continue
            S.add("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'")
    assert len(S) <= 12, f"पेज में {len(S)} तरह की script: सबको एक जैसा रखो या app.js में डालो"
    return sorted(S)


def chahiye(OUT, csp):
    s = "script-src 'self' " + " ".join(muhren(OUT)) + " " + BAHAR; csp = re.sub(r"script-src [^;]+", lambda m: s, csp)
    for x in ("object-src 'none'", "base-uri 'self'", "form-action 'self'", "upgrade-insecure-requests"):
        if x not in csp: csp += "; " + x
    return csp


def sab(fb): return next(x for x in fb["hosting"]["headers"] if x.get("source") == "**")["headers"]


def lagao(fb, OUT):
    H = sab(fb); p = json.dumps(H); c = next(h for h in H if h["key"] == "Content-Security-Policy"); c["value"] = chahiye(OUT, c["value"])
    for k, v in AUR.items():
        h = next((h for h in H if h["key"] == k), None)
        if h: h["value"] = v
        else: H.append({"key": k, "value": v})
    return json.dumps(H) != p


def jaanch(OUT):
    H = {h["key"]: h["value"] for h in sab(json.loads((R / "firebase.json").read_text(encoding="utf-8")))}; c = H["Content-Security-Policy"]; b = []
    for k in ("img-src", "connect-src", "media-src"):  # v159: GitHub वाली प्रति से चित्र, सूचियाँ और आवाज़ (Firebase की बचत)
        if not any(z.strip().startswith(k + " ") and "https://karnimaa-chirja.github.io" in z for z in c.split(";")): b.append(f"सुरक्षा: {k} में GitHub वाली प्रति नहीं, चित्र रुकेंगे")
    if "unsafe-inline" in re.search(r"script-src [^;]+", c)[0]: b.append("सुरक्षा: script-src में unsafe-inline")
    if chahiye(OUT, c) != c: b.append("सुरक्षा: पेज की script और firebase.json की मुहर अलग (build फिर चलाओ)")
    b += [f"सुरक्षा: {k} नहीं" for k, v in AUR.items() if H.get(k) != v]
    b += [f"सुरक्षा: पेज में सीधे लिखा handler: {f.relative_to(OUT)}" for f in OUT.rglob("*.html") if re.search(r'<[a-z][^>]*\son(?:click|error|load)="', f.read_text(encoding="utf-8"))][:3]
    return b


if __name__ == "__main__": b = jaanch(R / "public"); print("\n".join(b) or "✓ सुरक्षा के header ठीक"); sys.exit(bool(b))
