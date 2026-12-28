import urllib.request as u,xml.etree.ElementTree as E,concurrent.futures as cf,json,re,pathlib,sys
P=pathlib.Path
prefix='https://pmc-oa-opendata.s3.amazonaws.com/'
repo='https://raw.githubusercontent.com/YuanLiu-SJTU/protein-search-benchmark/main/Multi-domain/'
def sample(n):
 try:
  if n.startswith('?'):
   x=u.urlopen(prefix+n,timeout=16).read()
   choices=[e.text for e in E.fromstring(x).iter() if e.tag.endswith('Key') and 'Fig5' in e.text]
   print(n,choices,flush=True)
   for l in choices[:2]:
    b=u.urlopen(prefix+l,timeout=15).read()
    if b.startswith((b'\xff\xd8',b'RIFF',b'\x89PNG')):P('search/fig5.'+l.split('.')[-1]).write_bytes(b)
   return
  x=u.urlopen(repo+n,timeout=20).read()
  print(n,len(x.splitlines()),x[:90],flush=True)
  P('search/benchmark_'+n).write_bytes(x)
 except Exception as e:print(n,e,flush=True)
def cross(task):
 i,l=task
 f=l.split('|'); assert len(f)==8
 doi=f[6].split('doi.org/')[-1]
 if doi.startswith('10.'):
  try:
   if P('search/ref%02d.txt'%i).exists():return
   r=json.load(u.urlopen('https://api.crossref.org/works/'+doi,timeout=12))['message']
   res={'title':r['title'][0],'doi':r['DOI'],'year':r.get('published-online',r['published'])}
   P('search/ref%02d.txt'%i).write_text(json.dumps(res,ensure_ascii=False))
   print(i,res['title'][:60],flush=True)
  except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(5) as t:
 list(t.map(sample,['?list-type=2&prefix=PMC13651325','query.lst','target.lst','all_domains.csv','README.md']))
 list(t.map(cross,enumerate(P('catalog.psv').read_text().splitlines(),1)))
