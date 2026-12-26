"""चुनी हुई पुरानी रचनाएँ → repo/data/sangrah/rachna/<कवि>/<रचना>.json (सिर्फ़ कवि का मूल पाठ)"""
import sys,json,re,os,hashlib;sys.path.insert(0,'kaam');from mool import *
R='/home/claude/karni-chirja/data/sangrah/rachna';os.makedirs(R,exist_ok=True)
A='ank';S='sada'
# (कवि, id, शीर्षक, छोटी पंक्ति, विधा, माँ, विषय, [(पोस्ट, भाग-नाम, तरीका, विकल्प)])
W=[
('isardas-ji','hala-jhala','हालाँ झालाँ रा कुँडळिया','ध्रोळ के जसाजी और हलवद के रायसिंह का युद्ध · 50 कुंडळिया','कुंडळिया',[],['veer-ras'],[(181,'',A,{})]),
('isardas-ji','aashapura-mahima','आशापुरा देवी महिमा','श्रीकृष्ण की कुळदेवी की स्तुति','छंद',['mataji'],['shakti-stuti'],[(1447,'',S,{})]),
('isardas-ji','hansavalo-geet','गीत हंसावळो','महात्मा ईसरदास जी रो कह्यो','गीत',[],['bhakti'],[(1449,'',S,{})]),
('prithviraj-rathore','veli','वेलि क्रिसन रुकमणी री','श्रीकृष्ण-रुक्मिणी का विवाह · 305 वेलियो छंद','वेलि',[],['krishna'],[(175,'',A,{'drop':[r'^भावार्थ'],'bhag':[(1,'रुक्मिणी का रूप और श्रीकृष्ण को संदेश'),(67,'श्रीकृष्ण का कुन्दनपुर आना'),(117,'युद्ध'),(158,'मिलन'),(187,'छह ऋतुओं का वर्णन'),(269,'वंश, वेलि की महिमा और रचना-काल')]})]),
('dursa-adha','virud-chhihattari','विरुद छिहत्तरी','महाराणा प्रताप के सोरठे · परंपरा से दुरसा जी के नाम पर प्रसिद्ध','सोरठा',[],['maharana-pratap'],[(1389,'',A,{'lo':61})]),
('alunath-kaviya','jambhoji-chhappay','गुरु जांभोजी रा छप्पय','','छप्पय',[],['jambhoji'],[(512,'',A,{'lo':9})]),
('sanyaji-jhula','nagdaman','नागदमण','बाल कृष्ण और कालिय नाग','खंड-काव्य',[],['krishna'],[(184,'',S,{})]),
('narharidas-barhath','dhruv-stuti','ध्रुव स्तुति','‘अवतार चरित्र’ ग्रंथ से','स्तुति',[],['bhakti'],[(1451,'',S,{})]),
('narharidas-barhath','shiv-stuti','शिव स्तुति','','स्तुति',[],['shiv'],[(1452,'',S,{})]),
('mehaji-vithu','rang-karnal','जयो रंग करन्नल मात रमै','करणी माँ का रास','छंद',['karni'],['raas','shakti-stuti'],[(1504,'',S,{})]),
('mehaji-vithu','dungrechi-chhand','श्री डूंगरेचियां रौ छंद','आवड़ माँ और उनकी बहनों की स्तुति','छंद',['aavad'],['shakti-stuti'],[(369,'',S,{})]),
('mehaji-vithu','gorakhnath-chhand','गोरखनाथजी रा छंद','','छंद',[],['nath'],[(367,'',S,{})]),
('mehaji-vithu','khetarpal-chhand','छंद खेतरपाळजी रौ','','छंद',[],['bhairav'],[(1552,'',S,{})]),
('aasaji-rohadiya','lakhman-chhand','लखमणजी रा छंद','मूल पोथी में अधूरा मिला','छंद',[],['ram'],[(368,'',S,{})]),
('nandan-barhath','vaman-avtar','गीत वांमणावतार रौ','','गीत',[],['bhakti'],[(454,'',S,{})]),
('chauth-vithu','deshanrai-geet','देशाणराय रो गीत','','गीत',['karni'],['shakti-stuti'],[(450,'',S,{})]),
('kalyandas-gadan','sanga-maina','गीत सांगा मैणा रो','','गीत',[],['veer-ras'],[(776,'',A,{})]),
('tejsi-khidiya','durgadas-geet','दुर्गादास राठौड़ रो गीत','','गीत',[],['durgadas'],[(459,'',S,{})]),
('himmata-dholi','mukanddas-geet','मुकंददास दधवाड़िया री वीरता रो गीत','अहमदाबाद का युद्ध, वि.सं. 1787','गीत',[],['charan-veer'],[(345,'',S,{})]),
('karnidan-kaviya','shahpura-geet','शाहपुरा रै राजा उम्मेदसिंह नै कह्यो गीत','','गीत',[],['nirbhik-kavi'],[(420,'',S,{})]),
('pahadkhan-adha','gogade-rupak','रूपग गोगादेजी रो','','रूपक',[],['gogaji'],[(502,'',S,{})]),
('hamirdan-ratnu','chalkanechi-chamunda','चाळकनेची चामुंडा','','छंद',['chalkanechi'],['shakti-stuti'],[(549,'',S,{})]),
('hamirdan-ratnu','dev-datar-stuti','देवां दातारां जूझारां री स्तुति','धूप-दीप करते समय बोलने की स्तुति','छंद',['mataji'],['charan-veer'],[(438,'',S,{})]),
('hukmichand-khidiya','karni-geet','करणीजी रो गीत','गीत सपाखरो','गीत',['karni'],['shakti-stuti'],[(428,'',S,{})]),
('opa-adha','ghoda-olbho','गीत घोड़ा रै ओळभा रौ','धुर पैंड़ न हालै माथौ धूंणे','गीत',[],['hasya'],[(453,'',A,{})]),
('brahmdas-vithu','bhagatmal-tribhangi','भगतमाळ — छंद त्रिभंगी','','छंद',[],['bhakti'],[(358,'',S,{})]),
('brahmdas-vithu','bhagatmal-ilol','भगतमाळ — गीत चित्त इलोळ','','गीत',[],['bhakti'],[(451,'',S,{})]),
('kriparam-khidiya','rajiya-ra-duha','राजिया रा दूहा','नीति के सबसे प्रसिद्ध सोरठे','सोरठा',[],['niti'],[(186,'',S,{'cut':r'^अर्थात'})]),
('kriparam-khidiya','chalkanechi-raas','चाळकनेची रास रमण रा छप्पय','','छप्पय',['chalkanechi'],['raas'],[(499,'',S,{})]),
('bankidas-asiya','karni-kavach','श्री करणी रक्षा कवच','','कवच',['karni'],['shakti-stuti','raksha-kavach'],[(380,'',S,{})]),
('bankidas-asiya','karni-chhappay','करणी माता रा छप्पय','','छप्पय',['karni'],['shakti-stuti'],[(1410,'',S,{})]),
('bankidas-asiya','pabuji-geet','गीत पाबूजी राठौड़ रो','','गीत',[],['pabuji'],[(1411,'',S,{})]),
('brahmanand-swami','rasashtak-renki','रासाष्टक — छंद रेणकी','','छंद',[],['krishna','raas'],[(1494,'',S,{})]),
('brahmanand-swami','rasashtak-charchari','रासाष्टक — छंद चर्चरी','','छंद',[],['krishna','raas'],[(1493,'',S,{})]),
('brahmanand-swami','rang-bhar-sundar','रंगभर सुंदर श्याम रमै','','छंद',[],['krishna','raas'],[(1486,'',S,{})]),
('brahmanand-swami','dashavtar-stuti','दशावतार स्तुति','','स्तुति',[],['bhakti'],[(1495,'',S,{})]),
('brahmanand-swami','narnarayan-stuti','नरनारायण देव स्तुति','','स्तुति',[],['bhakti'],[(1491,'',S,{})]),
('brahmanand-swami','ghanshyam-ashtak','ध्यान चिंतामणि घनश्यामाष्टक','','अष्टक',[],['bhakti'],[(1492,'',S,{})]),
('brahmanand-swami','hari-kavyashtak','श्री हरि काव्याष्टक','','अष्टक',[],['bhakti'],[(1496,'',S,{})]),
('brahmanand-swami','sadguru-banda','सदगुरू का बंदा ब्रह्मानंदा','','छंद',[],['bhakti'],[(1497,'',S,{})]),
('brahmanand-swami','radha-raman-stuti','राधा रमण देव स्तुति','','स्तुति',[],['krishna'],[(1499,'',S,{})]),
('brahmanand-swami','siddheshwar-stuti','श्री सिद्धेश्वर महादेव स्तुति','','स्तुति',[],['shiv'],[(1501,'',S,{})]),
('brahmanand-swami','maya-panchak','माया पंचक','','पद',[],['niti'],[(1490,'',S,{})]),
('brahmanand-swami','kafi','काफी — संत-संगत के पद','','पद',[],['bhakti'],[(1500,'',S,{'keep':[r'.'],'drop':[r'^\s*\d+\s*$']})]),
('brahmanand-swami','shabdalankar-savaiya','शब्दालंकार सवैया','','सवैया',[],['krishna'],[(1487,'',S,{})]),
('brahmanand-swami','aajni-ghadi','આજની ઘડી રે ધન્ય','गुजराती पद · राग खमाच','पद',[],['bhakti'],[(1485,'',S,{})]),
('brahmanand-swami','natwar-nedo','લાગો મને નટવરથી નેડો','गुजराती पद','पद',[],['krishna'],[(1488,'',S,{})]),
('mahadan-mehdu','chalkanechi-jogan','जोगण चाळकनेच जयो','','छंद',['chalkanechi'],['shakti-stuti'],[(337,'',S,{})]),
('mahadan-mehdu','ghodi-geet','गीत घोड़ी री तारीफ रो','महाराणा भीमसिंह की दी हुई घोड़ी','गीत',[],['paryavaran'],[(448,'',S,{})]),
('kisnaji-adha','raghuvar-jas-prakas','रघुवरजसप्रकास','राजस्थानी छंदशास्त्र · हर छंद का उदाहरण राम-भक्ति में','ग्रंथ',[],['chhand-shastra','ram'],
 [(253,'मंगलाचरण और गण-विचार','rjp',{}),(254,'मात्रा और वर्ण प्रस्तार','rjp',{}),(255,'मात्रा छंद','rjp',{}),(256,'दूहा और गाथा प्रकरण','rjp',{}),(257,'मात्रा छंद और दंडक','rjp',{}),(258,'वर्ण छंद','rjp',{}),(259,'गीत प्रकरण: उक्ति, जथा, दोस','rjp',{}),(260,'गीत प्रकरण 2','rjp',{}),(261,'गीत प्रकरण 3','rjp',{}),(262,'गीत प्रकरण 4','rjp',{}),(263,'गीत प्रकरण 5 और ग्रंथ-समाप्ति','rjp',{})]),
('swarupdas-swami','pandav-yashendu-chandrika','पांडव यशेन्दु चन्द्रिका','पूरी महाभारत कथा 16 मयूखों में','महाकाव्य',[],['mahabharat','chhand-shastra'],
 [(209+k,t,'ankh',{}) for k,t in enumerate(['प्रथम मयूख: मंगलाचरण, पर्व-सूची','द्वितीय मयूख: छंद प्रकरण','तृतीय मयूख: अलंकार','चतुर्थ मयूख: आदि पर्व','पंचम मयूख: सभा पर्व','षष्टम मयूख: वन पर्व','सप्तम मयूख: विराट पर्व','अष्टम मयूख: उद्योग पर्व','नवम मयूख: दूत श्रीकृष्ण','दशम मयूख: भीष्म पर्व','एकादश मयूख: द्रोण पर्व','द्वादश मयूख: जयद्रथ वध','त्रयोदश मयूख: कर्ण पर्व','चतुर्दश मयूख: कर्ण-अर्जुन युद्ध','पंचदश मयूख: शल्य पर्व','षोडश मयूख: शांति और अंत'])]),
('suryamal-mishran','aauwa-satyagrah','आउवा सत्याग्रह','‘वंश भास्कर’ से','प्रसंग',[],['aauwa-dharna'],[(1471,'',S,{})]),
('suryamal-mishran','duv-sen-udaggan','दुव सेन उदग्गन','‘वंश भास्कर’ से · बूंदी का युद्ध','छंद',[],['veer-ras'],[(1473,'',A,{})]),
('suryamal-mishran','trikutbandh-geet','त्रिकूटबंध गीत','‘वंश भास्कर’ से','गीत',[],['veer-ras'],[(1469,'',S,{'drop':[r'^बूंदी के चहुवान राजा']})]),
('suryamal-mishran','bhramravali','भ्रमरावली','‘वंश भास्कर’ से · मावंडा का युद्ध','छंद',[],['veer-ras'],[(1470,'',S,{})]),
('suryamal-mishran','ganga-stuti','माँ गंगा की स्तुति','‘वंश भास्कर’ से · संस्कृत में','स्तुति',[],['bhakti'],[(1462,'',A,{})]),
('suryamal-mishran','mahadev-stuti','महादेव स्तुति','‘वंश भास्कर’ से','स्तुति',[],['shiv'],[(1474,'',S,{})]),
('suryamal-mishran','shikh-nakh','शिख-नख वर्णन','‘राम रंजाट’ से · दस साल की उम्र की रचना','छंद',[],['shringar'],[(1465,'',S,{})]),
('suryamal-mishran','balwant-kavitt','कवित्त — रतलाम के बलवंतसिंह','','कवित्त',[],['niti'],[(1467,'',S,{})]),
('ramnath-kaviya','draupadi-vinay','द्रौपदी विनय (करुण बहत्तरी)','चीरहरण के समय द्रौपदी की पुकार','सोरठा',[],['mahabharat','nari'],[(185,'','uddh2',{})]),
('ramnath-kaviya','beeshath-sortha','बीसहथ रा सोरठा','','सोरठा',['karni'],['shakti-stuti'],[(534,'',S,{})]),
('ramnath-kaviya','suryamal-marsiya','सूर्यमल्लजी मीसण रा मरसिया','','मरसिया',[],['marsiya'],[(1472,'',S,{})]),
('kandas-mehdu','birwadi-chhand','बिरवड़ीजी रा छंद','','छंद',['mataji'],['shakti-stuti'],[(301,'',S,{})]),
('kandas-mehdu','hanuman-vandana','हनुमान वंदना','','स्तुति',[],['hanuman'],[(322,'',S,{})]),
('gangaram-bogsa','karniji-chhand','करणीजी रा छंद','','छंद',['karni'],['shakti-stuti'],[(474,'',S,{'drop':[r'^छंद करनीजी रा-गंगारामजी']})]),
('gangaram-bogsa','khoobad-stuti','खूबड़जी री स्तुति','','स्तुति',['mataji'],['shakti-stuti'],[(807,'',S,{'drop':[r'^“श्री खूबड़जी']})]),
('gangaram-bogsa','somnath-stuti','सोमनाथ महादेव स्तुति','','स्तुति',[],['shiv'],[(315,'',S,{})]),
('nathuram-lalas','shainal-geet','आई शैणल मां रो गीत','','गीत',['saini'],['shakti-stuti'],[(442,'',S,{})]),
('chainji-sandu','supankhro','माताजी रो गीत सुपंखरो','','गीत',['mataji'],['shakti-stuti'],[(418,'',S,{})]),
('bagsiram-ratnu','kushal-ratnu-geet','गीत कुशळजी रतनू री वीरता रो','','गीत',[],['charan-veer'],[(458,'',S,{})]),
('modji-asiya','jehal-sujas-jadav','जेखल सुजस जड़ाव','','दूहा',[],['veer-ras'],[(527,'',S,{})]),
('saman-bai','ish-mahima','ईश-महिमा सवैया','','सवैया',[],['bhakti'],[(1459,'',S,{})]),
('saman-bai','gajendra-moksha','गजेन्द्र मोक्ष रा सवैया','','सवैया',[],['bhakti'],[(1457,'',S,{})]),
('saman-bai','ghanshyam-mile','घनश्याम मिले तो बताओ हमें','','सवैया',[],['krishna'],[(1460,'',S,{})]),
('saman-bai','bhakt-rakshak-savaiya','भक्त-रक्षक भगवान रा सवैया','','सवैया',[],['bhakti'],[(1458,'',S,{})]),
('saman-bai','bhagwat-mahima','श्रीमद्भागवत महिमा','','सवैया',[],['bhakti'],[(1455,'',S,{})]),
('saman-bai','banasa-madeel','बनासा री मदील मिजाज करे छै','विवाह-गीत','गीत',[],['tyohar'],[(1454,'',S,{})]),
('saman-bai','banasa-bachheri','बनासा री बछेरी सतेज घणेरी','विवाह-गीत','गीत',[],['tyohar'],[(1456,'',S,{})]),
('umardan-lalas','bhajan-mahima','भजन महिमा','','छंद',[],['bhakti'],[(1414,'',S,{})]),
('umardan-lalas','hanuman-ashtak','हनुमान अष्टक','','अष्टक',[],['hanuman'],[(1415,'',S,{})]),
('umardan-lalas','kothari-geet','गीत कोठारियां री अनीति रौ','','गीत',[],['nirbhik-kavi'],[(29,'',S,{})]),
('ganeshpuri-swami','suryamal-stuti','सूर्यमल्ल स्तुति','‘वीर विनोद’ का मंगलाचरण','कवित्त',[],['guru'],[(153,'',S,{})]),
('vajmal-mehdu','chalkanechi-chandika','नमो चंडिका रूप चाळक्कनेची','','छंद',['chalkanechi'],['shakti-stuti'],[(306,'',S,{})]),
('vajmal-mehdu','jagdamba-stavan','जगदंबा स्तवन','','गीत',['mataji'],['shakti-stuti'],[(460,'',S,{})]),
('hinglajdan-kaviya','mehai-mahima','मेहाई-महिमा','माँ करणी की लीलाएँ','ग्रंथ',['karni'],['shakti-stuti','itihas'],[(182,'',S,{})]),
('hinglajdan-kaviya','salgirah-shatak','सालगिरह शतक','खुड़द में करणी माँ का जन्मोत्सव · 100 छंद','शतक',['karni','indra-baisa'],['shakti-stuti'],[(183,'','sal',{})]),
('hinglajdan-kaviya','durga-bahattari','श्री दुर्गा-बहत्तरी','हिंगलाज माँ की यात्रा और स्तुति','छंद',['hinglaj'],['shakti-stuti',],[(180,'',S,{})]),
('hinglajdan-kaviya','mrigaya-mrigendra','मृगया-मृगेन्द्र','कुंवर शेरसिंह और सिंह का युद्ध · 201 छंद','खंड-काव्य',[],['veer-ras'],[(176,'',A,{'lo':96,'hi':308})]),
('hinglajdan-kaviya','avataran-pravada','अवतरण अर प्रवाड़ां रो गीत','','गीत',['karni','indra-baisa'],['shakti-stuti'],[(1481,'',S,{})]),
('hinglajdan-kaviya','bhavani-namo','भवानी नमो','','छंद',['mataji'],['shakti-stuti'],[(1482,'',S,{})]),
('hinglajdan-kaviya','indra-baisa-shikharini','इंद्र बाईसा रो शिखरणी छंद','','छंद',['indra-baisa'],['shakti-stuti'],[(1483,'',S,{})]),
('hinglajdan-kaviya','bhurji-balji-kavitt','भूरजी-बलजी रा कवित्त','','कवित्त',[],['veer-ras'],[(1480,'',A,{'drop':[r'^भावार्थ']})]),
('hinglajdan-kaviya','bhurji-balji-geet','भूरजी-बलजी रो गीत','गीत बड़ो साणोर','गीत',[],['veer-ras'],[(1477,'',S,{})]),
('kesari-singh-ji','chetavani-ra-chungatya','चेतावणी रा चूंगट्या','महाराणा फतहसिंह को लिखे 13 सोरठे, 1903','सोरठा',[],['krantikari','maharana-pratap'],[(1390,'','uddh2',{'lo':34,'hi':47})]),
('kesari-singh-ji','mahabharat-niti-path','महाभारत का प्राकृतिक नीति-पाठ','घनाक्षरी, 1931','कवित्त',[],['krantikari','mahabharat'],[(1390,'',S,{'lo':52,'hi':54})]),
('kishorsingh-barhaspatya','ashtapadi','श्री करणी अष्टपदी','','अष्टपदी',['karni'],['shakti-stuti'],[(431,'',S,{})]),
('pingalshi-narela','barahmasa','बारहमासा','छंद त्रिभंगी','छंद',[],['ritu'],[(488,'',S,{})]),
('pravin-sagar','sharda-stuti','शारदा स्तुति','','स्तुति',['mataji'],['saraswati'],[(325,'',S,{})]),
('pravin-sagar','kali-stavan','काली स्तवन','','स्तुति',['mataji'],['shakti-stuti'],[(483,'',S,{})]),
('pravin-sagar','shiv-vandana','शिव वंदना','','स्तुति',[],['shiv'],[(484,'',S,{})]),
('pravin-sagar','jharokhe-drag','झरोंखे दृग लायके','मनहरण कवित्त','कवित्त',[],['shringar'],[(401,'',S,{})]),
('meghani-zaverchand','charan-kanya','ચારણ-કન્યા','सिंह को ललकारने वाली चौदह साल की चारण बेटी · गुजराती','कविता',[],['nari','charan-veer'],[(1435,'',S,{'keep':[r'.'],'drop':[r'ઓડિયો',r'ઝવેરચંદ',r'^\[',r'^https?:']})]),
]
def sal(i):
    P=D[i]['p'];G=[];n=None;band=True
    for s,t in P[117:]:
        if s.startswith('Head'):
            m=re.match(r'^\[([०-९]+)\]$',t.strip());n=m.group(1) if m else None;band=not m;continue
        if s!='Kavya' : 
            if t.strip(): band=True
            continue
        if band or not n: continue
        L=[saaf(l) for l in t.split('\n') if saaf(l)]
        G.append((n,L))
    out=[];
    for n,L in G:
        while L and sirsh(L[0]): out.append({'s':L.pop(0)})
        if out and out[-1].get('n')==n: out[-1]['l']+=L
        else: out.append({'n':n,'l':L})
    return out
if __name__=='__main__':
    tot=[0,0,0];bad=0;rep=[];ALLC={}
    for kr_,(kv,rid,sh,up,vi,maa,vsh,parts) in enumerate(W,1):
        kh=[];src=[];pr=set();n=0;ch=0
        for i,nm,m,op in parts:
            op=dict(op);bh=op.pop('bhag',None)
            if m=='sal': o=sal(i);C=[]
            else: G,C=nikal(i,m,**op);o=chhand(G)
            if m!='sal': bad+=milao(i,o)
            d=D[i];src.append([d['मूल पन्ना'],d['शीर्षक']])
            for s,t in d['p']:
                for x in re.findall(r'(?:प्रेषित|प्रेषक|टंकण|टाइप|संकलन)\s*[:–—-]+\s*(?:कवि\s+)?([^\n()〈〉“"]{4,60})',t): pr.add(re.sub(r'\s+',' ',x).strip(' ,।-–'))
            ln=sum(len(x.get('l',[])) for x in o);n+=ln;ch+=sum('l' in x for x in o)
            if bh:
                T_=str.maketrans('०१२३४५६७८९','0123456789');cur=[];bi=0;wait=[]
                for x in o:
                    if 'n' in x and bi+1<len(bh) and int(x['n'].translate(T_))>=bh[bi+1][0]:
                        kh.append({'t':bh[bi][1],'p':cur});cur=[];bi+=1
                    cur.append(x)
                kh.append({'t':bh[bi][1],'p':cur})
            else: kh.append({**({'t':nm} if nm else {}),'p':o})
            sus=[l for x in o for l in x.get('l',[]) if aaj(l)>=.4 and m!='rjp']
            ALLC.setdefault((i,rid),[]).extend(C if m!='rjp' else []);rep.append((i,rid,ln,sum('n' in x for x in o),kram(o)[:5],[s[:60] for s in sus[:3]],[c[:60] for c in C if not c.startswith('शीर्षक')][:3] if m!='rjp' else len(C)))
        J={'id':rid,'क्रम':kr_,'कवि':kv,'शीर्षक':sh,**({'उपशीर्षक':up} if up else {}),'विधा':vi,'माँ':maa,'विषय':vsh,'पंक्तियाँ':n,'छंद':ch,'स्रोत':src,**({'भेजा':sorted(pr)} if pr else {}),'खंड':kh}
        os.makedirs(f'{R}/{kv}',exist_ok=True);json.dump(J,open(f'{R}/{kv}/{rid}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
        tot[0]+=1;tot[1]+=n;tot[2]+=ch
    print('रचनाएँ',tot[0],'पंक्तियाँ',tot[1],'छंद',tot[2],'अक्षर न मिले',bad,'कवि',len({w[0] for w in W}))
    json.dump(rep,open('kaam/rep.json','w'),ensure_ascii=False)
    for r in rep: 
        if r[4] or r[5] or (r[6] and not isinstance(r[6],int)) or r[2]<8: print(r)
    print('--- छोड़ी गई पंक्तियाँ (हर एक देखनी है)')
    for k,v in ALLC.items():
        v=[x for x in v if not x.startswith('शीर्षक')]
        if v: print(k,len(v),v[:14])
