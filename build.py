"""Build static, subdirectory-safe IndusBench documentation. Uses only public content."""
from pathlib import Path
import re, json, hashlib
from html import escape as h
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parent
src = BASE/'content'
data = json.loads((src/'catalog.json').read_text('utf-8'))
entries = data['entries']
groups = list(zip(data['categories'],[v.split() for v in data['groups']]))
sections = [('研究指南',['index','taxonomy','selection','catalog']),*groups]
order = [key for _,ids in sections for key in ids]
comparisons = data['comparisons']
topics = order[4:]
members = {k:k.split('-') for k in topics}
parent = {job:k for k,jobs in members.items() for job in jobs}
assert set(comparisons)==set(topics)-set(entries)
assert all(len(members[k])==2 for k in comparisons)
assert len(order)==len(set(order)) and sum(map(len,members.values()))==len(entries)
assert set(parent)==set(entries)
for category,ids in groups:
    assert all(entries[job]['category']==category for k in ids for job in members[k])
pages = order + [job for k in comparisons for job in members[k]]
titles={k:r['title'] for k,r in {**entries,**comparisons}.items()}
def number(k):
    return k.replace('-', ' / ')

def modes(k):
    return list(dict.fromkeys(entries[job]['mode'] for job in members[k]))

def mode_label(k):
    return '两种方式' if len(modes(k))>1 else modes(k)[0]

titles.update(index='研究概览',selection='选题与验证',taxonomy='分类框架',catalog='场景目录')
labels={'index':'Overview','selection':'Selection criteria','taxonomy':'Taxonomy','catalog':'Scenario library'}
md=MarkdownIt('commonmark',{'html':False}).enable('table')
# Change asset URLs with the site inputs so a cached index or filter script
# cannot be paired with a new set of scenario pages.
inputs = sorted(src.glob('*.md')) + [src/'catalog.json', Path(__file__), BASE/'assets/site.css', BASE/'assets/site.js']
version = hashlib.sha256(b'\0'.join(p.read_text('utf-8').encode() for p in inputs)).hexdigest()[:12]

def url(k):
    return ('case-'+k.lower() if k in entries or k in comparisons else k)+'.html'
def name(k):
    return (f'<span class="num">{number(k)}</span>' if k in entries or k in comparisons else '')+h(titles[k])
def link(k,now):
    active=' aria-current="page"' if k==now else ''
    return f'<a href="{url(k)}"{active}>{name(k)}</a>'
def sidebar(k):
    def branch(key):
        row=link(key,k)
        if key in comparisons and parent.get(k,k)==key:
            row+='<div class="subnav">'+''.join(link(job,k) for job in members[key])+'</div>'
        return row
    return ''.join('<section><h2>'+h(label)+'</h2>'+''.join(branch(key) for key in ids)+'</section>' for label,ids in sections)
def render(raw):
    # Protect math and monetary delimiters while Markdown processes its own syntax.
    tokens=[]
    def save(m):
        x=m.group()
        if x.startswith(chr(96)):return x
        n=len(tokens)
        display=x.startswith('$$')
        tex=x[2:-2] if display else x[1:-1]
        tokens.append('<span class="tex'+(' block' if display else '')+'">'+h(tex)+'</span>')
        return f'MATHEXPR{n:04d}END'
    marked=re.sub(r'\x60[^\x60\n]*\x60|\$\$[^\n]*?\$\$|\$[^\n$]+?\$',save,raw)
    text=md.render(marked).replace('&lt;br&gt;', '<br>')
    for n,t in enumerate(tokens):
        text=text.replace(f'MATHEXPR{n:04d}END',t)
    doc=BeautifulSoup(text,'html.parser')
    for t in doc.select('table'):
        t.wrap(doc.new_tag('div',attrs={'class':'tablewrap','tabindex':'0','role':'region','aria-label':'数据表格'}))
    for a in doc.find_all('a',href=True):
        if urlsplit(a['href']).scheme in ('http','https'):
            a['rel']='noopener noreferrer'
            a['target']='_blank'
    for node in doc.find_all(['h2','h3']):
        if node.find_next_sibling() is None or node.name=='h3' and node.find_next_sibling().name in ('h2','h3'):
            node.decompose()
    return str(doc)

def cards():
    items=[
       ('catalog',f'浏览 {len(topics)} 个场景','按工作内容和交付方式查找工单。'),
       ('01','从一张备件工单读起','机器换了轴，旧图上哪些尺寸得跟着改？'),
       ('taxonomy','为什么合并这五组？','哪些判断相同，哪些差异值得单列？'),
       ('selection','哪些场景值得留下？','怎样核实需求，怎样发现参考答案里的错误？')]
    return '<div class="cards">'+''.join(f'<a class="card" href="{url(k)}"><span class="arrow">→</span><strong>{title}</strong><p>{s}</p></a>' for k,title,s in items)+'</div>'
def library():
    rows=[]
    for k in topics:
        item=comparisons.get(k) or entries[k]
        label=mode_label(k)
        category=entries[members[k][0]]['category']
        examples=f'<span class="examples">{h(item["examples"])}</span>' if k in comparisons else ''
        rows.append(f"""<a href="{url(k)}" class="entry" data-group="{h(category)}" data-mode="{' '.join(modes(k))}">
          <span class="num">{number(k)}</span><span><strong>{h(item['title'])}</strong>{examples}<small>{h(item['blurb'])}</small></span>
          <span class="tag {'live' if label=='在线值守' else ''}">{label}</span><span class="arrow">→</span></a>""")
    def select(label,attr,options):
        return f'<select id="{attr}" aria-label="{label}"><option value="">{label}</option>'+''.join(f'<option>{o}</option>' for o in options)+'</select>'
    return '<h2>全部场景</h2><div class="filters">'+select('工作内容','group',data['categories'])+select('交付方式','mode',dict.fromkeys(v['mode'] for v in entries.values()))+'<span id="count" aria-live="polite">'+str(len(topics))+' 项</span></div><div class="library">'+''.join(rows)+'</div><p id="empty" hidden>没有匹配的场景。<button type="button" id="reset">重置筛选</button></p>'
def paginate(k,step):
    i=order.index(parent.get(k,k))+step
    if i<0 or i>=len(order):return '<span></span>'
    dst=order[i]
    return f'<a href="{url(dst)}"><small>{"← 上一项" if step<0 else "下一项 →"}</small><b>{name(dst)}</b></a>'
def page(k):
    raw=(src/(k+'.md')).read_text('utf-8')
    head,body=raw.split('\n',1)
    title=head.removeprefix('# ')
    detail=entries.get(k)
    if detail:
        desc=detail['summary']
        topic=parent[k]
        where=h(detail['category'])
        kind='候选场景'
        if topic!=k:
            where=f'<a href="{url(topic)}">{h(titles[topic])}</a>'
            kind='行业工单'
        article=f"""<div class="trail"><a href="catalog.html">场景目录</a><span>/</span>{where}</div>
        <div class="eyebrow">Case {k} <i></i> {h(detail['mode'])} <i></i> {kind}</div>
        <h1>{h(title)}</h1><p class="lead">{h(desc)}</p>
        <div class="note"><strong>想问问从业者</strong><p>{h(detail['ask'])}</p></div>"""
        if topic!=k:
            other=next(i for i in members[topic] if i!=k)
            article+=f'<p class="related"><a href="{url(topic)}">一起看这两份工单</a> · <a href="{url(other)}">{other} {h(titles[other])} →</a></p>'
        if k=='11':
            article+='<p class="related"><a href="taxonomy.html#s2">航班恢复和车间排产有什么不同？</a></p>'
        article+=render(body)
        article+=f'<p class="occupation">相关职业与行业　{h(detail["occupation"])}</p>'
    elif k in comparisons:
        desc,more=body.strip().split('\n\n',1)
        jobs=''.join(f'<a class="card" href="{url(i)}"><span class="arrow">→</span><strong>{name(i)}</strong><p>{h(entries[i]["mode"])} · 查看工单全文</p></a>' for i in members[k])
        article=f"""<div class="trail"><a href="catalog.html">场景目录</a><span>/</span>{h(entries[members[k][0]]['category'])}</div>
        <div class="eyebrow">{number(k)} <i></i> 两份工单 <i></i> {'暂时合并' if k=='04-08' else '一个候选场景'}</div>
        <h1>{h(title)}</h1><p class="lead">{h(desc)}</p><div class="cards">{jobs}</div>"""
        article+=render(more)
    else:
        first,more=body.strip().split('\n\n',1)
        desc=first
        mark='<img src="assets/mark.svg" width="86" height="86" alt="">' if k=='index' else ''
        article=f'<div class="intro">{mark}<div class="eyebrow">{labels[k]}</div></div><h1>{h(title)}</h1><p class="lead">{h(first)}</p>'
        if k=='index':
            second,more=more.split('\n\n',1)
            article+='<p class="deck">'+h(second)+'</p>'
        if k=='catalog':article+=library()
        if k=='index':article+=cards()
        article+=render(more)
    doc=BeautifulSoup(article,'html.parser')
    toc=[]
    for n,t in enumerate(doc.find_all('h2'),1):
        t['id']='s'+str(n)
        caption=t.get_text(strip=True)
        toc.append(f'<a href="#s{n}">{h(caption)}</a>')
        a=doc.new_tag('a',href=f'#s{n}',attrs={'class':'anchor','aria-label':'链接至'+caption})
        a.string='#'
        t.append(a)
    if detail:
        assert len(toc)==7 and all(t.get_text().startswith(f'{n}.') for n,t in enumerate(doc.find_all('h2'),1)), k
    text=doc.get_text(' ',strip=True)
    if len(toc)>2:
        jump=BeautifulSoup('<details class="jump"><summary>本页目录</summary><nav>'+''.join(toc)+'</nav></details>','html.parser')
        doc.select_one('.note' if detail else '.lead').insert_after(jump)
    hasmath=bool(doc.select('.tex'))
    section=entries[members[parent.get(k,k)][0]]['category'] if k in entries or k in comparisons else '研究指南'
    search_title=(number(k)+'  ' if k in entries or k in comparisons else '')+titles[k]
    if k in comparisons:
        search_title+=' · '+comparisons[k]['examples']
    search.append({'url':url(k),'title':search_title,
                   'group':section,'text':text})
    math='<link rel="stylesheet" href="assets/math/katex.min.css"><script defer src="assets/math/katex.min.js"></script>' if hasmath else ''
    html=f"""<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h('场景提案' if k=='index' else title)} · IndusBench</title><meta name="description" content="{h(desc)}">
<meta name="color-scheme" content="light dark"><link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="preload" href="assets/google-sans.woff2" as="font" crossorigin>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('indus-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch(e){{}}</script>
{math}<link rel="stylesheet" href="assets/site.css?v={version}">
<script src="assets/search-index.js?v={version}" defer></script><script src="assets/site.js?v={version}" defer></script></head>
<body class="{'home' if k=='index' else 'detail'}">
<a href="#main" class="skip">跳至正文</a><div id="progress"></div>
<header class="bar">
<a class="brand" href="index.html"><img src="assets/mark.svg" width="39" height="39" alt="">IndusBench <span>Docs</span></a>
<button id="find" aria-label="搜索文档"><svg viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><span>搜索文档</span><kbd>/</kbd></button>
<div class="actions"><a class="github" href="https://github.com/Jackwwj619/indus" rel="noopener">GitHub <span aria-hidden="true">↗</span></a>
<button id="theme" aria-label="切换主题"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2.2 2.2M18 18l2 2M4 20l2-2M18 6l2-2"/></svg></button>
<button id="menu" aria-label="场景导航" aria-controls="sidebar" aria-expanded="false"><svg viewBox="0 0 24 24"><path d="M3 5h18M3 12h18M3 19h18"/></svg></button>
</div></header>
<div id="veil"></div><div class="layout"><aside id="sidebar"><nav aria-label="站点目录">{sidebar(k)}</nav><a class="mobile-repo" href="https://github.com/Jackwwj619/indus">GitHub ↗</a></aside>
<main id="main"><article>{doc}</article><nav class="pager" aria-label="相邻页面">{paginate(k,-1)}{paginate(k,1)}</nav></main>
<aside class="toc"><strong>本页目录</strong><nav>{''.join(toc)}</nav><a href="#main" class="up">↑ 回到顶部</a></aside></div>
<dialog id="search" aria-label="搜索文档"><form method="dialog"><input type="search" id="query" autocomplete="off" placeholder="按场景、编号或正文搜索" aria-label="搜索关键词"><button>关闭</button></form><div id="results"></div></dialog>
</body></html>\n"""
    (BASE/url(k)).write_text(html,encoding='utf-8',newline='\n')
search=[]
for k in pages:page(k)
(BASE/'assets/search-index.js').write_text('window.DOCS='+json.dumps(search,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8',newline='\n')
print(len(pages),'pages written,',len(topics),'scenarios,',len(entries),'work orders')
