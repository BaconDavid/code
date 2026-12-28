from get_full import *
from urllib.error import HTTPError
def probe(t):
 k,url=t
 try:
  r=u.urlopen(url,timeout=17);b=r.read(35000000)
  print(k,r.status,len(b),r.url.split('?')[0][:90],b[:25],flush=True)
  (st/('find_'+k)).write_bytes(b)
 except HTTPError as e:
  b=e.read(1500);print(k,e.code,e.url.split('?')[0][:85],e.headers.get('Server'),e.headers.get('retry-after'),b[:130],flush=True)
 except Exception as e:print(k,str(e)[:118],flush=True)
urls={
'pub34':'https://pmc-oa-opendata.s3.amazonaws.com/PMC13340179.1/PMC13340179.1.pdf',
'web4':'https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1',
'xml4':'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextXML',
'bio4':'https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf',
'ebi4':'https://europepmc.org/api/fulltextRepo?pprId=PPR1279196&type=FILE&fileName=EMS219930-pdf.pdf&mimeType=application/pdf',
'cath32':'https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkag1208/9036064',
'cathpdf':'https://academic.oup.com/nar/advance-article-pdf/doi/10.1093/nar/gkag1208/73491379/gkag1208.pdf',
'cross32':'https://api.crossref.org/works/10.1093/nar/gkag1208/transform/application/vnd.crossref.unixref+xml',
'pdf4':'https://www.biorxiv.org/content/early/2026/07/13/2026.07.09.737428.full.pdf',
'nar32':'https://doi.org/10.1093/nar/gkag1208',
'core32':'https://api.core.ac.uk/v3/search/works/?q=doi:10.1093/nar/gkag1208',
'open32':'https://api.openaire.eu/search/publications?doi=10.1093%2Fnar%2Fgkag1208&format=json',
'init34':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13340179/fullTextXML',
'media4':'https://www.biorxiv.org/content/biorxiv/early/2026/07/13/2026.07.09.737428.source.xml',
'sem32':'https://pdfs.semanticscholar.org/f144/1f902aeadcd384650de625b630d16ba9aba6.pdf'}
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as t:list(t.map(probe,urls.items()))
