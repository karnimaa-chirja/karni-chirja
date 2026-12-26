# पन्ने के चित्र से पंक्तियाँ और शब्दों की जगह (Tesseract), JSON में
import json,sys,subprocess,os
from PIL import Image
out={}
for n in sys.argv[1:]:
    im=Image.open(f'panna/n{n}.jpg').convert('L'); im=im.resize((im.width*2,im.height*2),Image.LANCZOS); im.save(f'/tmp/o{n}.png')
    r=subprocess.run(['tesseract',f'/tmp/o{n}.png','-','-l','hin','--psm','6','tsv'],capture_output=True,text=True).stdout.split('\n')[1:]
    L={}
    for x in r:
        a=x.split('\t')
        if len(a)<12 or a[0]!='5' or not a[11].strip(): continue
        k=(int(a[2]),int(a[3]),int(a[4])); L.setdefault(k,[]).append([int(a[6])//2,int(a[7])//2,int(a[8])//2,int(a[9])//2,a[11]])
    out[n]=[L[k] for k in sorted(L)]; os.remove(f'/tmp/o{n}.png')
    print(n,len(out[n]),end='  ')
old=json.load(open('ocr.json')) if os.path.exists('ocr.json') else {}
old.update(out); json.dump(old,open('ocr.json','w'),ensure_ascii=False)
