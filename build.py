"""Build static, subdirectory-safe IndusBench documentation. Uses only public content."""
from pathlib import Path
import re, json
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
assert len(order)==len(set(order)) and set(order[4:])==set(entries)
titles={k:r['title'] for k,r in entries.items()}
titles.update(index='研究概览',selection='选题与验证',taxonomy='分类框架',catalog='场景目录')
labels={'index':'Overview','selection':'Selection criteria','taxonomy':'Taxonomy','catalog':'Scenario library'}
md=MarkdownIt('commonmark',{'html':False}).enable('table')
def url(k):
    return ('case-'+k.lower() if k in entries else k)+'.html'
def name(k):
    return (f'<span class="num">{k}</span>' if k in entries else '')+h(titles[k])
def link(k,now):
    active=' aria-current="page"' if k==now else ''
    return f'<a href="{url(k)}"{active}>{name(k)}</a>'
def sidebar(k):
    return ''.join('<section><h2>'+h(label)+'</h2>'+''.join(link(key,k) for key in ids)+'</section>' for label,ids in sections)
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
    text=md.render(marked)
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
       ('taxonomy','分类框架','从七类工作活动和三种交接方式看任务覆盖。'),
       ('selection','选题与验证','用六项指标和五级证据判断场景是否值得保留。'),
       ('catalog','场景目录','按工作活动和研究状态筛选全部 24 个场景。'),
       ('01','案例 · 3D 打印备件','从旧图纸到试制件，查看一份完整的任务委托。')]
    return '<div class="cards">'+''.join(f'<a class="card" href="{url(k)}"><span class="arrow">→</span><strong>{title}</strong><p>{s}</p></a>' for k,title,s in items)+'</div>'
def library():
    rows=[]
    for k,item in entries.items():
        rows.append(f"""<a href="{url(k)}" class="entry" data-group="{item['category']}" data-state="{item['status']}">
          <span class="num">{k}</span><span><strong>{h(item['title'])}</strong><small>{item['category']} · {item['mode']}</small></span>
          <span class="tag {'ready' if item['status']=='试点' else ''}">{item['status']}</span><span class="arrow">→</span></a>""")
    def select(label,attr,options):
        return f'<select id="{attr}" aria-label="{label}"><option value="">{label}</option>'+''.join(f'<option>{o}</option>' for o in options)+'</select>'
    return '<h2>全部场景</h2><div class="filters">'+select('全部工作活动','group',data['categories'])+select('全部状态','state',dict.fromkeys(v['status'] for v in entries.values()))+'<span id="count" aria-live="polite">24 项</span></div><div class="library">'+''.join(rows)+'</div><p id="empty" hidden>没有匹配的场景。<button type="button" id="reset">重置筛选</button></p>'
def paginate(k,step):
    i=order.index(k)+step
    if i<0 or i>=len(order):return '<span></span>'
    dst=order[i]
    return f'<a href="{url(dst)}"><small>{"← 上一篇" if step<0 else "下一篇 →"}</small><b>{name(dst)}</b></a>'
def page(k):
    raw=(src/(k+'.md')).read_text('utf-8')
    head,body=raw.split('\n',1)
    title=head.removeprefix('# ')
    detail=entries.get(k)
    if detail:
        desc=detail['summary']
        article=f"""<div class="trail"><a href="catalog.html">场景目录</a><span>/</span>{detail['category']}</div>
        <div class="eyebrow">Case {k} <i></i> {detail['mode']} <i></i> {detail['status']}</div>
        <h1>{h(title)}</h1><p class="lead">{h(desc)}</p>
        <div class="note"><strong>还需要判断什么</strong><p>{h(detail['test'])}</p>
        <strong>需要补充的依据</strong><p>{h(detail['risk'])}</p></div>"""
        if k=='16':article+='<p class="warning">本题跨越多个决策主体，已移出岗位评测。下文保留策略模拟的原始设想。</p>'
        article+=render(body)
    else:
        first,more=body.strip().split('\n\n',1)
        desc=first
        mark='<img src="assets/mark.svg" width="86" height="86" alt="">' if k=='index' else ''
        article=f'<div class="intro">{mark}<div class="eyebrow">{labels[k]}</div></div><h1>{h(title)}</h1><p class="lead">{h(first)}</p>'
        if k=='index':
            second,more=more.split('\n\n',1)
            article+='<p class="deck">'+h(second)+'</p>'+cards()
        if k=='catalog':article+=library()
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
    text=doc.get_text(' ',strip=True)
    hasmath=bool(doc.select('.tex'))
    search.append({'url':url(k),'title':(k+'  ' if k in entries else '')+titles[k],
                   'group':detail['category'] if detail else '研究指南','text':text})
    math='<link rel="stylesheet" href="assets/math/katex.min.css"><script defer src="assets/math/katex.min.js"></script>' if hasmath else ''
    html=f"""<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)} · IndusBench</title><meta name="description" content="{h(desc)}">
<meta name="color-scheme" content="light dark"><link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="preload" href="assets/google-sans.woff2" as="font" crossorigin>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('indus-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch(e){{}}</script>
{math}<link rel="stylesheet" href="assets/site.css">
<script src="assets/search-index.js" defer></script><script src="assets/site.js" defer></script></head>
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
for k in order:page(k)
(BASE/'assets/search-index.js').write_text('window.DOCS='+json.dumps(search,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8',newline='\n')
print(len(order),'pages written')
