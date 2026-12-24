"""Checker for units 5+: forms are generated per unit, so a form used before its grammar is taught is reported.
usage: python -X utf8 check_units.py"""
import re,unicodedata as U,sys,glob,collections
from build import ed,root
strip=lambda s:U.normalize('NFC',''.join(c for c in U.normalize('NFD',s) if c not in '\u0300\u0301\u0303'))
W=r'[^\W\d_]+'
G1='labas/laba rytas diena vakaras sveikas/sveika/sveiki iki viso/gero labanakt ačiū prašom atsiprašau taip ne gerai labai kaip sekasi kas/ką čia ir o nulis vienas/viena du trys keturi penki šeši septyni aštuoni devyni dešimt raidė žodis vardas kava arbata pienas duona upė eta'.split()
names='marta ona jonas lukas tomas emma oksana rytis eglė paulius petraitis petraitienė'.split()
order=['u01','u02','u03','u04','cp1','u05','u06','u07','u08','cp2','u09','u10','u11','u12','cp3','u13','u14','u15','u16','cp4','u17','u18','u19','u20','cp5']
soft=lambda st:st[:-1]+{'t':'č','d':'dž'}.get(st[-1],st[-1])
def case(w,ends):   # ends for -as -jas/-ius -is/-ys -us -a -ė; '+' softens t, d
    k=1 if w.endswith(('jas','ius')) else 0 if w.endswith('as') else 2 if w.endswith(('is','ys')) else 3 if w.endswith('us') else 4 if w.endswith('a') else 5 if w.endswith('ė') else None
    if k is None:return set()
    st=w[:-3] if w.endswith('ius') else w[:-1] if k>3 else w[:-2]
    return {st+e if e[0]!='+' else soft(st)+e[1:] for e in ends[k].split()}
def plur(w):   # plural-only nouns, listed in the plural
    return w[:-3]+'is' if w.endswith('iai') else w[:-2]+'as' if w.endswith('ai') else w[:-2]+'a' if w.endswith('os') else w[:-2]+'ė' if w.endswith('ės') else ''
def noun(w,n):   # n = unit number: which endings are already taught
    r={w}
    if n>=17:r|=case(w,['ui','ui iui','+iui','ui','ai','ei'])
    for x in {w,plur(w)}-{''}:
        if n>=18:r|=case(x,['uose','uose iuose','+iuose','uose','ose','ėse'])
        if n>=20:r|=case(x,['ais','ais iais','+iais','umis','omis','ėmis'])
    def add(st,sg,pl):
        r.update(st+x for x in sg)
        if n>=7:r.add(st+pl[0]) if not pl[0].startswith('+') else r.add(soft(st)+pl[0][1:])
        if n>=8:r.add(st+pl[1]) if not pl[1].startswith('+') else r.add(soft(st)+pl[1][1:])
    A=n>=5
    if n>=9:   # genitive plural
        if w.endswith('jas'):r.add(w[:-2]+'ų')
        elif w.endswith(('ius','ias')):r.add(w[:-2]+'ų')
        elif w.endswith(('is','ys')):r.add(soft(w[:-2])+'ių')
        elif w.endswith(('as','us')):r.add(w[:-2]+'ų')
        elif w.endswith('a'):r.add(w[:-1]+'ų')
        elif w.endswith('ė'):r.add(soft(w[:-1])+'ių')
    if n>=10:   # instrumental singular
        if w.endswith('us'):r.add(w[:-1]+'mi')
        elif w.endswith('as'):r.add(w[:-2]+'u')
        elif w.endswith(('is','ys')):r.add(soft(w[:-2])+'iu')
        elif w.endswith('ė'):r.add(w[:-1]+'e')
    if w.endswith('ius'):add(w[:-3],['iuje','iaus','iau']+['ių']*A,('iai','ius'))
    elif w.endswith('jas'):add(w[:-2],['e','o','au']+['ą']*A,('ai','us'))
    elif w.endswith('us'):add(w[:-2],['uje','aus','au']+['ų']*A,('ūs','us'))
    elif w.endswith('as'):add(w[:-2],['e','o','ai']+['ą']*A,('ai','us'))
    elif w.endswith(('is','ys')):
        st=w[:-2];add(st,['yje','i','y']+['į']*A,('+iai','+ius'));r.add(soft(st)+'io')
    elif w.endswith('a'):add(w[:-1],['oje','os']+['ą']*A,('os','as'))
    elif w.endswith('ė'):add(w[:-1],['ėje','ės','e']+['ę']*A,('ės','es'))
    return r
def comp(m):   # -esnis, -iausias, nominative
    st='did' if m=='didelis' else m[:-3] if m.endswith('ias') else m[:-2]
    return{st+x for x in('esnis','esnė','esni','esnės')}|{soft(st)+x for x in('iausias','iausia','iausi','iausios')}
def adjacc(x):   # accusative singular
    return x[:-2]+('ų' if x.endswith('us') else 'į' if x.endswith('is') else 'ą') if x.endswith('s') else x[:-1]+'ę' if x.endswith('ė') else x[:-1]+'ą' if x.endswith('a') else soft(x[:-1])+'ią'
ORD='pirmas antras trečias ketvirtas penktas šeštas septintas aštuntas devintas dešimtas'.split()
def adj(m,f,n=0):
    r=adj0(m,f,n)
    if n>=18 and m in ORD:r|={m[:-2]+'ame',m[:-2]+'iame' if m=='trečias' else m[:-2]+'ame',f+'je' if f!='trečia' else 'trečioje',f[:-1]+'oje'}|({'trečiame'} if m=='trečias' else set())
    if n>=13 and m.endswith(('as','us')) or m=='didelis' and n>=13:r|=comp(m)
    if n>=15:r|={adjacc(x) for x in r if x.endswith(('as','us','is','a','ė')) or x==f}
    return r
def adj0(m,f,n=0):
    if n>=10 and m.endswith('us'):return adj0(m,f)|{m[:-1]}
    if m.endswith('us'):st=m[:-2];return{m,f,st+'ūs',soft(st)+'ios'}
    if m=='didelis':return{m,f,'dideli','didelės'}
    if m.endswith('ias'):return{m,f,m[:-3]+'i',m[:-3]+'ios'}
    st=m[:-2];return{m,f,st+'i',st+'os'}
def fut(inf):
    st=inf[:-2];b=st if st[-1]=='s' else st[:-1]+'š' if st[-1] in 'šž' else st+'s'
    return{b+x for x in('iu','i','','ime','ite')}|({'bus'} if inf=='būti' else {'lis'} if inf=='lyti' else set())
def verb(p3,n=0,inf='',past=''):
    s=p3
    if s.endswith('ia'):b=s[:-2];r={b+x for x in('iu','i','ia','iame','iate')};
    elif s.endswith('a'):b=s[:-1];r={b+x for x in('u','i','a','ame','ate')}
    elif s.endswith('i'):b=s[:-1];r={b+x for x in('iu','i','ime','ite')}
    else:b=s[:-1];r={b+x for x in('au','ai','o','ome','ote')}
    if p3=='žaidžia':r|={'žaidi'}
    if n>=11:
        q=past or PAST.get(p3)
        if q:r|={q[:-1]+x for x in('au','ai','o','ome','ote')} if q[-1]=='o' else {soft(q[:-1])+'iau'}|{q[:-1]+x for x in('ei','ė','ėme','ėte')}
    if n>=12 and inf.endswith('ti'):
        st=inf[:-2];st=st[:-1] if st[-1] in 'kg' else st;r|={st+x for x in('k','kite','kime')}
    if n>=16 and inf.endswith('ti'):r|=fut(inf)
    return r|{'ne'+x for x in r}|({'n'+x for x in r} if p3=='eina' else set())
PAST=dict(x.split(':') for x in 'yra:buvo kalba:kalbėjo gyvena:gyveno dirba:dirbo studijuoja:studijavo laukia:laukė pietauja:pietavo skambina:skambino turi:turėjo neturi:neturėjo myli:mylėjo sėdi:sėdėjo stovi:stovėjo guli:gulėjo žiūri:žiūrėjo eina:ėjo važiuoja:važiavo grįžta:grįžo miega:miegojo pusryčiauja:pusryčiavo vakarieniauja:vakarieniavo sportuoja:sportavo geria:gėrė pradeda:pradėjo baigia:baigė valgo:valgė gamina:gamino mato:matė žino:žinojo skaito:skaitė daro:darė perka:pirko kainuoja:kainavo moka:mokėjo ieško:ieškojo užsako:užsakė ima:ėmė ragauja:ragavo atneša:atnešė rekomenduoja:rekomendavo'.split())
READ={'keliuosi':'keliuosi keliesi keliasi keltis kėlėsi','mokausi':'mokausi mokaisi mokosi mokytis mokėsi'}
FIX={'sesuo':'sesers seserį seserys','duktė':'dukters dukterį dukterys','šuo':'šuns šunį šunys','žmogus':'žmogaus žmogų žmonės','moteris':'moters moterį moterys','naktis':'nakties naktį naktys','žuvis':'žuvies žuvį žuvys','vanduo':'vandens vandenį','akis':'akies akį akys akių akimi','ausis':'ausies ausį ausys ausų ausimi','nosis':'nosies nosį nosyje','dantis':'danties dantį dantys dantų','širdis':'širdies širdį','durys':'durų duris','grindys':'grindų grindis','ruduo':'rudens rudenį','mėnuo':'mėnesio mėnesį mėnesiai mėnesių mėnesius','metai':'metų','pietūs':'pietus','sultys':'sultis','ryžiai':'ryžius','pusryčiai':'pusryčius'}
FIX9={'sesuo':'seserų','duktė':'dukterų','šuo':'šunų','žmogus':'žmonių','moteris':'moterų','naktis':'naktų','žuvis':'žuvų','pietūs':'pietų','sultys':'sulčių','ryžiai':'ryžių','pusryčiai':'pusryčių'}
FIX10={'sesuo':'seserimi','duktė':'dukterimi','šuo':'šunimi','žmogus':'žmogumi','moteris':'moterimi','žuvis':'žuvimi','vanduo':'vandeniu'}
FIX17=dict(x.split(':') for x in 'sesuo:seseriai duktė:dukteriai šuo:šuniui žmogus:žmogui moteris:moteriai žuvis:žuviai marti:marčiai širdis:širdžiai vanduo:vandeniui'.split())
FIX18=dict(x.split(':') for x in 'pietūs:pietuose akis:akyse ausis:ausyse žuvis:žuvyse dantis:dantyse pilis:pilyse stotis:stotyse žmogus:žmonėse durys:duryse grindys:grindyse naktis:naktyse'.split())
FIX20=dict(x.split(':') for x in 'pilis:pilimis stotis:stotimis sesuo:seserimis duktė:dukterimis šuo:šunimis žmogus:žmonėmis moteris:moterimis žuvis:žuvimis akis:akimis ausis:ausimis dantis:dantimis sultys:sultimis durys:durimis pietūs:pietumis ryžiai:ryžiais pusryčiai:pusryčiais'.split())
def irr(w,n):return{F[w] for m,F in((17,FIX17),(18,FIX18),(20,FIX20)) if n>=m and w in F}
def groups(src):
    m=re.search(r'WORDS\n(.*?)ENDWORDS',src,re.S);out=[];title='';need=0;n=0
    if not m:return out
    for l in m[1].strip().split('\n'):
        if l.startswith('G '):
            assert need==n,(title,need,n);title=l;need=int(re.search(r'\((\d+)\)\s*$',l)[1]);n=0;continue
        n+=1;p=l.split('|');assert len(p)==4,l;out.append((title,strip(p[0]),p[3]))
    assert need==n,(title,need,n);return out
def forms(title,lt,extra,n):
    lt=re.sub(r'\(e\d\)','',lt.lower());t=re.findall(W,lt);r=set(t)|set(re.findall(W,extra))|irr(t[0],n)|({t[0][:-2]+'ai'} if t[0].endswith('jus') and n>=7 else set())
    if t[0] in READ:return set(READ[t[0]].split())|{'ne'+x for x in READ[t[0]].split()}
    if t[0] in FIX:return{t[0]}|set(FIX[t[0]].split())|(set(FIX9.get(t[0],'').split()) if n>=9 else set())|(set(FIX10.get(t[0],'').split()) if n>=10 else set())|irr(t[0],n)
    if re.search('Глагол|Быть',title) and len(t) in(2,3) and ':' not in lt:return r|verb(t[1],n,*([t[0]]+t[2:]))
    if lt.startswith('būti') and n>=11:r|=verb('yra',n,'būti')
    if lt.startswith('kalbėti'):r|=verb('kalba',n,'kalbėti')
    if 'patinka' in t and n>=11:r|={'patiko','nepatiko'}
    if re.search('[Кк]акой|Цвета|Какая',title) and len(t)==2:return adj(*t,n)|set(extra.split())
    if 'готовые фразы' in title:return{t[0]}
    if re.search('Люди|Комната|Класс$|Класс\\|',title) or 1:
        for x in t:
            if len(x)>2:r|=noun(x,n)
    return r
src={u:open(root(u)/'source'/f'{u}.txt',encoding='utf-8').read() for u in order[1:] if (root(u)/'source'/f'{u}.txt').exists()}
G=[('u01',g,'',g.replace('/',' ')) for g in G1]
for u in src:
    for t,lt,e in groups(src[u]):G.append((u,t,e,lt))
allsents={}
def run(u):
    n={'cp1':4,'cp2':8,'cp3':12,'cp4':16,'cp5':20}.get(u) or int(u[1:]);k=order.index(u)
    F=collections.defaultdict(set);mine=[]
    for g in G:
        if order.index(g[0])>k:continue
        fs=set().union(*(noun(x,n) for x in g[3].split())) if g[0]=='u01' else forms(g[1],g[3],g[2],n)
        for f in fs:F[f].add(g)
        if g[0]==u:mine.append(g)
    nf=set().union(*(noun(x,n) for x in names))
    if n>=9:nf|={'ko'}|set('vieną du dvi tris keturis keturias penkis penkias šešis šešias septynis septynias aštuonis aštuonias devynis devynias'.split())
    cnt=collections.Counter();unk={};old=set();where=collections.defaultdict(list)
    for sec in re.split(r'(?m)^(?=## )',re.sub(r'WORDS\n.*?ENDWORDS','',src[u],flags=re.S)):
        head=sec.split('\n')[0];count=not re.search('Шаг 6|Ответы',head)
        for b in re.findall(r'\*\*(.+?)\*\*',ed(sec,'ru')):
            b=strip(b)
            if re.search('[А-Яа-я]',b) or re.match(r'E\d',b):continue
            for w in re.findall(W,b.lower()):
                if w in F:
                    for g in F[w]:
                        if count:cnt[g]+=1
                        old.add(g)
                elif w not in nf and len(w)>1:unk.setdefault(w,b[:70])
            for q in re.split(r'(?<=[.!?])\s+|→|·',b):
                q=' '.join(re.findall(r'\w+',q.lower()))
                if len(q.split())>=5:allsents.setdefault(q,u)
    print('==',u,'words',len(mine));print('  UNKNOWN',unk)
    print('  <6:',[(g[3],cnt[g]+1) for g in mine if cnt[g]+1<6])
    if u[:2]!='cp':
        pv={'u05':'u04','u09':'u08','u13':'u12','u17':'u16'}.get(u,order[k-1]);print('  not recycled from',pv,[g[3] for g in G if g[0]==pv and g not in old])
    else:
        for x in order[k-4:k]:print('  not used',x,len([g for g in G if g[0]==x and g not in old]))
    r,e=ed(src[u],'ru'),ed(src[u],'en')
    lt=lambda s:[x for x in re.findall(r'\*\*(.+?)\*\*',s) if re.search('[ąčęėįšųūž]|\\b(yra|esu|kur)\\b',x) and not re.search('[А-Яа-я]',x)]
    print('  same LT',lt(r.split('На что обратить')[0])==lt(e.split('Notes for English')[0]),'cyr in EN',re.findall('.*[А-Яа-я].*',e)[:3])
    er=re.sub(r'\*\*.*?\*\*|\(\w+\)','',r);print('  latin in RU',sorted({w for w in re.findall(r'[A-Za-z]{3,}',er)})[:40])
for u in [x for x in order[order.index('u05'):] if x in src]:run(u)
if len(sys.argv)>1:
    n=lambda x:' '+' '.join(re.findall(r'\w+',x.lower()))+' '
    txt={f:n(open(f,encoding='utf-8',errors='replace').read()) for f in glob.glob(sys.argv[1]+'/*.txt')}
    for q in sorted(allsents):
        h=[re.split(r'[\\/]',f)[-1][:45] for f,t in txt.items() if ' '+q+' ' in t]
        if h:print('in books:',allsents[q],q,len(h),h[:2])
