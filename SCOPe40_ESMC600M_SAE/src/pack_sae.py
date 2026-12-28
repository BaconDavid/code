from pathlib import Path
import hashlib, zipfile, re
p=Path('sae')
for f in ['check_test','check_all','open_test','open_all','retrieval_test','retrieval_all','known_test','known_all','audit_test','audit_all','reference','family']:
 assert 'PASS' in (p/'logs'/f).read_text(),f
h=(p/'REPORT.html').read_text()
assert h.count('<table')>=7 and '33.04%' in h
paths=re.findall(r'\]\(([^)]+)\)',(p/'REPORT.md').read_text())
for path in paths:
 if '://' not in path: assert (p/path).exists(),path
members=[]
for pat in ['*.json','*.md','*.html','*.sha256','*.css','*.svg','versions.txt','src/*.py','src/*.sh','weights/archive.json','weights/config.json','weights/sha256.txt','logs/*','results/*/*']:
 members.extend([q for q in p.glob(pat) if q.is_file()])
files=sorted(set(members))
assert len(files)>100 and all(q.stat().st_size for q in files)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
out=p/'SHA256SUMS'
out.write_text(''.join(sha(f)+'  '+str(f.relative_to(p))+'\n' for f in files))
z=p/'SCOPe40_ESMC600M_SAE.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as a:
 for f in files+[out]:a.write(f,str(f.relative_to(p)))
with zipfile.ZipFile(z) as a:assert a.testzip() is None
print(len(files),z.stat().st_size,sha(z),h.count('<table'),len(paths))
