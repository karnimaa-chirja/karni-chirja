import sys, json, pickle, numpy as np
sys.path.insert(0, '/tmp/asr'); from hr_align import LN, combine, align, mk
def run_region(P, t0, t1, v0, v1, star=-1.0, skip=-90.0):
    a0, a1 = int(round(t0 * 50)), int(round(t1 * 50))
    L = [x for x in LN if v0 <= x[0] <= v1]
    res = align(P[a0:a1] + 1e-9, [x[2] for x in L], star=star, skip=skip)
    out = []
    for i, x in enumerate(L):
        r = res.get(i)
        out.append([x[0], x[1], (r[0] + a0) / 50 if r else None, (r[1] + a0) / 50 if r else None, r[2] / r[3] if r else None])
    return out
if __name__ == '__main__':
    t0, t1, v0, v1, name = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    R = pickle.load(open('/tmp/asr/r_hr.pkl', 'rb')); N = max(a + len(p) for a, p, _ in R)
    assert N / 50 >= t1 - 0.5, ('emissions not ready', N / 50)
    P = combine(R, N); out = run_region(P, t0, t1, v0, v1)
    json.dump(out, open(f'/tmp/asr/{name}.json', 'w'))
    v1d = {(v, l): s for s, e, v, l in json.load(open('/tmp/asr/rows_v1.json'))}
    miss = [o[:2] for o in out if o[2] is None]
    d = np.array([o[2] - v1d[(o[0], o[1])] for o in out if o[2] is not None])
    sc = np.array([o[4] for o in out if o[4] is not None])
    print(name, 'lines', len(out), 'missing', miss[:12], '| vs my DP: median abs', round(float(np.median(np.abs(d))), 2), 'within 0.5 s', round(float(np.mean(np.abs(d) < .5)), 2), 'within 1 s', round(float(np.mean(np.abs(d) < 1)), 2), '| score pct5/50', np.percentile(sc, [5, 50]).round(2))
    big = [(o[0], o[1], round(o[2] - v1d[(o[0], o[1])], 2)) for o in out if o[2] is not None and abs(o[2] - v1d[(o[0], o[1])]) > 1.0]
    print('  >1 s differences:', len(big), big[:20])
