from paper_ids import *
def one(i):
 urls=['https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+uq.urlencode(dict(query='DOI:"'+doi[i]+'"',format='json',resultType='core',pageSize=3)),'https://api.openalex.org/works/https://doi.org/'+doi[i],'https://api.crossref.org/works/'+doi[i]]
 for k,url in enumerate(urls):
  try:
   d=json.loads(req(url,15))
   (st/f'id{i}_{k}.json').write_text(json.dumps(d))
   if k==0:
    for a in d['resultList']['result']:print(i,a.get('pmcid'),[v['url'] for v in a.get('fullTextUrlList',{}).get('fullTextUrl',[]) if v['documentStyle']=='pdf'],flush=True)
   elif k==1:print(i,[v['pdf_url'] for v in d['locations'] if v.get('pdf_url')][:4],flush=True)
   elif k==2:print(i, [o['URL'] for o in d['message'].get('link',[]) if 'pdf' in o['URL']][:3],flush=True)
  except Exception as e:print(i,k,str(e),flush=True)
with cf.ThreadPoolExecutor(5) as t:list(t.map(one,[32,4,34,35,24,21,16,7]))
