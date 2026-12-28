from common import *
def review(d):
 o=d.out
 z=np.load(o/'retrieval_sets.npz');tr=z['train'];q=z['q']
 sets={k:z[k] for k in z.files if k not in ['q','train']}
 assert len(np.unique(np.r_[q,tr]))==len(tr)+len(q)==d.n
 t=pd.read_csv(d.o/'remote_pairs.csv.gz');t=t[t.identity<.2]
 t[['i','j','sf','identity']].to_csv(o/'positive_pid.csv.gz',index=False)
 x=mat(t.i.values,t.j.values,np.ones(len(t)),d.n);x=(x+x.T).tocsr()
 q=q[np.asarray(x[q][:,tr].sum(1)).ravel()>0];assert d.ok[q].all()
 truth=x[q].toarray()>0;den=truth[:,tr].sum(1);rows=[]
 with threadpool_limits(limits=5,user_api='blas'):s=d.peaks[q]@d.peaks.T
 for key,ss in sets.items():
  for r,sel in enumerate(ss):
   assert not np.any(np.isin(sel,z['q']))
   assert len(sel)==len(np.unique(sel))==len(sets['SAEjoint'][0])
   # independent full sort, no label filtering
   out=sel[np.argsort(-s[:,sel],axis=1)[:,:5]]
   h=truth[np.arange(len(q))[:,None],out]
   retained=truth[:,sel].sum(1)
   samefamily=d.fam[q,None]==d.fam[out]
   samesf=d.sf[q,None]==d.sf[out]
   unkn=~d.ok[out]&samesf
   close=samesf&d.ok[out]&~samefamily&~h
   assert np.all(h+0+close+unkn+samefamily+(~samesf)==1)
   rows.extend(zip([key]*len(q),[r]*len(q),q,d.sf[q],den,retained,h.mean(1),h.sum(1)/den,(retained>=1)*1.,np.where(den>=2,retained>=2,np.nan),samefamily.mean(1),close.mean(1),unkn.mean(1),(~samesf).mean(1),samesf.mean(1)))
 u=pd.DataFrame(rows,columns=['method','repeat','q','sf','available','retained','P','R','kept1','kept2','sameFamily','close','unknownSFmember','otherSF','anySF'])
 u.to_csv(o/'decomposition.csv.gz',index=False);m=u.groupby('method')[['P','R','kept1','kept2','sameFamily','close','unknownSFmember','otherSF','anySF']].mean()
 m.to_csv(o/'composition.csv')
 print(len(q),sum(den>=2));print(m.round(5).to_string())
 t=pd.read_csv(o/'open_summary.csv').query("cut==5 and ranker=='SAE'").set_index('method')
 assert np.allclose(t.loc[m.index,['P','R']],m[['P','R']])
 for name in ['sameQ_FF','prop_FF','coreset']:
  w=pd.read_csv(o/(name+'.tsv'),sep='\t')
  v=(o/(name+'.fa')).read_text().splitlines()
  assert w.sid.is_unique and abs(w.weight.sum()-d.n)<1e-5
  assert [a.split()[0][1:] for a in v[::2]]==list(w.sid)
  seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
  assert np.array_equal(np.array(seq)[pd.Index(d.sid).get_indexer(w.sid)],v[1::2])
 rows=[];v=pd.read_csv(o/'groups.tsv',sep='\t')
 r=pd.read_csv(o/'positive_pid.csv.gz')
 for key in ['HH90','peak','HH95','prior_ESM2']:
  r[key]=(v[key].values[r.i]==v[key].values[r.j]).astype(float)
 w=r.groupby('sf')[['HH90','peak','HH95','prior_ESM2']].mean();w.to_csv(o/'macro_R.csv')
 for k in ['HH90','HH95','prior_ESM2']:
  diff=w.peak-w[k];a=pd.DataFrame(dict(delta=diff.values,sf=w.index))
  lo,hi=qinterval(a,'delta','sf')
  rows.append(dict(base=k,more=sum(diff>0),same=sum(diff==0),less=sum(diff<0),delta=diff.mean(),lo=lo,hi=hi))
 w=pd.DataFrame(rows);print(w.round(5).to_string(index=False));w.to_csv(o/'macro_diff.csv',index=False)
 print('PASS',d.sp)
if __name__=='__main__':review(get(sys.argv[1]))
