from bio import *
def check(kv):
 k,u=kv
 f=tmp/('test'+k)
 c,s,e=fetch(u,f,40)
 if c:out(k,c,s);return
 if b'%PDF-' in f.open('rb').read(700):
  out(k,'PDF',f.stat().st_size)
 else:
  a=f.read_text(errors='ignore'); out(k,len(a),re.findall('<title[^>]*>(.*?)</title>',a,re.S)[:1],re.findall('https?://[^ "<>]*?\\.pdf',a)[:3],a[:80])
if __name__=='__main__':
 urls={'reader3':'https://reader.openrxivlabs.org/content/'+bio(3)+'v1','readpdf':'https://reader.openrxivlabs.org/content/'+bio(3)+'v1.full.pdf','open':'https://openrxiv.org/labs-reader/','openrev':'https://api2.openreview.net/notes?id=H0GotyksG4','bio1':'https://biohub.org/papers/esm_protein.pdf','bio2':'https://biohub.org/blog/language-modeling-materializes-a-world-model-of-protein-biology/','docs':'https://api.biorxiv.org/','openrev2':'https://api.openreview.net/pdf?id=H0GotyksG4','kim':'https://raw.githubusercontent.com/Doyeon-Ha/lof_sae/main/README.md','hub':'https://huggingface.co/api/models/biohub/ESMC-6B','hub2':'https://www.biohub.org/','pmc23':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMC_ID%3APMC13803293&format=json','hub3':'https://biohub.ai/papers/esm_protein.pdf?__clerk_synced=true','pprs3':'https://api.crossref.org/works/10.64898/2026.05.29.727021'}
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(check,urls.items()))

