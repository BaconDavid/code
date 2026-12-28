from coreset import *
import heapq
@njit(cache=True)
def greedy(g,k,order,p,i,x,pt,it,xt,pp,ip,xp):
 n=len(g);z=np.zeros(n);out=np.empty(k,np.int64)
 for j in range(k):
  a=-1;b=-1.e12
  for q in order:
   if g[q]>b+1e-10:b=g[q];a=q
  assert a>=0
  out[j]=a;g[a]=-1e20
  for l in range(pp[a],pp[a+1]):g[ip[l]]-=xp[l]
  for u in range(p[a],p[a+1]):
   b=i[u];old=z[b];w=x[u]
   if old>=w:continue
   z[b]=w
   for v in range(pt[b],pt[b+1]):
    if xt[v]>old:g[it[v]]-=min(w,xt[v])-old
 return out
def triple(a):return a.indptr,a.indices,a.data
def sparse_order(s,p,k,order):
 return greedy(np.asarray(s.sum(1)).ravel(),k,order,*triple(s),*triple(s.T.tocsr()),*triple(p))
def seq_order(d,kind,k,seed):
 d.seq()
 s=mat(d.bi,d.bj,d.pid if kind!='RP' else np.exp(-d.e/100),d.n)
 s.setdiag(1);s.sort_indices()
 zero=csr_matrix(s.shape)
 p=zero if kind=='FL' else s+s.T
 return sparse_order(zero if kind=='SR' else s,p,k,np.random.default_rng(seed).permutation(d.n))
def dense_fl(s,k):
 n=len(s);m=np.zeros(n,np.float32);out=[];w=np.empty(n,np.float32)
 q=[(-np.maximum(row,0).sum(dtype=np.float64),i) for i,row in enumerate(s)];heapq.heapify(q)
 while len(out)<k:
  u,i=heapq.heappop(q);np.subtract(s[i],m,out=w);np.maximum(w,0,out=w)
  v=-w.sum(dtype=np.float64)
  if q and v>q[0][0]+1e-10:heapq.heappush(q,(v,i));continue
  out.append(i);np.maximum(m,s[i],out=m)
 return np.array(out)
def dense_ff(s,k):
 n=len(s);a=np.argmax([np.maximum(r,0).sum(dtype=np.float64) for r in s])
 z=np.full(n,-1.,np.float32);ids=[]
 for j in range(k):
  ids.append(a);np.maximum(z,s[a],out=z);z[a]=2.;a=np.argmin(z)
 return np.array(ids)
def validate():
 rng=np.random.default_rng(412)
 for rep in range(8):
  a=np.round(rng.uniform(0,1,(32,32)),4);a[a<.8]=0;np.fill_diagonal(a,1)
  for alpha,beta in [(1,1),(1,0),(0,1)]:
   s=alpha*a;p=beta*(a+a.T);order=rng.permutation(32)
   v=sparse_order(csr_matrix(s),csr_matrix(p),25,order)
   seen=[];m=np.zeros(32)
   for ix in v:
    b=np.maximum(0,s-m).sum(axis=1)-p[:,seen].sum(1);b[seen]=-np.inf
    assert abs(b[ix]-max(b))<1e-9
    seen.append(ix);m=np.maximum(m,s[ix])
   if not beta:
    seen=[];m=np.zeros(32)
    for ix in dense_fl(s.astype('float32'),25):
     b=np.maximum(0,s-m).sum(axis=1);b[seen]=-np.inf;assert abs(b[ix]-max(b))<2e-6
     seen.append(ix);m=np.maximum(m,s[ix])
 print('greedy tests passed')
if __name__=='__main__':validate()

