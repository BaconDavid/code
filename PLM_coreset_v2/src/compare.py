from engine import *
from coreset import local
def protocol():
 p=json.load(open('v2/config.json'))
 return {'Delete':p,'NoDelete':dict(p,rho=0.),'OnlyMass':dict(p,lam=0.,rho=0.),'OnlyID':dict(p,view='ID',rho=0.,lam=0.),'SingleLayer':dict(p,view='one'),'Symmetric':dict(p,asym=1.)}
def makeweights(pool,sel):
 W=np.zeros(pool.d.n,int);D=np.full(pool.d.n,-1,int);mask=np.zeros(pool.d.n,bool);mask[sel]=True
 for gg,m,z in pool.blocks:
  g=gg[:m];i=np.flatnonzero(mask[g]);assert len(i)
  if m==1:D[g]=g;W[g]=1;continue
  a,b,near=arrays(z,m,4)
  d=i[near[:,i].argmax(1)];d[i]=i;W[g]=np.bincount(d,minlength=m);D[g]=g[d]
 return W,D
def controls(pool,q,seed=0):
 rng=np.random.default_rng(185+seed)
 cases={key:[] for key in ['Random','FL','FF','HybridFF','MMD']}
 for (gg,m,z),l in zip(pool.blocks,q):
  g=gg[:m];assert 1<=l<=m
  if l==m:
   for x in cases:cases[x].extend(g)
   continue
  a,b,near=arrays(z,m,4)
  I=z[-1][:m,:m]
  cases['Random'].extend(rng.permutation(g)[:l])
  for key,V,fl in [('FF',a,False),('FL',a,True),('HybridFF',.7*I+.3*z[1][:m,:m],False)]:
   x,_=local(V,fl);cases[key].extend(g[x[:l]])
  # Equal-weight kernel herding on a PSD linear kernel of response vectors.
  kernel=a.T@a;mean=kernel.mean(1);score=np.zeros(m);chosen=np.zeros(m,bool)
  for j in range(l):
   crit=(j+1)*mean-score-.5*kernel.diagonal();crit[chosen]=-np.inf
   x=np.argmax(crit);chosen[x]=True;score+=kernel[x]
  cases['MMD'].extend(g[chosen])
 return {n:makeweights(pool,v) for n,v in cases.items()}
def save(pool,sets,tag):
 o=pool.o;d=pool.d
 rows=[];mats={}
 for name,(w,dst) in sets.items():
  assert sum(w>0)==pool.K and w.sum()==pool.n
  assert np.all(dst[dst>=0]>=0) and np.all(pool.lab[dst[dst>=0]]==pool.lab[dst>=0])
  assert np.all(w[dst[dst>=0]]>0)
  assert np.array_equal(np.bincount(dst[dst>=0],minlength=len(w)),w)
  ok=(dst>=0)&(w==0);both=ok&d.ok&d.ok[dst]
  m=assess(pool,w)
  rows.append(dict(method=name,train_n=pool.n,q=pool.Q,maxW=max(w),sfAgree=np.mean(d.sf[ok]==d.sf[dst[ok]]),famAgree=np.mean(d.fam[both]==d.fam[dst[both]]),nKnown=both.sum(),**m))
  mats[name]=w;mats[name+'_dest']=dst
 df=pd.DataFrame(rows);df.to_csv(o/(tag+'.csv'),index=False);np.savez_compressed(o/(tag+'.npz'),**mats)
 print(tag,df[['method','Fhit','Fmulti','W2','layer33_Q','mass33','del33','label_Q','remoteErr','remoteDel']].round(4).to_string(index=False),flush=True)
def run(sp):
 for split in [True,False]:
  p=Pool(sp,split)
  t=time.time();sets={}
  for key,v in protocol().items():
   sets[key]=compress(p,v);print(key,time.time()-t,flush=True)
  w=sets['Delete'][0];quota=np.bincount(p.lab[w>0])
  sets.update(controls(p,quota))
  sets['Delete-nearest']=makeweights(p,np.flatnonzero(w))
  if not split:
   tab=pd.read_csv(p.d.o/'Radius_assign.tsv',sep='\t');assert np.all(tab.sid==p.d.sid)
   idx=np.flatnonzero(tab.selected.values)
   sets['OldRadius']=makeweights(p,idx)
  save(p,sets,'query' if split else 'selection')
if __name__=='__main__':run(sys.argv[1])

