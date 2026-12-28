from common import *
from scipy.stats import rankdata
def rngnull(d,g,seed):
 rng=np.random.default_rng(seed);order=np.argsort(d.len);blocks=np.array_split(order,100)
 groups=clusters(g);idx=np.array([i for i,a in enumerate(groups) if len(a)>=5]);sel=[groups[i] for i in idx]
 rows=[]
 for step in range(51):
  lut=np.arange(d.n)
  if step>0:
   for b in blocks:lut[b]=rng.permutation(b)
  v=[]
  for i,x in zip(idx,sel):
   P=d.B[lut[x]].sum(axis=0)
   v.append((i,len(x),np.count_nonzero(P>=np.ceil(.8*len(x))),np.count_nonzero(P==len(x)),np.count_nonzero(P>0)))
  rows.append(v)
 a=np.asarray(rows,float)
 out=pd.DataFrame(dict(cluster=idx,n=a[0,:,1],observed80=a[0,:,2],null80=np.median(a[1:,:,2],axis=0),observed100=a[0,:,3],null100=np.median(a[1:,:,3],axis=0)))
 print('null',len(out),np.median(out.observed80),np.median(out.null80),np.median(out.observed100),np.median(out.null100),np.mean(out.observed80>out.null80),flush=True)
 return out
def rankstat(d,E):
 ratios=[]
 for subset,e in [('pure',E[E.bothPure]),('multionly',E[E.bothPure&(E.size1>=2)&(E.size2>=2)])]:
  for name in ['old2','add_center27','add_peak']:
   for key in ['J','IDF','peak']:
    x=e[e[name]]
    if len(x[x.sameSF]) and len(x[~x.sameSF]):
     ratios.append(dict(subset=subset,join=name,n=len(x),npos=sum(x.sameSF),neg=sum(~x.sameSF),measure=key,TP=x.loc[x.sameSF,key].median(),FP=x.loc[~x.sameSF,key].median(),auc=roc_auc_score(x.sameSF,x[key])))
 pd.DataFrame(ratios).to_csv(d.out/'joined_edges.csv',index=False)
 print('matched hh bin',flush=True)
 rows=[]
 for lo,hi in zip([20,40,60,80],[40,60,80,95]):
  z=E[E.bothPure&(E.hh>=lo)&(E.hh<hi)]
  if len(z[z.sameSF]) and len(z[~z.sameSF]):
   for key in ['J','IDF','peak','center27','hh']:
    rows.append(dict(min=lo,max=hi,**evalgrp(z.sameSF.values,z[key].values,key)))
 t=pd.DataFrame(rows);t.to_csv(d.out/'hh_bins.csv',index=False)
 print(t[t.method.isin(['J','hh'])].round(4).to_string(index=False))
def bootstrap(d):
 o=d.out;rng=np.random.default_rng(4955);idx=np.flatnonzero(d.sfam)
 z=np.load(o/'selection.npz');groups=pd.read_csv(o/'groups.tsv',sep='\t');c=groups.peak.values
 K=len(z['peak_joint']);g=clusters(c)
 def count(s):
  v=np.unique(d.fam[s][d.ok[s]])
  return np.bincount(d.f2s[v],minlength=d.S)
 ref=count(z['peak_joint']);values={}
 for key in z.files:values[key]=count(z[key])
 old=np.load(d.o/'orders_plus.npz')
 for key in ['Repset-ID','Mix-L','ESM-FF','Adaptive']:
  values[key]=np.mean([count(old[k][:K]) for k in old.files if k.split(':')[0]==key],0)
 tab=pd.read_csv(d.o/'Radius_assign.tsv',sep='\t')
 values['Radius']=count(np.flatnonzero(tab.selected.values))
 quota=np.bincount(c[z['peak_joint']])
 random=[]
 for i in range(50):
  a=np.concatenate([x if len(x)==k else rng.permutation(x)[:k] for x,k in zip(g,quota)])
  random.append(count(a))
 values['randomSameQuota50']=np.mean(random,0)
 v=rng.choice(idx,(3000,len(idx)));den=d.sfam[v].sum(1);rows=[]
 for k,y in values.items():
  dif=ref-y;lo,hi=np.quantile(dif[v].sum(1)/den,[.025,.975])
  rows.append(dict(method=k,k=K,hits=y.sum(),Fcov=y.sum()/d.F,delta=dif.sum()/d.F,lo=lo,hi=hi))
 pd.DataFrame(rows).to_csv(o/'selection_interval.csv',index=False)
def audit(sp):
 d=get(sp);o=d.out;groups=pd.read_csv(o/'groups.tsv',sep='\t');assert np.all(groups.sid==d.sid)
 E=pd.read_csv(o/'candidate_edges.csv.gz')
 rankstat(d,E);bootstrap(d)
 q=pd.read_csv(o/'quota.csv');w=pd.read_csv(o/'coreset.tsv',sep='\t')
 assert all(q.quota>=1) and all(q.quota<=q['size'])
 assert abs(w.weight.sum()-d.n)<1.e-6 and np.allclose(w.groupby('cluster').weight.sum(),q['size'])
 seq=(d.p/'seq.fa').read_text().splitlines()[1::2];s=(o/'coreset.fa').read_text().splitlines()
 assert len(set(w.sid))==len(w) and [x.split()[0][1:] for x in s[::2]]==list(w.sid)
 assert np.array_equal(np.array(seq)[pd.Index(d.sid).get_indexer(w.sid)],s[1::2])
 print('verified',sp,len(w),w.weight.sum(),flush=True)
 if sp!='dev':
  for key in ['HH95','prior_ESM2','peak']:
   print(key,flush=True)
   table=rngnull(d,groups[key].values,8762)
   table.to_csv(o/('null_'+key+'.csv'),index=False)
 print('PASS',sp)
if __name__=='__main__':audit(sys.argv[1])

