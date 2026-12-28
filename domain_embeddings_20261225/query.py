import urllib.parse,urllib.request,json,re,concurrent.futures,pathlib
jobs={
'd1':'(TITLE_ABS:"domain segmentation" OR TITLE_ABS:"domain boundary" OR TITLE_ABS:"domain boundaries" OR TITLE_ABS:"domain parsing" OR TITLE_ABS:"domain decomposition" OR TITLE_ABS:"domain partitioning") AND (TITLE_ABS:protein* AND (TITLE_ABS:embedding* OR TITLE_ABS:"language model*" OR TITLE_ABS:"deep learning" OR TITLE_ABS:ESM* OR TITLE_ABS:AlphaFold*))',
'd2':'(TITLE_ABS:"domain embedding" OR TITLE_ABS:"domain embeddings" OR TITLE_ABS:"domain aware" OR TITLE_ABS:"domain-level embeddings" OR TITLE_ABS:"domain language model" OR TITLE_ABS:"domain-centric" OR TITLE_ABS:"domain representation" OR TITLE_ABS:"domain representations") AND TITLE_ABS:protein*',
'd3':'(TITLE_ABS:"domain annotation" OR TITLE_ABS:"domain identification" OR TITLE_ABS:"domain detection" OR TITLE_ABS:"domain prediction" OR TITLE_ABS:"domain architecture" OR TITLE_ABS:"protein segmentation" OR TITLE_ABS:"domain classification") AND (TITLE_ABS:"protein language" OR TITLE_ABS:"protein embeddings" OR TITLE_ABS:ESM2 OR TITLE_ABS:"ProtT5" OR TITLE_ABS:"ESM-2" OR TITLE_ABS:"PLMs")',
'd4':'(TITLE_ABS:"protein domain" OR TITLE_ABS:"protein domains" OR TITLE_ABS:"multidomain proteins" OR TITLE_ABS:"multi-domain proteins" OR TITLE_ABS:"domain-level") AND (TITLE_ABS:"language model" OR TITLE_ABS:"language models" OR TITLE_ABS:"language modeling" OR TITLE_ABS:"embeddings" OR TITLE_ABS:"contrastive learning")',
'd5':'(TITLE_ABS:"homology search" OR TITLE_ABS:"protein search" OR TITLE_ABS:"homology detection" OR TITLE_ABS:"remote homology" OR TITLE_ABS:"sequence similarity search") AND (TITLE_ABS:domain* OR TITLE_ABS:"local alignment" OR TITLE_ABS:"local similarity") AND (TITLE_ABS:"language model" OR TITLE_ABS:"language models" OR TITLE_ABS:"embedding" OR TITLE_ABS:"embeddings" OR TITLE_ABS:"contrastive learning")'}
def loadit(x):
 k,q=x
 p=pathlib.Path('search/'+k+'.json')
 if p.exists():return
 url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query='('+q+') AND FIRST_PDATE:[2018-01-01 TO 2026-12-25]',resultType='core',pageSize=500,format='json'))
 try:
  j=json.load(urllib.request.urlopen(url,timeout=44))
  rs=[{k:a.get(k) for k in ['title','doi','pmcid','id','firstPublicationDate','authorString','abstractText','journalTitle']} for a in j['resultList']['result']]
  p.write_text(json.dumps(dict(query=q,url=url,total=j['hitCount'],records=rs),indent=1,ensure_ascii=False))
  print(k,len(rs),j['hitCount'],flush=True)
 except Exception as e:print(k,str(e),flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as p:list(p.map(loadit,jobs.items()))
d={}
for f in sorted(pathlib.Path('search').glob('d*.json')):
 for x in json.loads(f.read_text())['records']:
  d[x['doi'] or x['id']]=x
arr=sorted(d.values(),key=lambda a:a['firstPublicationDate'] or '',reverse=True)
pathlib.Path('combined.json').write_text(json.dumps(arr,ensure_ascii=False))
for i,a in enumerate(arr):
 if re.search('protein|embedding|homology|segment|Pfam|sequence|domain|PLM|function|domain|structural|ontology|progres',a['title'] or '',re.I) and not re.search('brain|membrane protein orientation|image |brain|molecular dynamics|chromatin|medical|contamin|diffusion|immune|antibod|predicting drug',a['title'],re.I):
  print(i, (a['firstPublicationDate'] or '')[:4],a['title'][:104])

