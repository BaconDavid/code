from common import *
def run(d):
 o=d.out;z=np.load(o/'retrieval_sets.npz')
 tr=z['train'];q=z['q']
 t=pd.read_csv(o/'positive_pid.csv.gz')
 x=mat(t.i.values,t.j.values,np.ones(len(t)),d.n);x=(x+x.T).tocsr()
 q=q[np.asarray(x[q][:,tr].sum(1)).ravel()>0]
 truth=x[q].toarray()>0;den=truth[:,tr].sum(1)
 with threadpool_limits(limits=5,user_api='blas'):s=d.peaks[q]@d.peaks.T
 rows=[];ind=np.arange(len(q))[:,None]
 for key in z.files:
  if key in ('q','train'):continue
  for rep,sel in enumerate(z[key]):
   ranks=sel[np.argsort(-s[:,sel],axis=1)]
   ok=d.ok[ranks]
   for name,mask in [('knownOnly',ok),('knownDiffFam',ok&(d.fam[ranks]!=d.fam[q,None]))]:
    target=ranks[mask&(mask.cumsum(1)<=5)].reshape(len(q),5)
    a=truth[ind,target];h=a.sum(1)
    rows.extend(zip([key]*len(q),[rep]*len(q),[name]*len(q),q,d.sf[q],h/5,h/den,(h>0)*1.,[d.ok[sel].sum()]*len(q)))
 a=pd.DataFrame(rows,columns=['method','rep','condition','q','sf','P','R','hit','known'])
 b=a.groupby(['method','condition'])[['P','R','hit','known']].mean().reset_index()
 b.to_csv(o/'known.csv',index=False)
 print(b[b.method.isin(['Repset-ID','Mix-L','sameQ_FF','SAEjoint','sameQ_FL'])].round(6).to_string(index=False))
 # Difference in filtered ranking, with one query as statistical unit and SF-block bootstrap
 r=pd.read_csv(o/'rank_queries.csv.gz').query("ranker=='SAE' and cut==5");r['condition']='remoteOnly'
 u=pd.read_csv(o/'open_queries.csv.gz').query("ranker=='SAE' and cut==5");u['condition']='all'
 rows=[]
 for name,t in pd.concat([a,r,u],ignore_index=True).groupby('condition'):
  for metric in ['P','R','hit']:
   p=t.pivot_table(index='q',columns='method',values=metric)
   for k in ['SAEjoint','sameQ_FF']:
    for base in ['Repset-ID','Mix-L','globalSAE_FL','sameQ_FL','sameQ_C27FF','prop_FF','HybridFF','Protected']:
     df=pd.DataFrame(dict(delta=(p[k]-p[base]).values,sf=d.sf[p.index.values]))
     lo,hi=qinterval(df,'delta','sf')
     rows.append(dict(condition=name,metric=metric,method=k,baseline=base,delta=df.delta.mean(),lo=lo,hi=hi))
 v=pd.DataFrame(rows);v.to_csv(o/'conditions_ci.csv',index=False)
 print(v.query("method=='sameQ_FF' and baseline=='Repset-ID'").round(5).to_string(index=False))
 print('PASS',d.sp)
if __name__=='__main__':run(get(sys.argv[1]))
