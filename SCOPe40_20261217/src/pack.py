from pathlib import Path
import zipfile,hashlib
fs=[Path(x) for x in ['REPORT.html','REPORT.md','report.css','comparison.png','README.md','data/source.url','data/source.sha256','logs/audit','logs/parse.log']]
fs+=sorted(x for x in Path('src').glob('*') if x.suffix in ['.py','.sh'])
fs+=sorted(x for x in Path('results').glob('*') if x.is_file())
for sp in ['dev','test','all']:
 p=Path('results')/sp
 fs.append(Path('data')/sp/'labels.tsv')
 fs+=sorted(p.glob('*.csv'))
 fs+=[p/'clusters.tsv']
 for m in ['ablate','finish','hh90']:fs.append(Path('logs')/(m+'_'+sp))
 if sp in ('test','all'):
  fs.extend([p/fn for fn in ['Radius.fa','Radius_assign.tsv','Adaptive_20.fa','Adaptive_20_assign.tsv','EveryCluster_50.fa','EveryCluster_50_assign.tsv','OnePerCluster.fa','OnePerCluster_assign.tsv','macro_low.csv']])
fs=sorted(set(fs))
assert 'OK, all assertions passed' in Path('logs/audit').read_text()
assert Path('REPORT.html').read_text().count('<table')==4
for p in fs:assert p.is_file(),p
Path('SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in fs))
with zipfile.ZipFile('SCOPe40_20261217.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
 for p in fs+[Path('SHA256SUMS')]:f.write(p)
with zipfile.ZipFile('SCOPe40_20261217.zip') as f:assert f.testzip() is None
print('verified',len(fs))

