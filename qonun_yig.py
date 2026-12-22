# lex.uz dan amaldagi kodeks va qonunlar matnini moddalarga ajratib, qonun/ papkasiga yozadi.
import json, os, re, sys, time, urllib.request, datetime
from lxml import html
D = {  # kod: (o'zbekcha id, ruscha id, qisqa nom uz, qisqa nom ru)
 'kon': ('-6445145','6445147','Konstitutsiya','Конституция'),
 'mjtk':('-97664','97661','MJtK','КоАО'),
 'jk':  ('-111453','111457','JK','УК'),
 'jpk': ('-111460','111463','JPK','УПК'),
 'fk1': ('-111189','111181','FK','ГК'),
 'fk2': ('-180552','180550','FK','ГК'),
 'fpk': ('-3517337','3517334','FPK','ГПК'),
 'ipk': ('-3523891','3523895','IPK','ЭПК'),
 'msk': ('-3527353','3527365','MSIYtK','КоАС'),
 'oila':('-104720','104723','Oila kodeksi','Семейный кодекс'),
 'mk':  ('-6257288','6257291','Mehnat kodeksi','Трудовой кодекс'),
 'ujk': ('-106136','106134','Uy-joy kodeksi','Жилищный кодекс'),
 'yer': ('-152653','','Yer kodeksi','Земельный кодекс'),
 'ist': ('-4704','','«Iste’molchilar huquqlari» qonuni','Закон о защите прав потребителей'),
 'yh':  ('-6764454','','«Yo‘l harakati to‘g‘risida» O‘RQ-900','Закон о дорожном движении ЗРУ-900'),
 'yhq': ('-5953883','','Yo‘l harakati qoidalari (VMQ-172)','Правила дорожного движения (ПКМ-172)'),
 'shdm':('-4396419','4396428','«Shaxsga doir ma’lumotlar» O‘RQ-547','Закон о персональных данных ЗРУ-547'),
 'xqz': ('-4494709','4494712','«Xotin-qizlarni zo‘ravonlikdan himoya qilish» O‘RQ-561','Закон о защите женщин от насилия ЗРУ-561'),
 'bola':('-7219502','7219505','«Bolalarni zo‘ravonlikdan himoya qilish» O‘RQ-996','Закон о защите детей от насилия ЗРУ-996'),
 'mur': ('-3336169','3336171','«Murojaatlar to‘g‘risida» O‘RQ-445','Закон об обращениях ЗРУ-445'),
 'boj': ('-4680944','4680955','«Davlat boji to‘g‘risida» O‘RQ-600','Закон о госпошлине ЗРУ-600'),
 'adv': ('-54503','58372','«Advokatura to‘g‘risida»gi Qonun','Закон об адвокатуре'),
}
def get(i):
    for k in range(4):
        try:
            r=urllib.request.Request('https://lex.uz/docs/'+i,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) NohaqTolama-qonun-bazasi','Accept-Language':'uz'})
            return urllib.request.urlopen(r,timeout=120).read().decode('utf-8','replace')
        except Exception as e:
            print('  qayta',i,e); time.sleep(5*(k+1))
    return ''
SUP=str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')
def txt(e):
    for s in e.iter('sup'):
        t=(s.text_content() or '').strip()
        if t.isdigit():
            for c in list(s): s.remove(c)
            s.text='\ue001'+t+'\ue002'
    return re.sub(r'\s+',' ',e.text_content().replace('\xa0',' ')).strip()
def show(t): return re.sub('\ue001(\\d+)\ue002',lambda m:m[1].translate(SUP),t)
def body(el):
    for d in el.iter('div'):
        i=d.get('id') or ''
        if re.fullmatch(r'-?\d+',i): return d,i
    return None,None
HEAD=re.compile('^(?:Статья\\s+)?(\\d+)(?:\ue001(\\d+)\ue002|[-–](\\d+)(?=[-–]?\\s*(?:modda|модда|\\.)))?\\s*(?:[-–]\\s*(?:modda|модда))?\\s*\\.?\\s*(.*)$',re.I)
SKIP=re.compile('COMMENT|CHANGES|INDEXES|BY_DEFAULT|PUBLICATION|SIGNATURE|FOOTNOTE|OFFICIAL')
def parse(h,mode):
    doc=html.fromstring(h); arts=[]; cur=None
    for el in doc.iter('div'):
        c=(el.get('class') or '').split(' ')[0]
        if not re.fullmatch(r'[A-Z_0-9]+',c or 'x') or SKIP.search(c): continue
        if any(SKIP.search((a.get('class') or '')) for a in el.iterancestors('div')): continue
        b,i=body(el)
        if b is None: continue
        if c=='CLAUSE_DEFAULT' and mode!='band':
            t=txt(b); m=HEAD.match(t)
            if m: cur={'n':m[1]+('-'+(m[2] or m[3]) if (m[2] or m[3]) else ''),'t':show(m[4]).strip(),'a':i,'x':[]}; arts.append(cur)
            else: cur=None
        elif c=='TEXT_HEADER_DEFAULT': 
            if mode!='band': cur=None
        elif c in('ACT_TEXT','TABLE_STD','ACT_ESSENTIAL_ELEMENTS'):
            t=txt(b)
            if not t: continue
            if mode=='band':
                m=re.match('^(\\d{1,3})(?:\ue001(\\d+)\ue002)?\\.\\s+(.{8,})$',t)
                if m: cur={'n':m[1]+('-'+m[2] if m[2] else ''),'t':show(m[3])[:90],'a':i,'x':[]}; arts.append(cur)
            if cur is not None: cur['x'].append(show(t))
    return arts
import shutil; shutil.rmtree('qonun',ignore_errors=True); os.makedirs('qonun'); open('.nojekyll','w').close(); man={}; today=datetime.date.today().isoformat(); bad=[]
for k,(uz,ru,nu,nr) in D.items():
    rec={'uz':nu,'ru':nr,'sana':today}
    for lg,i in(('uz',uz),('ru',ru)):
        if not i: continue
        h=get(i); time.sleep(1.5)
        old=bool(re.search(r'kuchini yo.qotgan&nbsp;|утратил[а]? силу&nbsp;',h))
        arts=parse(h,'band' if k=='yhq' else '') if h else []
        print(k,lg,i,len(h)//1000,'KB',len(arts),'modda','KUCHINI YOQOTGAN' if old else '')
        if len(arts)<15 or old: bad.append(k+':'+lg); continue
        p=f'qonun/{k}/{lg}'; os.makedirs(p,exist_ok=True); seen={}; idx=[]
        for a in arts:
            n=a['n']
            if k=='yhq' and (n in seen or a['n'] in ('1','2','3','4','5')): continue
            if n in seen: n=n+'_'+str(seen[a['n']]); 
            seen[a['n']]=seen.get(a['n'],1)+1
            x='\n'.join(a['x'])
            json.dump({'n':n,'t':a['t'],'a':a['a'],'x':x[:9000]},open(f'{p}/{n}.json','w'),ensure_ascii=False,separators=(',',':'))
            idx.append([n,a['t'][:140],a['a']])
        json.dump(idx,open(f'{p}/idx.json','w'),ensure_ascii=False,separators=(',',':'))
        rec[lg+'_id']=i; rec[lg+'_n']=len(idx)
    man[k]=rec
json.dump(man,open('qonun/man.json','w'),ensure_ascii=False,indent=1)
print('Xato:',bad); sys.exit(1 if len(bad)>6 else 0)
