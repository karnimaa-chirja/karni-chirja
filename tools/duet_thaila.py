"""दूसरे खाते (Duet) के लिए ज्ञान-कोश के अर्थ का थैला (v164): बचे छंद क्रम से, हर फ़ाइल में पूरी रचनाएँ, मापदंड और जाँच साथ.
python3 tools/duet_thaila.py <पहले हिस्से के छंद> [एक किस्त के छंद]   → /home/claude/kaam/duet3-kaam.zip
वापसी: ZIP खोलो → python3 tools/kist.py lagao natija-*.txt (वही कड़ी जाँच). साइट के पेज नहीं बदलता; सिर्फ़ लंबी कविताओं का बँटवारा लिखता है."""
import collections, contextlib, io, json, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import kist as T
K, KK, paath, nf, R = T.K, T.KK, T.paath, T.nf, T.R
JAANCH = (Path(__file__).parent / "duet_jaanch.txt").read_text(encoding="utf-8")


def rachna(i, H):
    for n, L, m in K.chhand(i):
        if len(L) > KK.LAMBA and not m and not paath.jodi(R, i, n) and len(paath.tukde(L)) < 2:
            P, _ = T.bante(L, paath.ROW[i]["v"])
            if P:
                with contextlib.redirect_stdout(io.StringIO()): KK.baanto(str(i), str(n), ",".join(map(str, P)))
                paath.jodi.cache_clear()
    r = paath.ROW[i]; C = K.dohe(i); o = [f"=== {i} {r['t'][:80]} | {r['p'][:40]} | {r['v']}"]; g = T.gadya(i, 1500); o += [re.sub(r" … \(और.*", " …", g)] if g else []; n = 0
    for k, L, m in C:
        if m or T.sada_v(L) in H: continue
        o.append(f"{k}| " + " / ".join(l.strip() for l in L)); n += 1
    return ("\n".join(o), n) if n else ("", 0)


def main(pehla, ek=100):
    paath.load(R, T.kosh.LOC); H = T.samaan(); F, c, s, kul, W = [], [], 0, 0, []
    for i, _ in list(T.kram()):
        t, n = rachna(i, H)
        if not n: continue
        if c and (s + n > ek * 1.25 or sum(map(len, c)) + len(t) > 60000): F.append((c, s)); c, s = [], 0
        c.append(t); s += n; kul += n; W.append(i)
        if s >= ek: F.append((c, s)); c, s = [], 0
    if c: F.append((c, s))
    j, had = 0, 0
    for a, (_, n) in enumerate(F, 1):
        had += n
        if had >= pehla: j = a; break
    j = j or len(F); print(len(W), "रचनाएँ", kul, "छंद", len(F), "किस्तें; पहला हिस्सा 1 से", j, "=", sum(n for _, n in F[:j]), "छंद; सबसे बड़ी", max(n for _, n in F))
    G = T.pakke_shabd(); namuna = []
    for i, ks in ((4322, "1.5"), (4459, "3.1 3.12"), (4721, "1.5 1.9"), (4312, "1.8"), (5047, "2.4")):
        D = {k: L for k, L, _ in K.dohe(i)}; B = {l[1:].split(":")[0].split("|")[0]: l for l in (R / f"data/kosh/bhav/{i}.txt").read_text(encoding="utf-8").splitlines() if l.startswith("#")}
        for k in ks.split():
            q = (B[k].split("|") + [""] * 4)[:5]; namuna.append(f"मूल: {' / '.join(D[k])}\n{k}|" + "|".join(q[1:]))
    S = JAANCH.replace("{KUL}", str(kul)).replace("{FILE}", str(len(F))).replace("{J}", str(j)).replace("{JCH}", str(sum(n for _, n in F[:j]))).replace("{J1}", str(j + 1))
    sandesh, niyam, py = S.split("\n@@@@\n")
    Z = Path("/home/claude/kaam/duet3-kaam.zip")
    with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("SANDESH.txt", sandesh); z.writestr("NIYAM.txt", niyam.replace("{NAMUNE}", "\n\n".join(namuna))); z.writestr("jaanch.py", py)
        z.writestr("shabd-kosh.txt", "\n".join(f"{a}={b}" for a, b in sorted(G.items())))
        for a, (c, n) in enumerate(F, 1): z.writestr(f"kaam-{a:02d}.txt", "\n\n".join(c) + "\n")
    Path("/home/claude/kaam/duet3-sandesh.txt").write_text(sandesh, encoding="utf-8"); print(Z, Z.stat().st_size // 1024, "KB; शब्द", len(G))


if __name__ == "__main__": main(int(sys.argv[1]), *map(int, sys.argv[2:]))
