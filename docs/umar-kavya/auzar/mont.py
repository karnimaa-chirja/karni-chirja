# python3 mont.py out.png key:x0,y0,x1,y1[:scale] ...  (key = चित्र के नाम का 6 अक्षर वाला टुकड़ा)
import sys,glob
from PIL import Image,ImageDraw
D=glob.glob('/tmp/claude-tool-results/*/')[0]
R=[]
for a in sys.argv[2:]:
    p=a.split(':'); im=Image.open(glob.glob(D+'*-'+p[0]+'-*')[0]).convert('L')
    if len(p)>1 and p[1]: im=im.crop(tuple(int(z) for z in p[1].split(',')))
    s=float(p[2]) if len(p)>2 else 2
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); R.append((p[0],im))
W=max(i.width for _,i in R)+4; H=sum(i.height+16 for _,i in R)
O=Image.new('L',(W,H),210); d=ImageDraw.Draw(O); y=0
for k,i in R: d.text((2,y+2),k,fill=0); O.paste(i,(0,y+14)); y+=i.height+16
O.save(sys.argv[1]); print(O.size)
