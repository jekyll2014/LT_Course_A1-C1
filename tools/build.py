"""One bilingual source (<level>/source) -> two markdown editions (<level>/ru, <level>/en). usage: python build.py [u05 cp2 ...]
{ru||en}, @ru/@en/@end, WORDS..ENDWORDS, EX n rung {title}."""
import re,sys,pathlib
BASE=pathlib.Path(__file__).resolve().parents[1]
LEVELS=[('A1',16),('A2',32),('B1',48),('B2',64),('C1',72)]   # last unit of each level
def root(u):   # folder of the level that unit or checkpoint u belongs to
    n=int(u[1:]) if u[0]=='u' else 4*int(u[2:])
    return BASE/next(l for l,last in LEVELS if n<=last)
sys.stdout.reconfigure(encoding='utf-8')
def names(m):   # in English a gloss like "**Goda** Goda" says nothing: drop it
    k=[g for g in m[2].rstrip('.').split('; ') if not re.fullmatch(r'\*\*(\S.*?)(?: \(.*\))?\*\* \1',g)]
    return m[1]+'; '.join(k)+'.' if k else ''
def ed(src,L):
    i=0 if L=='ru' else 1
    out=[];mode=None;words=False;first=True
    for l in src.split('\n'):
        if l in('@ru','@en'): mode=l[1:];continue
        if l=='@end': mode=None;continue
        if mode and mode!=L: continue
        if l=='WORDS': words=True;continue
        if l=='ENDWORDS': words=False;out.append('');continue
        l=re.sub(r'\{([^{}|]*(?:\|(?!\|)[^{}|]*)*)\|\|([^{}]*)\}',lambda m:m.group(i+1),l)
        if words:
            if l.startswith('G '):
                out+=['',f'__{l[2:]}__','',f'| LT | {L.upper()} |','|---|---|']
            elif l.strip():
                p=l.split('|'); out.append(f'| **{p[0]}** | {p[1+i]} |')
            continue
        m=re.match(r'EX (\d+) (\d) (.*)$',l)
        if m:
            n,r,t=m.groups()
            l=f'**{"Упражнение" if i==0 else "Exercise"} {n}** ({"ступень" if i==0 else "rung"} {r}). {t}'
            if not l.rstrip().endswith(('.','?','!',':','**')) : l+='.'
        out.append(l)
    s='\n'.join(out)
    s=re.sub(r'(?m)^__(.+?)__',r'**\1**',s)
    if i: s=re.sub(r'(?m)^(Words for the text: )(.*)$',names,s)
    return re.sub(r'\n{3,}','\n\n',s).strip()+'\n'
if __name__=='__main__':
    for u in(sys.argv[1:] or sorted(p.stem for p in BASE.glob('*/source/*.txt'))):
        src=open(root(u)/'source'/f'{u}.txt',encoding='utf-8').read()
        for L in('ru','en'):
            s=ed(src,L); assert '||' not in s and '{' not in s,(u,L,re.findall(r'.*(?:\|\||\{).*',s)[:3])
            open(root(u)/L/f'{u}.md','w',encoding='utf-8',newline='\n').write(s)
            print(u,L,len(s))
