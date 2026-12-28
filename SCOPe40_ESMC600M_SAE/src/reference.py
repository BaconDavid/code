from common import *
for split in ['test','all']:
 d=get(split);o=d.out
 u=np.load(o/'retrieval_sets.npz')
 tr=u['train'];q=u['q']
 t=pd.read_csv(o/'positive_pid.csv.gz')
 x=mat(t.i.values,t.j.values,np.ones(len(t)),d.n);x=(x+x.T).tocsr()
 q=q[np.asarray(x[q][:,tr].sum(1)).ravel()>0]
 truth=x[q].toarray()>0;den=truth[:,tr].sum(1)
 with threadpool_limits(limits=5,user_api='blas'):s=d.peaks[q]@d.peaks.T
 rows=[];b=[]
 for method in ['uncompressed','SAEjoint','sameQ_FF','Repset-ID','Mix-L','sameQ_FL','Protected','globalSAE_FL']:
  pools=tr[None,:] if method=='uncompressed' else u[method]
  for r,sel in enumerate(pools):
   top=sel[np.argsort(-s[:,sel],axis=1)[:,:10]];ind=np.arange(len(q))[:,None]
   ok=truth[ind,top]
   known=d.ok[top];sf=d.sf[q,None]==d.sf[top];fm=d.fam[q,None]==d.fam[top]
   tags=np.select([ok,fm,~sf,~known],['remote','sameFamily','otherSF','unknownInSF'],'close')
   b.append(pd.DataFrame(dict(method=method,repeat=r,q=np.repeat(q,5),target=top[:,:5].ravel(),rank=np.tile(np.arange(1,6),len(q)),label=tags[:,:5].ravel(),cosine=s[ind,top][:,:5].ravel())))
   for cut in [1,5,10]:
    hits=ok[:,:cut].sum(1)
    rows.append(dict(method=method,repeat=r,cut=cut,budget=len(sel),P=hits.mean()/cut,R=(hits/den).mean(),hit=(hits>0).mean(),SF_P=sf[:,:cut].mean()))
 z=pd.DataFrame(rows).groupby(['method','cut'])[['budget','P','R','hit','SF_P']].mean().reset_index()
 z.to_csv(o/'uncompressed.csv',index=False)
 pd.concat(b).to_csv(o/'top5.csv.gz',index=False)
 print(split,z[z.cut==5].round(6).to_string(index=False));print('PASS',split)
