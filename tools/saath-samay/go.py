import numpy as np,pickle,ctypes,json,sys
from scipy.ndimage import uniform_filter1d as uf, maximum_filter1d as mf
sys.path.insert(0,'/tmp/asr');from cls import *;from txt import L as ALL
R=pickle.load(open('/tmp/asr/r4.pkl','rb'));N=max(a+len(p) for a,p in R)
S_=np.zeros((N,len(CL)));Wt=np.full(N,1e-9)
for a,p in R:
    q=np.clip(uf(1-p[:,0],100,mode='nearest'),1e-3,None)**4;n=len(p)
    q*=np.clip(np.minimum(np.arange(n)+1+(1000 if a==0 else 0),n-np.arange(n))/40.,.02,1)
    S_[a:a+n]+=q[:,None]*p;Wt[a:a+n]+=q
P=S_/Wt[:,None]
if __name__=='__main__': 
    a=P[:,:].copy();o='';q=-1
    print('nonblank',(1-P[:,0]).mean())
def mk(t): 
    o=[CL.index(cl(c)) for c in t if cl(c)];return o
def align(P,LN,star=-1.0,skip=-90):
    Q=np.log(P/P.sum(1,keepdims=True)+1e-4).astype(np.float32)
    e=[0];bd=[1];pb=[-1];c2=[0];own=[(-1,0)];last=0
    for i,t in enumerate(LN):
        tk=mk(t)
        for j,k in enumerate(tk):
            if j: e.append(0);bd.append(0);pb.append(-1);c2.append(0);own.append((i,j))
            e.append(k);bd.append(0);pb.append(-1);c2.append(1 if j and tk[j-1]!=k else 0);own.append((i,j))
        e.append(0);bd.append(1);pb.append(last);c2.append(0);own.append((-1,i+1));last=len(e)-1
    A=lambda x:np.array(x,np.int32);e,bd,pb,c2=map(A,(e,bd,pb,c2));path=np.zeros(len(Q),np.int32)
    lib=ctypes.CDLL('/tmp/asr/al.so');I=ctypes.POINTER(ctypes.c_int);F=ctypes.POINTER(ctypes.c_float)
    f=lambda x:x.ctypes.data_as(I);Q=np.ascontiguousarray(Q)
    lib.al(len(Q),Q.shape[1],len(e),Q.ctypes.data_as(F),f(e),f(bd),f(pb),f(pb),f(c2),ctypes.c_float(star),ctypes.c_float(skip),f(path))
    res={}
    for t,s in enumerate(path):
        i=own[s][0]
        if i>=0 and e[s]: 
            r=res.setdefault(i,[t,t,0,0]);r[1]=t;r[2]+=Q[t,e[s]];r[3]+=1
    return res
if __name__=='__main__':
    LN=[x for x in ALL if x[3]!='गद्य'];r=align(P,[x[4] for x in LN])
    json.dump({str(i):[v[0]/50,v[1]/50,float(v[2]/v[3])] for i,v in r.items()},open('/tmp/asr/al1.json','w'))
    pt=0
    for i,x in enumerate(LN):
        v=r.get(i)
        if v: print(x[0],x[1],f'{v[0]/50:.2f} {v[1]/50:.2f} d{v[1]/50-v[0]/50:.1f} g{v[0]/50-pt:.1f} s{v[2]/v[3]:.2f}',x[4]);pt=v[1]/50
        else: print(x[0],x[1],'---',x[4])
