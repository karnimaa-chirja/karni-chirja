import sys, json, numpy as np
sys.path.insert(0, '/tmp/asr'); exec(open('/tmp/asr/t2.py').read()); from trl import tr
from hr_align import LN
from scipy.ndimage import uniform_filter1d
db = uniform_filter1d(np.load('/tmp/hrw/db.npy'), 5)
F = json.load(open('/tmp/asr/final_rows.json'))['rows']
keys = [(v, l) for v, l, _ in LN]; TX = {(v, l): t for v, l, t in LN}
out = []; prev_end = 0.0
for k in keys:
    s_, e_, sc = F[f"{k[0]}-{k[1]}"]
    lo = max(prev_end + 0.05, s_ - 1.0); i0, i1 = int(lo * 100), int(s_ * 100) + 1
    s2 = (i0 + int(np.argmin(db[i0:i1]))) / 100 if i1 > i0 + 2 else s_
    out.append([round(s2, 2), round(e_ + 0.1, 2), k[0], k[1], sc]); prev_end = e_
lead = np.array([F[f'{o[2]}-{o[3]}'][0] - o[0] for o in out])
print('start lead (s) pct 5/50/95:', np.percentile(lead, [5, 50, 95]).round(2))
json.dump([o[:4] for o in out], open('/tmp/asr/rows_asr.json', 'w'))
# gaps between line end and next start
gaps = [(out[i][1], out[i+1][0], out[i][2:4], out[i+1][2:4]) for i in range(len(out) - 1) if out[i+1][0] - out[i][1] >= 6.0]
print('gaps >= 6 s:', len(gaps))
G = []
for a, b, k1, k2 in gaps:
    txt = tr(dec(run(X[int((a - 0.2)*16000):int((b + 0.2)*16000)]))) if b - a < 40 else ''
    G.append([round(a, 2), round(b, 2), k1, k2, txt]); print(round(a, 1), round(b, 1), f'{b-a:.1f}s', 'after', k1, 'before', k2, '|', txt[:90])
json.dump(G, open('/tmp/asr/gaps.json', 'w'), ensure_ascii=False)
print('intro: first line starts at', out[0][0], '| last line ends at', out[-1][1])
