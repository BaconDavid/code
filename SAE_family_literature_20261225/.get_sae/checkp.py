from bio import *
def novel(ids,tname):
 q=' OR '.join('TITLE:"'+rows[n][2].split(':')[0].replace('-',' ')[:85].rsplit(' ',1)[0]+'"' for n in ids)
 u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+up.urlencode(dict(query='('+q+')',format='json',resultType='lite',pageSize=85))
 p=tmp/f'{tname}.json'
 a=fetch(u,p,24);out(tname,a)
 if a[0]:return
 for r in json.loads(p.read_text())['resultList']['result']:
  out(r['id'],r.get('doi'),r.get('pmcid'),r.get('title','')[:49])
def look(n):
 u=f'https://api.biorxiv.org/details/biorxiv/{bio(n)}'
 p=tmp/f'bio{n}.json'
 if not p.exists():
  a=fetch(u,p,20)
  if a[0]:out(n,a);return
 b=json.loads(p.read_text()).get('collection',[])
 if not b:return
 z=b[-1];out(n,z['version'],z['jatsxml'],z.get('published'),z['license'])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as ex:
  t=ex.submit(novel,ns[:6],'p1');t2=ex.submit(novel,ns[6:],'p2')
  list(ex.map(look,ns));t.result();t2.result()

