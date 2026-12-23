import numpy as np, pickle, ctypes, json, sys, re
from scipy.ndimage import uniform_filter1d as uf
sys.path.insert(0, '/tmp/asr'); from cls import CL, cl
D = json.load(open('/home/claude/karni-chirja/data/sahitya/isardas-ji/hariras/hariras.json', encoding='utf-8'))
LN = []  # (verse, line, text)
for k in D['खंड']:
    for x in k['सामग्री']:
        if x.get('मूल_पाठ'):
            for li, l in enumerate(x['मूल_पाठ'], 1): LN.append((x['संख्या'], li, ''.join(r['t'] for r in l)))
def combine(R, N):
    S_ = np.zeros((N, len(CL)), np.float32); Wt = np.full(N, 1e-9, np.float32)
    for a, p, _ in R:
        p = p.astype(np.float32); n = len(p)
        if a + n > N: n = N - a; p = p[:n]
        q = np.clip(uf(1 - p[:, 0], 100, mode='nearest'), 1e-3, None) ** 4
        q *= np.clip(np.minimum(np.arange(n) + 1 + (1000 if a == 0 else 0), n - np.arange(n)) / 40., .02, 1)
        S_[a:a+n] += q[:, None] * p; Wt[a:a+n] += q
    return S_ / Wt[:, None]
def mk(t): return [CL.index(cl(c)) for c in t if cl(c)]
lib = ctypes.CDLL('/tmp/asr/al.so'); I = ctypes.POINTER(ctypes.c_int); F = ctypes.POINTER(ctypes.c_float)
def align(P, texts, star=-1.0, skip=-90.0):
    Q = np.ascontiguousarray(np.log(P / P.sum(1, keepdims=True) + 1e-4).astype(np.float32))
    e = [0]; bd = [1]; pb = [-1]; c2 = [0]; own = [(-1, 0)]; last = 0
    for i, t in enumerate(texts):
        tk = mk(t)
        for j, k in enumerate(tk):
            if j: e.append(0); bd.append(0); pb.append(-1); c2.append(0); own.append((i, j))
            e.append(k); bd.append(0); pb.append(-1); c2.append(1 if j and tk[j-1] != k else 0); own.append((i, j))
        e.append(0); bd.append(1); pb.append(last); c2.append(0); own.append((-1, i + 1)); last = len(e) - 1
    A = lambda x: np.array(x, np.int32); e, bd, pb, c2 = map(A, (e, bd, pb, c2)); path = np.zeros(len(Q), np.int32)
    f = lambda x: x.ctypes.data_as(I)
    lib.al(len(Q), Q.shape[1], len(e), Q.ctypes.data_as(F), f(e), f(bd), f(pb), f(pb), f(c2), ctypes.c_float(star), ctypes.c_float(skip), f(path))
    res = {}
    for t, s in enumerate(path):
        i = own[s][0]
        if i >= 0 and e[s]:
            r = res.setdefault(i, [t, t, 0.0, 0]); r[1] = t; r[2] += float(Q[t, e[s]]); r[3] += 1
    return res
if __name__ == '__main__':
    R = pickle.load(open('/tmp/asr/r_hr.pkl', 'rb'))
    N = max(a + len(p) for a, p, _ in R)
    P = combine(R, N); np.save('/tmp/asr/P_hr.npy', P)
    print('frames', N, '=', N / 50, 's; windows', len(R))
