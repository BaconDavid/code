from adaptive import *
# Exploratory unconstrained size. No test-time labels enter the stopping decision.
def init(sp):
 d=Data(sp);q=json.load(open('results/adaptive.json'))
 s=similarity(d,q['layer']);s*=1-q['blend'];s+=q['blend']*cos_id(d)
 c=pd.read_csv(d.o/'clusters.tsv',sep='\t')['HH+PLM'].values
 gs=clusters(c);parts1=[]
 for g in gs:
  v=s[np.ix_(g,g)];ix,dist=local(v,False)
  dist[0]=2.
  parts1.append((g[ix],dist))
 return d,s,c,parts1
def select(parts1,tau):
 return np.concatenate([members[dist>1-tau] for members,dist in parts1])
def evaluate(d,s,c,p,tau,tag):
 sel=select(p,tau);chosen=np.zeros(d.n,bool);chosen[sel]=1
 dst=np.full(d.n,-1,int)
 for g,_ in p:
  ix=g[chosen[g]];assert len(ix)
  dst[g]=ix[s[np.ix_(g,ix)].argmax(1)]
 dst[sel]=sel;assert min(dst)>=0
 scores=s[np.arange(d.n),dst]
 if tau>0:assert min(scores)>=tau-1.e-6
 size=np.bincount(c);cnt=np.bincount(c[sel]);assert cnt.min()>=1
 ok=~chosen&d.ok&d.ok[dst]
 z=dict(tag=tag,tau=tau,budget=len(sel)/d.n,clusters=len(cnt),multiclusters=sum(cnt>1),maxQ=max(cnt),unassigned=sum(dst<0),SFacc=avg(d.sf[~chosen]==d.sf[dst[~chosen]]),knownPairs=sum(ok),familyAcc=avg(d.fam[ok]==d.fam[dst[ok]]),**d.coverage(sel))
 pd.DataFrame(dict(sid=d.sid,group=c,representative=d.sid[dst],selected=chosen,score=scores)).to_csv(d.o/(tag+'_assign.tsv'),sep='\t',index=False)
 pd.DataFrame(dict(group=np.arange(len(size)),size=size,selected=cnt)).to_csv(d.o/(tag+'_quota.csv'),index=False)
 sq=(d.p/'seq.fa').read_text().splitlines()[1::2]
 with open(d.o/(tag+'.fa'),'w') as f:
  for i in sel:print('>'+d.sid[i]+' group='+str(c[i])+'\n'+sq[i],file=f)
 return z
if __name__=='__main__':
 for sp in ['dev','test','all']:
  d,s,c,p=init(sp)
  if sp=='dev':
   tab=pd.DataFrame([dict(tau=i/200,**d.coverage(select(p,i/200))) for i in range(161)])
   tab.to_csv('results/dev_radius_search.csv',index=False)
   q=tab[(tab.Fcov>=.85)&(tab.W2>=.85)].iloc[0]
   tau=q.tau;print('target 85% families and 85% W2 in dev, threshold',tau,q.k)
   Path('results/radius.json').write_text(json.dumps(dict(tau=tau,floor=.85),indent=2))
  tab=pd.DataFrame([evaluate(d,s,c,p,0.,'OnePerCluster'),evaluate(d,s,c,p,tau,'Radius')])
  tab.to_csv(d.o/'radius.csv',index=False)
  print(sp,tab[['tag','budget','k','Fcov','W2','memberF','multiclusters','maxQ','SFacc','familyAcc']].round(4).to_string(index=False))
  a=np.load(d.o/'orders_plus.npz');rows=[]
  for key in a.files:
   method=key.split(':')[0]
   for tag,k in zip(tab.tag,tab.k):
    if method=='EveryCluster' or k>len(a[key]):continue
    rows.append(dict(method=method,tag=tag,**d.coverage(a[key][:k])))
  if rows:pd.DataFrame(rows).groupby(['method','tag']).mean().to_csv(d.o/'radius_same_k.csv')
  del s,d

