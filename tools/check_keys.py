"""Check the answer keys of the built units and checkpoints against their exercises.
usage: python -X utf8 check_keys.py   (all levels, both editions)"""
import re,glob,pathlib,collections
R=pathlib.Path(__file__).resolve().parent.parent
W=lambda s:sorted(re.findall(r'\w+',re.sub(r'\([^)]*\)','',s).lower()))
B=lambda s:' '.join(re.findall(r'\*\*(.+?)\*\*',s))
def items(t):   # numbered list, or numbers inside one line
    v=re.findall(r'(?m)^(\d+)\. (.+)$',t)
    if not v:v=re.findall(r'(?:^|\s|· )(\d+) (\*\*.+?)(?=(?: · | )\d+ \*\*|$)',re.sub(r'\s+',' ',t))
    return {int(a):b for a,b in v}
def keyitems(c):return {int(a):b for a,b in re.findall(r'(?:^|· |\| )(\d+)\)? (.+?)(?= · \d+\)? |$)',c.strip())}
bad=collections.Counter();n=0
def say(*a):bad[a[1]]+=1;print(*a)
def main():
    global n
    for f in sorted(glob.glob(str(R/'*/*/u*.md'))):
        p=pathlib.Path(f);ed=p.parent.name
        if ed not in('en','ru'):continue
        t=p.read_text(encoding='utf-8');n+=1;tag=ed+' '+p.stem
        ex={int(a):b for a,b in re.findall(r'(?ms)^\*\*(?:Exercise|Упражнение) (\d+)\*\*(.*?)(?=^\*\*(?:Exercise|Упражнение) \d+\*\*|^## )',t)}
        if sorted(ex)!=list(range(1,17)):say(tag,'EXERCISES',sorted(ex))
        k=re.split(r'(?m)^## (?:Answers|Ответы)',t)[-1]
        key={a:b for a,b in re.findall(r'(?m)^\| (\d+|Test|Тест) \| (.*) \|$',k)}
        miss=[i for i in map(str,[*range(1,11),12,13,14]) if i not in key]
        if miss:say(tag,'KEY ROWS',miss)
        T=keyitems(key.get('Test',key.get('Тест','')))
        if sorted(T)!=list(range(1,21)):say(tag,'TEST KEY',sorted(T))
        rows=re.findall(r'(?m)^\| (\d+) \| ',re.split(r'(?m)^## (?:Step 6|Шаг 6)',t)[-1].split('\n## ')[0])
        if list(map(int,rows))!=list(range(1,21)):say(tag,'TEST ROWS',rows)
        for i in(4,5,6,9,10,12,13,14):
            a=items(ex.get(i,''));b=keyitems(key.get(str(i),''))
            if a and len(a)!=len(b):say(tag,'COUNT',i,len(a),len(b),key.get(str(i),'')[:90]);continue
            for j in a:
                if j not in b:continue
                q,s=B(a[j]),B(b[j])
                if i==4 and s and s not in q:say(tag,'ODD',j,q,'=>',s)
                if i==6 and s and '/' in q and not set(W(s))<=set(W(q)):say(tag,'CHOICE',j,q,'=>',s)
                if i==12 and W(q)!=W(s.split('(')[0]):say(tag,'ORDER',j,q,'=>',s)
                if i==14 and W(q)==W(s) and re.sub(r'\W','',q)==re.sub(r'\W','',s):say(tag,'NO MISTAKE',j,q,'=>',s)
    for f in sorted(glob.glob(str(R/'*/*/cp*.md'))):
        p=pathlib.Path(f)
        if p.parent.name not in('en','ru'):continue
        t=p.read_text(encoding='utf-8');n+=1;tag=p.parent.name+' '+p.stem
        k=re.split(r'(?m)^## (?:Answers|Ответы)',t)[-1]
        for a,b in re.findall(r'(?m)^\| ([A-E]) \| (.*) \|$',k):
            x=len(re.findall(r'(?:^|· |\| )(\d+) ',b));want=8 if a=='A' else 10
            if x!=want:say(tag,'CP KEY',a,x,b[:120])
    print(n,'files',dict(bad))
main()
