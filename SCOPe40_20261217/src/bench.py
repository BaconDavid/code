from adaptive import *
from baselines import *
from freeze import guard
def run(sp):
 start=time.time();d=Data(sp);cfg=json.load(open('results/protocol.json'))
 q=json.load(open('results/adaptive.json')); q0=json.load(open('results/select.json'))
 det=grouped(d);c=det['HH+PLM']
 det['Guard']=guard(d,cfg['guard'],cos(d.centers(d.vector(cfg['guard']['layer']))))
 C=pd.DataFrame({key:d.measure(v) for key,v in det.items()}).T
 C.to_csv(d.o/'clustering.csv',index_label='method');print(C[['clusters','largest','b3P','b3R','b3F','crossP','crossR','crossMacro']].round(4),flush=True)
 pd.DataFrame(dict(sid=d.sid,sccs=d.fams,**det)).to_csv(d.o/'clusters.tsv',sep='\t',index=False)
 rates=sorted([cfg['primary_budget']]+cfg['other_budgets']);K=round(d.n*max(rates))
 sels={};rows=[]
 def save(name,idx,rep=0,cl=None):
  assert len(set(idx))==len(idx) and min(idx)>=0 and max(idx)<d.n and len(idx)>=K,name
  sel=idx[:K];sels[name+':'+str(rep)]=sel
  for b in rates:
   x=sel[:round(d.n*b)]
   r=d.coverage(x)
   if cl is not None:
    _,ct=np.unique(cl[x],return_counts=True)
    r.update(groupsHit=len(ct),extra=len(x)-len(ct),multiHit=sum(ct>=2),maxQ=max(ct))
   rows.append(dict(method=name,seed=rep,budget=b,**r))
   if b==.2 and rep==0:print(name,r['Fhit'],r['SFhit'],round(r['W2'],3),r.get('extra'),round(time.time()-start,1),flush=True)
 ids=cos_id(d);esm=similarity(d,q['layer']);s=q['blend']*ids+(1-q['blend'])*esm
 def take(name,g,sim,q):
  z=adapt(setup(g,sim),sim,K,q);save(name,z,cl=g);return z
 idx=take('Adaptive',c,s,q)
 for nm in ['MM','HH','PLM','Guard']:take('Adaptive-'+nm,det[nm],s,q)
 take('Adaptive-pureESM',c,esm,q)
 take('Adaptive-pureID',c,ids,q)
 v=cfg['multi'];alt=similarity(d,v['layer']);alt*=1-v['blend'];alt+=v['blend']*ids
 take('Multi',c,alt,v);del alt
 save('Local',run_order(c,ids if q0['layer']=='id' else similarity(d,q0['layer']),q0),cl=c)
 save('Local-ESM',run_order(c,esm,dict(q0,layer=q['layer'])),cl=c)
 save('MM-reps',np.r_[np.array([g[0] for g in d.g]),np.concatenate([g[1:] for g in d.g])],cl=det['MM'])
 gs=clusters(c)
 for rep in range(cfg['random_repeats']):
  rng=np.random.default_rng(d.seed+rep)
  save('Random',rng.permutation(d.n),rep)
  perm=np.arange(d.n)
  for g in gs:
   if len(g)>1:perm[g]=rng.permutation(g)
  save('QuotaRandom',perm[idx],rep,c)
 for method,kind in [('Repset-ID','ID'),('Repset-RP','RP'),('FL-ID','FL'),('SR-ID','SR')]:
  for rep in range(cfg['seeds']):save(method,seq_order(d,kind,K,d.seed+rep),rep)
 save('ESM-FF',dense_ff(esm,K));save('Hybrid-FF',dense_ff(s,K))
 save('ESM-FL',dense_fl(esm,K));save('Hybrid-FL',dense_fl(s,K))
 np.savez_compressed(d.o/'order.npz',**sels)
 pd.DataFrame({k.split(':')[0]:d.sid[v] for k,v in sels.items() if k.endswith(':0')}).to_csv(d.o/'representatives.tsv',index=False,sep='\t')
 t=pd.DataFrame(rows);t.to_csv(d.o/'selection_raw.csv',index=False)
 t.groupby(['method','budget']).mean(numeric_only=True).drop(columns='seed').to_csv(d.o/'selection.csv')
 t.groupby(['method','budget']).std(numeric_only=True).drop(columns='seed').to_csv(d.o/'selection_sd.csv')
 sq=(d.p/'seq.fa').read_text().splitlines()[1::2]
 for name in ['Adaptive','Multi']:
  xx=sels[name+':0']
  for r in rates:
   use=xx[:round(d.n*r)]
   with open(d.o/(name+'_'+str(round(100*r))+'.fa'),'w') as f:
    for i in use:print('>'+d.sid[i]+' group='+str(c[i])+'\n'+sq[i],file=f)
   z=np.bincount(c[use],minlength=max(c)+1)
   assert sum(z)==len(use)
   if r in [.2,.5]:
    pd.DataFrame(dict(group=np.arange(len(z)),size=np.bincount(c),selected=z)).to_csv(d.o/(name+'_'+str(round(r*100))+'_quota.csv'),index=False)
 print('DONE',sp,time.time()-start,flush=True)
if __name__=='__main__':run(sys.argv[1])

