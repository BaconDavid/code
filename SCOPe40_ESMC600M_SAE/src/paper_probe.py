from engine import *
from baselines import greedy,triple
from repeat import bootstrap
def run(sp):
 pool=Pool(sp,True);o=pool.o;d=pool.d
 data=np.load(o/'probe2.npz')
 keep=data['Protected_dest']>=0
 q=np.flatnonzero(~keep);train=np.flatnonzero(keep)
 assert len(q)==pool.Q
 sets={};rows=[]
 for name in ['Protected','FL','NoBranch','NoBackup','HybridFF','MMD','NoPLM','Random']:
  sets[name]=[(data[name][train]>0).astype(float)]
 t=pd.read_csv(d.p/'paper.tsv',sep='\t',header=None)
 i,j=[t[k].str[1:].astype(int).values for k in (0,1)]
 for name in ['Repset-ID','Mix-L']:
  def mat(u,v,x):
   M=csr_matrix((x,(u,v)),shape=(d.n,d.n))[train][:,train]
   M.setdiag(1.);M.sort_indices();return M
  if name=='Mix-L':
   s=mat(i,j,np.exp(-t[3].values/100));h=mat(i,j,t[2].values/100.)
   l=.002*d.len[train]
  else:
   s=h=mat(d.bi,d.bj,d.pid);l=0.
  reps=[]
  for seed in range(10):
   gain=np.asarray(s.sum(1)).ravel()+l
   idx=greedy(gain,pool.K,np.random.default_rng(seed+7723).permutation(len(train)),*triple(s),*triple(s.T.tocsr()),*triple(h+h.T))
   a=np.zeros(len(train));a[idx]=1
   assert sum(a)==pool.K
   reps.append(a)
  sets[name]=reps
 z=pd.read_csv(d.o/'remote_pairs.csv.gz');z=z[z.identity<.2]
 i,j=z.i.values,z.j.values;adj=csr_matrix((np.ones(len(i)),(i,j)),shape=(d.n,d.n))
 M=(adj+adj.T)[q][:,train]
 m=np.asarray(M.sum(1)).ravel()
 for name,seqs in sets.items():
  h=M@np.stack(seqs,axis=1)
  for threshold in [1,2]:
   valid=m>=threshold;v=np.mean(h>=threshold,1)
   for l,x in zip(q[valid],v[valid]):rows.append(dict(method=name,metric='kept'+str(threshold),q=l,x=x))
 df=pd.DataFrame(rows);df.to_csv(o/'support_by_query.csv',index=False)
 b=bootstrap(d,df);b.to_csv(o/'support_ci.csv',index=False);print(b.round(4).to_string(index=False))
 np.savez_compressed(o/'support_ids.npz',train=train,q=q,**sets)
if __name__=='__main__':run(sys.argv[1])

