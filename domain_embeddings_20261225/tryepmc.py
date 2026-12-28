from get_full import *
url='https://europepmc.org/api/fulltextRepo?pprId=PPR1279196&type=FILE&fileName=EMS219930-pdf.pdf&mimeType=application/pdf'
print((st/'find_cat').read_text(),(st/'find_ted').read_text(),flush=True)
for i in (4,32,34):
 o=json.loads((st/f'id{i}_1.json').read_text())
 print(i,[(d['id'],d.get("landing_page_url")) for d in o['locations']])
print(json.loads((st/'find_bio').read_text())['collection'][0]['jatsxml'],flush=True)
def query_ep(i,doi):
 try:
  k=json.loads(req('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+uq.urlencode({'query':'DOI:"'+doi+'"','format':'json','resultType':'core'}),18))
  for r in k['resultList']['result']:
   print(i,r.get('fullTextUrlList'),flush=True)
 except Exception as e:print(i,e)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as t:
  jobs=[t.submit(query_ep,i,doi[i]) for i in [7,34]]
  t.submit(do,4,[url,'https://europepmc.org/articles/PPR1279196?pdf=render','https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextPDF'])
