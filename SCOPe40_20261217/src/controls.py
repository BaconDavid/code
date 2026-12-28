from extended import *
# Extra controls requested by the analysis: fix the similarity input or fix the quota before comparing.
def main(sp):
 d=Data(sp);base=d.o
 q=json.load(open('results/adaptive.json'))
 s=similarity(d,q['layer']);s*=1-q['blend'];s+=q['blend']*cos_id(d)
 z=np.load(base/'orders_plus.npz')
 c=pd.read_csv(base/'clusters.tsv',sep='\t')['HH+PLM'].values
 seqs=(d.p/'seq.fa').read_text().splitlines()[1::2]
 for name,key in [('Adaptive-Guard','Guard'),('Adaptive-HH','HH')]:
  cc=pd.read_csv(base/'clusters.tsv',sep='\t')[key].values
  for b in [.20,.50]:
   xx=z[name+':0'][:round(d.n*b)]
   with open(base/(name+'_'+str(round(100*b))+'.fa'),'w') as f:
    for i in xx:print('>'+d.sid[i]+' group='+str(cc[i])+'\n'+seqs[i],file=f)
   pd.DataFrame(dict(group=np.arange(max(cc)+1),size=np.bincount(cc),selected=np.bincount(cc[xx],minlength=max(cc)+1))).to_csv(base/(name+'_'+str(round(100*b))+'_quota.csv'),index=False)
 # Condition on the same predicted groups. Mark uncovered domains as unassigned.
 store=[];rows=[]
 for m in ['Adaptive','Multi','QuotaFL','EveryCluster']:
  for b in ([.5] if m=='EveryCluster' else [.2,.5]):
   x=z[m+':0'][:round(d.n*b)];sel=np.zeros(d.n,bool);sel[x]=1;dest=np.full(d.n,-1)
   for g in clusters(c):
    a=g[sel[g]]
    if len(a):dest[g]=a[s[np.ix_(g,a)].argmax(1)]
   dest[sel]=np.flatnonzero(sel)
   avail=dest!=-1;ok=avail&~sel
   assert np.all(c[dest[avail]]==c[avail])
   both=ok&d.ok&d.ok[dest];sfok=ok&(d.sf[dest]==d.sf)
   rows.append(dict(method=m,budget=b,selected=len(x),unassigned=sum(~avail),assigned=ok.sum(),assignedFrac=ok.sum()/(d.n-len(x)),correctSF=sfok.sum(),precisionSF=sfok.sum()/ok.sum(),recallSF=sfok.sum()/(d.n-len(x)),knownPairs=both.sum(),sameFam=(d.fam[dest[both]]==d.fam[both]).mean()))
   if m in ['Adaptive','EveryCluster']:
    pd.DataFrame(dict(sid=d.sid,cluster=c,selected=sel,representative=np.where(avail,d.sid[dest],''))).to_csv(base/(m+'_'+str(round(100*b))+'_assign.tsv'),index=False,sep='\t')
 pd.DataFrame(rows).to_csv(base/'assign_stats.csv',index=False)
 print('assignment completed',flush=True)
 # Exact greedy FL + SR on identical positive hybrid similarity (symmetric).
 np.maximum(s,0,out=s)
 n=d.n;k=round(n*.5)
 for t in ['full','within']:
  if t=='within':
   for i in range(n):s[i,c!=c[i]]=0.
  res=dense_mix(s,k)
  print(t,d.coverage(res[:round(n*.2)]),flush=True)
  store.append(res)
 np.savez(base/'matched.npz',Matched=store[0],Blocked=store[1])
 pd.DataFrame([dict(method=m,budget=b,**d.coverage(v[:round(n*b)])) for m,v in zip(['Matched','Blocked'],store) for b in [.05,.1,.2,.3,.5]]).to_csv(base/'matched.csv',index=False)
 print('done')
@njit(cache=True)
def dense_mix(s,k):
 # marginal FL computed by lazy updates. Each step separately subtract updated SR from all upper bounds.
 n=len(s);ids=np.empty(k,np.int64);u=np.zeros(n);cost=np.zeros(n);best=np.zeros(n)
 for i in range(n):
  for j in range(n):u[i]+=s[i,j]
 for r in range(k):
  while True:
   ix=-1;a=-1e10;b=-1e10
   for j in range(n):
    value=u[j]-cost[j]
    if value>a:b=a;ix=j;a=value
    elif value>b:b=value
   x=0.
   for j in range(n):x+=max(0.,s[ix,j]-best[j])
   u[ix]=x
   if x-cost[ix]>=b-1e-10:break
  ids[r]=ix;u[ix]=-1e12
  for j in range(n):
   best[j]=max(best[j],s[ix,j]);cost[j]+=2*s[ix,j]
 return ids
if __name__=='__main__':
 rng=np.random.default_rng(63);s=rng.random((64,64));s=(s+s.T)*.5;np.fill_diagonal(s,1)
 m=csr_matrix(s);assert np.all(dense_mix(s,50)==sparse_order(m,m+m.T,50,np.arange(64)))
 main(sys.argv[1])

