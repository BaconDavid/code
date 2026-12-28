from install_pdfs import *
from http.client import IncompleteRead
from zipfile import ZipFile,is_zipfile
import zlib,struct
def stream(n):
 p=st/f'assets_4_{n}.zip'
 s='https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles'+(['?includeInlineImage=true','','?includeInlineImage=Y'][n])
 try:
  with u.urlopen(s,timeout=135) as f,p.open('wb') as w:
   while True:
    try:b=f.read(8192)
    except IncompleteRead as e:w.write(e.partial);break
    if not b:break
    w.write(b)
 except Exception as e:print(n,e,flush=True)
 if p.exists():readit(p)
def readit(p):
 b=p.read_bytes(); print(p.name,len(b),flush=True)
 for m in re.finditer(b'PK\x03\x04',b):
  pos=m.start()
  ns,xs=struct.unpack_from('<HH',b,pos+26);s=b[pos+30:pos+30+ns].decode()
  if not re.fullmatch(r'EMS219930[-._A-Za-z0-9]+',s):continue
  z=zlib.decompressobj(-15);d=z.decompress(b[pos+30+ns+xs:])
  print(s,len(d),z.eof,flush=True)
  if z.eof and (not (st/s).exists() or len(d)>(st/s).stat().st_size):(st/s).write_bytes(d)
if __name__=='__main__':
 readit(st/'ted_sup.zip')
 with cf.ThreadPoolExecutor(2) as t:list(t.map(stream,[0,1]))
