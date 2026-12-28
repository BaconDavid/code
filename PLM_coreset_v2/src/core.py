from pathlib import Path
import numpy as np,pandas as pd,sys,os,collections,math,time,json
from scipy.sparse import csr_matrix,coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
def unit(v):
 return v/np.maximum(1e-10,np.linalg.norm(v,axis=1,keepdims=True))
def cos(v):
 with threadpool_limits(limits=6,user_api='blas'): out=v@v.T
 np.clip(out,-1,1,out=out);np.fill_diagonal(out,1.)
 return out
def mat(i,j,v,n):return csr_matrix((v,(i,j)),shape=(n,n))
def pairs(count):return (count*(count-1))//2
def avg(x):return float(np.mean(x))
class Data:
 def __init__(self,sp):
  self.sp=sp;p=self.p=Path('data')/sp;self.o=Path('results')/sp;self.o.mkdir(exist_ok=True)
  self.sid,self.fams,self.len=np.array([r.split()[1:] for r in (p/'labels.tsv').read_text().splitlines()]).T
  self.len=self.len.astype(int);n=self.n=len(self.sid)
  self.sfs=np.array([f.rsplit('.',1)[0] for f in self.fams]);self.folds=np.array([f.rsplit('.',2)[0] for f in self.fams])
  self.ok=np.array([not x.endswith('.0') for x in self.fams]); self.fam=np.unique(self.fams,return_inverse=True)[1].ravel();self.sf=np.unique(self.sfs,return_inverse=True)[1].ravel()
  self.fc=np.bincount(self.fam[self.ok],minlength=max(self.fam)+1);self.sc=np.bincount(self.sf);self.F=sum(self.fc>0);self.S=len(self.sc)
  self.f2s=np.empty(len(self.fc),int);self.f2s[self.fam]=self.sf
  self.sfam=np.bincount(self.f2s[self.fc>0],minlength=self.S);self.fsf=self.sfam[self.sf]
  self.denom=pairs(np.bincount(self.sf[self.ok],minlength=self.S))-np.bincount(self.f2s,weights=pairs(self.fc),minlength=self.S)
  self.g=[np.array(r.split(),int) for r in (p/'micro.tsv').read_text().splitlines()];self.m=len(self.g)
  self.micro=np.empty(n,int)
  for i,mem in enumerate(self.g):self.micro[mem]=i
  self.h=pd.read_csv(p/'hh.tsv',sep='\t'); self.X=np.load(p/'esm.npy')
  self.seed=7723
 def vector(self,kind):
  layers={'15':[0],'26':[1],'33':[2],'avg':[1,2],'mix':[0,1,2],'raw':[2]}[kind]
  return unit(np.concatenate([unit(self.X[j]-self.X[j].mean(axis=0) if kind!='raw' else self.X[j]) for j in layers],axis=1))
 def centers(self,x):
  v=np.zeros((self.m,x.shape[1]),np.float32)
  for i,g in enumerate(self.g):v[i]=x[g].mean(0)
  return unit(v)
 def seq(self):
  if hasattr(self,'bi'):return
  s=pd.read_csv(self.p/'b.tsv',sep='\t',header=None)
  self.bi=i=s[0].str[1:].astype(int).values;self.bj=j=s[1].str[1:].astype(int).values
  self.pid=s[2].values/100.;self.e=s[3].values;self.bc=np.minimum((s[6].values-s[5].values+1)/self.len[i],(s[8].values-s[7].values+1)/self.len[j])
  assert len(set(zip(i,j)))==len(s)
 def groups(self,q,cent=None,links=False):
  if q['algo']=='MM':return self.micro.copy()
  h=self.h;a=h['query'].values;b=h['target'].values
  hx=(h.prob.values>=q['hh'])&(h.coverage.values>=q['cov'])&(h.cols.values>=30)
  u=a[hx];v=b[hx]
  if q.get('recip',False):
   z=np.isin(u*self.m+v,v*self.m+u);u=u[z];v=v[z]
  if q['algo'] in ('HH+PLM','PLM'):
   assert cent is not None
   if q['algo']=='PLM':u=np.empty(0,int);v=u
   add=q.get('add',1.1)
   if add<=1:
    p,r=np.nonzero(np.triu(cent>=add,1))
    if q.get('mutual',False) and len(p):
     k=q['mutual']; idx=np.argpartition(cent,-k-1,axis=1)[:,-k-1:]
     z=(idx[p]==r[:,None]).any(1)&(idx[r]==p[:,None]).any(1)
     p=p[z];r=r[z]
    u=np.r_[u,p];v=np.r_[v,r]
   if q['algo']=='HH+PLM':
    add2=(h.prob.values>=q['weak'])&(h.coverage.values>=q['cov'])&(h.cols.values>=30)&(cent[a,b]>=q['sim'])
    u=np.r_[u,a[add2]];v=np.r_[v,b[add2]]
  edge=mat(u,v,np.ones(len(u)),self.m)
  if q.get('graph','cc')=='cc':
   labels=connected_components(edge,directed=False,return_labels=True)[1]
  else:
   import igraph as ig,leidenalg as la
   xx,yy=(edge+edge.T).nonzero();z=xx<yy
   net=ig.Graph(self.m,list(zip(xx[z].tolist(),yy[z].tolist())))
   labels=np.array(la.find_partition(net,la.CPMVertexPartition,resolution_parameter=q['graph'],seed=self.seed,n_iterations=4).membership)
  return labels[self.micro]
 def measure(self,c):
  n=self.n; c=np.unique(c,return_inverse=True)[1].ravel();nc=np.bincount(c)
  ix=c*self.S+self.sf;hist=np.bincount(ix);num=hist[ix];within=pairs(hist).sum()
  prec=avg(num/nc[c]);rec=avg(num/self.sc[self.sf])
  mix=c[self.ok]*self.S+self.sf[self.ok]
  cnt=pairs(np.unique(mix,return_counts=True)[1])
  total=np.bincount(np.unique(mix)%self.S,weights=cnt,minlength=self.S)
  mix=c[self.ok]*len(self.fc)+self.fam[self.ok];idx,count=np.unique(mix,return_counts=True)
  hits=total-np.bincount(self.f2s[idx%len(self.fc)],weights=pairs(count),minlength=self.S)
  use=self.denom>0
  # Pair precision conditional on known, different families
  dx=pairs(np.bincount(c[self.ok])).sum()-pairs(count).sum()
  return dict(clusters=len(nc),largest=nc.max(),singleton_groups=sum(nc==1),b3P=prec,b3R=rec,b3F=2*prec*rec/(prec+rec),pairP=within/pairs(nc).sum(),pairR=within/pairs(self.sc).sum(),ari=adjusted_rand_score(self.sf,c),crossP=hits.sum()/max(1,dx),crossR=hits.sum()/self.denom.sum(),crossMacro=avg(hits[use]/self.denom[use]),crossTP=int(hits.sum()),crossDen=int(self.denom.sum()),remoteSF=sum(use))
 def coverage(self,sel):
  fc=np.bincount(self.fam[sel][self.ok[sel]],minlength=len(self.fc))
  sc=np.bincount(self.sf[sel],minlength=self.S);ok=self.fc>0
  ns=np.bincount(self.f2s[fc>0],minlength=self.S)
  mult=self.sfam>=2
  return dict(k=len(sel),Fhit=sum(fc>0),Fcov=avg(fc[ok]>0),Fsingle=avg(fc[self.fc==1]>0),Fmulti=avg(fc[self.fc>1]>0),SFhit=sum(sc>0),SFcov=avg(sc>0),Fwithin=avg(ns[mult]/self.sfam[mult]),W2=avg(ns[mult]>=2),known=avg(self.ok[sel]),allLabels=len(set(self.fam[sel]))/len(self.fc),memberF=avg(fc[self.fam[self.ok]]>0),memberSF=avg(sc[self.sf]>0))

