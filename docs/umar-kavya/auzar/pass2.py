# दूसरी और तीसरी मशीनी पढ़त: हर पंक्ति का कटा चित्र, 3 गुना, शब्दकोश बंद
import sys,os,subprocess,glob,json
sys.path.insert(0,'/home/claude/kaam/v78/uk')
from milao2 import *
from PIL import Image,ImageOps
D='/tmp/claude-tool-results/ac53458b-19b9-5a9e-ac18-79a146e008be/'
W='/tmp/patti/'; os.makedirs(W,exist_ok=True)
R=rows()
part,parts=int(sys.argv[1]),int(sys.argv[2])
imgs=sorted({r['img'] for r in R})
mine=[x for i,x in enumerate(imgs) if i%parts==part]
for im in mine:
    o=B+'ocr/'+im+'.p2.json'
    if os.path.exists(o): continue
    I=Image.open(D+im+'.jpg').convert('L'); rs=[r for r in R if r['img']==im]
    out={}
    for tag,sc,bw in (('a',3,False),('b',2.4,True)):
        L=[]
        for r in rs:
            x0,y0,x1,y1=r['box']; h=y1-y0
            if h>90 or h<14: continue
            c=I.crop((max(0,x0-8),max(0,y0-5),min(I.width,x1+10),min(I.height,y1+6)))
            c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
            if bw: c=c.point(lambda v:255 if v>150 else 0)
            c=ImageOps.expand(c,18,255); p=f'{W}{im}_{tag}_{r["i"]}.png'; c.save(p); L.append((r['i'],p))
        lf=f'{W}{im}_{tag}.txt'; open(lf,'w').write('\n'.join(p for _,p in L)+'\n')
        t=subprocess.run(['tesseract',lf,'-','-l','hin','--psm','7','-c','load_system_dawg=0','-c','load_freq_dawg=0'],capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}).stdout
        T=t.split('\f')
        for (i,p),x in zip(L,T): out.setdefault(str(i),{})[tag]=' '.join(x.split()); os.remove(p)
        os.remove(lf)
    json.dump(out,open(o,'w'),ensure_ascii=False)
