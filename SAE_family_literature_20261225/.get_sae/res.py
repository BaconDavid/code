from bio import *
def check2(kv):
 k,u=kv
 f=tmp/('resp'+k)
 c,s,e=fetch(u,f,60)
 if c:out(k,c,s,e[:72]);return
 if b'%PDF-' in f.open('rb').read(700):
  out(k,'PDF',f.stat().st_size)
 else:
  a=f.read_text(errors='ignore'); out(k,len(a),re.findall('<title[^>]*>(.*?)</title>',a,re.S)[:1],re.findall('https?://[^ "<>]*?\\.pdf',a)[:1],a[:130])
if __name__=='__main__':
 pmcquery=' OR '.join(f'"{bio(n)}"[doi]' for n in ns)
 urls={'ids':'https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?'+up.urlencode(dict(ids=','.join(bio(n) for n in ns),format="json")),'pmcall':'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+up.urlencode(dict(db='pmc',term=pmcquery,retmode='json')),'openpdf':'https://api2.openreview.net/attachment?id=H0GotyksG4&name=pdf','openhead':'https://api2.openreview.net/notes?forum=H0GotyksG4','labs':'https://reader.openrxivlabs.org/content/'+bio(1)+'v1','labshome':'https://reader.openrxivlabs.org/','pmchome':'https://pmc.ncbi.nlm.nih.gov/articles/PMC13803293/','bhs':'https://bhp-papers-prod.s3.us-west-2.amazonaws.com/esm_protein.pdf','bo3':'https://api.crossref.org/works/10.64898/2026.06.03.729735','bd':'https://www.biorxiv.org/content/10.64898/2026.06.03.729735v1','openrepo':'https://api.github.com/repos/continuous-foundation/openrxiv','pprb':'https://api.biorxiv.org/details/biorxiv/10.64898/2026.11.19.767884','oaop':'https://api2.openreview.net/notes/search?term=Decoding%20Loss-of-Function%20Variants&limit=1','hfs':'https://huggingface.co/api/datasets?search=biorxiv&limit=100'}
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(check2,urls.items()))

