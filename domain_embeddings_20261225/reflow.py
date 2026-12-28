from paper_ids import *
from lxml import html as H,etree as T
import base64,copy
style=P('reflow.css').read_text()
def picture(name):return 'data:image/jpeg;base64,'+base64.b64encode((st/name).read_bytes()).decode()
def neat(s):return ' '.join(s.split())
def esc(s):return html.escape(s or '',quote=True)
def save(t,title,info,authors,notice,body):
 htmlout='<!doctype html><html lang="en"><head><meta charset="UTF-8"><title>'+esc(title)+'</title><style>'+style+'</style></head><body><main><div class="kicker">'+info+'</div><h1>'+esc(title)+'</h1><div class="by">'+esc(authors)+'</div><div class="source">'+notice+'</div>'+body+'</main></body></html>'
 (st/f'read{t}.html').write_text(htmlout)
def cath():
 d=H.fromstring((st/'find_oahtml32').read_text())
 doc=d.xpath('//div[@class="article-content"]')[0]
 title=neat(d.xpath('//h1')[0].text_content())
 allnames=list(dict.fromkeys(neat(m.text_content()).split(' , ')[0].strip().split(' ,')[0] for m in d.xpath('//*[contains(@class,"author-name")]')))
 print('author samples',[(s[:37]) for s in allnames][:10])
 authors='Nicholas S Edmunds, Ian Sillitoe, David Miller, Vaishali P Waman, Claudia Alvarez-Carreño, David T Jones, Nicola Bordin, Christine Orengo'
 for c in doc.xpath('.//div[@class="table-modal" or @class="refLink-parent" or contains(@class,"figure-button-wrap") or contains(@class,"citation-links")] | .//script | .//style | .//a[@role="button"] | .//*[@aria-hidden="true"]'):
  if c.getparent() is not None:c.drop_tree()
 for x in doc.xpath('.//a'):
  href=x.get('href','')
  if 'gkag1208_supplemental_file.pdf' in href:x.set('href','https://doi.org/10.1093/nar/gkag1208')
  elif href.startswith('/'):x.set('href',uq.urljoin('https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkag1208/9036064',href))
  elif not href.startswith(('https://','http://','mailto:','#')):x.drop_tag()
 for x in doc.xpath('.//img'):
  src=x.get('src','')
  if 'gkag1208fig' in src:x.set('src',picture(uq.urlsplit(src).path.split('/')[-1]))
  else:x.drop_tree()
 for el in doc.iter():
  if el.get('data-legacy-id'):el.set('id',el.get('data-legacy-id'))
  for key in list(el.attrib):
   if key not in ('id','class','src','href','rowspan','colspan','alt'):el.attrib.pop(key)
 for x in doc.xpath('.//div[contains(@class,"ref-content")]'):
  x.set('id',x.get('id','').replace('ref-auto-',''))
 for p in doc.xpath('.//*[@data-legacy-id]'):
  p.set('id',p.get('data-legacy-id'))
 print('cath counts',len(doc.xpath('.//table')),len(doc.xpath('.//figure')),len(doc.xpath('.//img')),len(doc.xpath('.//div[contains(@class,"ref-content")]')))
 s=H.tostring(doc,encoding='unicode',method='html')
 assert 'HomCheck' in s and len(doc.xpath('.//img'))==6
 save(32,title,'Nucleic Acids Research &nbsp; / &nbsp; 12 November 2026 &nbsp; / &nbsp; gkag1208',authors,
 '<b>Offline reading edition</b> · Reflowed from the <a href="https://oup.silverchair-cdn.com/article-minimal/9036064">Oxford University Press full text</a> on 25 December 2026. The original English text, tables and illustrations are presented with new pagination. Navigation and author metadata are condensed. <a href="https://doi.org/10.1093/nar/gkag1208">doi.org/10.1093/nar/gkag1208</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.',s)
def tx(n):return ''.join(n.itertext()).strip() if n is not None else ''
def inner(n,lh=2):
 return esc(n.text)+''.join(convert(c,lh)+esc(c.tail) for c in n)
def convert(n,lh=2):
 tag=n.tag
 if type(tag)!=str:return ''
 if tag.startswith('{'):
  if tag.endswith('}math'):
   r=copy.deepcopy(n);r.tail=None
   for m in r.iter():m.tag=m.tag.split('}')[-1]
   T.cleanup_namespaces(r)
   return T.tostring(r,encoding='unicode')
  return inner(n,lh)
 si=' id="'+esc(n.get('id'))+'"' if n.get('id') else ''
 if tag=='sec' or tag=='ack':
  if n.get('id')=='SM':return '<h2>Supplementary Material</h2><p>See the separate file <i>TEDlm Supplementary Materials</i> in the appendix folder.</p>'
  heading='<h2>Acknowledgements</h2>' if tag=='ack' and n.find('title') is None else ''
  return '<section'+si+'>'+heading+inner(n,lh+1)+'</section>'
 if tag in ['alt-text','tex-math','media']:return ''
 if tag=='title':
  k=min(4,max(2,lh-1));return f'<h{k}>'+inner(n,lh)+f'</h{k}>'
 if tag=='xref':
  dst=n.get('rid','').split(' ')[0];u='<a href="#'+esc(dst)+'">'+inner(n,lh)+'</a>'
  return u
 if tag in ('ext-link','uri'):
  h=n.get('{http://www.w3.org/1999/xlink}href') or tx(n)
  return '<a href="'+esc(h)+'">'+inner(n,lh)+'</a>' if h.startswith('http') else inner(n,lh)
 if tag=='disp-formula':return '<div class="eqn">'+inner(n,lh)+'</div>'
 if tag in ['bold','italic','underline','list','list-item']:tag=dict(bold='b',italic='i',underline='u',list='ul',**{'list-item':'li'})[tag]
 if tag in ['p','sup','sub','table','thead','tbody','tfoot','tr','th','td','b','i','u','ul','li','strong']:
  at=si+''.join(f' {q}="{esc(n.get(q))}"' for q in ('rowspan','colspan') if n.get(q))
  return f'<{tag}{at}>'+inner(n,lh)+f'</{tag}>'
 return inner(n,lh)
def ref(n):
 vals=[]
 for e in n.iterchildren():
  if e.tag=='person-group':vals.append(', '.join(' '.join(tx(q) for q in x) if x.tag=='name' else ('et al.' if x.tag=='etal' else tx(x)) for x in e))
  elif e.tag=='pub-id':
   if e.get('pub-id-type')=='doi':vals.append('<a href="https://doi.org/'+esc(tx(e))+'">'+esc(tx(e))+'</a>')
  elif e.tag=='lpage' and vals:vals[-1]+='–'+esc(tx(e))
  elif e.tag in ['year','volume','source','fpage','publisher-name','publisher-loc','article-title','comment','ext-link','issue','elocation-id']:vals.append(esc(tx(e)))
  elif tx(e):vals.append(esc(tx(e)))
 return '. '.join(x.strip().rstrip('.') for x in vals if x.strip())+'.' if vals else esc(tx(n))
def ted():
 d=T.parse(str(st/'find_xml4'),T.XMLParser(no_network=True,resolve_entities=False))
 title=tx(d.find('.//article-title'))
 authors='Tiejun Wei, Shaun M. Kandathil, Daniel W. A. Buchan, David T. Jones'
 out='<h2>Abstract</h2>'+inner(d.find('.//abstract'))
 floats={}
 for n in d.find('floats-group'):
  idx=n.get('id');cap=n.find('caption')
  caption='<strong>'+esc(tx(n.find('label')))+'. '+esc(tx(cap.find('title')))+'</strong> '+''.join(inner(p)+' ' for p in cap.findall('p'))
  if n.tag=='fig':
   src=n.find('graphic').get('{http://www.w3.org/1999/xlink}href')+'.jpg'
   floats[idx]='<figure id="'+idx+'"><img src="'+picture(src)+'"><figcaption>'+caption+'</figcaption></figure>'
  else:
   floats[idx]='<div class="floater" id="'+idx+'"><div class="flabel">'+caption+'</div>'+convert(n.find('table'))+''.join(inner(e) for e in n.findall('table-wrap-foot'))+'</div>'
 mapping={'S3':['F1','T1'],'S4':['F2'],'S5':['T2','F3']}
 for top in d.find('body'):
  s=convert(top)
  for key,fids in mapping.items():
   if 'id="'+key+'"' not in s:continue
   ix=s.index('</section>',s.index('id="'+key+'"'))+10
   s=s[:ix]+''.join(floats.pop(f) for f in fids)+s[ix:]
  out+=s
 out+=''.join(floats.values())
 for v in d.find('back'):
  if v.tag=='ref-list':
   out+='<h2>References</h2>'
   for n in v.findall('ref'):
    citation=next((f for f in n if f.tag!='label'),n)
    out+='<div class="refrow" id="'+esc(n.get('id'))+'"><b>'+esc(tx(n.find('label')))+'.</b> '+ref(citation)+'</div>'
  elif v.tag=='fn-group':
   out+='<div class="affils">'+inner(v)+'</div>'
  else:out+=convert(v)
 print('ted counts',out.count('<img'),out.count('<table'),out.count('class="refrow"'),title)
 assert out.count('<img')==3 and out.count('<table')==2 and out.count('class="refrow"')==47
 save(4,title,'bioRxiv &nbsp; / &nbsp; 13 July 2026 &nbsp; / &nbsp; Preprint v1',authors,
 '<b>Offline reading edition</b> · Reflowed from the <a href="https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextXML">Europe PMC full text</a> and supplied figures on 25 December 2026. Pagination, figure placement and citation formatting differ. The source labels both F1 and F2 as Figure 1. <a href="https://doi.org/10.64898/2026.07.09.737428">Preprint DOI</a> · <a href="https://doi.org/10.1093/bioinformatics/btag948">Later journal article</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.',out)
if __name__=='__main__':cath();ted()

