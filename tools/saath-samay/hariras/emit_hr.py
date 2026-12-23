import numpy as np, pickle, time, sys
sys.path.insert(0, '/tmp/asr'); exec(open('/tmp/asr/t2.py').read())
from cls import CL, cl
M = np.zeros((len(T), len(CL)), np.float32); M[0, 0] = 1
for i, t in T.items():
    c = cl(t)
    if c: M[i, CL.index(c)] = 1
N = len(X) // 320; WIN, HOP = 1000, 400        # 20 s windows, 8 s hop (frames of 20 ms)
R = []; t0 = time.time()
for a in range(0, max(1, N - 250), HOP):
    b = min(N, a + WIN); l = run(X[a*320:b*320]).astype(np.float32)
    l = np.exp(l - l.max(-1, keepdims=True)); l /= l.sum(-1, keepdims=True)
    R.append((a, (l @ M).astype(np.float16), dec(l)))
    if len(R) % 20 == 0:
        print(a // 50, 's', round(time.time() - t0), 'elapsed', flush=True); pickle.dump(R, open('/tmp/asr/r_hr.pkl', 'wb'))
pickle.dump(R, open('/tmp/asr/r_hr.pkl', 'wb')); print('DONE', round(time.time() - t0), flush=True)
