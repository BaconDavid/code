from baselines import *
from adaptive import *
import collections
def add_methods(d):
 t=pd.read_csv(d.p/'paper.tsv',sep='\t',header=None)
 i,j=[t[k].str[1:].astype(int).values for k in (0,1)]
 assert len(set(zip(i,j)))==len(t)
 idm=mat(i,j,t[2].values/100.,d.n);idm.setdiag(1.)
 rp=mat(i,j,np.exp(-t[3].values/100.),d.n);rp.setdiag(1.)
 n=d.n;k=round(n*.50)
 order={}
 for method,s,p,theta in [('Mix',rp,idm,0.),('Mix-L',rp,idm,.001),('FL-RP',rp,idm*0,0.)]:
  for b in range(10):
   gain=np.asarray(s.sum(1)).ravel()+2*theta*d.len
   r=np.random.default_rng(d.seed+b).permutation(d.n)
   order[method+':'+str(b)]=greedy(gain,k,r,*triple(s),*triple(s.T.tocsr()),*triple(p+p.T))
 # Same adaptive quota, but use within-group greedy FL at each step, or give every group a first slot at 50%.
 z=np.load(d.o/'order.npz');xx=z['Adaptive:0']
 spec=json.load(open('results/adaptive.json'))
 sim=similarity(d,spec['layer']);sim*=1-spec['blend'];sim+=spec['blend']*cos_id(d)
 c=pd.read_csv(d.o/'clusters.tsv',sep='\t')['HH+PLM'].values
 idx=np.empty(d.n,int);idx[xx]=np.arange(len(xx));ii=np.ones(n,bool);ii[xx]=False;idx[ii]=k+np.arange(sum(ii))
 p=np.empty(d.n,int);root=np.zeros(d.n,bool)
 for g in clusters(c):
  perm=g[np.argsort(idx[g])]
  seq,gain=local(sim[np.ix_(g,g)],True)
  p[perm]=g[seq];root[perm[0]]=True
 order['QuotaFL:0']=p[xx]
 assert np.array_equal(c[p[xx]],c[xx])
 # Candidate medoid per predicted family, then fill remaining slots from Adaptive.
 nxt,first,sz,r,mass=setup(c,sim);a=np.flatnonzero(first)
 assert len(a)<=k and len(set(c[a]))==len(a)
 tail=xx[~first[xx]]
 all_slot=np.r_[a,tail][:k]
 assert len(all_slot)==k
 with open(d.o/'EveryCluster_50.fa','w') as f:
  seq=(d.p/'seq.fa').read_text().splitlines()[1::2]
  for i in all_slot:print('>'+d.sid[i]+' group='+str(c[i])+'\n'+seq[i],file=f)
 pd.DataFrame(dict(group=np.arange(c.max()+1),size=np.bincount(c),selected=np.bincount(c[all_slot]))).to_csv(d.o/'EveryCluster_50_quota.csv',index=False)
 order['EveryCluster:0']=all_slot
 return order
def main(sp):
 d=Data(sp);o=d.o;orders=dict(np.load(o/'order.npz'));extra=add_methods(d)
 orders.update(extra);np.savez_compressed(o/'orders_plus.npz',**orders)
 method=collections.defaultdict(list);rows=[];target=round(d.n*.20)
 c=pd.read_csv(o/'clusters.tsv',sep='\t')['HH+PLM'].values
 for k,seq in orders.items():
  m,b=k.split(':');assert len(set(seq))==len(seq)==round(.5*d.n)
  if m!='EveryCluster':method[m].append(seq)
  for t in [.05,.10,.2,.30,.50]:
   if m=='EveryCluster' and t!=.50:continue
   ix=seq[:round(d.n*t)];s=d.coverage(ix)
   ns=np.bincount(c[ix],minlength=max(c)+1)
   rows.append(dict(method=m,budget=t,seed=int(b),jointClusters=(ns>0).sum(),jointMulti=(ns>1).sum(),**s))
 raw=pd.DataFrame(rows);raw.to_csv(o/'all_raw.csv',index=False)
 summary=raw.groupby(['method','budget']).mean(numeric_only=True).drop(columns='seed')
 summary.to_csv(o/'summary.csv')
 print(summary.reset_index().query("budget==.2 and method in ['Adaptive','Mix','Mix-L','FL-RP','QuotaFL','Repset-ID']").round(4).to_string(index=False))
 pd.DataFrame({k.split(':')[0]:d.sid[v] for k,v in orders.items() if k.endswith(':0')}).to_csv(o/'all_orders.tsv',sep='\t',index=False)
 # Bootstrap together all family labels belonging to a superfamily, conditional on ranked lists.
 rng=np.random.default_rng(6382);B=4000
 active=np.where(d.sfam>0)[0]
 ix=rng.choice(active,size=(B,len(active)))
 den=d.sfam[ix].sum(1)
 h={};cost=[]
 for name,seqs in method.items():
  hits=[]
  for seq in seqs:
   a=seq[:target];u=np.unique(d.fam[a][d.ok[a]])
   hits.append(np.bincount(d.f2s[u],minlength=d.S))
   unique,first=np.unique(d.fam[seq][d.ok[seq]],return_index=True)
   place=np.sort(np.flatnonzero(d.ok[seq])[first])+1
   for pct in [.4,.5,.6,.7]:
    num=math.ceil(d.F*pct)
    cost.append(dict(method=name,fraction=pct,families=num,k=place[num-1] if len(place)>=num else np.nan))
  h[name]=np.mean(hits,axis=0)
 diff=[]
 for name,val in h.items():
  z=h['Adaptive']-val;dist=z[ix].sum(1)/den
  lo,hi=np.quantile(dist,[.025,.975])
  diff.append(dict(versus=name,deltaF=z.sum(),delta=z.sum()/d.F,lo=lo,hi=hi))
 pd.DataFrame(diff).to_csv(o/'paired.csv',index=False)
 pd.DataFrame(cost).groupby(['method','fraction','families']).k.agg(['mean','std','count','size']).to_csv(o/'cost.csv')
 pd.DataFrame(dict(superfamily=np.unique(d.sfs),families=d.sfam,**h)).to_csv(o/'per_superfamily.csv',index=False)
 print('finished',sp)
if __name__=='__main__':main(sys.argv[1])

