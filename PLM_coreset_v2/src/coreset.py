from core import *
from numba import njit
budgets=[.05,.10,.20,.30]
def clusters(c):
 z=np.argsort(c,kind='stable')
 return np.split(z,np.where(np.diff(c[z])!=0)[0]+1)
def grouped(d):
 gs=json.load(open('results/groups.json'))
 out={};cache={}
 for name,q in gs.items():
  l=q.get('layer')
  if l and l not in cache:cache[l]=cos(d.centers(d.vector(l)))
  out[name]=d.groups(q,cache.get(l))
 return out
def similarity(d,layer):
 if layer=='id':return cos_id(d)
 return cos(d.vector(layer))
def cos_id(d):
 d.seq(); v=mat(d.bi,d.bj,d.pid.astype('float32'),d.n);v=v.maximum(v.T).toarray();np.fill_diagonal(v,1)
 return v
@njit(cache=True)
def local(s,fl):
 n=len(s);seq=np.empty(n,np.int64);gain=np.empty(n);best=np.zeros(n);used=np.zeros(n,np.bool_)
 # farthest first uses positive cosine, same range as FL
 for r in range(n):
  a=-1;b=-1.
  for i in range(n):
   if used[i]:continue
   if r==0 or fl:
    x=0.
    for j in range(n):
     if s[i,j]>best[j]:x+=s[i,j]-best[j]
   else:x=1-best[i]
   if x>b+1e-9:a=i;b=x
  used[a]=True;seq[r]=a;gain[r]=b
  for j in range(n):best[j]=max(best[j],s[a,j])
 return seq,gain
def parts(c,s,fl):
 n=len(c);sz=np.empty(n);pos=np.empty(n);gain=np.empty(n);root=np.empty(n);mass=np.empty(n)
 for g in clusters(c):
  if len(g)==1:
   sz[g]=gain[g]=mass[g]=1;pos[g]=0;root[g]=g;continue
  t,v=local(s[np.ix_(g,g)],fl)
  ix=g[t];sz[g]=len(g);pos[ix]=np.arange(len(g));gain[ix]=v;root[g]=ix[0];mass[g]=v[0]
 return sz,pos,gain,root,mass
def order(parts,q):
 size,r,gain,root,mass=parts
 # logarithmic budget pressure; first score and marginal coverage use same cluster weight
 w=size**q['alpha']
 if q['mode']=='fl':base=gain/mass
 else:base=np.where(r==0,1,gain)
 b=w*base*np.where(r==0,1,q['gamma']/np.maximum(r,1)**q['beta'])
 return np.lexsort((np.arange(len(b)),r,-np.round(b,9)))
def run_order(c,s,q):
 return order(parts(c,s,q['mode']=='fl'),q)
def one_score(d,idx):
 z=d.coverage(idx);return z,.8*z['Fcov']+.2*z['SFcov']
def tune():
 d=Data('dev');c=grouped(d)['HH+PLM'];rows=[]
 for l in ['26','33','avg','mix','id']:
  s=similarity(d,l)
  for mode in ['ff','fl']:
   p=parts(c,s,mode=='fl')
   for alpha in [0,.05,.15,.35,.6,1.]:
    for beta in [0,.5,1.]:
     for gamma in [.35,.65,.85,1.]:
      q=dict(layer=l,mode=mode,alpha=alpha,beta=beta,gamma=gamma)
      idx=order(p,q)
      res=[one_score(d,idx[:round(d.n*b)]) for b in budgets]
      rows.append(dict(**q,**res[2][0],score=sum(w*y[1] for w,y in zip([.15,.2,.5,.15],res)),**{'hit%d'%round(b*100):z[0]['Fhit'] for b,z in zip(budgets,res)}))
  print(l,max(rows,key=lambda z:z['score']),flush=True)
 v=pd.DataFrame(rows);v.to_csv('results/dev_selection_search.csv',index=False)
 best=max(rows,key=lambda z:z['score'])
 q={k:best[k] for k in q}
 print('chosen',q)
 Path('results/select.json').write_text(json.dumps(q,indent=2))
if __name__=='__main__':tune()

