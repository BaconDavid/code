from get_full import *
def look(i):
 x=json.loads((st/f'id{i}_1.json').read_text());urls=[x['content_urls']['pdf']]
 if i==4:urls+=['https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf']
 do(i,urls)
def explore(t):
 k,url=t
 try:
  b=req(url,15);(st/('find_'+k)).write_bytes(b)
  print(k,len(b),b[:125],flush=True)
  if k.startswith('ep'):
   for a in json.loads(b)['resultList']['result']:
    if re.search('tedlm|cath and ted in',a.get('title',''),re.I):print(a.get('id'),a.get('pmcid'),a.get('hasPDF'),a.get('fullTextUrlList'),flush=True)
  if k.startswith('zen'):print([x['key'] for x in json.loads(b)['files']],flush=True)
  if k.startswith('git'):print([t['path'] for t in json.loads(b).get('tree',[]) if t['path'].endswith('.pdf')])
 except Exception as e:print(k,str(e),flush=True)
urls={'bio':'https://api.biorxiv.org/details/biorxiv/10.64898/2026.07.09.737428','ep1':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE%3ATEDlm&format=json&resultType=core','ep2':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE%3A%22CATH%20and%20TED%22&format=json&resultType=core','git':'https://api.github.com/repos/psipred/tedlm/git/trees/main?recursive=1','zen':'https://zenodo.org/api/records/20814105','ep3':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TEDlm&format=json','oupc':'https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkag1208/9036064','oupt':'https://academic.oup.com/bioinformatics/advance-article/doi/10.1093/bioinformatics/btag948/9258625','cat':'https://api.semanticscholar.org/graph/v1/paper/DOI:10.1093/nar/gkag1208?fields=title,openAccessPdf','ted':'https://api.semanticscholar.org/graph/v1/paper/DOI:10.1093/bioinformatics/btag948?fields=title,openAccessPdf'}
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as t:
  a=[t.submit(look,i) for i in [4,32]]
  list(t.map(explore,urls.items()))
