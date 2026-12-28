from probe_full import *
from datetime import date
from urllib.parse import urlencode
prefix='https://discovery.ucl.ac.uk/cgi/oai2'
def oai(u):return prefix+'?'+urlencode(u)
def listucl(d,end):return oai({'verb':'ListRecords','metadataPrefix':'oai_dc','from':d,'until':end})
look={
'uclcheck':oai({'verb':'Identify'}),'uclist':listucl('2026-11-12','2026-11-12'),
'ucl2026':'https://discovery.ucl.ac.uk/view/subjects/ISC.html',
'bioep':'https://www.ebi.ac.uk/biostudies/api/v1/search?query=EMS219930',
'openar':'https://api.openaire.eu/search/publications?title=CATH%20and%20TED%20in%202026&format=json',
'pubmed':'https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_xml/43016063/unicode',
'ftp':'https://ftp.ebi.ac.uk/pub/databases/pmc/',
'crossbio':'https://api.crossref.org/works/10.64898/2026.07.09.737428',
'ucloai':'https://discovery.ucl.ac.uk/view/year/2026.html',
'pmcid':'https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?ids=43016063,43204444&format=json',
'uclex':'https://discovery.ucl.ac.uk/view/creators/Orengo=3AChristine=3A=3A.html',
'openalexcore':'https://api.openalex.org/works/https://doi.org/10.1093/nar/gkag1208?select=locations',
'fig32':'https://api.figshare.com/v2/articles?resource_doi=10.1093%2Fnar%2Fgkag1208',
'uni32':'https://api.unpaywall.org/v2/10.1093/nar/gkag1208?email=research%40example.org'}
look.pop('uni32')
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as t:list(t.map(probe,look.items()))
