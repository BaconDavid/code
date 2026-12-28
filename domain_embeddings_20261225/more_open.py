from probe_full import *
from tryepmc import url
def run():
 pub=[('supp4','https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles?includeInlineImage=true'),('orig4','https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles'),('pub4',url),('ebi_f4','https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextXML?format=pdf'),('oup32b','https://api.openalex.org/works/https://doi.org/10.1093/nar/gkag1208'),('cam32','https://discovery.ucl.ac.uk/cgi/search/simple?q=gkag1208&_action_search=Search'),('cathsite','https://www.cathdb.info/wiki/doku.php?id=publications'),('lit32','https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%22CATH%20and%20TED%20in%202026%22&format=json&resultType=core'),('openarch','https://api.openaire.eu/search/publications?doi=10.1093/nar/gkag1208&format=json'),('bio4later','https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf')]
 with cf.ThreadPoolExecutor(5) as t:list(t.map(probe,pub))
if __name__=='__main__':run()
