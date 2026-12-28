from common import *
for sp in ['test','all']:
 d=Data(sp);p=Path('sae/results')/sp
 v=np.load(p/'extra.npz');sets={k:v[k] for k in v.files}
 k=sets['joint'].shape[1]
 old=np.load(d.o/'orders_plus.npz')
 for name in ['Repset-ID','Mix-L']:
  sets[name]=np.stack([old[h][:k] for h in old.files if h.split(':')[0]==name])
 a=pd.read_csv(d.o/'Radius_assign.tsv',sep='\t')
 assert np.array_equal(a.sid,d.sid)
 sets['Radius']=np.flatnonzero(a.selected.values)[None,:]
 vals={};rows=[]
 for name,w in sets.items():
  counts=[]
  for u in w:
   assert len(np.unique(u))==len(u)==k
   f=np.unique(d.fam[u][d.ok[u]])
   counts.append(np.bincount(d.f2s[f],minlength=d.S))
  vals[name]=np.mean(counts,0)
 np.savez_compressed(p/'family_sets.npz',**sets)
 i=np.flatnonzero(d.sfam);ix=np.random.default_rng(4955).choice(i,(3000,len(i)));den=d.sfam[ix].sum(1)
 for name,s in vals.items():
  delta=vals['sameQ_FF']-s
  lo,hi=np.quantile(delta[ix].sum(1)/den,[.025,.975])
  rows.append(dict(method=name,reps=len(sets[name]),k=k,hits=s.sum(),Fcov=s.sum()/d.F,delta=delta.sum()/d.F,lo=lo,hi=hi))
 z=pd.DataFrame(rows);z.to_csv(p/'family_FF_ci.csv',index=False)
 print(sp,z.round(5).to_string(index=False))
 print('PASS',sp)
