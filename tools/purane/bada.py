# शक वाली पंक्तियाँ बड़ी करके एक चित्र में:  python3 bada.py out.jpg vir:7.2 vir:13.1 ...
import sys,pickle
sys.path.insert(0,'/home/claude/kaam/v78/uk')
from milao2 import *
from PIL import Image,ImageDraw
D='/tmp/claude-tool-results/ac53458b-19b9-5a9e-ac18-79a146e008be/'
R,A=pickle.load(open(B+'milan.pkl','rb')); out=sys.argv[1]; H=[]
for a in sys.argv[2:]:
    f,k=a.split(':'); n,j=k.rsplit('.',1); seen=set()
    for u in A[f]:
        if u['n']==n and str(u['j'])==j and u['r'] is not None and u['r'] not in seen:
            seen.add(u['r']); r=R[u['r']]; x0,y0,x1,y1=r['box']; I=Image.open(D+r['img']+'.jpg').convert('L')
            c=I.crop((max(0,x0-6),max(0,y0-8),min(I.width,x1+8),min(I.height,y1+8))); s=min(2.1,1500/c.width); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
            t=Image.new('L',(1540,c.height+16),255); t.paste(c,(0,16)); ImageDraw.Draw(t).text((2,0),a+' '+r['img'].split('-')[5],fill=90); H.append(t)
W=Image.new('L',(1540,sum(h.height for h in H)),255); y=0
for h in H: W.paste(h,(0,y)); y+=h.height
W.save(out,quality=85); print(W.size)
