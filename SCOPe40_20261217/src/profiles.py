from pathlib import Path
import sys,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import numpy as np
p=Path('data')/sys.argv[1];t=time.time()
seq=p.joinpath('seq.fa').read_text().splitlines()[1::2]
n=len(seq)
g=[set() for _ in seq]
for row in (p/'mm.tsv').open():
 a,b,pid,e,bits,qc,tc=row.split();a,b=int(a[1:]),int(b[1:])
 if a!=b and float(e)<=1e-3 and min(float(qc),float(tc))>=.6:
  g[a].add(b);g[b].add(a)
groups={};taken=set()
for a in sorted(range(n),key=lambda x:(-len(g[x]),-len(seq[x]),x)):
 if a in taken:continue
 m=[a]+sorted(g[a]-taken)
 groups[a]=m;taken.update(m)
assert len(taken)==n
with (p/'micro.tsv').open('w') as f:
 for a,m in groups.items():print(*m,file=f,sep='\t')
print(sys.argv[1],n,len(groups),'multi',sum(len(m)>1 for m in groups.values()),'max',max(map(len,groups.values())),flush=True)
def gen(pair):
 a,m=pair
 s=''.join(f'>q{j}\n{seq[j]}\n' for j in m)
 if len(m)>1:
  s=subprocess.run(['mafft','--thread','1','--quiet','--retree','1','--maxiterate','0','-'],input=s,text=True,stdout=subprocess.PIPE,check=True).stdout
  msa=[''.join(r.splitlines()[1:]).upper() for r in s.strip().split('>')[1:]]
  assert len(msa)==len(m)
  s=''.join('>q%d\n%s\n'%(k,''.join(c if r!='-' else (c.lower() if c!='-' else '') for c,r in zip(z,msa[0]))) for k,z in zip(m,msa))
 s=s.replace('U','X').replace('O','X')
 return 'q%d'%a,s.encode()+b'\0'
with ThreadPoolExecutor(12) as pool,open(p/'db_a3m.ffdata','wb') as data, open(p/'db_a3m.ffindex','w') as ix:
 for name,blob in pool.map(gen,sorted(groups.items(),key=lambda kv:'q%d'%kv[0])):
  print(name,data.tell(),len(blob),sep='\t',file=ix);data.write(blob)
print('profile A3M done',round(time.time()-t,2))
