from select_sae import *
from Bio import Align
from Bio.Align import substitution_matrices
from multiprocessing import Pool
import re
def ident(pair):
 i,j=pair;z=al.align(seq[i],seq[j])[0];return z.counts().identities/z.shape[1]
def selected(d,tr,k):
 p=json.load(open('sae/select.json'))['joint'];t=pd.read_csv(d.out/'groups.tsv',sep='\t')
 d.idf=np.log((len(tr)+1)/(d.B[tr].sum(0)+1)).astype('f')
 groups=[tr[idx] for idx in clusters(t.peak.values[tr])]
 with threadpool_limits(limits=3,user_api='blas'):
  M=calc(d,groups,p['mode']);ix,curves=fit(groups,M,p['beta']);x,quota=solve(groups,ix,curves,p['alpha'],k)
  out={'SAEjoint':[x]}
  for method,fl in [('sameQ_FL',True),('sameQ_FF',False)]:
   r=[]
   for g,q in zip(groups,quota):
    if q==len(g):r.extend(g);continue
    s=(d.peaks[g]@d.peaks[g].T).astype(float)
    h,_=local(s,fl);r.extend(g[h[:q]])
   out[method]=[np.array(r)]
 print('core set',len(groups),k,'train',len(tr),flush=True);return out
from baselines import dense_fl,dense_ff
def extra(d,tr,k,base):
 g0=pd.read_csv(d.out/'groups.tsv',sep='\t').peak.values
 groups=[tr[h] for h in clusters(g0[tr])]
 quota=np.array(list(map(len,groups)))
 v=d.peaks[tr]
 with threadpool_limits(limits=6,user_api='blas'):s=v@v.T
 np.clip(s,0,1,out=s);np.fill_diagonal(s,1.)
 out={'globalSAE_FL':[tr[dense_fl(s,k)]],'globalSAE_FF':[tr[dense_ff(s,k)]]}
 del s
 print('global ready',k,flush=True)
 # Allocate the extra slots proportionally to the number of members after the first in each cluster
 residual=(quota-1)*(k-len(groups))/(len(tr)-len(groups))
 a=np.floor(residual).astype(int)
 a[np.argsort(a-residual,kind='stable')[:k-len(groups)-a.sum()]]+=1
 R=[];V=[];pq=np.bincount(g0[base],minlength=g0.max()+1)
 for g,z in zip(groups,a+1):
  mat=(d.peaks[g]@d.peaks[g].T).astype(float)
  h,_=local(mat,False)
  R.extend(g[h[:z]])
  count=pq[g0[g[0]]]
  u,_=local((d.vc[g]@d.vc[g].T).astype(float),False)
  V.extend(g[u[:count]])
 out['prop_FF']=[np.asarray(R)]
 out['sameQ_C27FF']=[np.asarray(V)]
 return out
def full(d):
 z=np.load(d.out/'selection.npz');x=z['peak_joint']
 sets=extra(d,np.arange(d.n),len(x),x)
 for key in ['joint','sameQ_FL','sameQ_FF']:sets[key]=[z['peak_'+key]]
 seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
 g0=pd.read_csv(d.out/'groups.tsv',sep='\t').peak.values
 rows=[]
 for key,(v,) in sets.items():
  assert len(np.unique(v))==len(v)==len(x)
  rows.append(dict(method=key,**d.coverage(v)))
  if key in ['sameQ_FF','prop_FF']:
   weight=np.bincount(g0)/np.bincount(g0[v]);assert abs(weight[g0[v]].sum()-d.n)<1e-5
   pd.DataFrame(dict(sid=d.sid[v],cluster=g0[v],weight=weight[g0[v]])).to_csv(d.out/(key+'.tsv'),sep='\t',index=False)
   with open(d.out/(key+'.fa'),'w') as f:
    for u in v:print('>'+d.sid[u]+f' group={g0[u]} weight={weight[g0[u]]:.9f}\n'+seq[u],file=f)
 t=pd.DataFrame(rows);t.to_csv(d.out/'extra.csv',index=False)
 print(t[['method','k','Fhit','Fcov','SFhit','SFcov']].round(5).to_string(index=False))
 np.savez_compressed(d.out/'extra.npz',**sets)

def queryeval(d):
 global al,seq
 seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',s) for s in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 al=Align.PairwiseAligner(mode='global');al.substitution_matrix=substitution_matrices.load('BLOSUM62');al.open_gap_score=-10;al.extend_gap_score=-.5
 inp=np.load('v2/'+d.sp+'/support_ids.npz');tr=inp['train'];q=inp['q']
 k=int(inp['Repset-ID'][0].sum())
 sets=selected(d,tr,k)
 sets.update(extra(d,tr,k,sets['SAEjoint'][0]))
 for key in ['Protected','Repset-ID','Mix-L','HybridFF']:
  sets[key]=[tr[v>0] for v in inp[key]]
 rng=np.random.default_rng(27142);sets['random']=[rng.choice(tr,k,replace=False) for _ in range(10)]
 for key,aa in sets.items():
  for a in aa: assert len(np.unique(a))==len(a)==k and not np.intersect1d(q,a).size
 np.savez_compressed(d.out/'retrieval_sets.npz',q=q,train=tr,**sets)
 z=pd.read_csv(d.o/'remote_pairs.csv.gz');z=z[z.identity<.2]
 i=z.i.values;j=z.j.values;adj=mat(i,j,np.ones(len(i)),d.n);adj=(adj+adj.T).tocsr()
 q=q[np.asarray(adj[q][:,tr].sum(1)).ravel()>0]
 truth=adj[q].toarray()>0;den=truth[:,tr].sum(1)
 keep=(d.ok[None,:]&((d.sf[q,None]!=d.sf[None,:])|truth))
 # Keep known positives with PID<20 and verify every competing negative that could enter top k.
 print('query set',len(q),'positive count',den.sum(),flush=True)
 vc=unit(d.v-d.v[tr].mean(0))
 with threadpool_limits(limits=7,user_api='blas'):
  v={'C27':d.v[q]@d.v.T,'SAE':d.peaks[q]@d.peaks.T}
  # centered ESMC, recompute from unnormalized embeddings
  lookup=pd.Index(pd.read_csv('data/all/labels.tsv',sep='\t',header=None)[1]).get_indexer(d.sid)
  a=np.load('sae/data/dense.npy',mmap_mode='r')[0,lookup]
  a=unit(a-a[tr].mean(0));v['C27c']=a[q]@a.T
 for embed,s in v.items():s[~keep]=-2.
 def top(s,sel):
  z=s[:,sel]
  idx=np.argpartition(-z,9,axis=1)[:,:10]
  return sel[np.take_along_axis(idx,np.argsort(-np.take_along_axis(z,idx,axis=1),axis=1),axis=1)]
 seen=set();pairs=[];ind=np.arange(len(q))[:,None]
 with Pool(8) as pool:
  for step in range(12):
   test=set()
   for embed,s in v.items():
    for aa in sets.values():
     for sel in aa:
      out=top(s,sel);assert np.all(s[ind,out]>-2.)
      row,col=np.where(~truth[ind,out]);test.update((row*d.n+out[row,col]).tolist())
   diff=np.array(sorted(test-seen),int)
   if not len(diff):break
   seen.update(test);u=diff//d.n;w=diff%d.n
   pid=np.array(pool.map(ident,zip(q[u],w),chunksize=80));bad=pid>=.2
   for a in v.values():a[u[bad],w[bad]]=-2
   pairs.extend(zip(q[u],w,pid))
   print('aligned',step,len(diff),sum(bad),flush=True)
  else:raise RuntimeError('negative verification not converged')
 pd.DataFrame(pairs,columns=['query','target','identity']).to_csv(d.out/'ranking_negative_pid.csv.gz',index=False)
 rows=[]
 for embed,s in v.items():
  for name,aa in sets.items():
   for repeat,sel in enumerate(aa):
    out=top(s,sel);rel=truth[ind,out];r=truth[:,sel].sum(1)
    assert np.all(s[ind,out]>-2.)
    for cut in [1,5,10]:
     tp=rel[:,:cut].sum(1)
     rows.extend(zip([embed]*len(q),[name]*len(q),[repeat]*len(q),[cut]*len(q),q,d.sf[q],den,r,tp,tp/cut,tp/den,(tp>0).astype(float),r/den))
 t=pd.DataFrame(rows,columns=['ranker','method','repeat','cut','q','sf','available','retained','tp','P','R','hit','ceiling'])
 t.to_csv(d.out/'rank_queries.csv.gz',index=False)
 y=t.groupby(['ranker','method','cut','q','sf']).mean(numeric_only=True).reset_index()
 b=y.groupby(['ranker','method','cut'])[['P','R','hit','ceiling']].mean().reset_index();b['Q']=len(q);b['budget']=k
 b.to_csv(d.out/'rank_summary.csv',index=False)
 print(b[(b.cut==5)&(b.ranker!='C27c')].round(4).to_string(index=False))
 rows=[]
 for (ranker,cut),r in y.groupby(['ranker','cut']):
  for col in ['P','R','hit','ceiling']:
   w=r.pivot(index='q',columns='method',values=col)
   for name in w.columns:
    df=pd.DataFrame(dict(delta=(w.SAEjoint-w[name]).values,sf=d.sf[w.index.values]))
    lo,hi=qinterval(df,'delta','sf')
    rows.append(dict(ranker=ranker,cut=cut,metric=col,method=name,delta=df.delta.mean(),lo=lo,hi=hi))
 pd.DataFrame(rows).to_csv(d.out/'rank_ci.csv',index=False)
 print('PASS',d.sp)
if __name__=='__main__':
 d=get(sys.argv[1]);full(d);queryeval(d)

