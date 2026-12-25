"""जो वीडियो साइट के अंदर नहीं चलते (मालिक ने रोक रखा है, हट चुके, निजी या भारत में बंद), वे साइट पर कहीं नहीं (v76, विक्रम जी 26-12-2026: "फालतू का नहीं रखता है").
सूची YouTube API की जाँच से: data/gherav/*-jaanch.csv (tools/yt_jaanch.py, Action में gali=jaanch…). चिरजा, कलाकार, माँ, आरती, साहित्य, कोश, खोज, सब यहीं से छँटते हैं.
वीडियो डेटा (data/bhajan.json आदि) से मिटता नहीं: मालिक रोक हटाए तो अगली जाँच के बाद अपने-आप लौट आता है."""
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def jaanch():
    """{वीडियो: {चलेगा, कारण, views, अवधि}}"""
    O = {}
    for f in sorted((ROOT / "data/gherav").glob("*-jaanch.csv")):
        with open(f, encoding="utf-8") as h: O.update({r["id"]: r for r in csv.DictReader(h)})
    return O
BAND = frozenset(v for v, r in jaanch().items() if r["चलेगा"] == "0")
