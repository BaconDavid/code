from common import *
from guard import dynamic
from coreset import local
@njit(cache=True)
def pathK(K):
 n=len(K);mean=np.zeros(n);v=np.zeros(n);used=np.zeros(n,np.bool_);order=np.zeros(n,np.int64);cost=np.zeros(n)
 for i in range(n):
  for j in range(n):mean[i]+=K[i,j]/n
 u=mean.mean();tot=0.;cross=0.
 for h in range(n):
  q=h+1;best=1.e10;s=-1
  for i in range(n):
   if used[i]:continue
   delta=2*v[i]+K[i,i]-2*q*mean[i]
   if delta<best-1e-12:best=delta;s=i
  used[s]=True;order[h]=s
  tot+=2*v[s]+K[s,s];cross+=mean[s]
  cost[h]=max(0.,u-2*cross/q+tot/(q*q))
  for i in range(n):v[i]+=K[i,s]
 cost[-1]=0.
 return order,cost
def calc(d,gs,mode):
 res=[]
 for g in gs:
  n=len(g)
  if n==1:res.append(None);continue
  if mode=='C27':x=d.vc[g]
  elif mode=='peak':x=d.peaks[g]
  else:
   X=d.B[g].astype('f');p=X.mean(0)
   if mode=='shared':w=(p>=.5)*d.idf
   elif mode=='unweighted':w=1.
   elif mode=='global':w=d.idf
   elif mode=='variable':w=d.idf*(1.-p)
   else:w=d.idf*(1.-p)*np.minimum(1.,n*p/2)
   x=unit(X*np.sqrt(w))
  A=(x@x.T).astype(float);np.clip(A,-1,1,out=A)
  res.append(A)
 return res
def fit(gs,M,beta):
 curves=[];ix=[]
 for g,a in zip(gs,M):
  if a is None:ix.append(g);curves.append(np.zeros(1));continue
  order,c=pathK((1-beta)*a+beta*a*a)
  ix.append(g[order]);curves.append(c)
 return ix,curves
def solve(gs,ix,curves,alpha,K):
 size=np.array(list(map(len,gs)))
 quota=dynamic(len(gs),np.cumsum(size)-size,size,np.concatenate(curves),alpha,K)
 assert sum(quota)==K and (quota>=1).all() and (quota<=size).all()
 return np.concatenate([g[:k] for g,k in zip(ix,quota)]),quota
def budget(d):return int(pd.read_csv(d.o/'radius.csv').iloc[-1].k)
def train(d,c):
 gs=clusters(c);k=budget(d);rows=[]
 with threadpool_limits(limits=4,user_api='blas'):
  for mode in ['stable','variable','global','unweighted','shared','C27','peak']:
   M=calc(d,gs,mode)
   for beta in [0.,.5,1.]:
    ix,curves=fit(gs,M,beta)
    for alpha in [.5,1.,1.5,2.,2.5]:
     sel,quota=solve(gs,ix,curves,alpha,k);m=d.coverage(sel)
     rows.append(dict(mode=mode,beta=beta,alpha=alpha,**m,score=.65*m['Fcov']+.2*m['W2']+.15*m['Fmulti']))
   print(mode,'done',flush=True)
 t=pd.DataFrame(rows).sort_values('score',ascending=False)
 t.to_csv(d.out/'selection_grid.csv',index=False)
 config={k:dict(mode=r['mode'],beta=float(r.beta),alpha=float(r.alpha)) for k,r in [(x,g.iloc[0]) for x,g in t.groupby('mode')]}
 config['joint']=t[(t['mode'].isin(['stable','variable']))&(t.beta>0)].iloc[0][['mode','beta','alpha']].to_dict()
 Path('sae/select.json').write_text(json.dumps(config,indent=2))
 print(t[['mode','alpha','beta','Fhit','W2','score']].groupby('mode').head(1).to_string(index=False));print(config['joint'])
def measure(d,c,groups,sel,quota):
 r=d.coverage(sel);r['nClusters']=len(groups);r['extraClusters']=sum(quota>1);r['maxQuota']=max(quota)
 if d.sp!='dev':
  z=d.far;i=z.i.values;j=z.j.values;mask=np.zeros(d.n,bool);mask[sel]=True
  ok=mask[i]&mask[j];r['paired']=ok.mean();r['macroPairs']=pd.Series(ok).groupby(d.sf[i]).mean().mean();r['SF2']=len(set(d.sf[i[ok]]))
 return r
def bench(d):
 t=pd.read_csv(d.out/'groups.tsv',sep='\t');K=budget(d)
 if d.sp=='dev':train(d,t.peak.values)
 else:
  z=pd.read_csv(d.o/'remote_pairs.csv.gz');d.far=z[z.identity<.2]
 params=json.load(open('sae/select.json'));rows=[];sets={}
 for block in ['peak','prior_ESM2','HH90','center27']:
  c=t[block].values;gs=clusters(c)
  if len(gs)>K:continue
  def record(name,x,q):
   assert len(x)==len(set(x))==K and np.array_equal(np.bincount(c[x]),q)
   rows.append(dict(group=block,method=name,**measure(d,c,gs,x,q)));sets[block+'_'+name]=x
  with threadpool_limits(limits=4,user_api='blas'):
   for name in (['joint','no_pair','no_residual','C27','peak','unweighted','shared','global','variable','stable'] if block=='peak' else ['joint']):
    p=params['joint' if name.startswith('no_') else name]
    A=calc(d,gs,'global' if name=='no_residual' else p['mode'])
    order,curve=fit(gs,A,0. if name=='no_pair' else p['beta'])
    x,q=solve(gs,order,curve,p['alpha'],K)
    record(name,x,q)
    if name=='joint':
     Q=q.copy()
     if block=='peak':
      seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
      w=np.bincount(c)/q;pd.DataFrame(dict(sid=d.sid[x],cluster=c[x],weight=w[c[x]])).to_csv(d.out/'coreset.tsv',sep='\t',index=False)
      pd.DataFrame(dict(cluster=np.arange(len(gs)),size=np.bincount(c),quota=q,weight=w)).to_csv(d.out/'quota.csv',index=False)
      with open(d.out/'coreset.fa','w') as f:
       for u in x:print('>'+d.sid[u]+f' group={c[u]} weight={w[c[u]]:.9f}\n'+seq[u],file=f)
   score=calc(d,gs,'peak')
   for key in ['FL','FF','Random','center27FL']:
    r=[]
    for g,a,b in zip(gs,score,Q):
     if len(g)==b:r.extend(g);continue
     if key=='Random':r.extend(np.random.default_rng(1709+int(g[0])).permutation(g)[:b]);continue
     if key=='center27FL':a=(d.vc[g]@d.vc[g].T).astype(float)
     h,_=local(a,key!='FF');r.extend(g[h[:b]])
    record('sameQ_'+key,np.array(r),Q)
 v=pd.DataFrame(rows);v.to_csv(d.out/'select.csv',index=False)
 np.savez_compressed(d.out/'selection.npz',**sets)
 print(v[['group','method','Fhit','Fcov','Fmulti','W2','extraClusters']].round(4).to_string(index=False),flush=True)
 print('DONE',d.sp)
if __name__=='__main__':bench(get(sys.argv[1]))

