"""v69: Yatra One में "ं" के ठीक बाद "ि" आए (मंदिर, पंक्ति, शांति) तो बिंदी मात्रा की टोपी में दब जाती है।
यह बिंदी को ज़रा बाएँ सरकाता है (GPOS में एक नियम)। fonts/yatra.woff2 दोबारा काटनी पड़े तो इसे एक बार फिर चलाना है:
python3 tools/font_bindu.py   (दोबारा चलाने पर कुछ नहीं बदलता; अक्षर OFL 1.1, बदलाव की छूट है)"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue, buildLookup

P = Path(__file__).resolve().parent.parent / "fonts/yatra.woff2"
SARKAO = -135
t = TTFont(P); cm = t.getBestCmap(); g = t["GPOS"].table; I = cm[0x93F]


def roop(n):
    """ि के सब रूप (GSUB उसे अक्षर की चौड़ाई के हिसाब से बदलता है)"""
    S = {n}; badla = True
    while badla:
        badla = False
        for lk in t["GSUB"].table.LookupList.Lookup:
            for s in lk.SubTable:
                s = getattr(s, "ExtSubTable", s)
                m = getattr(s, "mapping", None) or {}
                for a, b in m.items():
                    if a in S and isinstance(b, str) and b not in S: S.add(b); badla = True
    return S


if any(lk.LookupType == 2 for lk in g.LookupList.Lookup): print("बिंदी पहले से ठीक है"); sys.exit()
J = {(cm[b], i): (buildValue({"XPlacement": SARKAO}), None) for b in (0x902,) for i in roop(I)}
sub = buildPairPosGlyphs(J, t.getReverseGlyphMap())
lk = buildLookup(sub); g.LookupList.Lookup.append(lk); g.LookupList.LookupCount = n = len(g.LookupList.Lookup)
for f in g.FeatureList.FeatureRecord:
    if f.FeatureTag == "abvm": f.Feature.LookupListIndex.append(n - 1); f.Feature.LookupCount = len(f.Feature.LookupListIndex)
t.flavor = "woff2"; t.save(P); print("ि के रूप", len(roop(I)), "· सेव", P.stat().st_size)
