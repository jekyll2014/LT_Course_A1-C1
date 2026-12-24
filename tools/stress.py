import sqlite3,sys
sys.stdout.reconfigure(encoding='utf-8'); sys.stdin.reconfigure(encoding='utf-8')
c=sqlite3.connect('file:D:/_LT_LEARN/tutor_model/lookup.sqlite?mode=ro',uri=True,timeout=60)
for w in sys.stdin.read().split():
    a={r[0] for r in c.execute('select stressed from lemma where word=? and stressed is not null',(w,))}
    b={(r[0],r[1],r[2]) for r in c.execute('select f.stressed,f.slot,l.word from form f join lemma l on l.id=f.lemma_id where f.form=?',(w,))}
    b2=sorted({x[0] for x in b if x[0]}); s=sorted({x[1] for x in b if x[0]})[:4]
    print(w,'L',*sorted(a),'| F',*b2,s, '' if a or b else 'NOT FOUND')
