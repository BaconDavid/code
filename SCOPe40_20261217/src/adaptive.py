from coreset import *
@njit(cache=True)
def allocate(nxt,first,sim,k,weights):
 # Only the next farthest point of each cluster can bid. Measure novelty across all chosen points.
 n=len(nxt);z=np.zeros(n);active=first.copy();ids=np.empty(k,np.int64)
 for j in range(k):
  val=-1.;a=-1
  for x in range(n):
   if active[x]:
    b=weights[x]*(1-z[x])
    if b>val+1.e-9:a=x;val=b
  assert a>=0
  ids[j]=a;active[a]=False
  if nxt[a]!=-1:active[nxt[a]]=True
  for x in range(n):z[x]=max(z[x],sim[a,x])
 return ids
def setup(c,loc):
 size,r,gain,root,mass=parts(c,loc,False)
 ix=np.lexsort((r,c));nxt=np.full(len(c),-1,int)
 good=c[ix[1:]]==c[ix[:-1]]
 nxt[ix[:-1][good]]=ix[1:][good]
 return nxt,r==0,size,r,mass
def adapt(pre,sim,k,q):
 nxt,first,size,r,mass=pre
 w=size**q['alpha']*np.where(first,1.,q['gamma']/np.maximum(r,1)**q['beta'])
 return allocate(nxt,first,sim,k,w)
def tune():
 d=Data('dev');c=grouped(d)['HH+PLM'];rows=[]
 ids=cos_id(d)
 for l in ['26','33','avg','mix']:
  esm=similarity(d,l)
  for blend in [0.,.35,.7]:
   sim=(1-blend)*esm+blend*ids
   pre=setup(c,sim)
   for alpha in [0,.03,.1,.25]:
    for gamma in [.6,.9,1.,1.2]:
     for beta in [0.,.5]:
      q=dict(layer=l,blend=blend,alpha=alpha,gamma=gamma,beta=beta)
      idx=adapt(pre,sim,round(d.n*.3),q)
      res=[one_score(d,idx[:round(d.n*b)]) for b in budgets]
      kc=round(d.n*.2);extra=kc-len(np.unique(c[idx[:kc]]))
      rows.append(dict(**q,**res[2][0],score=sum(w*y[1] for w,y in zip([.15,.2,.5,.15],res)),extra=extra,**{'hit%d'%round(b*100):z[0]['Fhit'] for b,z in zip(budgets,res)}))
  print(l,max(rows,key=lambda z:z['score']),flush=True)
 v=pd.DataFrame(rows);v.to_csv('results/dev_adaptive_search.csv',index=False)
 best=max(rows,key=lambda z:z['score']);q={k:best[k] for k in q}
 print('chosen',q)
 Path('results/adaptive.json').write_text(json.dumps(q,indent=2))
if __name__=='__main__':tune()

