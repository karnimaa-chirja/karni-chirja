#!/usr/bin/env python3
"""पोथी रखो (v218): विक्रम जी की दी हुई कोई ZIP उनके Drive पोथीघर में रखने का पूरा क्रम. चढ़ाता Claude का Drive connector है; यह औज़ार पहले और बाद की जाँच और बही करता है.
  python3 tools/pothi_rakho.py jaanch <ZIP> "<Drive वाला नाम>"   → ZIP साबुत है, 7 MB से छोटी, पहले नहीं रखी गई, repo की प्रति से मिलान; फिर connector को देने वाली बातें
  python3 tools/pothi_rakho.py darj <ZIP> "<नाम>" <Drive id> <Drive का fileSize> "<क्या है>"  → नाप मिले तभी बही (data/pothighar-bahi.json) और docs/pothighar.md में पंक्ति
  python3 tools/pothi_rakho.py soochi  → अब तक क्या-क्या रखा
नियम: Drive में उसी नाम की फ़ाइल पहले खोजो; पुरानी फ़ाइल न बदलो, न मिटाओ. ZIP repo में नहीं रखनी."""
import datetime, hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath
R = Path(__file__).resolve().parent.parent; B = R / "data/pothighar-bahi.json"; D = R / "docs/pothighar.md"
GHAR = "1skbC_hos9CNxqqI9IM10Tp0rthkqeG4R"; HADD = 7_000_000  # फ़ोल्डर "4 - Perplexity और सारी रिसर्च"
NIKAS = R.parent / "kaam/drive"
bahi = lambda: json.loads(B.read_text(encoding="utf-8")) if B.exists() else []
mu = lambda b: hashlib.sha256(b).hexdigest()
def jaanch(f, nam):
    b = Path(f).read_bytes(); h = mu(b); z = zipfile.ZipFile(f); N = [i for i in z.infolist() if not i.is_dir()]
    if z.testzip(): sys.exit("रुका: ZIP टूटी है: " + z.testzip())
    if len(b) > HADD: sys.exit(f"रुका: {len(b):,} बाइट, सीमा {HADD:,}; हिस्सों में बाँटो")
    if "/" in nam or not nam.endswith(".zip"): sys.exit("रुका: नाम .zip पर ख़त्म हो, बिना /")
    if [i for i in N if i.filename.startswith("/") or ".." in PurePosixPath(i.filename).parts]: sys.exit("रुका: ZIP के भीतर ग़लत पता")
    for x in bahi():
        if x["sha256"] == h: sys.exit(f"रुका: यही ZIP पहले से रखी है: {x['नाम']} ({x['कब']})")
        if x["नाम"] == nam: sys.exit(f"रुका: इस नाम की ZIP पहले से है ({x['कब']}), भीतर की चीज़ अलग है; दूसरा नाम पूछो")
    G = {}
    for p in subprocess.run(["git", "ls-files", "-z"], cwd=R, capture_output=True, text=True).stdout.split("\0"):
        if p and not p.startswith("public/"): G.setdefault(p.rsplit("/", 1)[-1], []).append(R / p)
    ek, alag, nahi = 0, [], []
    for i in N:
        P = [p for p in G.get(PurePosixPath(i.filename).name, []) if p.exists()]; c = z.read(i)
        if any(p.read_bytes() == c for p in P): ek += 1
        else: (alag if P else nahi).append(i.filename)
    NIKAS.mkdir(parents=True, exist_ok=True); t = (NIKAS / nam).resolve(); shutil.copyfile(f, t)
    print(f"✓ ZIP साबुत: {len(N)} फ़ाइलें, {len(b):,} बाइट\nrepo से एक जैसी {ek} | अलग {len(alag)} {alag} | repo में इस नाम की नहीं {len(nahi)} {nahi}")
    print(f"\nअब connector create_file: title={nam} · parentId={GHAR} · contentMimeType=application/zip · disableConversionToGoogleType=true\nbase64Content=sha256:{h}:{t}")
def darj(f, nam, i, n, baat):
    b = Path(f).read_bytes()
    if len(b) != int(n.replace(",", "")): sys.exit(f"रुका: यहाँ {len(b)} बाइट, Drive पर {n}; दर्ज नहीं किया")
    K = bahi()
    if any(x["id"] == i for x in K): sys.exit("पहले से दर्ज")
    kab = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime("%d-%m-%Y, %H:%M")
    K.append({"नाम": nam, "id": i, "फ़ोल्डर": GHAR, "बाइट": len(b), "sha256": mu(b), "कब": kab, "क्या": baat}); B.write_text(json.dumps(K, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    D.write_text(D.read_text(encoding="utf-8").rstrip() + f"\n- **{kab}: `{nam}`** फ़ोल्डर 4 में (Drive id `{i}`, {len(b):,} बाइट): {baat}\n", encoding="utf-8"); print("✓ दर्ज:", nam)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["jaanch"] and len(a) == 3: jaanch(*a[1:])
    elif a[:1] == ["darj"] and len(a) == 6: darj(*a[1:])
    elif a == ["soochi"]: [print(x["कब"], x["नाम"], f"{x['बाइट']:,}", x["क्या"]) for x in bahi()]
    else: sys.exit(__doc__)
