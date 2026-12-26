# python3 badal.py <बाहर.jpg> "<चित्र के नाम का टुकड़ा>|x0|x1|<लेबल>|y0|y1" …
import sys,glob
from PIL import Image,ImageDraw,ImageFilter,ImageFont
D=glob.glob('/tmp/claude-tool-results/*/')[0]
R=[]
for a in sys.argv[2:]:
    k,x0,x1,l=a.split('|')[:4]; y=a.split('|')[4:]
    im=Image.open(glob.glob(D+f'*{k}*')[0]).convert('L')
    y0,y1=(int(y[0]),int(y[1])) if y else (0,im.height)
    c=im.crop((int(x0),y0,int(x1),y1)); s=230/c.height
    c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,160,2)); R.append((l,c))
rows=[];x=0;row=[]
for l,c in R:
    if x+c.width+16>1150 and row: rows.append(row);row=[];x=0
    row.append((l,c));x+=c.width+16
rows.append(row)
H=sum(max(c.height for _,c in r)+26 for r in rows); m=Image.new('L',(1160,H),255); d=ImageDraw.Draw(m); y=0
for r in rows:
    x=0
    for l,c in r: d.text((x+4,y+4),l,fill=0); m.paste(c,(x,y+22)); x+=c.width+16
    y+=max(c.height for _,c in r)+26
m.save(sys.argv[1],quality=85); print(m.size)
