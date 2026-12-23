import re,pickle,time
src=open('/tmp/asr/t.py').read().split('for name,af')[0];exec(src)
from cls import *
M=np.zeros((9812,len(CL)),np.float32);M[0,0]=1
for i,t in T.items():
    c=cl(t)
    if c:M[i,CL.index(c)]=1
w=wave.open('/tmp/asr/a.wav');X=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
N=len(X)//320;R=[]
for a in range(0,N-250,200):
    b=min(N,a+500);l=run(X[a*320:b*320]);l=np.exp(l-l.max(-1,keepdims=True));l/=l.sum(-1,keepdims=True);R.append((a,l@M))
    if a%2000==0:print(a//50,flush=True);pickle.dump(R,open('/tmp/asr/r4.pkl','wb'))
pickle.dump(R,open('/tmp/asr/r4.pkl','wb'));print('DONE')
