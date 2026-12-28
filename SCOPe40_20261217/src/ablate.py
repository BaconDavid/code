from radius import *
from collections import defaultdict
def main(sp):
 d,sim,c,p=init(sp);tau=json.load(open('results/radius.json'))['tau'];a=select(p,tau);k=len(a)
 dct=pd.read_csv(d.o/'clusters.tsv',sep='\t')
 rng=np.random.default_rng(4142)
 groups=clusters(c);used=np.zeros(d.n,bool);used[a]=True
 fl=[];rands=[[] for _ in range(50)];quotas=[]
 for g in groups:
  v=sim[np.ix_(g,g)];num=used[g].sum();ix,gain=local(v,True)
  fl.extend(g[ix[:num]]);quotas.append(num)
  for r in rands:r.extend(rng.permutation(g)[:num])
 h=defaultdict(list);raw=[]
 def record(n,idx):
  idx=np.array(idx)
  assert len(idx)==len(np.unique(idx))==k
  raw.append(dict(method=n,**d.coverage(idx)))
  sf=np.unique(d.fam[idx][d.ok[idx]])
  h[n].append(np.bincount(d.f2s[sf],minlength=d.S))
 record('Radius',a);record('SameQuota-FL',fl)
 assert np.array_equal(np.bincount(c[fl]),np.bincount(c[a]))
 for r in rands:record('SameQuota-Random',r)
 z=np.load(d.o/'orders_plus.npz')
 for name in z.files:
  if name.split(':')[0] in ['Mix-L','Repset-ID','Adaptive','Adaptive-HH','Adaptive-Guard','Hybrid-FF','ESM-FF','ESM-FL','Random','SR-ID','Mix']:
   record(name.split(':')[0],z[name][:k])
 allg={}
 for n in ['MM','HH','HH+PLM','Guard']:
  lab=dct[n].values;res=np.empty(d.n);rank=np.empty(d.n)
  for g in clusters(lab):
   ix,b=local(sim[np.ix_(g,g)],False);ix=g[ix]
   res[ix]=b;res[ix[0]]=2;rank[ix]=np.arange(len(ix))
  order=np.lexsort((np.arange(d.n),rank,-res))
  val=order[res[order]>1-tau];allg[n]=dict(groups=len(np.unique(lab)),**d.coverage(val))
  if n=='HH+PLM':assert set(val)==set(a)
  if len(np.unique(lab))<=k:record('FixedK-'+n,order[:k])
 pd.DataFrame(allg).T.to_csv(d.o/'same_threshold.csv')
 pd.DataFrame(raw).groupby('method').mean().to_csv(d.o/'radius_control.csv')
 np.savez_compressed(d.o/'radius_control_ids.npz',Radius=a,QuotaFL=fl,QuotaRandom=rands)
 ix=rng.choice(np.flatnonzero(d.sfam>0),size=(4000,sum(d.sfam>0)))
 den=d.sfam[ix].sum(1);rows=[]
 for n,x in h.items():
  delta=h['Radius'][0]-np.mean(x,axis=0)
  low,high=np.quantile(delta[ix].sum(1)/den,[.025,.975])
  rows.append(dict(method=n,deltaF=delta.sum(),delta=delta.sum()/d.F,lo=low,hi=high))
 pd.DataFrame(rows).to_csv(d.o/'radius_paired.csv',index=False)
 print(sp,pd.DataFrame(rows).round(4).to_string(index=False))
 # Price of reaching the same coverage as Radius, independent of any assigned sequence.
 costs=[];target=d.coverage(a)['Fhit']
 for name in z.files:
  m=name.split(':')[0]
  if m=='EveryCluster':continue
  x=z[name];index=np.flatnonzero(d.ok[x]);first=np.unique(d.fam[x[index]],return_index=True)[1]
  costs.append(dict(method=m,k=(np.sort(index[first])[target-1]+1 if len(first)>=target else np.nan)))
 pd.DataFrame(costs).groupby('method').k.agg(['mean','std','count','size']).to_csv(d.o/'radius_cost.csv')
if __name__=='__main__':main(sys.argv[1])

