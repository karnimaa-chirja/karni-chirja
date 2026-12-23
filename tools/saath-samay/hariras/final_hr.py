import sys, json, pickle, numpy as np
sys.path.insert(0, '/tmp/asr'); from hr_align import LN, combine, align, mk
from region import run_region
R = pickle.load(open('/tmp/asr/r_hr.pkl', 'rb')); N = max(a + len(p) for a, p, _ in R)
P = combine(R, N) + 1e-9; np.save('/tmp/asr/P_hr.npy', P)
rows = {}
for n in ['region1', 'region2a', 'region2b', 'region3', 'region4']:
    for v, l, s, e, sc in json.load(open(f'/tmp/asr/{n}.json')): rows[(v, l)] = [s, e, sc]
# verse 9 line 2 was skipped: force-align verses 8-10 without skipping in their window
loc = run_region(P, 146.0, 205.0, 8, 10, star=-1.0, skip=-1e4)
print('forced 8-10:', [(o[0], o[1], o[2], o[3], round(o[4], 2) if o[4] else None) for o in loc])
for v, l, s, e, sc in loc: rows[(v, l)] = [s, e, sc]
keys = [(v, l) for v, l, _ in LN]
assert all(rows[k][0] is not None for k in keys), [k for k in keys if rows[k][0] is None]
# monotonic check
st = [rows[k][0] for k in keys]; print('monotonic', all(b > a for a, b in zip(st, st[1:])))
# independent per-line check: own text vs neighbours in the same span
TX = {(v, l): t for v, l, t in LN}
def score(t, a, b):
    a, b = int(a * 50), int(b * 50) + 1
    r = align(P[a:b], [t], star=-4.0, skip=-1e4)
    return r[0][2] / r[0][3] if 0 in r else -99
bad = []
for i, k in enumerate(keys):
    s, e, _ = rows[k]; s0, e0 = s - 0.3, e + 0.3
    own = score(TX[k], s0, e0)
    nb = {keys[j]: score(TX[keys[j]], s0, e0) for j in range(max(0, i - 2), min(len(keys), i + 3)) if j != i}
    best = max(nb, key=nb.get)
    if nb[best] > own + 0.05: bad.append((k, best, round(own, 2), round(nb[best], 2)))
print('lines where a neighbour fits better:', len(bad), 'of', len(keys))
print(bad[:40])
json.dump({'rows': {f'{k[0]}-{k[1]}': rows[k] for k in keys}, 'bad': [[list(a), list(b), c, d] for a, b, c, d in bad]}, open('/tmp/asr/final_rows.json', 'w'))
