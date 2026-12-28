from probe_full import *
def read(a):
 k,url=a
 try:
  b=req(url,33);(st/('find_'+k)).write_bytes(b)
  print(k,len(b),b[:40],b.find(b'HomCheck'),b.find(b'fulltext'),flush=True)
 except Exception as e:print(k,str(e)[:120],flush=True)
more={
 'oahtml32':'https://oup.silverchair-cdn.com/article-minimal/9036064',
 'oahtml4':'https://oup.silverchair-cdn.com/article-minimal/9258625',
 'ebi_lis':'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/metadata',
 'bio4journal':'https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf',
 'ebipub':'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextXML',
 'archive32':'https://www.ebi.ac.uk/europepmc/webservices/rest/MED/43016063/fullTextXML',
 'cathgit':'https://api.github.com/repos/UCLOrengoGroup/domain-annotation-pipeline/git/trees/main?recursive=1',
 'eubio':'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles?includeInlineImage=Y',
 'unpaywall4':'https://api.openalex.org/works/https://doi.org/10.64898/2026.07.09.737428?select=locations'}
if __name__=='__main__':
 print((st/'assets_4_0.zip').read_text())
 with cf.ThreadPoolExecutor(5) as t:list(t.map(read,more.items()))
