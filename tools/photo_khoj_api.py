"""photo_khoj.py / photo_lao.py के साझा औज़ार"""
import re, time, urllib.request
UA = {"User-Agent": "karni-chirja-photo-khoj/1.0 (https://karni-chirja.web.app)"}
def get(u):
    for t in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: print("  फिर:", e); time.sleep(5 * (t + 1))
def strip(x): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x or "")).strip()
