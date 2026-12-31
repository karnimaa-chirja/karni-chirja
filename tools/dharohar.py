#!/usr/bin/env python3
"""v202: भंडार (saamagri/) की नई धरोहर सामग्री से साइट के हल्के चित्र. दोबारा चलाना सुरक्षित.
  python3 tools/dharohar.py        → assets/img/roop/ में jh-*.webp (झरोखे) और pt-*.webp (शीर्षक पट्टियाँ), नाप और वज़न के साथ
बदलना हो तो नीचे CHEEZ में id बदलो; "ख़ाली जगह" (%) भंडार की saamagri.json से आती है और CSS (src/dharohar.css) में लिखी है."""
import json
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent; S = R / "saamagri"; O = R / "assets/img/roop"
CHEEZ = {"jb-lal": ("jharokha-49", 640, 50), "jb-sang": ("jharokha-46", 640, 50), "jb-jais": ("jharokha-47", 640, 50), "jb-chandi": ("jharokha-48", 640, 50),
         "jh-lal": ("jharokha-49", 300, 52), "jh-sang": ("jharokha-46", 300, 52), "jh-jais": ("jharokha-47", 300, 52), "jh-chandi": ("jharokha-48", 300, 52),
         "pt-hathi": ("patti-31", 640, 50), "pt-mor": ("patti-29", 640, 50), "pt-oont": ("patti-30", 640, 50), "pt-kamal": ("patti-33", 640, 50)}
SHARE = {"mahal": ("jharokha-49", 720, 60), "hathi": ("patti-31", 980, 58), "mor": ("patti-29", 980, 58), "oont": ("patti-30", 980, 58), "kamal": ("patti-33", 980, 58)}  # शेयर की फ़ोटो के लिए, शेयर दबाने पर ही
if __name__ == "__main__":
    D = json.loads((S / "saamagri.json").read_text(encoding="utf-8")); B = {o["id"]: o for o in D["cheez"]}
    for n, (i, w, q), O in [(*x, R / "assets/img/roop") for x in CHEEZ.items()] + [(*x, R / "assets/img/share") for x in SHARE.items()]:
        im = Image.open(S / f"chitr/{i}.webp").convert("RGBA"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); p = O / f"{n}.webp"; im.save(p, "WEBP", quality=q, method=6, alpha_quality=40)
        B[i]["laga"] = sorted({*B[i].get("laga", []), n}); print(n, i, im.size, f"{p.stat().st_size / 1024:.1f} KB", B[i]["khali"])
    (S / "saamagri.json").write_text(json.dumps(D, ensure_ascii=False, indent=0, separators=(",", ":")), encoding="utf-8")
