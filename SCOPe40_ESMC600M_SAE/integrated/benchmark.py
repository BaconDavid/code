from select_sae import *
from coreset import cos_id
from pathlib import Path
import sys
root=Path('sae/integrated')
def pairs1(v):return int((v*(v-1)//2).sum())
def paircalc(d,c,sub):
 _,ix=np.unique(c,return_inverse=True)
 pred=pairs1(np.bincount(ix));den=pairs1(d.sc)
 hit=pairs1(np.unique(ix*d.S+d.sf,return_counts=True)[1])
 lr=avg(ix[sub.i.values]==ix[sub.j.values])
 return dict(cells=len(set(c)),pred=pred,tp=hit,true=den,pairP=hit/pred,pairR=hit/den,lowR=lr)
def radius(d,glabel,tr,k):
 # Same paths as the original Radius; match budget by taking largest in-path insertion distances.
 groups=[tr[p] for p in clusters(glabel[tr])]
 opts=json.load(open('results/adaptive.json'))
 v=d.vector(opts['layer'])
 d.seq();A=csr_matrix((d.pid.astype('f'),(d.bi,d.bj)),shape=(d.n,d.n));A=A.maximum(A.T)
 ids=[];dist=[];steps=[]
 for g in groups:
  if len(g)==1:s=np.array([0]);dg=np.array([2.])
  else:
   m=v[g]@v[g].T;np.clip(m,-1,1,out=m);m*=1-opts['blend'];m+=opts['blend']*A[g][:,g].toarray()
   np.fill_diagonal(m,1.);s,dg=local(m,False);dg[0]=2.
  ids.extend(g[s]);dist.extend(dg);steps.extend(np.arange(len(g)))
 ids=np.asarray(ids);dist=np.asarray(dist)
 original=ids[dist>1-json.load(open('results/radius.json'))['tau']]
 chosen=ids[np.lexsort((ids,steps,-dist))[:k]]
 assert len(np.unique(glabel[chosen]))==len(groups)
 return chosen,original
def reselect(d,glabel,tr,k):
 p=json.load(open('sae/select.json'))['joint']
 groups=[tr[g] for g in clusters(glabel[tr])]
 if len(groups)>k:return None
 d.idf=np.log((len(tr)+1)/(1+d.B[tr].sum(0))).astype('f')
 M=calc(d,groups,p['mode']);order,curve=fit(groups,M,p['beta'])
 _,q=solve(groups,order,curve,p['alpha'],k)
 r=[]
 for g,v in zip(groups,q):
  if v==len(g):r.extend(g);continue
  s=(d.peaks[g]@d.peaks[g].T).astype(float)
  o,_=local(s,False);r.extend(g[o[:v]])
 return np.array(r)
def ranktask(d,groups,sub,o):
 old=np.load(d.out/'retrieval_sets.npz');tr=old['train'];q=old['q'];k=old['sameQ_FF'].shape[1]
 sets={name:old[name] for name in old.files if name not in ('train','q')}
 with threadpool_limits(limits=3,user_api='blas'):
  for col in ['prior_ESM2','peak','HH90','center27']:
   label=groups[col].values
   if col in ['peak','prior_ESM2']:
    a,r=radius(d,label,tr,k);print('radius',col,'native',len(r),'vs matched',k)
    sets['RadiusK_'+col]=a[None,:]
   if col!='peak':
    a=reselect(d,label,tr,k)
    if a is not None:sets[col+'_sameQ_FF']=a[None,:]
 np.savez_compressed(o/'probe_sets.npz',q=q,train=tr,**sets)
 adj=mat(sub.i.values,sub.j.values,np.ones(len(sub)),d.n);adj=(adj+adj.T).tocsr()
 truth=adj[q].toarray()>0;den=truth[:,tr].sum(1);eligible=den>0
 print('held out',len(q),'eligible',eligible.sum(),flush=True)
 rows=[]
 lookup=pd.Index(pd.read_csv('data/all/labels.tsv',sep='\t',header=None)[1]).get_indexer(d.sid)
 a=np.load('sae/data/dense.npy',mmap_mode='r')[0,lookup]
 for ranker,v in [('SAE',d.peaks),('C27c',unit(a-a[tr].mean(0)))]:
  with threadpool_limits(limits=5,user_api='blas'):s=v[q]@v.T
  for key,rep in sets.items():
   for r,sel in enumerate(rep):
    assert len(np.unique(sel))==len(sel)==k and not np.intersect1d(q,sel).size
    t=s[:,sel];i=np.argpartition(-t,4,axis=1)[:,:5]
    top=sel[np.take_along_axis(i,np.argsort(-np.take_along_axis(t,i,axis=1),axis=1),axis=1)]
    rel=truth[np.arange(len(q))[:,None],top];n=rel.sum(1)
    sf=d.sf[q,None]==d.sf[top];fam=(d.fam[q,None]==d.fam[top])&d.ok[q,None]
    ret=truth[:,sel].sum(1)
    rows.append(pd.DataFrame(dict(method=key,ranker=ranker,repeat=r,q=q,sf=d.sf[q],ntrue=den,ret=ret,SF1=sf[:,0]*1.,SF5=sf.mean(1),F1known=np.where(d.ok[q],fam[:,0],np.nan),P5=np.where(eligible,n/5,np.nan),R5=np.where(eligible,n/np.maximum(1,den),np.nan),hit5=np.where(eligible,n>0,np.nan),kept1=np.where(eligible,ret>0,np.nan),kept2=np.where(den>=2,ret>1,np.nan))))
 t=pd.concat(rows);t.to_csv(o/'probe_raw.csv.gz',index=False)
 u=t.groupby(['ranker','method','q','sf']).mean(numeric_only=True).reset_index()
 z=u.groupby(['ranker','method'])[['SF1','SF5','F1known','P5','R5','hit5','kept1','kept2']].mean().reset_index();z['N']=len(tr);z['K']=k;z['Q']=len(q);z['Q_remote']=eligible.sum()
 z.to_csv(o/'probe_summary.csv',index=False)
 print(z[z.ranker=='SAE'].round(5).to_string(index=False),flush=True)
 prior=pd.read_csv(d.out/'open_summary.csv').query('cut==5')
 a=z.merge(prior,on=['method','ranker'])
 assert len(a)==24 and np.allclose(a.P,a.P5) and np.allclose(a.R,a.R5)
 rows=[]
 for r,x in u.groupby('ranker'):
  for col in ['SF1','SF5','P5','R5','hit5','kept2']:
   w=x.pivot(index='q',columns='method',values=col).dropna()
   for name in w.columns:
    a=pd.DataFrame(dict(delta=(w.sameQ_FF-w[name]).values,sf=d.sf[w.index.values]))
    lo,hi=qinterval(a,'delta','sf')
    rows.append(dict(ranker=r,metric=col,base=name,delta=a.delta.mean(),lo=lo,hi=hi))
 pd.DataFrame(rows).to_csv(o/'probe_ci.csv',index=False)
def full(d,g,sub,o):
 x=np.load(d.out/'family_sets.npz')
 sets={k:x[k] for k in x.files};k=sets['sameQ_FF'].shape[1]
 anchors=np.load(d.out/'selection.npz')
 for label in ['HH90','prior_ESM2','center27']:
  key=label+'_sameQ_FF';sets[key]=anchors[key][None,:]
 for key in ['no_pair','no_residual','sameQ_Random']:
  sets[key]=anchors['peak_'+key][None,:]
 old=np.load('v2/'+d.sp+'/primary.npz')
 for key in ['Protected','HybridFF']:sets[key]=np.flatnonzero(old[key]>0)[None,:]
 assert set(sets['Radius'][0])==set(np.flatnonzero(old['RadiusNative']>0))
 with threadpool_limits(limits=3,user_api='blas'):
  sets['RadiusK_peak']=radius(d,g.peak.values,np.arange(d.n),k)[0][None,:]
  aa,original=radius(d,g.prior_ESM2.values,np.arange(d.n),k)
  print('Radius recomputed overlap',len(set(original)&set(sets['Radius'][0])),len(original),k,flush=True)
 np.savez_compressed(o/'full_sets.npz',**sets)
 with threadpool_limits(limits=6,user_api='blas'):sim=d.peaks@d.peaks.T
 rows=[];arows=[];native={};fcounts={}
 for key,rep in sets.items():
  ff=[]
  for r,sel in enumerate(rep):
   assert len(np.unique(sel))==len(sel)==k
   m=np.zeros(d.n,bool);m[sel]=True
   sf=d.sf;represented=np.bincount(sf[sel],minlength=d.S)>0
   a=d.coverage(sel)
   f=np.unique(d.fam[sel][d.ok[sel]])
   ff.append(np.bincount(d.f2s[f],minlength=d.S))
   i=sub.i.values;j=sub.j.values
   rows.append(dict(method=key,repeat=r,**a,unselected=(~m).sum(),hasSF=represented[sf[~m]].mean(),both=(m[i]&m[j]).mean(),either=(m[i]|m[j]).mean()))
   def assess(mode,dst):
    assert (dst[sel]==sel).all() and m[dst].all()
    ok=d.ok&d.ok[dst]&~m;eq=sf==sf[dst];ef=d.fam==d.fam[dst]
    arows.append(dict(method=key,repeat=r,mode=mode,correct=int(eq[~m].sum()),wrong=int((~eq[~m]).sum()),SFAgree=eq[~m].mean(),known=int(ok.sum()),famAgree=ef[ok].mean(),**paircalc(d,dst,sub)))
   sel=np.sort(sel)
   dst=np.arange(d.n)
   for u in np.array_split(np.flatnonzero(~m),12):dst[u]=sel[sim[np.ix_(u,sel)].argmax(1)]
   assess('global_SAE',dst)
   if key in ['globalSAE_FF','globalSAE_FL','Mix-L','Repset-ID']:continue
   if key in ['Protected','HybridFF','Radius']:
    tag='RadiusNative' if key=='Radius' else key
    dst=old[tag+'_dest']
   else:
    col=key.removesuffix('_sameQ_FF') if key.endswith('_sameQ_FF') else 'peak'
    dst=np.arange(d.n)
    for c in clusters(g[col].values):
     b=c[m[c]];assert len(b)
     dst[c]=b[sim[np.ix_(c,b)].argmax(1)]
    dst[sel]=sel
   assess('within_group',dst);native[key]=dst
   if key=='sameQ_FF':
    assert np.all(g.peak.values[dst]==g.peak.values)
    pd.DataFrame(dict(sid=d.sid,cluster=g.peak,chosen=m,representative=d.sid[dst],similarity=sim[np.arange(d.n),dst],sf_match=eqv(d.sf,dst))).to_csv(o/'cluster_assignments.tsv',sep='\t',index=False)
    representatives=pd.DataFrame(dict(sid=d.sid[sel],cluster=g.peak.values[sel],assigned=np.bincount(dst,minlength=d.n)[sel]))
    representatives.to_csv(o/'selected.tsv',sep='\t',index=False)
    assert representatives.assigned.sum()==d.n
    seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
    (o/'selected.fa').write_text(''.join(f'>{d.sid[i]} cluster={g.peak[i]}\n{seq[i]}\n' for i in sel))
    assert set(pd.read_csv(d.out/'sameQ_FF.tsv',sep='\t').sid)==set(d.sid[sel])
  fcounts[key]=np.mean(ff,0)
 np.savez_compressed(o/'assignments.npz',**native)
 a=pd.DataFrame(rows);a.to_csv(o/'coverage_raw.csv',index=False)
 t=a.groupby('method').mean(numeric_only=True).drop(columns=['repeat']);t.to_csv(o/'coverage.csv')
 a=pd.DataFrame(arows);a.to_csv(o/'assignment_raw.csv',index=False)
 z=a.groupby(['mode','method']).mean(numeric_only=True).drop(columns=['repeat']);z.to_csv(o/'assignment.csv')
 d0=paircalc(d,g.peak.values,sub)
 print('original',d0,flush=True)
 print(t[['SFhit','Fhit','W2','hasSF']].round(5).to_string(),flush=True)
 print(z[['SFAgree','pairP','pairR','lowR']].round(5).to_string(),flush=True)
 fref=fcounts['sameQ_FF'];rng=np.random.default_rng(1663);v=rng.integers(d.S,size=(3000,d.S));delta=[]
 for key,f in fcounts.items():
  diff=fref-f;ci=np.quantile(diff[v].sum(1)/d.sfam[v].sum(1),[.025,.975])
  delta.append(dict(base=key,delta=diff.sum()/d.F,lo=ci[0],hi=ci[1]))
 pd.DataFrame(delta).to_csv(o/'coverage_ci.csv',index=False)
 pd.DataFrame([dict(parent=label,**paircalc(d,g[label].values,sub)) for label in ['HH95','HH90','prior_ESM2','center27','peak']]).to_csv(o/'parents.csv',index=False)
def eqv(v,dst):return v==v[dst]
if __name__=='__main__':
 d=get(sys.argv[1]);o=root/d.sp;o.mkdir(exist_ok=True)
 g=pd.read_csv(d.out/'groups.tsv',sep='\t');assert np.array_equal(d.sid,g.sid)
 sub=pd.read_csv(d.out/'positive_pid.csv.gz')
 ranktask(d,g,sub,o);full(d,g,sub,o)
 print('PASS',d.sp)
