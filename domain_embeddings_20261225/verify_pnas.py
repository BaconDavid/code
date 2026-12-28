from install_pdfs import *
from get_full import norm
def integrate(i,src,url,override=''):
 b=src.read_bytes()
 info=subprocess.check_output(['pdfinfo',str(src)],stderr=subprocess.DEVNULL).decode(errors='ignore');n=int(re.search(r'Pages:\s*(\d+)',info)[1])
 text=subprocess.check_output(['pdftotext','-f','1','-l','2',str(src),'-'],stderr=subprocess.DEVNULL).decode(errors='ignore')
 print(i,n,text[:110])
 assert n>2 and (norm(override or papers[i][3]) in norm(text) or norm(doi[i]) in norm(text))
 dst=base/filename(i);old=st/f'{i:02}.json';new=st/f'{i:02}.pdf'
 if dst.exists():
  m=json.loads(old.read_text())
  assert m['sha']==hashlib.sha256(dst.read_bytes()).hexdigest()
  if m['sha']==hashlib.sha256(b).hexdigest():return
  assert i==34 and m['url'].startswith('https://arxiv.org/')
  shutil.copy2(old,st/'preprint34.json')
  shutil.copy2(dst,st/'preprint34.pdf')
  assert (st/'preprint34.pdf').read_bytes()==dst.read_bytes()
  oldver=base/'附录'/'其他版本';oldver.mkdir(parents=True,exist_ok=True)
  if not (oldver/'34 - PUFFIN - arXiv 2604.14796v1.pdf').exists():dst.rename(oldver/'34 - PUFFIN - arXiv 2604.14796v1.pdf')
  else:raise RuntimeError('previous version exists already')
 new.write_bytes(b)
 z=dict(id=i,title=papers[i][3],doi=doi[i],url=url,n=n,size=len(b),sha=hashlib.sha256(b).hexdigest(),match=norm(papers[i][3]) in norm(text))
 old.write_text(json.dumps(z))
 (st/f'{i:02}.txt').write_text(text)
 collect()
if __name__=='__main__':
 integrate(34,st/'find_pub34','https://pmc-oa-opendata.s3.amazonaws.com/PMC13340179.1/PMC13340179.1.pdf')
 for a in st.glob('assets_*.zip'):
  print(a.name,a.stat().st_size,a.read_bytes()[:110])
 print((st/'find_openarch').read_text()[:240])
 for i in (1,2,3,5,6,8,9,11,14,15,17,18,19,20,21,22,23,24,26,27,28,29,30,31,33,34,35,37,38):
  m=json.loads((st/f'{i:02}.json').read_text());s=(st/f'{i:02}.txt').read_text();print(i,m['n'],norm(doi.get(i,'x')) in norm(s),s[:46].replace('\n',' '))
