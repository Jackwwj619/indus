const $ = s => document.querySelector(s);
const all = s => Array.from(document.querySelectorAll(s));
for (const el of all('.tex')) {
  if (!window.katex) break;
  katex.render(el.textContent, el, {displayMode:el.classList.contains('block'),throwOnError:false,strict:'ignore',trust:false});
}
const dm=$('#theme');
function labelTheme(){
  dm.setAttribute('aria-label', document.documentElement.dataset.theme==='dark'?'切换浅色模式':'切换深色模式');
  dm.title=dm.getAttribute('aria-label');
}
labelTheme();
dm.onclick=()=>{
  const next=document.documentElement.dataset.theme==='dark'?'light':'dark';
  document.documentElement.dataset.theme=next;
  try{localStorage.setItem('indus-theme',next)}catch{}
  labelTheme();
};
const menu=$('#menu');
function nav(open){
  document.body.classList.toggle('open',open);
  menu.setAttribute('aria-expanded',open);
}
menu.onclick=()=>nav(!document.body.classList.contains('open'));
$('#veil').onclick=()=>nav(false);
window.matchMedia('(max-width:880px)').addEventListener('change',()=>nav(false));
const current=$('#sidebar [aria-current]');
if(current && current.offsetTop>$('#sidebar').clientHeight-55)$('#sidebar').scrollTop=current.offsetTop-130;
const toc=all('.toc nav a');
function position(){
  const max=document.documentElement.scrollHeight-innerHeight;
  $('#progress').style.transform='scaleX('+Math.max(0,max>0?scrollY/max:0)+')';
  const active=toc.filter(a=>$(a.hash).getBoundingClientRect().top<140).pop();
  for (const a of toc) a.classList.toggle('active',a===active);
}
position();
addEventListener('scroll',position,{passive:true});
addEventListener('resize',position);
if(document.fonts)document.fonts.ready.then(position);
const modal=$('#search'),query=$('#query'),results=$('#results');
let focus=0;
function draw(){
  const s=query.value.trim().toLowerCase();
  const hits=window.DOCS.map(d=>{
    const ti=d.title.toLowerCase().indexOf(s),i=d.text.toLowerCase().indexOf(s);
    return {...d,i,score:d.title.split('  ')[0].toLowerCase()===s?5:ti===0?4:ti>0?3:d.group.toLowerCase().includes(s)?2:i>=0?1:0};
  }).filter(d=>d.score).sort((a,b)=>b.score-a.score);
  results.replaceChildren();
  for(const item of hits){
    const a=document.createElement('a'),sub=document.createElement('small');
    a.href=item.url;a.textContent=item.title;
    if(!s||item.i<0)sub.textContent=item.group;
    else{
      const start=Math.max(item.i-19,0);
      const marker=document.createElement('mark');
      marker.textContent=item.text.slice(item.i,item.i+s.length);
      sub.append((start?'…':'')+item.text.slice(start,item.i),marker,item.text.slice(item.i+s.length,item.i+s.length+50)+'…');
    }
    a.append(sub);results.append(a);
  }
  if(!hits.length)results.textContent='未找到相关场景，试试工序、行业或编号。';
  focus=0;selection(false);modal.scrollTop=0;
}
function selection(scroll=true){
  const links=all('#results a');
  links.forEach((a,i)=>a.setAttribute('aria-selected',i===focus));
  if(scroll&&links[focus]){
    let link=links[focus],top=link.offsetTop-modal.scrollTop;
    if(top<$('dialog form').offsetHeight)modal.scrollTop=link.offsetTop-$('dialog form').offsetHeight;
    else if(top+link.offsetHeight>modal.clientHeight)modal.scrollTop+=top+link.offsetHeight-modal.clientHeight;
  }
}
function search(){nav(false);query.value='';modal.showModal();draw();query.focus()}
$('#find').onclick=search;
query.oninput=draw;
modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
query.onkeydown=e=>{
  let links=all('#results a');
  if(e.key==='Enter'){e.preventDefault();links[focus]?.click()}
  if(links.length && ['ArrowUp','ArrowDown'].includes(e.key)){
    e.preventDefault();focus=(focus+(e.key==='ArrowUp'?-1:1)+links.length)%links.length;selection();
  }
};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if(modal.open){e.preventDefault();modal.close()}
    nav(false);
    return;
  }
  if(modal.open||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
  if(e.key==='/'||((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k')){e.preventDefault();search()}
});
const jump=$('.jump');
if(jump)jump.addEventListener('click',e=>{
  if(e.target.closest('a'))jump.open=false;
});
if ($('#group')) {
  const filters = all('.filters select');
  function filter() {
    let count = 0;
    for (const a of all('.entry')) {
      a.hidden = filters.some(f => f.value && f.value !== a.dataset[f.id]);
      if (!a.hidden) count++;
    }
    $('#count').textContent = count + ' 项';
    $('#empty').hidden = count > 0;
    $('#empty span').textContent = $('#subgroup').value.startsWith('C3 ')
      ? '诊断与恢复暂时没有确定的场景。' : '没有符合这些条件的场景。';
    position();
  }
  for (const f of filters) f.onchange = filter;
  $('#reset').onclick = () => { filters.forEach(f => f.value = ''); filter(); };
  filter();
  addEventListener('pageshow', filter);
}
