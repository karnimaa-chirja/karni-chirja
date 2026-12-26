# पंक्तियों का क्रम पन्ने से मिलता है? (पन्ना, ऊपर से दूरी)
import json,pickle,sys
sys.path.insert(0,'/home/claude/kaam/v78/uk')
from milao2 import *
P=json.load(open(B+'panna.json')); R,A=pickle.load(open(B+'milan.pkl','rb'))
for f in A:
    prev=None; bad=[]
    for u in A[f]:
        if u['r'] is None: bad.append((u['n'],u['j'],'नहीं मिली',u['t'])); continue
        r=R[u['r']]; pg=P.get(r['img'].split('-')[5],0); pos=(pg,r['box'][1])
        if prev and (pos[0]<prev[0] or (pos[0]==prev[0] and pos[1]<prev[1]-12)) : bad.append((u['n'],u['j'],prev,pos,u['t'][:40]))
        prev=pos if pg else prev
    if bad: print('##',f); [print('  ',*x) for x in bad[:14]]
