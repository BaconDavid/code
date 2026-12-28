from radius import *
from hashlib import sha256
def audit(sp):
 d,s,c,p=init(sp);o=d.o;z=np.load(o/'orders_plus.npz');gc=pd.read_csv(o/'clusters.tsv',sep='\t')
 assert np.array_equal(gc.sid,d.sid)
 sq=(d.p/'seq.fa').read_text().splitlines()[1::2]
 assert sum(map(len,d.g))==d.n and np.all(np.isfinite(d.X))
 assert np.array_equal(np.sort(np.concatenate(d.g)),np.arange(d.n))
 radius=pd.read_csv(o/'radius.csv');k=int(radius.iloc[-1].k)
 a=pd.read_csv(o/'Radius_assign.tsv',sep='\t');q=pd.read_csv(o/'Radius_quota.csv')
 assert a.selected.sum()==k==q.selected.sum() and min(q.selected)>=1 and min(a.score)>=.26-1e-6
 assert set(a.representative)==set(a.sid[a.selected])
 assert np.all(a['group']==a.representative.map(a.set_index('sid')['group']))
 sid_to_seq=dict(zip(d.sid,sq));seqfiles=0
 assert len(sid_to_seq)==d.n
 for fa in o.glob('*.fa'):
  text=fa.read_text().splitlines();ids=[v.split()[0][1:] for v in text[::2]];seqfiles+=1
  assert len(text)==2*len(set(ids)) and [sid_to_seq[i] for i in ids]==text[1::2]
  if fa.stem=='Radius':assert set(ids)==set(a.representative)
  if fa.stem=='Adaptive_20':assert ids==list(d.sid[z['Adaptive:0'][:round(d.n*.2)]])
 assert seqfiles>=17
 if sp!='dev':
  stat=pd.read_csv(o/'low_id.csv');clu=pd.read_csv(o/'clustering.csv',index_col=0)
  for x in stat.query("level=='all'").itertuples():assert abs(x.precision-clu.loc[x.method,'crossP'])<1e-8 and abs(x.recall-clu.loc[x.method,'crossR'])<1e-8
 # Hold the joint partition and budget fixed while changing the within-group scores.
 ids=cos_id(d);esm=similarity(d,'26');rows=[]
 f=np.zeros(d.n,bool);f[np.load(o/'radius_control_ids.npz')['Radius']]=True
 count=np.bincount(c[f])
 for method,m in [('Identity',ids),('ESM',esm),('Hybrid',s)]:
  res=np.empty(d.n);rank=np.empty(d.n);v=[]
  for g in clusters(c):
   t,gain=local(m[np.ix_(g,g)],False);ix=g[t]
   res[ix]=gain;res[ix[0]]=2;rank[ix]=np.arange(len(ix))
   v.extend(ix[:count[c[g[0]]]])
  z1=np.lexsort((np.arange(d.n),rank,-res))[:k]
  for kind,xx in [('sameK',z1),('sameQuota',np.array(v))]:
   if method=='Hybrid':assert set(xx)==set(np.flatnonzero(f))
   rows.append(dict(method=method,mode=kind,**d.coverage(xx)))
 pd.DataFrame(rows).to_csv(o/'radius_ablation.csv',index=False)
 print(sp,d.n,d.F,d.S,'known',d.ok.sum(),'multi family SF',sum(d.denom>0),'seqfiles',seqfiles,'min score',a.score.min(),'test verified',flush=True)
if __name__=='__main__':
 assert sha256(Path('data/astral40.fa').read_bytes()).hexdigest()=='e6d3213b38225f617966686809fa5531f0de6a7d00d01692477476a1493ab037'
 datasets={};folds={}
 for sp in ['dev','test','all']:
  df=pd.read_csv('data/'+sp+'/labels.tsv',sep='\t',header=None);datasets[sp]=set(df[1]);folds[sp]=set('.'.join(t.split('.')[:2]) for t in df[2]);audit(sp)
 assert not folds['dev']&folds['test'] and not datasets['dev']&datasets['test']
 assert datasets['dev']|datasets['test']==datasets['all']
 print('OK, all assertions passed')

