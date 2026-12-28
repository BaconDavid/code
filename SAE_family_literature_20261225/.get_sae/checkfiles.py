from grab import *
for n in [1,3,13,19,24,28,29,30,33,25]:
 if path(n).exists():continue
 if n==25:
  u='https://openreview.net/pdf?id=H0GotyksG4'
  paths=[f for f in dir.glob('*.pdf') if re.match('^(?:b4172|2a735|H0Got|Decoding|[0-9]+_Decoding)',f.name)]
 else:
  u='https://www.biorxiv.org/content/'+re.search(r'10\.\d+/\d{4}\.\d+\.\d+\.\d+',rows[n][11])[0]+('v2' if n in [13,33] else 'v1')+'.full.pdf'
  paths=[p for p in dir.glob(u.split('/')[-1][:-3]+'*') if p.suffix in ('.html','.pdf')]
 for f in paths:
  if path(n).exists():break
  ok,m=verify(n,f);out(n,f.name,ok,m)
  if ok:save(n,f,u,m)
print('missing:',[(i,rows[i][2][:12]) for i in range(1,35) if not path(i).exists()])
