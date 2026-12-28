from verify_pnas import *
from probe_full import probe
for k in (4,32):
 if k==4:
  source='https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/fullTextXML'
  title='TEDlm: domain-centric protein language models with optional structural pre-training'
 else:
  source='https://oup.silverchair-cdn.com/article-minimal/9036064'
  title=papers[k][3]
 integrate(k,st/f'read{k}.pdf',source,title)
 dest=base/'附录'/'可离线阅读的原文'
 dest.mkdir(parents=True,exist_ok=True)
 nm=('04 - TEDlm - bioRxiv' if k==4 else '32 - CATH and TED - NAR')
 for fr,to in [(st/f'read{k}.html',dest/(nm+'.html')),(st/('gkag1208_supplemental_file.pdf' if k==32 else 'EMS219930-supplement-supplementary_matrials.pdf'),dest.parent/(nm+' - 补充材料.pdf'))]:
  if not to.exists():shutil.copy2(fr,to)
  assert to.read_bytes()==fr.read_bytes()
def checkpages(i):
 f=base/filename(i)
 data=json.loads((st/f'{i:02}.json').read_text())
 info=subprocess.check_output(['pdfinfo',str(f)],timeout=15).decode(errors='ignore')
 assert int(re.search(r'Pages:\s*(\d+)',info)[1])==data['n'],i
 tx=subprocess.check_output(['pdftotext',str(f),'-'],stderr=subprocess.DEVNULL,timeout=60).decode(errors='ignore')
 assert len(tx)>2600,(i,len(tx))
 assert norm(data['title']) in norm(tx[:18000]) or (i==4 and norm('TEDlm: domain-centric protein language models with optional structural pre-training') in norm(tx)) or (i==13 and doi[i] in tx[:560]),i
 subprocess.run(['pdftoppm','-scale-to','212','-f','1','-l','1','-singlefile','-png',str(f),str(st/f'cover{i:02}')],check=True,timeout=20,stderr=subprocess.DEVNULL)
 return (i,len(tx),data['n'])
with cf.ThreadPoolExecutor(5) as pool:
 results=list(pool.map(checkpages,list(papers)))
 print('PASS',len(results),sum(s[2] for s in results),flush=True)
from PIL import Image,ImageDraw
sheet=Image.new('RGB',(8*170,5*225),'#d7d7d7')
for i in papers:
 im=Image.open(st/f'cover{i:02}.png')
 sheet.paste(im,(((i-1)%8)*170,((i-1)//8)*225))
 ImageDraw.Draw(sheet).text((((i-1)%8)*170+1,((i-1)//8)*225+1),str(i),fill='#800')
sheet.save(st/'allcovers.jpg',quality=91)
