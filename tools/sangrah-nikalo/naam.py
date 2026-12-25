import json,re,collections,unicodedata
NF=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFC',s or '').replace('“','"').replace('”','"').replace('‘',"'").replace('’',"'")).strip()
R='/home/claude/karni-chirja/';IND=0 if open('/home/claude/karni-chirja/data/kosh/charans-org.json').read(40).count('\n ')==0 else 1
K=json.load(open(R+'data/kosh/charans-org.json'));O=json.load(open('/home/claude/charans-zip/kaam/poora.json'))
U={d['मूल पन्ना'].rstrip('/'):d for d in O}
old=collections.Counter(r['p'] for r in K['rows'] if r['p']);OID={n:i+1 for i,(n,_) in enumerate(old.most_common())}
A={}
def al(c,*v):
    for x in v+(c,): A[NF(x)]=c
al('गिरधरदान रतनू “दासोड़ी”','गिरधारिय दान')
al('डॉ. नरपतदान आसिया “वैतालिक”','नरपतदान आसिया','डॉ. नरपत दान आसिया "वैतालिक"','नरपत दान आशिया "वैतालिक"')
al('डॉ. गजादान चारण “शक्तिसुत”','डॉ. गजादान चारण')
al('राजेन्द्रसिंह कविया (संतोषपुरा)','राजेन्द्रसिंह कविया','राजेन्द्रसिंह कविया संतोषपुरा सीकर','राजेंद्रसिंह कविया संतोषपुरा सीकर','राजेंन्द्रसिंह कविया (संतोषपुरा सीकर)','राजेन्द्रसिंह कविया (संतोषपुरा सीकर)')
al('वीरेन्द्र लखावत','विरेन्द्र');al('दुला भाया “काग”','કવિ દુલા ભાયા ‘કાગ’','પદ્મ શ્રી દુલા ભાયા કાગ','भगतबापु // लाभुभाई गढवी')
al('भंवरदान जी बीठू “मधुकर” (झणकली)','कवि स्व. भंवर दान जी, झणकली','स्व. भँवरदान जी वीठू “मधुकर” (झणकली)')
al('भंवरदान जी माड़वा “मधुकर”','कवि भंवरदान माडवा “मधुकर”','कवि भंवरदान गढवी “मधुकर”')
al('अज्ञात कवि','कवि अज्ञात');al('गिरधारीदान बारहठ (रामपुरिया)','गिरधारी दान बारहठ (रामपुरिया)','जी. डी. बारहठ(रामपुरिया)','जी.डी.बारहठ (रामपुरिया)','कवि जी. डी. रामपुरिया','जी.डी.रामपुरिया')
al('મયુર સિધ્ધપુરા (જામનગર)','મયુર. સિધ્ધપુરા-જામનગર','મયુર.સિધ્ધપુરા-જામનગર','મયુર.સિધ્ધપુરા - જામનગર','પ્રેષિત-સંકલનઃ મયુર. (સિધ્ધપુરા -જામનગર)')
al('કવિ દાદ','દાદ','કવિ: દાદ','દાદુદાન ગઢવી','दाद');al('कुंवर कैलाशदान उज्ज्वल (आई.ए.एस.)','स्व. श्री कैलाश दान उज्ज्वल (पूर्व आइ. ए. एस.)','श्री कैल़ाश दान उज्ज्वल आईएएस (रिटायर्ड)','Bhagwati Shri Karniji Maharaj')
al('डॉ. नरेन्द्र सिंह आढ़ा (झांकर)','डॉ.नरेन्द्र सिंह आढा (झांकर)','डॉ. नरेन्द्र सिंह आढ़ा');al('डॉ. चन्द्रप्रकाश देवल','चन्द्र प्रकाश देवल','चंद्रप्रकास देवल')
al('रेवतदान जी चारण “कल्पित”','कवि रेवतदान चारण');al('डॉ. रेवंतदान बारहठ','डॉ. रेवंत दान बारहट','डॉ. रेवंत दान बारहठ');al('विरधदान जी बारहठ (नाथूसर)','विरधदानजी बारठ','बिड़ददान जी बारहट (नाथूसर)')
al('जंवाहरजी किनिया (सुवाप)','जंवारजी किनिया','जंवाहरजी किनिया सुवाप');al('जगमाल सिंह “ज्वाला”',"सुरताणिया जगमालसिंह 'ज्वाला'");al('जनकवि ब्रजलाल जी कविया','वृजलाल जी कविया')
al('प्रवीण सागर','प्रबीन सागर से','प्रबीन सागर से सवैया','"प्रबीणसागर" से','प्रबीन सागर');al('अनोपजी बीठू','अनोपजी वीठू','कवि अनोप जी वीठू');al('कानदासजी मेहडु','કાનદાસ મેહડુ')
SAH={x['id']:x for x in json.load(open(R+'data/sangrah/kavi.json'))['कवि']}
KN={NF(n):x for x in SAH.values() for n in x.get('कोश',[])}
def pakka(n0):
    q=NF(n0);k=KN.get(q) or KN.get(NF(A.get(q,'')));return k['नाम'] if k else A.get(q,n0)
C=collections.Counter();B=collections.Counter()
for r in K['rows']:
    d=U.get(r['u'].rstrip('/'));z=(d or {}).get('कवि/लेखक','').strip();n0=z or r['p']
    if n0 in('टीम www.charans.org','देवल माता'): n0=''
    n=pakka(n0) if n0 else '';o0=r['p'];r['p']=n
    if o0 and pakka(o0)!=n and o0 not in('टीम www.charans.org','श्री करणी माता','देवल माता','महाराणा प्रताप') and any(len(w)>3 and NF(w)[:4] in NF(r['t']) for w in re.split(r'[ ().“”"]+',o0)): r['b']=pakka(o0);B[r['b']]+=1
    if n: C[n]+=1
ID={};used={}
for p,i in OID.items():  # पुराने नंबर: सबसे छोटा (सबसे ज़्यादा रचनाओं वाला) नंबर पक्के नाम को
    n=pakka(p)
    if (n in C or n in B) and n not in ID: ID[n]=i;used[i]=n
nx=300
for n,_ in C.most_common()+B.most_common():
    if n not in ID: ID[n]=nx;nx+=1
RED={i:ID.get(pakka(p)) for p,i in OID.items() if used.get(i)!=pakka(p) or pakka(p) not in ID}
if __name__=='__main__':
    K['तारीख़_नाम']='2026-12-25: कवि-नाम संग्रह से सुधारे, एक कवि के कई नाम मिलाए'
    json.dump(K,open(R+'data/kosh/charans-org.json','w',encoding='utf-8'),ensure_ascii=False,indent=IND)
    json.dump({'_':'v70: कवि-पेज के पक्के नंबर (/kosh/kavi/N/), ताकि पुराने लिंक न टूटें. "साहित्य": जिनका पेज /sahitya/<id>/ पर है. "मुड़े": पुराने नंबर → नया नंबर (null = सूची पर)','नंबर':ID,'साहित्य':{x['नाम']:i for i,x in SAH.items()},'मुड़े':RED},open(R+'data/kosh/kavi-id.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('बारे में',dict(B));print('कवि',len(C),'पुराने',len(OID),'मुड़े',RED);print('न मिले',[x['नाम'] for x in SAH.values() if x['नाम'] not in C]);print([p for p,i in OID.items() if RED.get(i,1) is None])
