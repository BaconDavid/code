from grab import *
def look(kv):
 k,u=kv
 f=tmp/(k+'.txt')
 try:
  c,s,e=fetch(u,f,23);out(k,s,e if c else f.stat().st_size)
  if c:return
  a=f.read_text(errors='ignore')
  if k=='pmc':
   for t in json.loads(a)['resultList']['result']:
    out(t.get('id'),t.get('doi'),t.get('pmcid'),t.get('fullTextUrlList',{}).get('fullTextUrl',[])[:2])
  elif k=='git':out([v['path'] for v in json.loads(a)['tree'] if re.search(r'\.(pdf|tex|docx|md)$',v['path'])][:25])
  else:
   out(k,re.findall(r'.{0,40}(?:\.pdf[?"\x27]|citation_pdf_url|\.pdf\b|https://academic.oup.com/bioinformatics/article/).{0,85}',a,re.I)[:5])
 except Exception as e:out(k,repr(e))
d=['10.1093/bioinformatics/btag923','10.1093/bib/bbag637','10.1093/bioinformatics/btag685','10.21203/rs.3.rs-11803377/v1','10.1038/s41592-025-02836-7','10.1073/pnas.2506316122','10.1038/s41467-026-77333-2']
qs={'pmc':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+up.urlencode(dict(query=' OR '.join('DOI:"'+i+'"' for i in d),format='json',resultType='core')),'git':'https://api.github.com/repos/xiaoyu12/ec_bench/git/trees/main?recursive=1','oup12':rows[12][12],'oup17':rows[17][11],'oup27':rows[27][11],'rs':'https://www.researchsquare.com/article/rs-11803377/v1','rs2':'https://api.crossref.org/works/10.21203/rs.3.rs-11803377/v1','rs3':'https://api.openalex.org/works/https://doi.org/10.21203/rs.3.rs-11803377/v1'}
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(look,qs.items()))

