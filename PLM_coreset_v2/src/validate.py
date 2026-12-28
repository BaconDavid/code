from finalrun import *
import itertools
def loss(z,w):
 m=len(w);a,b,near=arrays(z,m,4);I=z[-1][:m,:m]
 B=(I>=.22)&(near>=.35)
 t=b.sum(1);r=t-b.max(1)
 E=(a@w-a.sum(1))/(a.sum(1)+.25);F=(b@w-t)/(t+.25)
 H=(b@w-(b*w).max(1)-r)/(r+.25)
 v=E**2+.25*F**2+.5*H**2*np.where(H<0,2.,1.)
 return (v+(1+4*t/(t+.25))/B.sum(1)*(B@(w>0).astype(int)==0)).sum()
def test():
 rng=np.random.default_rng(499)
 for step in range(50):
  n=rng.integers(2,12)
  X=[rng.normal(size=(n,6)) for _ in range(2)]
  a,b=[np.clip((u@u.T)/np.outer(np.linalg.norm(u,axis=1),np.linalg.norm(u,axis=1)),0,1) for u in X]
  I=rng.choice([0,.2,.3],(n,n));I=np.triu(I,1);I=I+I.T;np.fill_diagonal(I,1.)
  z=(a,b,a,I);V,M,N=arrays(z,n,4);B=(I>=.22)&(N>=.35)
  from guard import branch,dynamic
  j,k,L=branch(V,M,N,np.argsort(-N,axis=1,kind='stable'),1.,.25,.5,.25,2.,1,B.astype(float),1.,4.)
  w=np.ones(n)
  for u,(x,y) in enumerate(zip(j,k)):
   l=[]
   for i in np.flatnonzero(w):
    dst=np.argmax(np.where((w>0)&(np.arange(n)!=i),N[i],-1.))
    v=w.copy();v[dst]+=v[i];v[i]=0
    l.append(loss(z,v))
   w[y]+=w[x];w[x]=0
   assert abs(L[u]-loss(z,w))<1.e-7 and abs(L[u]-min(l))<1.e-7
  curves=[rng.random(int(rng.integers(1,6))) for j in range(4)]
  for x in curves:x[-1]=0.
  n=np.array(list(map(len,curves)));k=rng.integers(4,n.sum()+1)
  opt=dynamic(4,np.cumsum(n)-n,n,np.concatenate(curves),0.,k)
  best=min(sum(curves[r][l] for r,l in enumerate(v)) for v in itertools.product(*[range(m) for m in n]) if sum(v)+4==k)
  assert abs(best-sum(x[j-1] for x,j in zip(curves,opt)))<1e-8
 print('50 random exact path and DP checks passed')
def audit(sp):
 p=Pool(sp);d=p.d;o=p.o
 for tag in ['primary','auto']:
  t=pd.read_csv(o/(tag+'_assignment.tsv'),sep='\t')
  assert all(t.sid==d.sid) and t.weight.sum()==d.n
  a=t.representative.map(pd.Series(p.lab,index=d.sid));assert all(t.cluster==a)
  cnt=t.representative.value_counts();assert np.array_equal(cnt.reindex(t.sid,fill_value=0).values,t.weight)
  z=pd.read_csv(o/(tag+'_quota.csv'))
  assert z.quota.min()>=1 and (z.quota<=z.n).all()
  assert np.array_equal(t[t.weight>0].groupby('cluster').size(),z.quota)
  f=(o/(tag+'.fa')).read_text().splitlines()
  seq=np.array((d.p/'seq.fa').read_text().splitlines()[1::2])
  assert list(t.sid[t.weight>0])==[r.split()[0][1:] for r in f[::2]]
  assert f[1::2]==list(seq[t.weight>0])
  assert list(t.weight[t.weight>0])==[int(r.split('=')[-1]) for r in f[::2]]
  ok=t.weight==0;u=pd.Index(d.sid).get_indexer(t.representative)
  both=ok&d.ok&d.ok[u]
  print(sp,tag,'n',d.n,'k',z.quota.sum(),'extraGroups',sum(z.quota>1),'maxQuota',z.quota.max(),'maxW',t.weight.max(),'SF',sum(ok&(d.sf==d.sf[u])),sum(ok),'fam',sum(both&(d.fam==d.fam[u])),sum(both))
 # Quantify family/superfamily coverage AND number of actual remote pairs with endpoints both selected.
 if sp=='dev':return
 low=pd.read_csv(d.o/'remote_pairs.csv.gz');low=low[low.identity<.2]
 i,j=low.i.values,low.j.values
 rows=[];hs={}
 def take(n,s):
  a=np.zeros(d.n,bool);a[s]=True
  represented=np.zeros(len(d.fc),bool);represented[d.fam[s][d.ok[s]]]=True
  hs.setdefault(n,[]).append(np.bincount(d.f2s[represented],minlength=d.S))
  b=a[i]&a[j];one=a[i]|a[j];q=np.bincount(d.sf[i],minlength=d.S)
  group=np.bincount(d.sf[i[b]],minlength=d.S)
  rows.append(dict(method=n,k=len(s),SF2=sum(group>0),eligible=sum(q>0),both=sum(b),any=sum(one),fraction=np.mean(b),macro=np.mean(group[q>0]/q[q>0]),**{x:y for x,y in d.coverage(s).items() if x!='k'}))
 z=np.load(o/'primary.npz')
 for key in z.files:
  if not key.endswith('_dest'):take(key,np.flatnonzero(z[key]))
 orig=np.load(d.o/'orders_plus.npz')
 for key in orig.files:
  n=key.split(':')[0]
  if n in ['Repset-ID','Mix-L','Adaptive','Hybrid-FF','Random']:take('global-'+n,orig[key][:p.K])
 pd.DataFrame(rows).groupby('method').mean().to_csv(o/'low_identity.csv')
 rng=np.random.default_rng(20261218);ok=np.flatnonzero(d.sfam)
 g=rng.choice(ok,(4000,len(ok)));den=d.sfam[g].sum(1)
 tab=[]
 for n,a in hs.items():
  dif=hs['Protected'][0]-np.mean(a,axis=0);lo,hi=np.quantile(dif[g].sum(1)/den,[.025,.975])
  tab.append(dict(versus=n,delta=dif.sum()/d.F,lo=lo,hi=hi))
 pd.DataFrame(tab).to_csv(o/'intervals.csv',index=False)
 print('low-ID cross family pairs',len(i),'validated',sp)
if __name__=='__main__':
 test()
 for s in ['dev','test','all']:audit(s)
 print('PASS')

