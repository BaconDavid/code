import html,hashlib,csv,json,io,re,collections
from pathlib import Path as P
from verify_sources import files
from html.parser import HTMLParser
groups=dict(A='整链自动分段与编码',B='域和子结构编码器',C='注释、切分与局部单元',D='域标识、架构与文本',E='三维结构与多证据',F='检索与评价对照')
raw=[s.split('|') for s in P('catalog.psv').read_text().splitlines() if s]
assert len(raw)==38 and all(len(x)==8 for x in raw)
extra={1:'Protein domain embeddings for fast and accurate similarity search',6:'Hierarchy-Aware Protein Domain Similarity Learning Through Ranking and Distance Supervision',7:'ContrasTED: contrastive domain embeddings for scalable remote homology classification',10:'Greater than the Sum of Its Parts: Building Substructure into Protein Encoding Models',11:'LEMON-ZEST: Evolution-Informed Tokenization for Efficient Protein Language Modeling',13:'A protein language model for domain, functional site, and variant effect prediction',14:'Investigation of protein family relationships with deep learning',25:'ProtFAD: Introducing function-aware domains as implicit modality towards protein function prediction',36:'PROTOCOL: Late Interaction Retrieval for Protein Homolog Search'}
def writecsv(f,records):
 with open(f,'w',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows(records)
def digest(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
es=html.escape
opts=''.join(f'<option value="{g}">{g}　{s} ({sum(r[0]==g for r in raw)})</option>' for g,s in groups.items())
rows=[]
csvrows=[['序号','问题类别','模型或工作','文献题名','日期或版本','输入或边界来源','方法和表示','局限和用途判断','论文','代码或数据']]
for i,(g,n,y,x,o,l,p,c) in enumerate(raw,1):
 f=P('search/ref%02d.txt'%i)
 title=json.loads(f.read_text())['title'] if f.exists() else extra[i]
 title=html.unescape(re.sub('<[^>]+>','',title))
 csvrows.append([i,groups[g],n,title,y,x,o,l,p,c])
 other=f'<a href="{es(c)}">代码或数据</a>' if c else ''
 rows.append(f'<tr data-g="{g}" data-title="{es(title)}"><td><small>{g} · {i:02}　{es(y)}</small><b>{es(n)}</b><p><a href="{es(p)}" title="{es(title)}">论文</a>{other}</p></td><td>{es(x)}</td><td>{es(o)}</td><td>{es(l)}</td></tr>')
writecsv('domain_models.csv',csvrows)
source=[['文件','来源','SHA-256']]
def add(f,u):
 if P(f).exists():source.append([f,u,digest(f)])
for k,u in files.items():add('search/'+k+'.src','https://raw.githubusercontent.com/'+u)
for n in ['target.lst','query.lst','all_domains.csv','README.md']:add('search/benchmark_'+n,'https://raw.githubusercontent.com/YuanLiu-SJTU/protein-search-benchmark/main/Multi-domain/'+n)
add('search/benchmark.xml','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13651325/fullTextXML')
add('search/fig5.webp','https://pmc-oa-opendata.s3.amazonaws.com/PMC13651325.1/13059_2026_4201_Fig5_HTML.webp')
qs=[];hits=[]
for i in range(1,6):
 f=f'search/d{i}.json';v=json.loads(P(f).read_text());hits.append(v['total']);add(f,v['url']);qs.append(f'<a href="{f}">检索 {i}（{v["total"]}）</a>')
for f in sorted(P('search').glob('ref*.txt')):add(str(f),'https://api.crossref.org/works/'+json.loads(f.read_text())['doi'])
writecsv('sources.csv',source)
pg=P('page.tpl').read_text().replace('@@OPTIONS@@',opts).replace('@@ROWS@@','\n'.join(rows)).replace('@@QUERIES@@','　'.join(qs)).replace('@@HITS@@',str(sum(hits)))
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,x in attrs:
   if k in ['href','src'] and not x.startswith(('#','https://')):assert P(x).is_file(),x
Check().feed(pg)
assert '@@' not in pg
assert len(json.loads(P('combined.json').read_text()))==307
d=list(csv.reader(open('MIL_BC_domain_vectors.csv',encoding='utf-8-sig')))
assert len(d)==34 and all(len(x)==482 for x in d)
P('index.html').write_text(pg)
print('Verified',len(rows),len(source)-1,hits,len(pg),len(d)-1)
print('Preprint titles',*(csvrows[j][3] for j in [10,11,25,36]),sep='\n')

