"""मूल पाठ से वह सब हटाना जो कवि का नहीं: भावार्थ, टिप्पणी, शब्दार्थ, प्रेषक/संकलन की पंक्ति. साथ में छंद के बीच आए शीर्षक अलग करना.
हटी हर पंक्ति छपती है, ताकि आँख से जाँची जा सके. shirshak.py के बाद चलाएँ."""
import json,re,glob,sys
R='/home/claude/karni-chirja/data/sangrah/rachna/'
NAHI=re.compile(r'^[(\s—–-]*(भावार्थ|टिप्पणी|शब्दार्थ|संकलन|सम्पादन|संपादन|संपादक|प्रेषक|प्रेषित|प्रकाशक|पुस्तक\s*:|साभार|सन्दर्भ|संदर्भ|टंकण|टाइप|प्रष्ट|पृष्ठ संख्या|आभार|सम्पूर्ण|साहित्य अकादमी|सौभाग्य सिंह|શ્રી બ્રહ્માનંદ સ્વામી)')
# किसी एक रचना की: (पंक्ति की शुरुआत)
KHAS={'indra-baisa-shikharini':['शब्दार्थः','क्रतध्वंसी–','त्रिदवेसां–','निर्वीजा–','बीजासुर अली','अलिक–','व्रस-धुजा—','प्रथुल–'],
 'salgirah-shatak':['कवि कविया हिंगऴाज रो जस','अबिढा लछणां','गाडण शम्भुदान','नमन है मां'],
 'chalkanechi-jogan':['इस रचना को'],'nagdaman':['भक्त कवि श्री सांयाजी','समंवाद(संवाद) काली','चवे दास दासांन “सांयो” चितारो','ॐ जय माताजी','नागदमण','चारण भक्त कवि सांयाजी','एक ऐसी घटना','एक समय शाम को'],'aashapura-mahima':['श्रीकृष्णचंद्र की कुळदेवी'],
 'pandav-yashendu-chandrika':['यदि कोई पूछे कि','जैसे छ: अक्षर की सूची','हे गोपीवल्लभ','सफेद, काला, पीला','सफेद, काला, लाल','इसमें एक वाक्य','बहुत सारे अर्थों','जिसमें पूछे गए','जहाँ थोड़ा दे कर','ऊंचा फेंकना','नाक-मुँह सिकोड़ना','उपर्युक्त दोनों दृष्टांत'],
 'raghuvar-jas-prakas':['दस मात्रा की पताका का दूसरा रूप'],'charan-kanya':['**1928'],'dungrechi-chhand':['**']}
SHREY={'jambhoji-chhappay':'पाठ ‘सिद्ध अलूनाथ कविया’ (सं. फतहसिंह मानव, साहित्य अकादमी) से, भेजने वाले उदाराम खिलेरी','karni-kavach':'संकलन: मोहन सिंह रतनू','somnath-stuti':'संकलन: महेंद्र सिंह नरावत, सरवड़ी',
 'avataran-pravada':'संकलन: राजेन्द्रसिंह कविया, संतोषपुरा','bhavani-namo':'भेजने वाले: राजेन्द्रसिंह कविया, संतोषपुरा','mehai-mahima':'भेजने वाले: राजेन्द्रसिंह कविया, संतोषपुरा','shabdalankar-savaiya':'भेजने वाले: नरपत आसिया “वैतालिक”',
 'hansavalo-geet':'टाइप: हरि गढवी, ववार (कच्छ)','chalkanechi-jogan':'भेजने वाले: नरपत आसिया “वैतालिक”. कुछ विद्वान इसे मावलजी वरसड़ा की रचना मानते हैं','vaman-avtar':'सौभाग्यसिंह शेखावत के संग्रह से, ‘वरदा’ पत्रिका में छपा',
 'shiv-stuti':'‘अवतार चरित्र’ से','gogade-rupak':'टाइप: डॉ. लक्ष्मणसिंह गोगादेव, गड़ा','chalkanechi-chandika':'भेजने वाले: नरहरदान जी बाटी','jagdamba-stavan':'भेजने वाले: गिरधरदान रतनू “दासोड़ी”, जसवंत नाथूभा जाडेजा के सौजन्य से'}
SHREY.update({x:'संचै और संपादन: गिरधरदान रतनू दासोड़ी (मेहा वीठू काव्य संचै, साहित्य अकादमी)' for x in('dungrechi-chhand','gorakhnath-chhand','khetarpal-chhand','rang-karnal')})
BICH=re.compile(r'^[।॥|]{1,2}\s*(?:दू[हू]ा|दूहौ|दूहो|दुहौ|दोहा|दोहो|सोरठा|सोरठो|सवैया|छप्पय|छंद[^।॥]{0,24}|छन्द[^।॥]{0,24}|कवित्त?|गाहा|कलश|भुजंगी|त्रिभंगी)\s*[।॥|]{1,2}$')
SIRF={'duv-sen-udaggan':['प्रायो ब्रजदेशीय प्राकृत मिश्रित भाषा'],'raghuvar-jas-prakas':['विरचिते कड़खौ','निरूपण वरणण नांम','।।समाप्त।।'],'pandav-yashendu-chandrika':['उद्योगपर्व','द्रोणपर्व','कर्णपर्व','स्त्रीपर्व','सौप्तिकपर्व']}
TARA=re.compile(r'\s*\*+\s*$')   # संपादक की पाद-टिप्पणी का निशान (टिप्पणी हम नहीं रखते)
def chalao(J):
    ht=[]
    for k in J['खंड']:
        o=[]
        for x in k['p']:
            if 's' in x:
                x['s']=TARA.sub('',x['s'])
                if any(x['s'].startswith(z) for z in KHAS.get(J['id'],[])): ht.append(x['s']); continue
                o.append(x); continue
            if 'l' not in x: o.append(x); continue
            cur=[]; n=x.get('n')
            for l in x['l']:
                l=TARA.sub('',l); t=l.strip()
                if not t: ht.append('*'); continue
                if NAHI.match(t) or any(t.startswith(z) for z in KHAS.get(J['id'],[])): ht.append(l); continue
                if BICH.match(t) or any(t.startswith(z) for z in SIRF.get(J['id'],[])):
                    if cur: o.append({'l':cur}); cur=[]
                    o.append({'s':l}); continue
                cur.append(l)
            if cur: o.append({**({'n':n} if n else {}),'l':cur})
        k['p']=o
    if J['id'] in SHREY: J['श्रेय']=SHREY[J['id']]
    J['पंक्तियाँ']=sum(len(x['l']) for k in J['खंड'] for x in k['p'] if 'l' in x); J['छंद']=sum('l' in x for k in J['खंड'] for x in k['p'])
    return ht
if __name__=='__main__':
    for f in sorted(glob.glob(R+'*/*.json')):
        t0=open(f,encoding='utf-8').read(); J=json.loads(t0); h=chalao(J)
        if J['id']=='supankhro':
            P=J['खंड'][0]['p']
            for i,x in enumerate(P):
                if x.get('s','').startswith('पदां कंज'): P[i+1]['l']=[x['s']]+P[i+1]['l']; P.pop(i); break
            J['पंक्तियाँ']=sum(len(x['l']) for x in P if 'l' in x)
        t1=json.dumps(J,ensure_ascii=False,separators=(',',':'))
        if h: print(J['id'],J['छंद']); [print('    −',l[:110]) for l in h]
        if t1!=t0 and '-n' not in sys.argv: open(f,'w',encoding='utf-8').write(t1)
