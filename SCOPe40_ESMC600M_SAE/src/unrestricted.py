from common import *
def run(d):
 x=np.load(d.out/'retrieval_sets.npz')
 tr=x['train'];q=x['q'];sets={n:x[n] for n in x.files if n not in ('q','train')}
 z=pd.read_csv(d.o/'remote_pairs.csv.gz');z=z[z.identity<.2]
 adj=mat(z.i.values,z.j.values,np.ones(len(z)),d.n);adj=(adj+adj.T).tocsr()
 q=q[np.asarray(adj[q][:,tr].sum(1)).ravel()>0]
 truth=adj[q].toarray()>0;den=truth[:,tr].sum(1);idx=np.arange(len(q))[:,None]
 lookup=pd.Index(pd.read_csv('data/all/labels.tsv',sep='\t',header=None)[1]).get_indexer(d.sid)
 a=np.load('sae/data/dense.npy',mmap_mode='r')[0,lookup]
 a=unit(a-a[tr].mean(0))
 rows=[]
 for ranker,v in [('SAE',d.peaks),('C27c',a),('C27',d.v)]:
  with threadpool_limits(limits=6,user_api='blas'):score=v[q]@v.T
  for method,lists in sets.items():
   for repeat,sel in enumerate(lists):
    k=len(sel)
    assert len(np.intersect1d(sel,x['q']))==0
    s=score[:,sel]
    t=np.argpartition(-s,9,axis=1)[:,:10]
    top=sel[np.take_along_axis(t,np.argsort(-np.take_along_axis(s,t,axis=1),axis=1),axis=1)]
    hits=truth[idx,top].cumsum(1);ret=truth[:,sel].sum(1)
    for cut in [1,5,10]:
     h=hits[:,cut-1]
     rows.extend(zip([ranker]*len(q),[method]*len(q),[repeat]*len(q),[cut]*len(q),q,d.sf[q],den,ret,h,h/cut,h/den,(h>0).astype(float),ret/den))
 t=pd.DataFrame(rows,columns=['ranker','method','repeat','cut','q','sf','available','retained','tp','P','R','hit','ceiling'])
 t.to_csv(d.out/'open_queries.csv.gz',index=False)
 y=t.groupby(['ranker','method','cut','q','sf']).mean(numeric_only=True).reset_index()
 b=y.groupby(['ranker','method','cut'])[['P','R','hit','ceiling']].mean().reset_index()
 b['Q']=len(q);b['budget']=k;b['n_sf']=len(set(d.sf[q]));b['relevant']=den.sum();b['pool']=len(tr);b['heldout']=len(x['q'])
 b.to_csv(d.out/'open_summary.csv',index=False)
 print(b.query("cut==5 and ranker=='SAE'").round(5).to_string(index=False),flush=True)
 # Sanity: an unrestricted top-k cannot recover more remote positives than a filtered top-k.
 r=pd.read_csv(d.out/'rank_summary.csv').merge(b,on=['ranker','method','cut'])
 assert np.all(r.R_x>=r.R_y-1e-7) and np.allclose(r.ceiling_x,r.ceiling_y)
 rows=[]
 for cut,g in y.groupby('cut'):
  for col in ['P','R','hit','ceiling']:
   w=g.pivot(index='q',columns=['method','ranker'],values=col)
   for m,rank in w.columns:
    for n,other in [('SAEjoint',rank),(m,'SAE'),('sameQ_FF',rank)]:
     if (m,rank)==(n,other): continue
     df=pd.DataFrame(dict(delta=(w[n,other]-w[m,rank]).values,sf=d.sf[w.index.values]))
     lo,hi=qinterval(df,'delta','sf')
     rows.append(dict(cut=cut,metric=col,selectorA=n,rankerA=other,selectorB=m,rankerB=rank,delta=df.delta.mean(),lo=lo,hi=hi))
 pd.DataFrame(rows).drop_duplicates().to_csv(d.out/'open_ci.csv',index=False)
 print('PASS',d.sp)
if __name__=='__main__':run(get(sys.argv[1]))
