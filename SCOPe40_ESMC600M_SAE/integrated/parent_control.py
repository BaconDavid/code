from benchmark import *
def run(sp):
 d=get(sp);o=root/sp
 g=pd.read_csv(d.out/'groups.tsv',sep='\t');assert np.array_equal(d.sid,g.sid)
 x=np.load(o/'probe_sets.npz')
 sub=pd.read_csv(d.out/'positive_pid.csv.gz')
 adj=mat(sub.i.values,sub.j.values,np.ones(len(sub)),d.n);adj=(adj+adj.T).tocsr()
 q=x['q'];tr=x['train']
 truth=adj[q].toarray()>0;den=truth[:,tr].sum(1);yes=den>0
 with threadpool_limits(limits=5,user_api='blas'):s=d.peaks[q]@d.peaks.T
 rows=[];w=[];out={};summ=[]
 with threadpool_limits(limits=3,user_api='blas'):
  for exp,ix in [('complete',np.arange(d.n)),('holdout',tr)]:
   k=len(np.unique(g.HH95.values[ix]))
   print(exp,len(ix),k,flush=True)
   for col in ['HH95','HH90','peak','prior_ESM2','center27']:
    c=g[col].values
    ids=reselect(d,c,ix,k);out[exp+'_'+col]=ids
    assert len(ids)==len(np.unique(ids))==k and len(np.unique(c[ids]))==len(np.unique(c[ix]))
    cov=d.coverage(ids)
    if exp=='complete':
     rows.append(dict(parent=col,groups=len(np.unique(c)),**cov))
    else:
     assert not np.intersect1d(ids,q).size
     top=ids[np.argsort(-s[:,ids],axis=1)[:,:5]]
     n=truth[np.arange(len(q))[:,None],top].sum(1)
     w.append(pd.DataFrame(dict(q=q,sf=d.sf[q],parent=col,groups=len(np.unique(c[ix])),k=k,SF1=(d.sf[q]==d.sf[top[:,0]]).astype(float),P5=np.where(yes,n/5,np.nan),R5=np.where(yes,n/np.maximum(den,1),np.nan),hit5=np.where(yes,n>0,np.nan))))
 a=pd.DataFrame(rows);a.to_csv(o/'parent_control_full.csv',index=False)
 print(a[['parent','k','groups','Fhit','SFhit','Fcov']].round(6).to_string(index=False))
 t=pd.concat(w)
 t.to_csv(o/'parent_control_raw.csv.gz',index=False)
 z=t.groupby('parent')[['k','groups','SF1','P5','R5','hit5']].mean();z.to_csv(o/'parent_control_probe.csv')
 print(z.round(6).to_string())
 for key in ['P5','R5','hit5','SF1']:
  m=t.pivot(index='q',columns='parent',values=key).dropna()
  for c in m.columns:
   v=pd.DataFrame(dict(delta=(m.peak-m[c]).values,sf=d.sf[m.index.values]))
   lo,hi=qinterval(v,'delta','sf');summ.append(dict(base=c,metric=key,delta=v.delta.mean(),lo=lo,hi=hi))
 y=pd.DataFrame(summ);y.to_csv(o/'parent_control_ci.csv',index=False)
 print(y[y.base=='HH95'].round(6).to_string(index=False))
 np.savez_compressed(o/'parent_control_sets.npz',**out)
 print('PASS',sp)
if __name__=='__main__':run(sys.argv[1])
