// The pages are complete without this file; it adds saved choices, the answers panel, checking, progress and search.
{
const $=i=>document.getElementById(i),root=document.documentElement,D=JSON.parse($('data').textContent),{lang,id,ui}=D;
// choices live in cookies for a year; where a browser refuses cookies (a page opened from disk), in localStorage
const cookie=k=>{try{return document.cookie.match(new RegExp('(?:^|; )lt-book-'+k+'=([^;]*)'))?.[1]}catch{}};
const save=(k,v)=>{try{document.cookie=`lt-book-${k}=${v};max-age=31536000;path=/;SameSite=Lax`}catch{}if(cookie(k)!==v)try{localStorage['lt-book-'+k]=v}catch{}};
const saved=k=>{const c=cookie(k);if(c!==undefined)return c;try{return localStorage['lt-book-'+k]}catch{}};
const done=new Set((saved('done')||'').split('.').filter(Boolean));       // finished units and checkpoints
const file=i=>(i[0]==='u'?'unit-'+i.slice(1):'checkpoint-'+i.slice(2))+'.html',label=i=>i[0]==='u'?`${ui.unit} ${i.slice(1)}`:`${ui.cp} ${i.slice(2)}`;
save('lang',lang);

// theme
const dark=()=>getComputedStyle(root).colorScheme==='dark'||getComputedStyle(root).colorScheme!=='light'&&matchMedia('(prefers-color-scheme:dark)').matches;
const modes=[...document.querySelectorAll('.mode')],draw=()=>{const d=dark();for(const b of modes){b.textContent=d?'☀':'☾';b.title=d?ui.light:ui.dark;b.setAttribute('aria-label',b.title)}};
for(const b of modes)b.onclick=()=>{root.dataset.mode=dark()?'light':'dark';save('mode',root.dataset.mode);draw()};
draw();

// first-visit notice
if(saved('notice')!=='1'){$('note').hidden=false;$('note').querySelector('button').onclick=()=>{save('notice','1');$('note').hidden=true}}

if(id||D.tables){
  if(id)save('last',id);
  // sections menu; the language link keeps the section
  const side=$('side'),links=[...side.querySelectorAll(':scope>a')],heads=[...document.querySelectorAll('article h2')],other=[...document.querySelectorAll('.lang')],plainUrl=other[0].getAttribute('href');
  const menu=v=>{side.classList.toggle('on',v);$('menu').setAttribute('aria-expanded',v)};
  $('menu').onclick=()=>menu(!side.classList.contains('on'));
  addEventListener('click',e=>{if(side.classList.contains('on')&&(e.target.closest('#side>a')||!e.target.closest('#side,#menu')))menu(false)});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&side.classList.contains('on')){e.stopImmediatePropagation();menu(false);$('menu').focus()}});
  const mark=()=>{const k=heads.findLastIndex(h=>h.getBoundingClientRect().top<140),old=side.querySelector('[aria-current]'),a=links[k];
    if(a===(old??undefined))return;old?.removeAttribute('aria-current');for(const o of other)o.setAttribute('href',plainUrl+(k<0?'':'#s'+k));
    if(a){a.setAttribute('aria-current','true');const t=a.offsetTop-side.scrollTop;if(t<0||t>side.clientHeight-60)side.scrollTop=a.offsetTop-80}};
  addEventListener('scroll',mark,{passive:true});mark();
  // open the page at the address, once the fonts have set the height of the text
  if(location.hash)document.fonts.ready.then(()=>{const h=$(location.hash.slice(1));if(h&&Math.abs(h.getBoundingClientRect().top)<900)h.scrollIntoView()});
}
if(id){
  const side=$('side');
  // answers panel
  let open=saved('answers')==='1';
  const set=v=>{open=v;$('key').hidden=!v;$('ans').setAttribute('aria-expanded',v);root.classList.toggle('open',v)},shut=()=>{set(false);save('answers','0');$('ans').focus()};
  $('ans').onclick=()=>{set(!open);save('answers',open?'1':'0')};$('key').querySelector('.shut').onclick=shut;set(open);
  addEventListener('keydown',e=>{if(e.key==='Escape'&&open&&!side.classList.contains('on'))shut()});
  // finished
  const b=$('done'),show=()=>{const v=done.has(id);b.setAttribute('aria-pressed',v);b.textContent=v?'✓ '+ui.finished:ui.finish};
  b.onclick=()=>{done.has(id)?done.delete(id):done.add(id);save('done',[...done].join('.'));show()};show();

  // gap exercises: the letters bar, Check, a mark at every gap
  const norm=s=>s.normalize('NFC').toLowerCase().replace(/[.,!?;:„“"]/g,' ').replace(/\s+/g,' ').trim(),bare=s=>norm(s).normalize('NFD').replace(/\p{M}/gu,'');
  let at;
  for(const box of document.querySelectorAll('.try')){
    const gaps=[...document.querySelectorAll(`.gap[data-x="${box.dataset.x}"]`)],out=box.querySelector('output');
    const test=()=>{let ok=0;for(const g of gaps){const say=g.nextElementSibling,v=norm(g.value),a=g.dataset.a.split('|');g.classList.remove('ok','no');say.className='say';say.textContent='';g.removeAttribute('aria-invalid');
        if(!v)continue;const y=a.some(x=>norm(x)===v);ok+=y;g.classList.add(y?'ok':'no');say.classList.add(y?'ok':'no');g.setAttribute('aria-invalid',!y);say.textContent=y?'✓':a.some(x=>bare(x)===bare(v))?ui.letters:'✗'}
      out.textContent=`${ok} ${ui.of} ${gaps.length}`};
    box.querySelector('button').onclick=test;
    for(const g of gaps){g.addEventListener('keydown',e=>{if(e.key==='Enter'){const n=gaps[gaps.indexOf(g)+1];n?n.focus():test()}});
      g.addEventListener('focus',()=>{at=g;if(box.nextElementSibling?.className==='keys')return;document.querySelector('.keys')?.remove();const k=document.createElement('div');k.className='keys';k.setAttribute('role','group');k.setAttribute('aria-label',ui.lt);
        for(const c of 'ąčęėįšųūž'){const b=document.createElement('button');b.type='button';b.lang='lt';b.textContent=c;b.onmousedown=e=>e.preventDefault();b.onclick=()=>{at.focus();at.setRangeText(c,at.selectionStart,at.selectionEnd,'end')};k.append(b)}box.after(k)})}
  }
}else if($('q')){
  // contents: continue, finished marks, search
  const last=saved('last'),go=document.querySelector('.go');
  if(last&&/^(u|cp)\d+$/.test(last)){go.textContent=`${ui.go_on}: ${label(last)}`;go.setAttribute('href',file(last))}
  for(const s of document.querySelectorAll('.lv')){const li=[...s.querySelectorAll('li')],n=li.filter(l=>{const d=done.has(l.dataset.id);l.classList.toggle('done',d);if(d)l.firstChild.title=ui.finished;return d}).length;s.querySelector('.n').textContent=n?`${ui.finished}: ${n} ${ui.of} ${li.length}`:''}
  const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase(),q=$('q'),hits=$('hits');let ready;
  const need=()=>ready??=new Promise((ok,no)=>{const s=document.createElement('script');s.src=D.search;s.onload=ok;s.onerror=()=>{ready=undefined;s.remove();no()};document.head.append(s)});
  const el=(t,x,p)=>{const e=document.createElement(t);if(x)e.textContent=x;p?.append(e);return e};
  const look=async()=>{
    const w=fold(q.value.trim());if(w.length<2){hits.replaceChildren();return}
    try{await need()}catch{hits.replaceChildren(el('p',ui.fail));return}
    if(w!==fold(q.value.trim()))return;
    const end=c=>c===undefined||/[^\p{L}]/u.test(c),rank=r=>{const i=r[2].indexOf(w);return i<0?9:i===0?(end(r[2][w.length])?0:1):end(r[2][i-1])?2:3};
    const found=window.bookSearch.map(r=>[rank(r),r]).filter(h=>h[0]<9).sort((a,b)=>a[0]-b[0]),p=el('p',found.length?`${ui.found}: ${found.length}`:ui.none),ul=el('ul');p.setAttribute('role','status');
    for(const [,r] of found.slice(0,30)){const a=el('a','',el('li','',ul)),s=el('span','',a);a.href=file(r[3])+'#s'+r[4];if(r[1]){el('b',r[0],s).lang='lt';s.append(' '+r[1])}else s.textContent=r[0];el('small',label(r[3]),a)}
    hits.replaceChildren(p,ul)};
  q.oninput=look;if(q.value)look();if(location.hash==='#search')q.focus();
}
}
