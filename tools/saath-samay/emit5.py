import pickle
src=open('/tmp/asr/t.py').read().split('for name,af')[0];exec(src)
from go import *
LN=[x for x in ALL if 1<=x[0]<=92];r=align(P,[x[4] for x in LN]);print(len(LN),len(r))
M=np.zeros((9812,len(CL)),np.float32);M[0,0]=1
for i,t in T.items():
    c=cl(t)
    if c:M[i,CL.index(c)]=1
w=wave.open('/tmp/asr/a.wav');X=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
O=[]
for i in range(len(LN)):
    a=max(0,r[i][0]-32);b=min(N,r[min(i+1,len(LN)-1)][1]+12)
    l=run(X[a*320:b*320]);l=np.exp(l-l.max(-1,keepdims=True));l/=l.sum(-1,keepdims=True)
    O.append((a,r[i][1]-a,l@M,dec(l)))
    if i%40==0:print(i,flush=True);pickle.dump(O,open('/tmp/asr/r5.pkl','wb'))
pickle.dump((LN,r,O),open('/tmp/asr/r5.pkl','wb'));print('DONE')
