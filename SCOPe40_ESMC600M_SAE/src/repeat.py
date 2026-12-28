from compare import *
from guard import candidates,select
from finalrun import chains
from collections import defaultdict
def bootstrap(d,t,ref='Protected',num=3000):
 rng=np.random.default_rng(2241);out=[]
 for metric in t.metric.unique():
  sub=t[t.metric==metric].copy()
  sub['sf']=d.sf[sub.q.values]
  by=sub.pivot(index='q',columns='method',values='x')
  sf=d.sf[by.index.values]
  groups,inv=np.unique(sf,return_inverse=True);inv=inv.ravel()
  idx=rng.integers(len(groups),size=(num,len(groups)));n=np.bincount(inv)[idx].sum(1)
  for nm in by.columns:
   delta=by[ref].values-by[nm].values
   dif=np.bincount(inv,weights=delta)[idx].sum(1)/n
   lo,hi=np.quantile(dif,[.025,.975])
   out.append(dict(metric=metric,n=len(delta),sfs=len(groups),method=nm,mean=by[nm].mean(),delta=delta.mean(),lo=lo,hi=hi))
 return pd.DataFrame(out)
def check(sp):
 pool=Pool(sp,True);d=pool.d;o=pool.o;tab=np.load(o/'probe2.npz')
 data=[]
 for key in tab.files:
  if key.endswith('_dest'):continue
  w=tab[key]
  for gg,m,z in pool.blocks:
   if m==len(gg):continue
   q=gg[m:];g=gg[:m];assert np.all(w[q]==0)
   c=z[2][m:,:m];absent=z[-1][m:,:m]==0
   a=c**2*absent
   far=(d.sf[q,None]==d.sf[g])&(d.fam[q,None]!=d.fam[g])&d.ok[q,None]&d.ok[g]&absent
   for name,x,sm in [('plm',a,.25),('label',far.astype(float),1.)]:
    valid=(x.sum(1)>0)
    raw,delete=errors(x,w[g],sm)
    count=((x>0)&(w[g]>0)).sum(1);idx=(x>0).sum(1)>=2
    for metric,v,use in [('mass',raw,valid),('del',delete,valid),('two',count>=2,idx)]:
     data.extend((key,name+'_'+metric,int(j),float(k)) for j,k in zip(q[use],v[use]))
 t=pd.DataFrame(data,columns=['method','metric','q','x'])
 t.to_csv(o/'probes_raw.csv.gz',index=False);b=bootstrap(d,t);b.to_csv(o/'probe_ci.csv',index=False)
 print('done',sp)
if __name__=='__main__':check(sys.argv[1])

