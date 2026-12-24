"""Checker for units 21+ and checkpoints 6+: word forms come from the dictionary database, each grammatical slot opens in the unit that teaches it.
usage: python -X utf8 check_later.py u21 [u22 cp6 ...] [--books folder]"""
import re,sys,glob,sqlite3,collections,pathlib,unicodedata as U
from build import ed,root,BASE
DB=BASE.parent/'tutor_model'/'lookup_backup_20261223_prerefill.sqlite'
c=sqlite3.connect(f'file:{DB.as_posix()}?mode=ro',uri=True,timeout=60)
strip=lambda s:U.normalize('NFC',''.join(x for x in U.normalize('NFD',s) if x not in '\u0300\u0301\u0303'))
W=r'[^\W\d_]+'
MIN=lambda n:6 if n<=25 else 5 if n<=32 else 4 if n<=48 else 3          # uses of a new word inside its unit
FIRST='labas laba rytas diena vakaras sveikas iki viso geras labanakt ačiū prašom atsiprašyti taip ne gerai labai kaip sektis kas čia ir o nulis vienas du trys keturi penki šeši septyni aštuoni devyni dešimt raidė žodis vardas kava arbata pienas duona upė eta'.split()
NAMES='marta ona jonas lukas tomas emma oksana rytis eglė paulius petraitis petraitienė trakai vilnius kaunas klaipėda vytautas vytautai vytauto rygoje rygą paryžiuje paryžių romoje rūta rasa ieva emilis emilio žalgirio stalinui'.split()
OPEN='mano tavo jo jos mūsų jūsų jų savo aš tu jis ji mes jūs jie jos čia ten'.split()
def opened(slot,pos,n):   # is this slot taught by unit n?
    s=slot
    if s.startswith('ptc.pass.past'):return n>=36
    if s.startswith('ptc.pass.pres'):return n>=38
    if s.startswith('ptc.act.past'):return n>=33
    if s.startswith('ptc.act.pres'):return n>=44
    if s.startswith('cond'):return n>=23
    if s.startswith('freq'):return n>=27
    if s.startswith('pron.') or '.pron.' in s:return n>=37
    if s=='pl.dat':return n>=25
    if pos in('adj','num','pron') and s.count('.')==2:
        case=s.split('.')[-1]
        if case=='gen':return n>=22
        if case=='acc' and '.pl.' in s:return n>=24
        if case in('dat','ins','loc'):return n>=26
    if s.startswith(('comp','sup')) and s.split('.')[-1]!='nom':return n>=29
    return True
EXTRA={   # forms taught in a unit without a headword
    18:'pirmame antrame trečiame ketvirtame penktame šeštame septintame aštuntame devintame dešimtame pirmoje antroje trečioje ketvirtoje penktoje',
    21:'dviejų trijų keturių penkių šešių septynių aštuonių devynių dešimties vienuolikos dvylikos pirmos antros trečios ketvirtos penktos šeštos septintos aštuntos devintos dešimtos vienuoliktą dvyliktą vienuoliktos dvyliktos',
    60:'pečiais',
    66:'nesijuokti',
    71:'kurčiu išdykę suglumę',
    70:'te teeina telydi nusikalę',
    69:'manosios',
    68:'beišeinanti beišeinąs beišeiną beišeinančios beeinąs beeinanti besakanti beužmieganti beišvažiuoją berašąs miškan vakarop dangun širdin rudeniop einava tylita viduje',
    65:'besiginčydami',
    64:'įsitikinę esę',
    58:'tiltus',
    57:'palaukit aštuonerių',
    56:'stengiau devynerių',
    55:'treniruojamasi pa prisi persi stengsi dvidešimtame',
    53:'nei duomenimis',
    52:'važiavote važiavo niekur at pri ap pra par gedimino',
    51:'labiau sutrikę sutrikusios nu vyresniems vyresni vyresnius vyresnių',
    50:'žalioji žaliosios žaliąją žaliojoje šuniukas',
    49:'važiavę sekėsi nevėlu keturiasdešimties penkiasdešimties šešiasdešimties septyniasdešimties aštuoniasdešimties devyniasdešimties keturiasdešimčiai penkiasdešimčiai šešiasdešimčiai septyniasdešimčiai aštuoniasdešimčiai devyniasdešimčiai',
    48:'einam žinom darom žinot galit eit daryt valgyt paklausim jei nebūna nevažiavo nevažiavome',
    47:'vaikštome katiukas pušiukas vištynus lapynas ku',
    46:'jauniko toliausiai būsi būna būnu lis važiavome važiavau mirusieji mirusiųjų mirusiuosius jaunieji jaunuosius',
    45:'didokas didoka didokos mažokas mažoka plonokas plonoka storokas storoka plonutis plonutė kartokas',
    44:'kažko kažkam kažką kažkuo trečiaisiais antraisiais pirmaisiais ketvirtaisiais',
    43:'labiausiai dažniausiai mažiausiai trisdešimčiai dvidešimčiai',
    42:'buvusio buvusi buvusią buvusios buvusiam',
    41:'aštuonetas septynetas šešetas devynetas dvejeto trejeto ketverto penketo dvejetą trejetą ketvertą penketą keturiese penkiese',
    40:'viskam visko viską viskuo vaikšto vaikščioja',
    38:'penkeriems penkeriais ketveriems šešeriems val rusiškas rusiška rusišką rusų toliau tiltą tiltu tilte tiltai tiltų',
    37:'pirmasis pirmojo pirmajam pirmąjį pirmuoju pirmajame pirmieji pirmųjų pirmiesiems pirmuosius pirmaisiais pirmuosiuose pirmoji pirmosios pirmajai pirmąją pirmąja pirmojoje pirmosioms pirmąsias pirmosiomis pirmosiose antrasis antrojo antrajam antrąjį antruoju antrajame antrieji antrųjų antriesiems antruosius antraisiais antruosiuose antroji antrosios antrajai antrąją antrąja antrojoje antrosioms antrąsias antrosiomis antrosiose ketvirtasis ketvirtojo ketvirtajam ketvirtąjį ketvirtuoju ketvirtajame ketvirtieji ketvirtųjų ketvirtiesiems ketvirtuosius ketvirtaisiais ketvirtuosiuose ketvirtoji ketvirtosios ketvirtajai ketvirtąją ketvirtąja ketvirtojoje ketvirtosioms ketvirtąsias ketvirtosiomis ketvirtosiose penktasis penktojo penktajam penktąjį penktuoju penktajame penktieji penktųjų penktiesiems penktuosius penktaisiais penktuosiuose penktoji penktosios penktajai penktąją penktąja penktojoje penktosioms penktąsias penktosiomis penktosiose šeštasis šeštojo šeštajam šeštąjį šeštuoju šeštajame šeštieji šeštųjų šeštiesiems šeštuosius šeštaisiais šeštuosiuose šeštoji šeštosios šeštajai šeštąją šeštąja šeštojoje šeštosioms šeštąsias šeštosiomis šeštosiose septintasis septintojo septintajam septintąjį septintuoju septintajame septintieji septintųjų septintiesiems septintuosius septintaisiais septintuosiuose septintoji septintosios septintajai septintąją septintąja septintojoje septintosioms septintąsias septintosiomis septintosiose aštuntasis aštuntojo aštuntajam aštuntąjį aštuntuoju aštuntajame aštuntieji aštuntųjų aštuntiesiems aštuntuosius aštuntaisiais aštuntuosiuose aštuntoji aštuntosios aštuntajai aštuntąją aštuntąja aštuntojoje aštuntosioms aštuntąsias aštuntosiomis aštuntosiose devintasis devintojo devintajam devintąjį devintuoju devintajame devintieji devintųjų devintiesiems devintuosius devintaisiais devintuosiuose devintoji devintosios devintajai devintąją devintąja devintojoje devintosioms devintąsias devintosiomis devintosiose dešimtasis dešimtojo dešimtajam dešimtąjį dešimtuoju dešimtajame dešimtieji dešimtųjų dešimtiesiems dešimtuosius dešimtaisiais dešimtuosiuose dešimtoji dešimtosios dešimtajai dešimtąją dešimtąja dešimtojoje dešimtosioms dešimtąsias dešimtosiomis dešimtosiose vienuoliktasis vienuoliktojo vienuoliktajam vienuoliktąjį vienuoliktuoju vienuoliktajame vienuoliktieji vienuoliktųjų vienuoliktiesiems vienuoliktuosius vienuoliktaisiais vienuoliktuosiuose vienuoliktoji vienuoliktosios vienuoliktajai vienuoliktąją vienuoliktąja vienuoliktojoje vienuoliktosioms vienuoliktąsias vienuoliktosiomis vienuoliktosiose dvyliktasis dvyliktojo dvyliktajam dvyliktąjį dvyliktuoju dvyliktajame dvyliktieji dvyliktųjų dvyliktiesiems dvyliktuosius dvyliktaisiais dvyliktuosiuose dvyliktoji dvyliktosios dvyliktajai dvyliktąją dvyliktąja dvyliktojoje dvyliktosioms dvyliktąsias dvyliktosiomis dvyliktosiose tryliktasis tryliktojo tryliktajam tryliktąjį tryliktuoju tryliktajame tryliktieji tryliktųjų tryliktiesiems tryliktuosius tryliktaisiais tryliktuosiuose tryliktoji tryliktosios tryliktajai tryliktąją tryliktąja tryliktojoje tryliktosioms tryliktąsias tryliktosiomis tryliktosiose keturioliktasis keturioliktojo keturioliktajam keturioliktąjį keturioliktuoju keturioliktajame keturioliktieji keturioliktųjų keturioliktiesiems keturioliktuosius keturioliktaisiais keturioliktuosiuose keturioliktoji keturioliktosios keturioliktajai keturioliktąją keturioliktąja keturioliktojoje keturioliktosioms keturioliktąsias keturioliktosiomis keturioliktosiose penkioliktasis penkioliktojo penkioliktajam penkioliktąjį penkioliktuoju penkioliktajame penkioliktieji penkioliktųjų penkioliktiesiems penkioliktuosius penkioliktaisiais penkioliktuosiuose penkioliktoji penkioliktosios penkioliktajai penkioliktąją penkioliktąja penkioliktojoje penkioliktosioms penkioliktąsias penkioliktosiomis penkioliktosiose šešioliktasis šešioliktojo šešioliktajam šešioliktąjį šešioliktuoju šešioliktajame šešioliktieji šešioliktųjų šešioliktiesiems šešioliktuosius šešioliktaisiais šešioliktuosiuose šešioliktoji šešioliktosios šešioliktajai šešioliktąją šešioliktąja šešioliktojoje šešioliktosioms šešioliktąsias šešioliktosiomis šešioliktosiose septynioliktasis septynioliktojo septynioliktajam septynioliktąjį septynioliktuoju septynioliktajame septynioliktieji septynioliktųjų septynioliktiesiems septynioliktuosius septynioliktaisiais septynioliktuosiuose septynioliktoji septynioliktosios septynioliktajai septynioliktąją septynioliktąja septynioliktojoje septynioliktosioms septynioliktąsias septynioliktosiomis septynioliktosiose aštuonioliktasis aštuonioliktojo aštuonioliktajam aštuonioliktąjį aštuonioliktuoju aštuonioliktajame aštuonioliktieji aštuonioliktųjų aštuonioliktiesiems aštuonioliktuosius aštuonioliktaisiais aštuonioliktuosiuose aštuonioliktoji aštuonioliktosios aštuonioliktajai aštuonioliktąją aštuonioliktąja aštuonioliktojoje aštuonioliktosioms aštuonioliktąsias aštuonioliktosiomis aštuonioliktosiose devynioliktasis devynioliktojo devynioliktajam devynioliktąjį devynioliktuoju devynioliktajame devynioliktieji devynioliktųjų devynioliktiesiems devynioliktuosius devynioliktaisiais devynioliktuosiuose devynioliktoji devynioliktosios devynioliktajai devynioliktąją devynioliktąja devynioliktojoje devynioliktosioms devynioliktąsias devynioliktosiomis devynioliktosiose dvidešimtasis dvidešimtojo dvidešimtajam dvidešimtąjį dvidešimtuoju dvidešimtajame dvidešimtieji dvidešimtųjų dvidešimtiesiems dvidešimtuosius dvidešimtaisiais dvidešimtuosiuose dvidešimtoji dvidešimtosios dvidešimtajai dvidešimtąją dvidešimtąja dvidešimtojoje dvidešimtosioms dvidešimtąsias dvidešimtosiomis dvidešimtosiose trisdešimtasis trisdešimtojo trisdešimtajam trisdešimtąjį trisdešimtuoju trisdešimtajame trisdešimtieji trisdešimtųjų trisdešimtiesiems trisdešimtuosius trisdešimtaisiais trisdešimtuosiuose trisdešimtoji trisdešimtosios trisdešimtajai trisdešimtąją trisdešimtąja trisdešimtojoje trisdešimtosioms trisdešimtąsias trisdešimtosiomis trisdešimtosiose trečiasis trečiojo trečiąjį trečiuoju trečioji trečiosios trečiąją trečiojoje paskutinis paskutinė paskutinį paskutinę',
    35:'būdamas būdama būdami būdamos lietuviškas lietuviška lietuviški lietuviškos lietuvišką lietuviško latviškai lietuviškai rusiškai angliškai',
    33:'buvęs buvusi buvę buvusios nebuvęs nebuvusi nebuvę',
    32:'pirma pirmos pirmą pirmų pirmais antra antros antrą antrų antrais trečia trečios trečią trečių trečiais ketvirta ketvirtos ketvirtą ketvirtų ketvirtais penkta penktos penktą penktų penktais šešta šeštos šeštą šeštų šeštais septinta septintos septintą septintų septintais aštunta aštuntos aštuntą aštuntų aštuntais devinta devintos devintą devintų devintais dešimta dešimtos dešimtą dešimtų dešimtais vienuolikta vienuoliktos vienuoliktą vienuoliktų vienuoliktais dvylikta dvyliktos dvyliktą dvyliktų dvyliktais trylikta tryliktos tryliktą tryliktų tryliktais keturiolikta keturioliktos keturioliktą keturioliktų keturioliktais penkiolikta penkioliktos penkioliktą penkioliktų penkioliktais šešiolikta šešioliktos šešioliktą šešioliktų šešioliktais septyniolikta septynioliktos septynioliktą septynioliktų septynioliktais aštuoniolikta aštuonioliktos aštuonioliktą aštuonioliktų aštuonioliktais devyniolikta devynioliktos devynioliktą devynioliktų devynioliktais dvidešimta dvidešimtos dvidešimtą dvidešimtų dvidešimtais trisdešimta trisdešimtos trisdešimtą trisdešimtų trisdešimtais devyniasdešimta devyniasdešimtos devyniasdešimtą devyniasdešimtų devyniasdešimtais',
    31:'kurio kuriam kurį kuriuo kuriame kurie kurių kuriems kuriuos kuriais kuriuose kurios kuriai kurią kuria kurioje kurioms kurias kuriomis kuriose vienerių vienerius vienerias dvejų dvejus dvejas dvejiems trejų trejus trejas ketveri ketverios ketverių ketverius ketverias penkeri penkerių penkerius šešeri šešerių šešerius septynerių septynerius tūkstančiai tūkstančių pirmais antrais trečiais ketvirtais penktais šeštais septintais aštuntais devintais dešimtais dvidešimtais devyniasdešimtais šimtas kauno',
    30:'manęs mane manimi manyje tavęs tave tavimi tavyje tau jo jam jį juo jame jos jai ją ja joje mūsų mums mus mumis mumyse jūsų jums jus jumis jumyse jų jiems juos jais juose joms jas jomis jose savęs sau save savimi savyje abiejų abiem abu abi abiejuose abiejose vienas kito kitam kitą kitu viena kitos kitai kita',
    27:'patikdavo nepatikdavo gyven namelis namelyje namelį namelio namelyje sesutė sesutę sesutės broliukas broliuką broliuko laivelis laivelį paukštelis knygelė knygelę paveikslėlis paveikslėlį vaikiukas mergytė mergytę stalelis',
    26:'vieno vienos vienam vienai vieną vienu viename vienoje dviem dviejuose dviejose trims tris trimis trijuose trijose keturiems keturioms keturis keturias keturiais keturiomis keturiuose keturiose penkiems penkioms penkis penkias penkiais penkiomis penkiuose penkiose šešiems šešioms šešis šešias šešiais šešiomis septyniems septynioms septynis septynias septyniais aštuoniems aštuonioms aštuonis aštuonias aštuoniais devyniems devynioms devynis devynias devyniais',
    25:'anksčiau blogiau nebėra nebe čiaudžiu čiaudi čiaudime čiaudite nebečiaudžiu nebečiaudi nebesiskundžia slaugytojoms',
    23:'būčiau būtum būtų būtume būtumėte nebūčiau nebūtum nebūtų nebūtume nebūtumėte',
}
def groups(src):
    m=re.search(r'WORDS\n(.*?)ENDWORDS',src,re.S);out=[];title='';need=n=0
    if not m:return out
    for l in m[1].strip().split('\n'):
        if l.startswith('G '):
            assert need==n,(title,need,n);title=l;need=int(re.search(r'\((\d+)\)\s*$',l)[1]);n=0;continue
        n+=1;p=l.split('|');assert len(p)==4,l;out.append((title,strip(p[0]),p[3]))
    assert need==n,(title,need,n);return out
src={}
for f in BASE.glob('*/source/*.txt'):src[f.stem]=f.read_text(encoding='utf-8')
num=lambda u:int(u[1:]) if u[0]=='u' else 4*int(u[2:])
OPEN+='patiko patiks nepatiko nepatiks'.split()
G=[(1,w,w,'') for w in FIRST]+[(1,w,w,'') for w in OPEN]
for u in sorted((x for x in src if x[0]=='u'),key=num):
    for t,lt,e in groups(src[u]):G.append((num(u),lt,re.sub(r'\(e\d\)','',lt.lower()),e))
STOP={'par','ais','iais','ėmis','imis','omis','su','į','po','per','prie','už','nuo','iki','ant','be','iš','kas','ką','ko','ne','ir','kam','kuo','apie','to','tai','kad'}
soft=lambda st:st[:-1]+{'t':'č','d':'dž'}.get(st[-1],st[-1])
def rnoun(w,n):   # regular noun endings, for nouns with gaps in the database
    dp=n>=25
    def mk(st,e):return {st+x if x[0]!='+' else soft(st)+x[1:] for x in e.split()}
    for a,st,e,d in(('ius',3,'ius iaus iui ių iumi iuje iau iai ių ius iais iuose','iams'),('jus',2,'us aus ui ų umi uje au ai ų us ais uose','ams'),('us',2,'us aus ui ų umi uje au ūs ų us umis uose','ums'),('ias',3,'ias io iui ią iu yje iai ių ius iais iuose','iams'),('as',2,'as o ui ą u e ai ų us ais uose','ams'),
        ('is',2,'is +io +iui į +iu yje i +iai +ių +ius +iais +iuose','+iams'),('ys',2,'ys +io +iui į +iu yje y +iai +ių +ius +iais +iuose','+iams'),('a',1,'a os ai ą oje os ų as omis ose','oms'),('ė',1,'ė ės ei ę e ėje ės +ių es ėmis ėse','ėms'),
        ('iai',3,'iai ių ius iais iuose','iams'),('ai',2,'ai ų us ais uose','ams'),('os',2,'os ų as omis ose','oms'),('ės',2,'ės +ių es ėmis ėse','ėms'),('ūs',2,'ūs ų us umis uose','ums')):
        if w.endswith(a):return mk(w[:-st],e+(' '+d if dp else ''))
    return set()
AS='as o am ą u ame i ų iems us ais uose a os ai ą a oje os ų oms as omis ose'.split()
US='ęs usio usiam usį usiu usiame ę usių usiems usius usiais usiuose usi usios usiai usią usia usioje usios usioms usias usiomis usiose'.split()
IS='is į io iam iu iame ys ių iems ius iais iuose i ios iai ią ia ioje ios ioms ias iomis iose'.split()
def rptc(inf,pr,pa,n,rf):   # participles, half-participle, padalyvis, each from the unit that teaches it
    st=inf[:-2];ps=pa[:-1];r=set();x=lambda b,E:{b+e for e in E}
    y=pa.endswith('ė') and inf.endswith('yti');sf=soft(ps) if y else ps;i='i' if y else ''
    if n>=33:
        r|={ps+e if e[0]=='ę' else sf+i+e for e in US}
        if rf:r|={ps+'ęsis',sf+i+'usis',sf+i+'usisi',sf+i+'usiosi',ps+'ęsi'}
    if n>=35:r|={st+e for e in ('damas','dama','dami','damos')+(('damasis','damasi','damiesi','damosi') if rf else ())}
    if n>=36:r|=x(st+'t',AS)|{st+'ta'}
    if n>=38:r|=x(pr+'m',AS)|{pr+'ma'}
    e=pr[-2:] if pr.endswith('ia') else pr[-1];b=pr[:-len(e)];v={'ia':'iant','a':'ant','i':'int','o':'ant'}.get(e,'ant')
    if n>=39:r|={b+v,sf+i+'us'}|({b+v+'is',sf+i+'usis'} if rf else set())
    if n>=43:r|={pr+'m'+e for e in ('esnis esnio esniam esnį esniu esniame esni esnių esnius esniais esnė esnės esnei esnę esnes iausias iausio iausiam iausią iausiu iausiame iausi iausių iausiems iausius iausiais iausia iausios iausiai iausioje iausioms iausias iausiomis').split()}
    if n>=44:r|={(b+v if e in ('is','į','ys','iems','i') else b+soft(v))+e for e in IS}|{b+v[:-2].replace('ia','ią').replace('a','ą').replace('i','į') if v!='iant' else b+'ią',b+('iąs' if v=='iant' else 'įs' if v=='int' else 'ąs')}
    if n>=53:
        z=st if st[-1]=='s' else st[:-1]+'š' if st[-1] in 'šž' else st+'s';r|={z+'iąs',z+'ianti',z+'ią',z+'iant',z+'iančios',z+'iantis',z+'iantys'}
    if n>=58:r|=x(st+'tin',AS)
    if n>=60:r|={st+'te'}
    return r
def rverb(t,n):   # infinitive, present 3, past 3 -> regular forms, reflexive too
    inf,pr,pa=t;rf=inf.endswith('tis');r=set(t)
    if rf:inf,pr,pa=inf[:-1],pr[:-2],pa[:-2]
    e=pr[-2:] if pr.endswith('ia') else pr[-1];b=pr[:-len(e)]
    P={'ia':'iu i ia iame iate','a':'u i a ame ate','i':'iu i i ime ite','o':'au ai o ome ote'}.get(e,'').split();f={b+x for x in P}
    f|={(pa[:-1] if x!='iau' else soft(pa[:-1]))+x for x in ('au ai o ome ote' if pa.endswith('o') else 'iau ei ė ėme ėte').split()}
    st=inf[:-2];k=st[:-1] if st[-1] in 'kg' else st;f|={k+x for x in('k','kite','kime')}
    z=st if st[-1]=='s' else st[:-1]+'š' if st[-1] in 'šž' else st+'s';f|={z+x for x in('iu','i','','ime','ite')}
    if n>=23:
        f|={st+'č'+'iau'}|{st+x for x in('tum','tumei','tų','tume','tumėme','tumėte','tute')}
    r|=rptc(inf,pr,pa,n,rf)
    if n>=27:f|={st+x for x in('davau','davai','davo','davome','davote')}
    if not rf:return r|f
    for x in f:   # reflexive endings
        r.add(x+'si' if x[-1] in 'aioųė' and not x.endswith(('iu','u')) else x+'si')
        if x.endswith('iu') or x.endswith('u') and not x.endswith('au'):r.add(x[:-1]+'uosi')
        if x.endswith('i') and not x.endswith(('ai','ei')):r.add(x[:-1]+'iesi')
        if x.endswith(('me','te')):r.add(x[:-1]+'ės')
        if x[-1] in 'ks':r.add(x+'is')
        if x.endswith('ęs') or x.endswith('ant') or x.endswith('int') or x.endswith('us'):r.add('nesi'+x)
        r.add('nesi'+x)
    return r
_f={}
def lemforms(w):
    if w not in _f:
        _f[w]=[(a,s,p) for i,p in c.execute('select id,pos from lemma where word=?',(w,)).fetchall() for a,s in c.execute('select form,slot from form where lemma_id=?',(i,))]
    return _f[w]
def forms(g,n):
    _,_,lt,extra=g;t=re.findall(W,lt);r=set(t)|set(re.findall(W,extra))
    for x in ([w for w in t if w not in STOP] or t):
        for a,s,p in lemforms(x):
            if opened(s,p,n) or a==x:r.add(a.lower())
        if x.endswith(('ai','ūs','os','ės','iai')) and not lemforms(x):   # plural headword stored in the singular
            for (i,) in c.execute("select lemma_id from form where form=? and slot='pl.nom'",(x,)).fetchall():
                r|={a for a,s in c.execute('select form,slot from form where lemma_id=?',(i,)) if s.startswith('pl') and opened(s,'noun',n)}
    if len(t)==3 and ',' in lt and t[0].endswith(('ti','tis')):r|=rverb(t,n)
    if len(t)==2 and ',' in lt and t[0].endswith('ti'):
        pa=[a for a,s,p in lemforms(t[0]) if s=='past.3'];r|=rverb([t[0],t[1],(pa or [t[1][:-1]+'o'])[0]],n)
    elif not extra and not(len(t)==2 and t[0].endswith('ti')):
        for x in t[:1] if len(t)==2 and ',' in lt else t:
            if len(x)>3 and x not in STOP:
                q={p for a,s,p in lemforms(x)}
                if len(t)==1 or not q or 'noun' in q:
                    r|=rnoun(x,n)
                    if len(t)==2 and ',' in lt and t[1][-1] in 'aė':r|=rnoun(t[1],n)
    if len(t)==2 and ',' in lt and t[0].endswith(('as','us','is')):   # adjective: neuter and adverb
        st=t[0][:-3] if t[0].endswith('ias') else t[0][:-2];r|={st+'iai',st+'ai',soft(st)+'iai',t[0][:-1]}|({soft(st)+'iau',soft(st)+'iausiai'} if n>=25 else set())
        if n>=34:r|={st+'um'+x for x in 'as o ą u ui e ai ų us ais'.split()}
        if n>=29:   # regular comparison in all cases
            r|={st+x for x in('esnis','esnio','esniam','esnį','esniu','esniame','esni','esnių','esniems','esnius','esniais','esniuose','esnė','esnės','esnei','esnę','esne','esnėje','esnes','esnėms','esnėmis')}
            r|={soft(st)+'iausi'+x for x in('as','o','am','ą','u','ame','ų','ems','us','ais','a','os','ai','oje','oms','omis','osios')}|{soft(st)+'iausia'}
        if t[0].endswith('as') and not t[0].endswith('ias'):
            r|={st+x for x in('i','os','ą')}|({st+x for x in('o','ų')} if n>=22 else set())|({st+x for x in('us','as')} if n>=24 else set())|({st+x for x in('am','ai','u','a','ame','oje','iems','oms','ais','omis','uose','ose')} if n>=26 else set())
    if t[0]=='keliuosi':r|=rverb(['keltis','keliasi','kėlėsi'],n)
    if t[0]=='mokausi':r|=rverb(['mokytis','mokosi','mokėsi'],n)
    if n>=37 and len(t)==2 and ',' in lt and t[0].endswith(('as','us','is')) and t[1][-1] in 'ai':   # definite adjectives
        d=t[0][:-3] if t[0].endswith('ias') else t[0][:-2];j='i' if t[0].endswith(('us','is')) else ''
        r|={d+e for e in (('usis','ųjį') if j else ('asis','ąjį'))}|{(soft(d)+j if j else d)+e for e in 'ojo ajam uoju ajame ųjų uosius aisiais uosiuose oji osios ajai ąją ąja ojoje osioms ąsias osiomis osiose'.split()}|{d+'ieji',d+'iesiems'}
    if n>=25 and re.match(r'\w+ti(s)?\b',lt):r|={'nebe'+x for x in r}|({'tebe'+x for x in r} if n>=33 else set())
    return r|{'ne'+x for x in r}|{x+y for x in ('n',) for y in r if y[0]=='e'}
def early(w,n):   # known lemma, slot not taught yet
    return sorted({s for (i,s) in c.execute('select lemma_id,slot from form where form=?',(w,))})[:3]
def check(u):
    n=num(u);cp=u[:2]=='cp';F=collections.defaultdict(set);mine=[g for g in G if g[0]==n and not cp]
    for g in G:
        if g[0]<=n:
            for f in forms(g,n):F[f].add(g)
    nf=set().union(*({a for a,s,p in lemforms(x)}|{x}|rnoun(x,n) for x in NAMES))|set('ką ko kam kuo viską visko šešis penkis septynis du dvi tris keturis aštuonis devynis keturias penkias šešias septynias aštuonias devynias vieną jį ją juos jas skanu'.split())
    for k,v in EXTRA.items():nf|=set(v.split()) if k<=n else set()
    for gl in re.findall(r'Слова к тексту: (.*?)\|\|',src[u]):
        for w in re.findall(r'\*\*(.+?)\*\*',gl):
            for x in re.findall(W,strip(w).lower()):nf|={x}|{a.lower() for a,s,p in lemforms(x)}|(rnoun(x,n) if not x.endswith('ti') else set())
            t=re.findall(W,strip(w).lower())
            if len(t)==3 and t[0].endswith(('ti','tis')):v=rverb(t,n);nf|=v|{'ne'+x for x in v}
            elif len(t)==2:nf|=forms((1,w,strip(w).lower(),''),n)
    cnt=collections.Counter();unk={};old=set()
    for sec in re.split(r'(?m)^(?=## )',re.sub(r'WORDS\n.*?ENDWORDS','',src[u],flags=re.S)):
        head=sec.split('\n')[0];count=not re.search('Шаг 6|Ответы',head)
        if 'На что обратить' in head:count=True
        for b in re.findall(r'\*\*(.+?)\*\*',ed(sec,'ru')):
            b=strip(b)
            if re.search('[А-Яа-я]',b) or re.match(r'E\d',b):continue
            for w in re.findall(r'(?<=[\w,] )[A-ZĄČĘĖĮŠŲŪŽ]'+W,b):nf.add(w.lower());nf|=rnoun(w.lower(),n)   # names
            for w in re.findall(W,b.lower()):
                if w in F:
                    for g in F[w]:
                        old.add(g);cnt[g]+=count
                elif w not in nf and not any(w.startswith(x[:-2]) and len(w)-len(x)<4 for x in NAMES) and len(w)>1 and '-'+w not in b:unk.setdefault(w,(b[:60],early(w,n)))
            for q in re.split(r'(?<=[.!?])\s+|→|·',b):
                q=' '.join(re.findall(r'\w+',q.lower()))
                if len(q.split())>=5:SENTS.setdefault(q,u)
    print('==',u,'words',len(mine))
    PR=('pa','su','iš','nu','per','at','už','ap','pri','į','par')
    pf=sorted(w for w in unk if n>=33 and any(w.startswith(p) and w[len(p):] in F and len(w)-len(p)>3 for p in PR+tuple('ne'+q for q in PR)))
    if pf:print('  prefixed:',*pf)
    for w,(b,s) in unk.items():
        if w not in pf:print('  ?',w,s,'|',b)
    if not cp:
        print('  few:',[(g[1],cnt[g]+1) for g in mine if cnt[g]+1<MIN(n)])
        print('  not recycled:',[g[1] for g in G if g[0]==n-1 and g not in old])
        seen={re.findall(W,g[2])[0]:g[0] for g in G if g[0]<n and len(re.findall(W,g[2]))<=3 and g[0]>1}
        print('  already taught:',[(g[1],seen[g[2].strip().split(',')[0]]) for g in mine if g[2].strip().split(',')[0] in seen])
        print('  no stress mark:',[l.split('|')[0] for l in re.search(r'WORDS\n(.*?)ENDWORDS',src[u],re.S)[1].strip().split('\n') if not l.startswith('G ') and any(len(re.findall('[aeiouyąęėįųū]',strip(w)))>1 and strip(w)==w for w in re.sub(r'\(E\d\)|,','',U.normalize('NFC',l.split('|')[0])).split())])
        ex=[int(x) for x in re.findall(r'(?m)^EX (\d+)',src[u])];an=re.findall(r'(?m)^\| (\d+) \|',src[u].split('||Answers}')[-1]);ti=re.findall(r'(?m)^\| (\d+) \| .* \| \d \|',src[u])
        if ex!=list(range(1,17)):print('  EXERCISES',ex)
        if len(ti)!=20:print('  TEST ITEMS',len(ti))
        if an!=[str(i) for i in range(1,15) if i!=11]:print('  ANSWERS',an)
        k=[int(x) for x in re.findall(r'(\d+)\)',src[u].split('||Answers}')[-1])]
        if k[-20:]!=list(range(1,21)):print('  TEST KEY',k)
    else:
        for x in range(n-3,n+1):print('  not used',x,len([g for g in G if g[0]==x and g not in old]),'of',len([g for g in G if g[0]==x]))
    r,e=ed(src[u],'ru'),ed(src[u],'en')
    cy=re.findall('.*[А-Яа-я].*',e)
    if cy:print('  CYRILLIC IN EN',cy[:3])
    er=sorted({w for w in re.findall(r'[A-Za-z]{3,}',re.sub(r'\*\*.*?\*\*|\(\w+\)','',r))})
    en=re.sub(r'\*\*.*?\*\*','',e)
SENTS={}
if __name__=='__main__':
    a=sys.argv[1:];books=None
    if '--books' in a:i=a.index('--books');books=a[i+1];a=a[:i]
    for u in a:check(u)
    if books:
        k=lambda x:' '+' '.join(re.findall(r'\w+',x.lower()))+' '
        txt={f:k(open(f,encoding='utf-8',errors='replace').read()) for f in glob.glob(books+'/*.txt')}
        for q in sorted(SENTS):
            h=[pathlib.Path(f).name[:45] for f,t in txt.items() if ' '+q+' ' in t]
            if h:print('in books:',SENTS[q],q,len(h),h[:2])
