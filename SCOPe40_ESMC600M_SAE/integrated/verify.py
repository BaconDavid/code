from benchmark import *
from collections import Counter
def n2(items):return sum(n*(n-1)//2 for n in Counter(items).values())
for sp in ['test','all']:
 d=Data(sp);o=root/sp;prior=Path('sae/results')/sp
 w=pd.read_csv(o/'cluster_assignments.tsv',sep='\t')
 z=pd.read_csv(o/'selected.tsv',sep='\t')
 assert w.sid.tolist()==d.sid.tolist()
 assert np.array_equal(z.assigned,w.groupby('representative').size().loc[z.sid])
 assert np.array_equal(z.sid,w.sid[w.chosen])
 assert w.sf_match.values[~w.chosen].sum()==(6677 if sp=='test' else 9022)
 assert w.groupby('cluster').chosen.sum().min()>0
 c=pd.read_csv(o/'assignment.csv')
 a=c[(c['mode']=='within_group')&(c.method=='sameQ_FF')].iloc[0]
 assert n2(w.representative)==a.pred and n2(zip(w.representative,d.sfs))==a.tp
 assert n2(d.sfs)==a.true
 ids=np.load(o/'full_sets.npz')
 g=pd.read_csv(prior/'groups.tsv',sep='\t')
 seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
 ix=ids['RadiusK_peak'][0];ii=np.sort(ix)
 assert len(np.unique(g.peak.values[ii]))==g.peak.nunique()
 (o/'radius_peak.fa').write_text(''.join(f'>{d.sid[i]} cluster={g.peak[i]}\n{seq[i]}\n' for i in ii))
 for name,key in [('selected','sameQ_FF'),('radius_peak','RadiusK_peak')]:
  lines=(o/(name+'.fa')).read_text().splitlines()
  v=np.sort(ids[key][0]);assert np.array_equal([x.split()[0][1:] for x in lines[::2]],d.sid[v])
  assert [seq[i] for i in v]==lines[1::2]
  assert len(set(v))==len(z)
 a=pd.read_csv(o/'coverage.csv')
 b=pd.read_csv(o/'probe_summary.csv').query("ranker=='SAE'").copy()
 b['method']=b.method.replace({'RadiusK_prior_ESM2':'Radius','SAEjoint':'joint'})
 a=a.merge(b,on='method',how='left')
 a=a.merge(c[c['mode']=='global_SAE'][['method','SFAgree','pairP','pairR']].rename(columns={'SFAgree':'common_SF','pairP':'common_P','pairR':'common_R'}),on='method')
 a=a.merge(c[c['mode']=='within_group'][['method','SFAgree','pairP','pairR']],on='method',how='left')
 a[['method','k','SFhit','SFcov','Fhit','Fcov','W2','hasSF','common_SF','common_P','common_R','SFAgree','pairP','pairR','K','Q','SF1','Q_remote','P5','R5','hit5','kept2']].rename(columns={'k':'coverage_budget','K':'probe_budget'}).to_csv(o/'overview.csv',index=False)
 print(sp,'parents, multi, single selected',w.cluster.nunique(),(w.groupby('cluster').chosen.sum()>1).sum(),(w.groupby('cluster').chosen.sum()==1).sum(),flush=True)
 print(sp,'PASS')

