from grab import *
ns=[1,3,13,19,23,24,28,29,30,32,33]
def bio(n):return re.search(r'10\.\d+/\d{4}\.\d+\.\d+\.\d+',rows[n][11])[0]
def getpmc():
 url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+up.urlencode(dict(query=' OR '.join('DOI:"'+bio(n)+'"' for n in ns),format='json',resultType='core'))
 a=tmp/'ppr.json'
 if not a.exists():out(fetch(url,a,35))
 m={}
 for t in json.loads(a.read_text())['resultList']['result']:
  n=next(n for n in ns if bio(n)==t['doi'])
  out(n,t['id'],t.get("hasPDF"),t.get("hasFullText"),[(i["url"]) for i in t.get('fullTextUrlList',{}).get('fullTextUrl',[]) if i['site']!='DOI']);m[n]=t['id']
 return m
if __name__=='__main__':
 m=getpmc()
 def probe(i):
  k,u=i;p=tmp/('ppr'+k)
  out(k,fetch(u,p,50),p.stat().st_size if p.exists() else 0)
  if p.exists() and p.stat().st_size>5000:out(k,p.open('rb').read(140))
 urls={'xml':f'https://www.ebi.ac.uk/europepmc/webservices/rest/{m[3]}/fullTextXML','xml2':f'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR/{m[3]}/fullTextXML','pdf':f'https://europepmc.org/articles/{m[3]}?pdf=render','url':f'https://api.biorxiv.org/details/biorxiv/{bio(3)}','oa':f'https://api.openalex.org/works/https://doi.org/{bio(3)}','doc':f'https://www.ebi.ac.uk/europepmc/webservices/rest/{m[3]}/fullTextPDF','bio':f'https://www.biorxiv.org/content/{bio(3)}v1.full.pdf','repo':'https://api.github.com/repos/Doyeon-Ha/lof_sae/git/trees/main?recursive=1','oa25':'https://api2.openreview.net/notes/search?term=Decoding%20Loss-of-Function%20Variants%20with%20Sparse%20Concept%20Features%20of%20ESM-2&limit=5'}
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(probe,urls.items()))
