from pathlib import Path
import hashlib,zipfile
p=Path('v2')
fs=[x for x in p.iterdir() if x.is_file() and x.suffix in ('.html','.md','.json','.csv','.txt')]
fs.extend((p/'src').glob('*.py'));fs.extend((p/'src').glob('*.sh'))
fs.append(p/'logs'/'validate')
assert (p/'logs'/'validate').read_text().strip().endswith('PASS')
for sp in ('dev','test','all'):
 o=p/sp;fs.extend(o.glob('*.csv'));fs.extend(o.glob('*assignment.tsv'));fs.extend(o.glob('*.fa'));fs.append(o/'inputs.npz')
 log=p/'logs'/('verify'+sp)
 assert log.read_text().count('identical')==2
 fs.append(log)
 if sp!='dev':assert (o/'support_ci.csv').exists()
files=sorted(set(fs));assert all(f.is_file() for f in files)
(p/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(p))+'\n' for f in files))
with zipfile.ZipFile(p/'PLM_coreset_v2.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for f in files+[p/'SHA256SUMS']:z.write(f,str(f.relative_to(p)))
with zipfile.ZipFile(p/'PLM_coreset_v2.zip') as z:assert z.testzip() is None
print(len(files),'files verified')

