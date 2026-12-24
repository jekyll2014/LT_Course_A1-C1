import csv,sqlite3,re,sys,collections,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding='utf-8')
U=[l.rstrip('\n').split('|') for l in open(ROOT/'plan'/'units.txt',encoding='utf-8')]
assert all(len(u)==6 for u in U),[u for u in U if len(u)!=6]
print(collections.Counter(u[0] for u in U),len(U))
T='D:/_LT_LEARN/tutor_model/'
rows=list(csv.DictReader(open(T+'grammar_topics.csv',encoding='utf-8-sig')))
ids={r['id'] for r in rows}; pl={}
for i,u in enumerate(U):
    for t in u[5].split(): pl.setdefault(t,[]).append(u[0])
print('unique topics',len(ids),'missing',sorted(ids-set(pl)),'unknown',sorted(set(pl)-ids))
o='A1 A2 B1 B2 C1'.split()
lv=collections.defaultdict(set)
for r in rows: lv[r['id']].add(r['level'])
print('moved:',[(t,sorted(lv[t]),v) for t,v in pl.items() if t in ids and v[0] not in lv[t]])
c=sqlite3.connect('file:'+T+'lookup.sqlite?mode=ro',uri=True)
ok=lambda w:any(c.execute(f"select 1 from {t} where form=? limit 1",(x,)).fetchone() for t in('form','homoform','attested') for x in(w,w.lower()))
for u in U:
    for f in (4,3):
        for w in re.findall(r'[A-Za-zĄČĘĖĮŠŲŪŽąčęėįšųūž]+',u[f]):
            if f==3 and not re.search('[ąčęėįšųūž]',w): continue
            if not ok(w): print(u[0],u[1],'?',w)
for u in U:
    if u[0]!='A1':continue
    print(u[1],'::',u[4])
    for w in re.findall(r'\w+',u[4]):
        q=c.execute("select tag,n_reading from homoform where form in(?,?) order by n_reading desc limit 2",(w,w.lower())).fetchall(); print('   ',w,q)
