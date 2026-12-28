from pathlib import Path
import hashlib,zipfile,re
p=Path('sae/integrated')
assert 'PASS test' in (p/'test.log').read_text() and 'PASS all' in (p/'all.log').read_text()
for sp in ['test','all']:
 assert ('PASS '+sp) in (p/('control_'+sp+'.log')).read_text()
 assert (sp+' PASS') in (p/'verified.log').read_text() and (sp+' PASS') in (p/'map.log').read_text()
for i in re.findall(r'\]\(([^)]+)\)',(p/'REPORT.md').read_text()):
 if '://' not in i:assert (p/i).exists(),i
files=[q for q in p.rglob('*') if q.is_file() and q.name!='SHA256SUMS' and q.suffix not in ('.zip','.pyc')]
ck=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
manifest=p/'SHA256SUMS'
manifest.write_text(''.join(ck(q)+'  '+str(q.relative_to(p))+'\n' for q in sorted(files)))
z=p/'integrated.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as a:
 for q in files+[manifest]:a.write(q,q.relative_to(p))
with zipfile.ZipFile(z) as a:assert a.testzip() is None
print(len(files),z.stat().st_size,ck(z))
