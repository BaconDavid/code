from radius import *
def main(sp):
 d,s,c,p=init(sp);o=d.o
 h=d.groups(dict(algo='HH',hh=90,cov=.35,graph='cc'))
 r=pd.read_csv(o/'Radius_assign.tsv',sep='\t');k=sum(r.selected)
 a=np.flatnonzero(r.selected);b=setup(h,s)
 assert len(np.unique(h))<=k
 gain=np.zeros(d.n);pos=np.zeros(d.n)
 for g in clusters(h):
  ix,v=local(s[np.ix_(g,g)],False);gain[g[ix]]=v;gain[g[ix[0]]]=2;pos[g[ix]]=np.arange(len(g))
 xx=np.lexsort((np.arange(d.n),pos,-gain))[:k]
 assert len(set(h[xx]))==len(set(h))
 def stats(x,lab):
  z=np.zeros(d.n,bool);z[x]=True;dest=np.zeros(d.n,int)
  for g in clusters(lab):
   u=g[z[g]];dest[g]=u[s[np.ix_(g,u)].argmax(1)]
  ok=~z&d.ok&d.ok[dest]
  return dict(SFacc=avg(d.sf[dest[~z]]==d.sf[~z]),familyAcc=avg(d.fam[dest[ok]]==d.fam[ok]),knownN=sum(ok),**d.coverage(x))
 def counts(x):
  f=np.unique(d.fam[x][d.ok[x]])
  return np.bincount(d.f2s[f],minlength=d.S)
 delta=counts(a)-counts(xx)
 assert sum(delta)==d.coverage(a)['Fhit']-d.coverage(xx)['Fhit']
 rng=np.random.default_rng(91);i=rng.choice(np.flatnonzero(d.sfam>0),size=(4000,sum(d.sfam>0)))
 lo,hi=np.quantile(delta[i].sum(1)/d.sfam[i].sum(1),[.025,.975])
 df=pd.DataFrame([dict(method='HH90',**stats(xx,h)),dict(method='HH+PLM',lo=lo,hi=hi,**stats(a,c))])
 df.to_csv(o/'fixed_radius_hh90.csv',index=False);print(sp,df[['method','k','Fhit','Fcov','W2','SFacc','familyAcc','lo','hi']].round(4).to_string(index=False))
 np.save(o/'hh90_fixed_indices.npy',xx)
 if sp=='dev':return
 u=pd.read_csv(o/'remote_pairs.csv.gz');u['HH90']=h[u.i]==h[u.j]
 tab=u[u.identity<.2].groupby('sf')[['HH','HH90','HH+PLM','Guard']].mean()
 tab.to_csv(o/'macro_low.csv')
 delta=(tab.Guard-tab.HH90).values;dif=rng.choice(delta,size=(4000,len(delta))).mean(1)
 print(sp,'macroGuard-HH90',delta.mean(),np.quantile(dif,[.025,.975]),sum(delta>0),sum(delta<0),sum(delta==0))
if __name__=='__main__':main(sys.argv[1])

