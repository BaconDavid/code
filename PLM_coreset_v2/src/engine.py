from pathlib import Path
import json,math,time,sys,heapq,hashlib
import numpy as np,pandas as pd
from numba import njit
from core import Data
from coreset import clusters
from scipy.sparse import csr_matrix
class Pool:
 def __init__(self,sp,split=False):
  self.d=d=Data(sp);d.seq()
  self.o=Path('v2')/sp
  t=pd.read_csv(d.o/'clusters.tsv',sep='\t')
  assert np.all(d.sid==t.sid)
  self.lab=c=t['HH+PLM'].values
  self.K=int(pd.read_csv(d.o/'radius.csv').iloc[-1].k)
  x=[d.vector(l) for l in ('15','26','33')]
  bl=csr_matrix((d.pid,(d.bi,d.bj)),shape=(d.n,d.n));bl=bl.maximum(bl.T)
  self.blocks=[];self.groups=clusters(c);self.holdout=split
  rng=np.random.default_rng(12425);self.Q=0;self.n=0
  for g in self.groups:
   q=max(1,len(g)//5) if split and len(g)>=4 else 0
   if q:
    left=np.sort(rng.choice(g,size=q,replace=False));g=np.r_[np.setdiff1d(g,left),left]
   m=len(g)-q;self.Q+=q;self.n+=m
   if len(g)==1:self.blocks.append((g,m,None));continue
   C=[np.maximum(0.,z[g]@z[g].T).astype(float) for z in x]
   for a in C:np.fill_diagonal(a,1.)
   I=bl[g][:,g].toarray();np.fill_diagonal(I,1.)
   self.blocks.append((g,m,(*C,I)))
  if split:self.K=len(self.blocks)+round((self.n-len(self.blocks))*(self.K-len(self.blocks))/(d.n-len(self.blocks)))
  self.B=self.K-len(self.blocks)
  assert self.B>=0
def arrays(z,m,power,view='PLM'):
 x,y,v,I=(a[:m,:m] for a in z)
 a=(np.minimum(x,y)**power if view=='PLM' else I.copy() if view=='ID' else y**power)
 return np.ascontiguousarray(a),np.ascontiguousarray(a*(I==0)),np.ascontiguousarray(.5*(x+y) if view=='PLM' else I if view=='ID' else y)
@njit(cache=True)
def path(a,b,near,pref,eta,lam,rho,scale,asym,neighbors):
 # Start with exact unit weights. Each move transfers an entire representative to another.
 n=len(a);w=np.ones(n,np.int64);src=np.zeros(n-1,np.int64);dst=src.copy();loss=np.zeros(n-1)
 target=a.sum(axis=1);t=b.sum(axis=1)
 survive=np.zeros(n);q=np.zeros(n);r=np.zeros(n);mx=np.zeros(n);second=np.zeros(n);ix=np.zeros(n,np.int64)
 for i in range(n):survive[i]=t[i]-b[i].max()
 for step in range(n-1):
  for i in range(n):
   q[i]=0.;r[i]=0.;mx[i]=0.;second[i]=0.;ix[i]=-1
   for j in range(n):
    if w[j]==0:continue
    q[i]+=w[j]*a[i,j];u=w[j]*b[i,j];r[i]+=u
    if u>mx[i]:second[i]=mx[i];mx[i]=u;ix[i]=j
    elif u>second[i]:second[i]=u
  best=1.e100;s=-1;d=-1
  for j in range(n):
   if w[j]==0:continue
   seen=0
   for l in range(n):
    k=pref[j,l]
    if k==j or w[k]==0:continue
    val=0.
    for i in range(n):
     u=q[i]+w[j]*(a[i,k]-a[i,j])
     v=r[i]+w[j]*(b[i,k]-b[i,j])
     top=max(second[i] if ix[i]==j else mx[i],(w[j]+w[k])*b[i,k])
     E=(u-target[i])/(scale+target[i])
     F=(v-t[i])/(scale+t[i])
     H=(v-top-survive[i])/(scale+survive[i])
     val+=eta*E*E+lam*F*F+rho*H*H*(asym if H<0 else 1.)
    if val<best-1e-13:best=val;s=j;d=k
    seen+=1
    if seen>=neighbors:break
  assert s>=0 and d>=0
  w[d]+=w[s];w[s]=0;src[step]=s;dst[step]=d;loss[step]=best
 return src,dst,loss
def compress(pool,cfg):
 moves=[];heap=[];cuts=np.zeros(len(pool.blocks),int)
 for i,(g,m,z) in enumerate(pool.blocks):
  if m==1:moves.append(None);continue
  a,b,near=arrays(z,m,cfg['power'],cfg['view'])
  pref=np.argsort(-near,axis=1,kind='stable')
  j,k,L=path(a,b,near,pref,cfg['eta'],cfg['lam'],cfg['rho'],cfg['tau'],cfg['asym'],cfg['neighbors'])
  inc=np.diff(np.r_[0.,L])*(m**(-cfg['alpha']))
  moves.append((j,k,inc))
  heapq.heappush(heap,(inc[0],i))
 for _ in range(pool.n-pool.K):
  val,i=heapq.heappop(heap);cuts[i]+=1;t=cuts[i];v=moves[i][2]
  if t<len(v):heapq.heappush(heap,(v[t],i))
 W=np.zeros(pool.d.n,int);D=np.full(pool.d.n,-1,int)
 for i,(g,m,z) in enumerate(pool.blocks):
  g=g[:m];w=np.ones(m,int);dest=np.arange(m)
  if m>1:
   j,k,_=moves[i]
   for x,y in zip(j[:cuts[i]],k[:cuts[i]]):
    assert w[x]>0 and w[y]>0
    w[y]+=w[x];w[x]=0;dest[dest==x]=y
  W[g]=w;D[g]=g[dest]
 assert sum(W)==pool.n and sum(W>0)==pool.K
 assert np.array_equal(np.bincount(D[D>=0],minlength=len(W)),W)
 return W,D
def errors(a,w,tau=.25):
 # Never use a structural label to estimate the weights.
 v=a*w[None,:];r=v.sum(1);t=a.sum(1)
 u=r-v.max(1);p=t-a.max(1)
 return np.abs(r-t)/(t+tau),np.abs(u-p)/(p+tau)
def assess(pool,w):
 d=pool.d;s=np.flatnonzero(w);result=d.coverage(s)
 assert len(s)==pool.K and np.isclose(w.sum(),pool.n)
 v=[];u=[];f=[];r=[];o=[]
 for g,m,z in pool.blocks:
  if m==1:continue
  a,b,c,i=z
  ix=np.arange(m,len(g)) if pool.holdout else np.arange(m)
  if len(ix)==0:continue
  prob=c[ix,:m]**2*(i[ix,:m]==0)
  mass,delete=errors(prob,w[g[:m]])
  use=prob.sum(1)>0
  v.extend(mass[use]);u.extend(delete[use])
  if not pool.holdout:
   f.append([np.sum(w[g]>0),len(g)])
  q=g[ix];train=g[:m]
  far=(d.sf[q,None]==d.sf[train])&(d.fam[q,None]!=d.fam[train])&d.ok[q,None]&d.ok[train]&(i[ix,:m]==0)
  use=far.sum(1)>0
  err,er2=errors(far.astype(float),w[train],1.)
  r.extend(err[use]);o.extend(er2[use])
 result.update(layer33_Q=len(v),mass33=np.mean(v),del33=np.mean(u),label_Q=len(r),remoteErr=np.mean(r),remoteDel=np.mean(o))
 return result
def params(**kw):
 q=dict(power=2,view='PLM',eta=1.,lam=1.,rho=1.,tau=.25,asym=2.,alpha=0.,neighbors=1)
 q.update(kw);return q
def main():
 pool=Pool('dev');val=Pool('dev',True)
 rows=[];t=time.time()
 for power in [1,2,4]:
  for lam,rho in [(.25,.5),(1.,1.),(1.,4.),(.25,4.)]:
   for alpha in [0.,.5,1.]:
    p=params(power=power,lam=lam,rho=rho,alpha=alpha)
    w,_=compress(pool,p);m=assess(pool,w);w2,_=compress(val,p);v=assess(val,w2)
    score=.5*m['Fcov']+.2*m['W2']-.15*v['mass33']-.15*v['del33']
    rows.append(dict(**p,**m,valMass=v['mass33'],valDel=v['del33'],score=score))
    print(len(rows),round(time.time()-t,2),p,round(score,4),m['Fhit'],round(v['mass33'],3),round(v['del33'],3),flush=True)
 tab=pd.DataFrame(rows);tab.to_csv('v2/dev_grid.csv',index=False)
 best=max(rows,key=lambda x:x['score'])
 Path('v2/config.json').write_text(json.dumps({k:best[k] for k in p},indent=2))
if __name__=='__main__':main()

