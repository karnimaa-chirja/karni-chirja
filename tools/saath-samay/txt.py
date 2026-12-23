import json,sys
sys.path.insert(0,'/tmp/asr')
from cls import *
d=json.load(open('/home/claude/kc/data/sahitya/isardas-ji/deviyaan/deviyaan.json'));L=[];n=0
for k in d['खंड']:
    for x in k['सामग्री']:
        ls=x.get('मूल_पाठ')
        if ls: n+=1
        for j,l in enumerate(ls or x.get('पाठ',[]),1):
            t=''.join(r['t'] for r in l) if isinstance(l,list) else l['t']
            L.append((n if ls else 0,j,k['शीर्षक'],x['प्रकार'],t))
if __name__=='__main__':
    for x in L: print(x)
