from paper_ids import *
for t in [32,4]:
 a=(st/f'find_oahtml{t}').read_text()
 print(t,a[:315])
 print('counts',[(w,a.count(w)) for w in ['article-body','<figure','<img','<table','<fig','reference__','ref-list','pdf','PDF','download','Abstract','Creative Commons','References','<h2','<p>']])
 print('headings',[re.sub('<[^>]+>','',' '.join(s.split()))[:100] for s in re.findall('<h2.+?</h2>',a,re.S)][:15])
 print('links',[(re.sub(r'\?.*','',x))[:180] for x in re.findall('(?:src|href)="([^"]+)"',a) if re.search('pdf|silverchair|.jpg|.png|.gif|watermark',x)][:16])
 print([l.strip()[:190].split('?')[0] for l in a.splitlines() if 'pdf' in l.lower()][:8])
j=json.load(open(st/'find_cathgit')); print([v['path'] for v in j['tree'] if v['path'].endswith('.pdf')])
