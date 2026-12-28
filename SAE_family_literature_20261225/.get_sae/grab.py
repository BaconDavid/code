from pathlib import Path
import re,html,urllib.parse as up,subprocess as sp,concurrent.futures as cf,json,os,time,hashlib,csv,shutil,sys
dir=Path.home()/'Downloads'/'SAE'
tmp=Path('.get_sae')
rows=[None]+list(csv.reader(open('SAE_family.csv',encoding='utf-8-sig')))[1:]
def out(*args):print(*args,flush=True)
def fetch(u,p,timeout=48):
 a=sp.run(['curl','-sS','-fL','--proto','=https','--max-redirs','7','--connect-timeout','9','--max-time',str(timeout),'--max-filesize','180000000','-A','Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36','-o',str(p),'-w','%{http_code} %{content_type}',u],capture_output=True)
 return a.returncode,a.stdout.decode(errors="ignore"),a.stderr.decode(errors="ignore")[-110:]
def slug(t):return re.sub('[^a-z0-9]','',t.lower())
def verify(n,p):
 if not p.exists() or p.stat().st_size < 10000 or b'%PDF-' not in p.open("rb").read(700):return False,'not pdf'
 x=sp.run(['pdfinfo',str(p)],capture_output=True,timeout=16).stdout.decode(errors='ignore')
 pages=int((re.findall(r'^Pages:\s*(\d+)',x,re.M) or [0])[0])
 if pages<2:return False,'not multipage'
 t=sp.run(['pdftotext','-f','1','-l','3',str(p),'-'],capture_output=True,timeout=22).stdout.decode(errors="ignore")
 a=slug(t);b=slug(rows[n][2]); mat=sum(b[i:i+9] in a for i in range(len(b)-8))/(len(b)-8)
 (tmp/f'{n:02}.head').write_text(t[:1900])
 if mat<.74:return False,'similarity %.3f'%mat
 return True, [pages,mat]
def path(n):
 d=rows[n];t=re.sub(r'[\\/:?"*<>|]+',' -',d[2]);return dir/(f'{n:02d} - {d[4][:4]} - '+t+'.pdf')
def save(n,p,u,metrics):
 dest=path(n); assert not dest.exists(),str(dest)
 shutil.copyfile(p,dest);cksum=hashlib.sha256(dest.read_bytes()).hexdigest()
 (tmp/f'{n:02}.ok').write_text(json.dumps(dict(n=n,u=u,metrics=metrics,dest=dest.name,sha256=cksum)))
 out('OK',n,metrics,round(dest.stat().st_size/1e6,2),u[:90]);p.unlink()
def grab(n,urls,tag='a'):
 if path(n).exists():return
 for k,u in enumerate(urls):
  if not u:continue
  p=tmp/f'{n:02}.{tag}{k}'
  try:
   code,s,e=fetch(u,p,640 if n in (1,8) else 245)
   if code:out(n,'failed',s,e[:65],up.urlparse(u).hostname);continue
   ok,m=verify(n,p)
   if ok:save(n,p,u,m);break
   out(n,s,m,p.stat().st_size,u[:95])
  except Exception as e:out('error',n,repr(e)[:90])
def run(tasks,tag='a',w=6):
 with cf.ThreadPoolExecutor(w) as ex: list(ex.map(lambda kv:grab(*kv,tag),tasks.items()))
def links(n):
 r=rows[n]
 ar=re.search(r'arxiv.org/(?:html|abs|pdf)/([0-9.]+)',r[11]+' '+r[12]);bio=re.search(r'(10\.(?:1101|64898)/\d{4}\.\d\d\.\d\d\.\d+)',r[11]+' '+r[12])
 arl=['https://arxiv.org/pdf/'+ar[1]] if ar else []
 bl=['https://www.biorxiv.org/content/'+bio[1]+('v2' if n in (2,13) else 'v1')+'.full.pdf'] if bio else []
 pmlr={2:'v267/adams25a',4:'v311/silberg25a'}
 if n in pmlr:
  vol,id=pmlr[n].split('/')
  return [f'https://raw.githubusercontent.com/mlresearch/{vol}/main/assets/{id}/{id}.pdf',f'https://proceedings.mlr.press/{vol}/{id}/{id}.pdf']+bl
 custom={1:['https://biohub.ai/papers/esm_protein.pdf'],5:[r[12].split('#')[0]],6:[r[11]+'.pdf','https://europepmc.org/articles/PMC13631247?pdf=render'],7:['https://www.pnas.org/doi/pdf/10.1073/pnas.2506316122','https://europepmc.org/articles/PMC12403088?pdf=render'],8:[r[11]+'.pdf'],25:[r[11].split('#')[0]]}
 return custom.get(n,[])+arl+bl
if __name__=='__main__':
 run({n:links(n) for n in range(1,35)})

