from engine import *
@njit(cache=True)
def branch(a,b,near,pref,eta,lam,rho,scale,asym,neighbors,B,weight,gap):
 # Start with exact unit weights. Each move transfers an entire representative to another.
 n=len(a);w=np.ones(n,np.int64);src=np.zeros(n-1,np.int64);dst=src.copy();loss=np.zeros(n-1)
 target=a.sum(axis=1);t=b.sum(axis=1)
 survive=np.zeros(n);q=np.zeros(n);r=np.zeros(n);mx=np.zeros(n);second=np.zeros(n);ix=np.zeros(n,np.int64)
 for i in range(n):survive[i]=t[i]-b[i].max()
 cnt=B.sum(axis=1);mass=B.sum(axis=1);importance=(1.+gap*(t/(t+scale)))/cnt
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
     if mass[i]-B[i,j]<.5:val+=weight*importance[i]
    if val<best-1e-13:best=val;s=j;d=k
    seen+=1
    if seen>=neighbors:break
  assert s>=0 and d>=0
  mass-=B[:,s];w[d]+=w[s];w[s]=0;src[step]=s;dst[step]=d;loss[step]=best
 return src,dst,loss

def candidates(pool,cfg,mode,weight,gap):
 curves=[];st=[]
 for i,(g,m,z) in enumerate(pool.blocks):
  if m==1:curves.append(np.zeros(1));st.append(None);continue
  a,b,near=arrays(z,m,cfg['power'],cfg['view'])
  pref=np.argsort(-near,axis=1,kind='stable')
  I=z[-1][:m,:m]
  B=I>0
  if mode=='pair': B=B & (near>=.42)
  if mode=='link': B=B | ((near>=.77)&(a>.2))
  if mode=='seed':B=(pool.d.micro[g[:m],None]==pool.d.micro[g[:m]])
  if mode=='tight':B=(I>=.22)&(near>=.35)
  j,k,L=branch(a,b,near,pref,cfg['eta'],cfg['lam'],cfg['rho'],cfg['tau'],cfg['asym'],cfg['neighbors'],B.astype(float),weight,gap)
  curves.append(np.r_[L[::-1],0.]);st.append((j,k))
 return curves,st
@njit(cache=True)
def dynamic(n,pointers,lens,cost,alpha,K):
 # Exact allocation conditional on one candidate chain per group. x is count of extra slots.
 X=K-n;memo=np.full(X+1,1.e100);memo[0]=0
 back=np.zeros((n,X+1),np.int32)
 for g in range(n):
  m=lens[g]
  if m<=1:continue
  hold=np.full(X+1,1.e100)
  for q in range(min(X+1,m)):
   loss=cost[pointers[g]+q]*m**alpha
   for h in range(q,X+1):
    test=memo[h-q]+loss
    if test<hold[h]:hold[h]=test;back[g,h]=q
  memo=hold
 qs=np.ones(n,np.int64);h=X
 for i in range(n-1,-1,-1):
  u=back[i,h];qs[i]+=u;h-=u
 assert h==0
 return qs
def select(pool,curves,st,alpha,k=None):
 lens=np.array(list(map(len,curves)));pointers=np.cumsum(lens)-lens
 k=pool.K if k is None else k
 qs=dynamic(len(lens),pointers,lens,np.concatenate(curves),alpha,k)
 return apply(pool,st,qs)
def apply(pool,st,qs):
 W=np.zeros(pool.d.n,int);D=np.full(pool.d.n,-1,int)
 for (gg,m,z),pair,q in zip(pool.blocks,st,qs):
  g=gg[:m];w=np.ones(m,int);dest=np.arange(m)
  if m>1:
   j,k=pair
   for x,y in zip(j[:m-q],k[:m-q]):w[y]+=w[x];w[x]=0;dest[dest==x]=y
  W[g]=w;D[g]=g[dest]
 assert sum(W)==pool.n and sum(W>0)==sum(qs) and np.array_equal(np.bincount(D[D>=0],minlength=len(W)),W)
 return W,D
def run(pool,cfg):
 return candidates(pool,json.load(open('v2/config.json')),**cfg)
def job(mode):
 pool=Pool('dev');val=Pool('dev',True)
 rows=[]
 for weight in [1.,8.,50.]:
  for gap in [0.,4.]:
   cfg=dict(mode=mode,weight=weight,gap=gap)
   a=run(pool,cfg);b=run(val,cfg)
   for alpha in [-.25,0.,.25,.5,.85]:
    w,_=select(pool,*a,alpha);v,_=select(val,*b,alpha)
    m=assess(pool,w);r=assess(val,v)
    score=m['Fcov']+.15*m['W2']-.055*r['mass33']-.055*r['del33']
    rows.append(dict(**cfg,alpha=alpha,**m,valMass=r['mass33'],valDel=r['del33'],score=score))
   print(mode,weight,gap,'done',flush=True)
 pd.DataFrame(rows).to_csv('v2/dev/guard_'+mode+'.csv',index=False)
if __name__=='__main__':job(sys.argv[1])

