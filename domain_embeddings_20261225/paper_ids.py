import csv,json,urllib.parse as uq, urllib.request as u,pathlib,concurrent.futures as cf,xml.etree.ElementTree as E,re,time,subprocess,hashlib,html,os
P=pathlib.Path
base=P.home()/'Downloads/Domain_Embeddings'
papers={int(x[0]):x for x in list(csv.reader(open('domain_models.csv',encoding='utf-8-sig')))[1:]}
doi={i:x[8].split('doi.org/')[-1] for i,x in papers.items() if 'doi.org/' in x[8]}
doi.update({1:'10.1101/gr.279127.124',7:'10.64898/2026.08.28.747864',13:'10.64898/2026.11.03.764008',14:'10.1093/bioadv/vbae132'})
st=P('/private/tmp/paper_domain_yz_20261225')
st.mkdir(exist_ok=True,mode=0o700)
def req(url,timeout=17,cap=47000000):
 h=u.Request(url,headers={'User-Agent':'DomainLiterature/1.0 (academic literature retrieval)'})
 with u.urlopen(h,timeout=timeout) as rr:return rr.read(cap)
def saveids():
 ids={1:'PMC11529836',2:'PMC13760209',3:'PMC12617893',5:'PMC13462929',12:'PMC13838233',13:'PMC13780772',14:'PMC11467057',15:'PMC12970593',20:'PMC13073253',37:'PMC13775224',38:'PMC13651325'}
 for x in json.load(open('combined.json')):
  for j,n in doi.items():
   if x['doi']==n and x.get('pmcid'):ids[j]=x['pmcid']
 def epmc(t):
  url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+uq.urlencode(dict(query=' OR '.join('DOI:"'+doi[i]+'"' for i in t),pageSize=100,format='json'))
  try:
   b=json.loads(req(url,22))['resultList']['result']
   for x in b:
    for j in t:
     if x.get('doi','').lower()==doi[j].lower() and x.get('pmcid'):ids[j]=x['pmcid']
  except Exception as e:print('epmc',e,flush=True)
 miss=[j for j in doi if j not in ids]
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(epmc,[miss[q:q+7] for q in range(0,len(miss),7)]))
 (st/'ids.json').write_text(json.dumps(ids))
 print(ids,'unknown',set(doi)-set(ids))
if __name__=='__main__':saveids()
