from compare import *
from guard import candidates,select,apply
def chains(pool):
 q=json.load(open('v2/guard.json'));alpha=q.pop('alpha')
 p=json.load(open('v2/config.json'))
 v=candidates(pool,p,**q)
 return v,alpha,p,q
def auton(pool,v,alpha,price):
 qs=np.array([1+np.argmin(x*len(x)**alpha+price*np.arange(1,len(x)+1)) for x in v[0]])
 return apply(pool,v[1],qs)
def bench(sp):
 for split in [True,False]:
  pool=Pool(sp,split);v,alpha,p,q=chains(pool);d=pool.d
  sets={};sets['Protected']=select(pool,*v,alpha)
  w=sets['Protected'][0];quota=np.bincount(pool.lab[w>0])
  sets['NoBackup']=select(pool,*candidates(pool,dict(p,rho=0.),**q),alpha)
  sets['NoMask']=select(pool,*candidates(pool,dict(p,lam=0.,rho=0.),**dict(q,gap=0.)),alpha)
  sets['NoBranch']=select(pool,*candidates(pool,p,**dict(q,weight=0.)),alpha)
  sets['NoLinkWeight']=select(pool,*candidates(pool,p,**dict(q,gap=0.)),alpha)
  sets['NoPLM']=select(pool,*candidates(pool,dict(p,view='ID',lam=0.,rho=0.),**dict(q,mode='raw',gap=0.)),alpha)
  sets.update(controls(pool,quota))
  sets['Protected-nearest']=makeweights(pool,np.flatnonzero(w))
  if not split:
   tab=pd.read_csv(d.o/'Radius_assign.tsv',sep='\t')
   sets['OldRadius']=makeweights(pool,np.flatnonzero(tab.selected.values))
   # Assign native weights to the previous implementation.
   dest=pd.Index(d.sid).get_indexer(tab.representative)
   sets['RadiusNative']=(np.bincount(dest,minlength=d.n),dest)
   print('quota total',sum(quota),sum(quota>1),max(quota))
  save(pool,sets,'probe2' if split else 'primary')
  if split:continue
  if sp=='dev':
   grid=np.geomspace(.001,50,301)
   count=np.array([sum(1+np.argmin(x*len(x)**alpha+pr*np.arange(1,len(x)+1)) for x in v[0]) for pr in grid])
   price=grid[np.argmin(abs(count-pool.K))]
   Path('v2/price.json').write_text(json.dumps(dict(price=price,k=pool.K,actual=int(count[np.argmin(abs(count-pool.K))])),indent=2))
  else:price=json.load(open('v2/price.json'))['price']
  w,dst=auton(pool,v,alpha,price)
  np.savez_compressed(pool.o/'auto.npz',w=w,dst=dst)
  c=pool.lab;rows=[];orders=np.load(d.o/'orders_plus.npz')
  for tag,weight in [('auto',w),('primary',sets['Protected'][0])]:
   k=int(sum(weight>0))
   rows.append(dict(method='Protected',tag=tag,**d.coverage(np.flatnonzero(weight))))
   for name in orders.files:
    n=name.split(':')[0]
    if n not in ['Mix','Mix-L','Repset-ID','SR-ID','Adaptive','Hybrid-FF','ESM-FF','ESM-FL','Random','Adaptive-Guard']:continue
    if k<=len(orders[name]):rows.append(dict(method=n,tag=tag,**d.coverage(orders[name][:k])))
   g=c[weight>0];ns=np.bincount(g);assert ns.min()>0
   pd.DataFrame(dict(cluster=np.arange(len(ns)),n=np.bincount(c),quota=ns)).to_csv(pool.o/(tag+'_quota.csv'),index=False)
   dest=dst if tag=='auto' else sets['Protected'][1]
   pd.DataFrame(dict(sid=d.sid,cluster=c,representative=d.sid[dest],weight=weight)).to_csv(pool.o/(tag+'_assignment.tsv'),index=False,sep='\t')
   seqs=(d.p/'seq.fa').read_text().splitlines()[1::2]
   with open(pool.o/(tag+'.fa'),'w') as out:
    for i in np.flatnonzero(weight):print('>'+d.sid[i]+' cluster='+str(c[i])+' weight='+str(weight[i])+'\n'+seqs[i],file=out)
  pd.DataFrame(rows).groupby(['tag','method']).mean().to_csv(pool.o/'global.csv')
 print('DONE',sp)
if __name__=='__main__':bench(sys.argv[1])

