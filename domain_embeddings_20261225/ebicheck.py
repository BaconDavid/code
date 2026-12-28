from ftp_ebi import *
from http.client import IncompleteRead
import zipfile,io
def gather(url,name):
 p=st/name
 try:
  with u.urlopen(url,timeout=125) as r,p.open('wb') as f:
   print('OPEN',name,r.status,r.headers.get('Content-Type'),flush=True)
   while True:
    try:b=r.read(8192)
    except IncompleteRead as e:f.write(e.partial);break
    if not b:break
    f.write(b)
    if f.tell()>20000000:break
 except Exception as e:print(name,e,flush=True)
 if p.exists():
  data=p.read_bytes();print(name,len(data),data[:28],flush=True)
  if data[:2]==b'PK':
   print(name,re.findall(rb'[a-zA-Z0-9_-]+[.](?:jpg|pdf|png|xml)',data)[:12],flush=True)
   if zipfile.is_zipfile(p):print(zipfile.ZipFile(p).namelist(),flush=True)
  elif name.endswith('html'):
   print([s[:160] for s in re.findall('(?:src|href)="([^"]+)"',data.decode(errors='ignore')) if '219930' in s or '.pdf' in s][:9],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as t:
  t.submit(see,'pdf/OA/')
  t.submit(gather,prefix+'article-html/PPR/01/2/7/9/ppr-PPR1279196.html','ted_ebi.html')
  t.submit(gather,"https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles?includeInlineImage=true",'ted_images.zip')
  t.submit(gather,"https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles",'ted_sup.zip')
