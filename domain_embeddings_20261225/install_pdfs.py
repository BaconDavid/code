from paper_ids import *
import shutil,unicodedata
base.mkdir(exist_ok=True)
def filename(i):
 a=papers[i];model=a[2].split(' • ')[0].replace(' / ',' and ')
 title=a[3];year=a[4][0:4]
 if model.lower() not in title.lower() and len(model)<36 and not model.endswith('等'):title=model+' - '+title
 nn=re.sub('[/:?*"<>|\\\\]',' ',title)
 nn=' '.join(nn.split()).strip('. ')
 while len(nn.encode())>211:nn=nn.rsplit(' ',1)[0]
 return f'{i:02} - {year} - {nn}.pdf'
def collect():
 found={}
 for f in sorted(st.glob('??.json')):
  v=json.loads(f.read_text());i=v['id']
  src=f.with_suffix('.pdf');dst=base/filename(i)
  assert hashlib.sha256(src.read_bytes()).hexdigest()==v['sha']
  if not dst.exists():
   with dst.open('xb') as w,src.open('rb') as r:shutil.copyfileobj(r,w)
  assert hashlib.sha256(dst.read_bytes()).hexdigest()==v['sha']
  found[i]=v
 assert len({v['sha'] for v in found.values()})==len(found)
 return found
if __name__=='__main__':
 d=collect();print(len(d),sum(v['n'] for v in d.values()),'missing',set(papers)-set(d))
 for i in papers:print(filename(i)[:92])
