from go import *
import difflib
LN,r,O=pickle.load(open('/tmp/asr/r5.pkl','rb'));n=len(LN)
P2=np.full((N,len(CL)),0.0);W2=np.full(N,1e-9)
for i,(a,e1,p,d) in enumerate(O):
    q=np.clip(uf(1-p[:,0],60,mode='nearest'),1e-3,None)**3; m=np.arange(len(p));q=q*np.where(m<=e1+8,1.0,.15)*np.clip(np.minimum(m+4,len(p)-m)/12.,.05,1)
    P2[a:a+len(p)]+=q[:,None]*p;W2[a:a+len(p)]+=q
ok=W2>1e-6;PF=np.where(ok[:,None],P2/W2[:,None],P);PF=PF+1e-9
print('nonblank',(1-PF[:,0]/PF.sum(1)).mean())
r2=align(PF,[x[4] for x in LN],star=-1.0,skip=-1e4)
D=np.array([r2[i][0]-r[i][0] for i in range(n)])/50;print('शुरुआत का फ़र्क दोनों बार: median',np.median(np.abs(D)),'>0.25s:',[(LN[i][:2],round(D[i],2)) for i in range(n) if abs(D[i])>.25])
sc=[r2[i][2]/r2[i][3] for i in range(n)];print('score',np.percentile(sc,[1,5,25,50]))
# स्वतंत्र जाँच: हर खिड़की की पहली पंक्ति किस पाठ-पंक्ति से सबसे ज़्यादा मिलती है
C=lambda t:''.join(CL[k] for k in mk(t));ref=[C(x[4]) for x in LN];bad=[]
def loc(p,t):
    w=np.log(p/p.sum(1,keepdims=True)+1e-4)
    x=align(p+1e-9,[t],star=-4,skip=-1e4);return x[0][2]/x[0][3]-0.0 if 0 in x else -99
for i,(a,e1,p,d) in enumerate(O):
    pp=p[:e1+10]
    s={j:loc(pp,LN[j][4]) for j in range(max(0,i-3),min(n,i+4))};b=max(s,key=s.get)
    if b!=i: bad.append((LN[i][:2],LN[b][:2],round(s[i],2),round(s[b],2),d[:60]))
print('दूसरी पंक्ति से ज़्यादा मिली:',len(bad));[print(x) for x in bad]
# आवाज़ की ऊर्जा से शुरुआत: बोलने से ठीक पहले की चुप्पी
import wave
w=wave.open('/tmp/asr/a.wav');X=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
en=np.sqrt(np.add.reduceat(X[:N*320]**2,np.arange(0,N*320,320))/320);en=20*np.log10(en+1e-5);es=uf(en,3)
st=[r2[i][0] for i in range(n)];nd=[r2[i][1] for i in range(n)]
lead=[]
for i in range(n):
    lo=max(nd[i-1] if i else 0,st[i]-20);seg=es[lo:st[i]+1];lead.append(st[i]-(lo+int(np.argmin(seg))))
print('ध्वनि-तल से शुरुआत का फ़र्क (फ़्रेम)',np.percentile(lead,[5,50,95]),'dB',np.percentile(en,[5,50,95]))
g=[(st[i+1]-nd[i])/50 for i in range(n-1)];d_=[(st[i+1]-st[i])/50 for i in range(n-1)]
print('gap',np.percentile(g,[0,5,50,95,100]),'pitch',np.percentile(d_,[0,1,50,99,100]));print([(LN[i][:2],round(d_[i],2)) for i in range(n-1) if not 1.8<d_[i]<3.5 and LN[i][0]<90])
json.dump([[round(s/50,2),round(e/50,2),x[4]] for s,e,x in zip(st,nd,LN)],open('/tmp/asr/final.json','w'),ensure_ascii=False)
