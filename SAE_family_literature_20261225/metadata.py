import json, urllib.request as u, urllib.parse as p, concurrent.futures as f, os
def get(url):
 return u.urlopen(u.Request(url,headers={'User-Agent':'BibliographyCheck/1.0'}),timeout=15).read()
def task(tup):
 name,url=tup
 try:
  data=get(url)
  if name=="pmc":
   x=json.loads(data)
   result=[dict(doi=q['doi'], title=q.get('title'),date=q.get('firstPublicationDate'),authors=[s.get('fullName',s.get('collectiveName')) for s in q.get('authorList',{}).get('author',[])]) for q in x["resultList"]["result"] if 'doi' in q];print(name,len(result))
   open('authors.json','w').write(json.dumps(result,ensure_ascii=False,indent=1))
  elif name=='fig':
   d=json.loads(data); print([d.get(k) for k in ["title","published_date","doi","authors","description"]][:4],str(d["description"])[:430])
  elif name=='ec':
   print(name,[q for q in data.decode().splitlines() if 'layer27' in q or 'codebook' in q or 'layer60' in q][:9])
  else:print(name,str(data[:80]))
 except Exception as e:print(name,str(e))
ids='10.64898/2026.06.03.729735 10.1101/2025.02.06.636901 10.64898/2026.05.29.727021 10.1101/2025.10.02.680154 10.1101/2025.08.22.671739 10.1038/s41467-026-77333-2 10.1073/pnas.2506316122 10.1038/s41592-025-02836-7 10.1093/bioinformatics/btag923 10.64898/2026.08.20.746077 10.21203/rs.3.rs-11803377/v1 10.1093/bib/bbag637 10.64898/2026.09.27.754758 10.64898/2026.11.19.767884 10.64898/2026.05.12.724593 10.1093/bioinformatics/btag685 10.64898/2026.12.11.773404 10.64898/2026.08.28.747907 10.64898/2026.05.12.724472 10.64898/2026.07.31.742035 10.64898/2026.03.04.709491'.split()
urls={"pmc":"https://www.ebi.ac.uk/europepmc/webservices/rest/search?"+p.urlencode(dict(query=" OR ".join('DOI:"'+i+'"' for i in ids),format='json',pageSize=100,resultType='core')),'ec':"https://raw.githubusercontent.com/xiaoyu12/ec_bench/main/code/scripts/compute_embeddings.py","fig":"https://api.figshare.com/v2/articles/33402301"}
with f.ThreadPoolExecutor(3) as pool:list(pool.map(task,urls.items()))
