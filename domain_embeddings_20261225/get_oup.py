from paper_ids import *
from urllib.parse import urlsplit
def take(link):
 src=html.unescape(link)
 name=urlsplit(src).path.split('/')[-1]
 pp=st/name
 if pp.exists():return
 try:
  b=req(src,35)
  print(name,len(b),b[:8],flush=True)
  if b.startswith((b'\xff\xd8',b'%PDF',b'\x89PNG')):pp.write_bytes(b)
 except Exception as e:print(name,str(e)[:85],flush=True)
a=(st/'find_oahtml32').read_text()
sources=list(dict.fromkeys(x for x in re.findall('(?:src|href)="([^"]+)"',a) if x.startswith("https://oup.silverchair-cdn.com/oup/backfile/Content_public/")))
print([(x.split('?')[0].split('/')[-1],len(x)) for x in sources])
for k in [32,4]:
 h=(st/f'find_oahtml{k}').read_text()
 print('file',k,re.findall('(?:data\-pdf|citation_pdf_url|PDFLink).{0,120}',h))
 print([r[:135] for r in h.splitlines() if 'article-id' in r or 'article-content' in r or 'pdf-only' in r or 'fulltext' in r][:8])
q=E.parse(st/'find_xml4');print('XML',[(t.tag,t.attrib) for t in q.findall('.//graphic')])
print((st/'find_bio').read_text()[-470:])
with cf.ThreadPoolExecutor(3) as t:list(t.map(take,sources))
