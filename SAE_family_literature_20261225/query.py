import urllib.request, urllib.parse, json, concurrent.futures, re, pathlib
def fetch(k,q):
 if k.startswith('pmc'):
  data={'query':'('+q+') AND FIRST_PDATE:[2024-01-01 TO 2026-12-25]','format':'json','pageSize':1000,'resultType':'core'}
  url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(data)
 elif k.startswith('alex'):
  url='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'from_publication_date:2024-01-01,to_publication_date:2026-12-25,title_and_abstract.search:'+q,'per_page':150,'select':'title,doi,publication_date'})
 else:
  url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.title':q,'filter':'from-pub-date:2024-01-01,until-pub-date:2026-12-25','rows':120,'select':'title,DOI,published'})
 try:
  x=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'BibliographyCheck/1.0'}),timeout=19))
  if k.startswith('pmc'):arr=[(s.get('title'),s.get('doi'),s.get('firstPublicationDate')) for s in x['resultList']['result']];n=x['hitCount']
  elif k.startswith('alex'):arr=[(s.get('title'),s.get('doi'),s.get('publication_date')) for s in x['results']];n=x['meta']['count']
  else:arr=[(s.get('title',[''])[0],s.get('DOI'),s.get('published')) for s in x['message']['items']];n=x['message']['total-results']
  pathlib.Path('search/'+k+'.json').write_text(json.dumps(dict(query=q,url=url,count=n,results=arr),ensure_ascii=False,indent=1))
  print(k,n,len(arr),flush=True)
 except Exception as e:print(k,repr(e),flush=True)
jobs={'pmc1':'(TITLE_ABS:"sparse autoencoder" OR TITLE_ABS:"sparse autoencoders" OR TITLE_ABS:"SAE features" OR TITLE_ABS:"InterPLM") AND (TITLE_ABS:protein* OR TITLE_ABS:ESM* OR TITLE_ABS:antibody OR TITLE_ABS:PFAM)','pmc2':'(TITLE_ABS:"sparse autoencoders" OR TITLE_ABS:"sparse autoencoder") AND (TITLE_ABS:"language model" OR TITLE_ABS:"language models")','alex1':'"sparse autoencoders" AND "protein language"','alex2':'"sparse autoencoder" AND "proteins"','cross1':'sparse autoencoders protein language models','cross2':'protein sparse autoencoder features'}
with concurrent.futures.ThreadPoolExecutor(4) as p:list(p.map(lambda a:fetch(*a),jobs.items()))

