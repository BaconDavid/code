import io
from install_pdfs import *
from html.parser import HTMLParser
from urllib.parse import quote,unquote
from collections import Counter
d=collect()
assert set(papers)==set(d)
app=base/'附录'
support=app/'检索与核对'
support.mkdir(exist_ok=True,parents=True)
def write_new(f,b):
 if isinstance(b,str):b=b.encode()
 if f.exists() and f.read_bytes()==b:return
 with f.open('xb') as w:w.write(b)
def esc(s):return html.escape(s,quote=True)
def link(href,name):return '<a href="'+esc(quote(href,safe='/'))+'">'+esc(name)+'</a>'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
variants={4:'bioRxiv v1 · 公开全文重新排版',7:'bioRxiv v1 · 清单链接为 v2',10:'arXiv v2 · ICLR 2026 会议稿',11:'arXiv v2',13:'bioRxiv v1 · PMC 存档',16:'bioRxiv v1',21:'UCL 作者接收稿',25:'arXiv v2',32:'期刊 HTML 全文重新排版',36:'arXiv v1'}
def version(i):return variants.get(i,'期刊 PDF')
def localtitle(i):return papers[i][3] if i!=4 else 'TEDlm: domain-centric protein language models with optional structural pre-training'
def mkrow(i):
 x=d[i]
 return [f'{i:02}',papers[i][2],localtitle(i),version(i),filename(i),x['n'],x['size'],papers[i][8],x['url'],x['sha']]
f=io.StringIO(newline='');w=csv.writer(f);w.writerow(['编号','方法','本地论文题名','文件版本','PDF 文件名','页数','字节数','原清单论文链接','本地 PDF 来源或重新排版底本','SHA-256'])
for i in papers:w.writerow(mkrow(i))
write_new(app/'下载核对表.csv',f.getvalue().encode('utf-8-sig'))
doc=P('index.html').read_text()
head=doc.split('<h2>三个最接近的入口')[0]
start=doc.index('<section class="opts">')
end=doc.index('<footer id="evidence">')
content=doc[start:end]
def insert(m):
 row=m.group(0);i=int(re.search(r'· (\d\d)　',row)[1])
 v=d[i]
 opener='<div class="ll">'+link(filename(i),'本地 PDF · '+str(v['n'])+' 页')+'</div><small>'+esc(version(i))+'</small>'
 if i in [4,32]:
  stub='04 - TEDlm - bioRxiv' if i==4 else '32 - CATH and TED - NAR'
  opener+='<div>'+link('附录/'+stub+' - 补充材料.pdf','补充 PDF')+link('附录/可离线阅读的原文/'+stub+'.html','离线网页')+'</div>'
 row=row.replace('</b><p>', '</b>'+opener+'<p>',1).replace('>论文</a>','>原文链接</a>')
 return row
content=re.sub('<tr data-g=.*?</tr>',insert,content,flags=re.S)
assert content.count('本地 PDF · ')==38
pgs=sum(y['n'] for y in d.values())
tagline=f'<div class="eyebrow">论文下载索引　/　2026 年 12 月 25 日　·　共 {len(papers)} 篇主文，{pgs} 页</div><h1>蛋白质结构域与语言模型</h1>'
note='<p>38 篇主文按原清单编号排列。点击“本地 PDF”即可离线打开。第 04 篇依据 TEDlm 预印本全文，第 32 篇依据 CATH 和 TED 的期刊网页，两份均按 CC BY 4.0 许可重新排版并附原图、数据表和补充 PDF。第 07 篇保存 v1，原链接指向 v2。第 21 篇保存作者接收稿。PUFFIN 主目录收录期刊版，附录另存预印本。</p>'
nav='<nav>'+link('附录/方法比较与研究笔记.html','方法比较与核查记录')+link('附录/下载核对表.csv','版本和来源 CSV')+link('附录/检索与核对/domain_models.csv','方法清单 CSV')+link('附录/SHA256SUMS.txt','校验值')+'</nav>'
styles=head.split('<main>')[0].replace('未知蛋白的结构域嵌入 | 方法与证据','结构域论文 | 本地索引').replace('</style>','.ll a{background:#00625e;color:white;padding:5px 10px;border-radius:5px;margin:6px 0;text-decoration:none}td:first-child{min-width:215px}.ll a:hover{background:#063e4b}td small{line-height:1.5}</style>')
page=styles+'<main><header>'+tagline+note+nav+'</header>'+content+'<footer>本地核对日期为 2026 年 12 月 25 日。两篇重排版与出版社 PDF 页码不同，引用时请按各篇 DOI 回到论文原始版本。第 04 篇发表后题名有所变更，文件名沿用期刊题名。第 32 篇数据表中的样本量按照原文保留。</footer>'+doc[doc.index('</main><script>'):]
index=base/'00 - 结构域论文索引.html'
class Verify(HTMLParser):
 def __init__(self,folder):
  super().__init__();self.root=folder
 def handle_starttag(self,tag,attrs):
  for k,href in attrs:
   if k in ('href','src') and not href.startswith(('http','#','data:')):
    assert (self.root/unquote(href)).is_file(),href
for v in sorted(set(re.findall(r'(?:href|src)="(?!http|#)([^"]+)"',doc))):
 path=P(v)
 assert path.exists() and '..' not in path.parts
 dst=support/path
 dst.parent.mkdir(exist_ok=True,parents=True)
 write_new(dst,path.read_bytes())
 doc=doc.replace('="'+v+'"','="检索与核对/'+v+'"')
doc=doc.replace('方法与证据页不包含这 38 项的全文合集。','<a href="../00%20-%20结构域论文索引.html">返回 38 篇论文的离线索引</a>。')
doc=doc.replace('详见上方证据说明','详见上方证据说明')
for p in sorted(P('search').glob('*.src')):
 (support/'search').mkdir(exist_ok=True);write_new(support/p,p.read_bytes())
for p in sorted(P('search').glob('ref??.txt')):write_new(support/p,p.read_bytes())
for v in ['benchmark_all_domains.csv','benchmark_query.lst','benchmark_target.lst','benchmark_README.md','benchmark.xml']:
 p=P('search')/v
 if p.exists():write_new(support/p,p.read_bytes())
write_new(app/'方法比较与研究笔记.html',doc)
write_new(index,page)
allpdf=sorted(base.rglob('*.pdf'))
hashes=[(sha(x),x.relative_to(base)) for x in allpdf]
assert len(hashes)==len({q[0] for q in hashes})
write_new(app/'SHA256SUMS.txt',''.join(f'{k}  {x}\n' for k,x in hashes))
print('Papers',len(d),pgs,sum(v['size'] for v in d.values())/1048576)
print('All PDFs',len(allpdf),sum(p.stat().st_size for p in allpdf)/1048576)
print('Index links verified',index)


Verify(base).feed(page);Verify(app).feed(doc)
