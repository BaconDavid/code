from pathlib import Path as P
import csv,io,json,collections,hashlib
files=[P('search/benchmark_'+n) for n in ['query.lst','target.lst','all_domains.csv']]
queries,targets=[set(f.read_text().strip().splitlines()) for f in files[:2]]
tab=list(csv.DictReader(files[2].open()))
print('Unique query and target counts, and their overlap',len(queries),len(targets),len(queries&targets))
print([x['chopping'] for x in tab[:10]])
for ids in (queries,targets):
 xs=[x['chopping'] for x in tab if x['uniprot_id'] in ids]
 print('domains',len(xs),'single ranges',sum(s.count('-')==1 for s in xs))
