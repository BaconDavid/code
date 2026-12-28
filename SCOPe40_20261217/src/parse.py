import numpy as np,sys,re,collections
from pathlib import Path
for sp in sys.argv[1:]:
 p=Path('data')/sp
 with open(p/'micro.tsv') as f:gs=[list(map(int,r.split())) for r in f]
 n=len((p/'labels.tsv').read_text().splitlines());assert sorted(sum(gs,[]))==list(range(n))
 mp={m[0]:i for i,m in enumerate(gs)}
 lengths=np.array(list(map(len,(p/'seq.fa').read_text().splitlines()[1::2])))
 query=set();dbq=set();neff=[];hits={};valid=0;multi=0;nb=0;ps=[]
 with open(p/'hits.ffdata','rb') as fd:
  for row in (p/'hits.ffindex').open():
   qid,off,sz=row.split();fd.seek(int(off));blob=fd.read(int(sz));assert blob.endswith(b'\0'),(qid,sz)
   lines=blob.decode().splitlines();assert lines[0].split()[1]==qid,(qid,lines[:2]);assert 'Prob E-value' in lines[8],lines[8]
   a=int(qid[1:]);i=mp[a];query.add(a)
   assert int(lines[1].split()[1])==lengths[a]
   neff.append(float(lines[3].split()[1]));ps.append(int(lines[4].split()[1]))
   isself=False
   for ln in lines[9:]:
    if not ln.strip():break
    w=ln.split(); assert w[1].startswith('q'),ln
    b=int(w[1][1:]);j=mp[b];prob=float(w[2]);e=float(w[3]);cols=int(w[7]);cov=cols/max(lengths[a],lengths[b])
    if a==b:isself=True;continue
    if prob<10: continue
    if (i,j) not in hits or hits[i,j][0]<prob:hits[i,j]=(prob,e,cols,cov)
   valid+=isself
 assert query==set(mp) and len(neff)==len(mp)
 with (p/'db_a3m.ffdata').open('rb') as f:
  for row in (p/'db_a3m.ffindex').open():
   nam,off,sz=row.split();f.seek(int(off));a3m=f.read(int(sz)).decode().strip('\0').splitlines();assert a3m[0]=='>'+nam
   ix=mp[int(nam[1:])];assert len(a3m)==2*len(gs[ix])
   for a,seq in zip(a3m[::2],a3m[1::2]):
    ii=int(a[2:]);assert ii not in dbq and len(seq.replace('-',''))==lengths[ii];dbq.add(ii)
 assert len(dbq)==n
 with (p/'hh.tsv').open('w') as out:
  print('query','target','prob','e','cols','coverage',sep='\t',file=out)
  for (i,j),info in sorted(hits.items()):print(i,j,*info,sep='\t',file=out)
 print(sp,n,len(gs),len(query),'selfhits',valid,'MSA>1',sum(len(g)>1 for g in gs),'seqs in multi',sum(len(g) for g in gs if len(g)>1),'neff>1',sum(u>1.001 for u in neff),'searched',np.mean(ps),'HHR edges',len(hits),'>=90 cov>=.5',sum(pr>=90 and cv>=.5 for pr,ev,l,cv in hits.values()),flush=True)

