from common import *
def labelset(d):
 c=d.hh;gs=clusters(c);assert np.all(np.unique(c)==np.arange(len(gs)))
 return c,gs
def candidates(d):
 c,gs=labelset(d);h=d.h;u,v=h['query'].values,h['target'].values
 q=np.array([c[ix[0]] for ix in d.g]);L=np.minimum(q[u],q[v]);R=np.maximum(q[u],q[v])
 valid=(h.coverage.values>=.35)&(h.cols.values>=30)&(L!=R)&(h.prob.values>=20)
 df=pd.DataFrame(dict(i=L[valid],j=R[valid],hh=h.prob.values[valid])).groupby(['i','j']).hh.max().reset_index()
 assert df.hh.max()<95
 P=np.zeros((len(gs),16384),np.float32)
 for id,g in enumerate(gs):P[id]=d.B[g].mean(0)
 idf=d.idf
 fs={'dense27':d.v,'center27':d.vc,'last':d.last,'peak':d.peaks,'center2':d.vector('26')}
 for key,x in fs.items():
  z=unit(np.array([x[g].mean(0) for g in gs]))
  df[key]=np.array([(z[a]*z[b]).sum(1) for a,b in zip(np.array_split(df.i.values,50),np.array_split(df.j.values,50))]).ravel() if len(df)%50==0 else np.concatenate([(z[a]*z[b]).sum(1) for a,b in zip(np.array_split(df.i.values,50),np.array_split(df.j.values,50))])
 features=[]
 for l in range(0,len(df),256):
  a=df.i.values[l:l+256];b=df.j.values[l:l+256];x=P[a];y=P[b]
  mn=np.minimum(x,y);mx=np.maximum(x,y)
  v=x>=.5;w=y>=.5
  features.append(np.column_stack([mn.sum(1)/mx.sum(1),(mn@idf)/(mx@idf),((x*y)@(idf**2))/np.sqrt(((x*x)@(idf**2))*((y*y)@(idf**2))),(v&w).sum(1)/np.maximum(1,(v|w).sum(1))]))
 df[['J','IDF','profcos','coreJ']]=np.vstack(features)
 z=np.array([d.sf[g[0]] if np.all(d.sf[g]==d.sf[g[0]]) else -1 for g in gs])
 sizes=np.array(list(map(len,gs)));a=df.i.values;b=df.j.values
 df['bothPure']=(z[a]>=0)&(z[b]>=0);df['sameSF']=z[a]==z[b];df['size1']=sizes[a];df['size2']=sizes[b]
 old=d.oldc
 df['old2']=np.array([old[g[0]] for g in gs])[a]==np.array([old[g[0]] for g in gs])[b]
 # descriptive states only, independent of parameter selection
 df.to_csv(d.out/'candidate_edges.csv.gz',index=False)
 return df
def clusters_for(d,df,mask):
 a=df.i.values[mask];b=df.j.values[mask];n=d.hh.max()+1
 V=mat(a,b,np.ones(len(a)),n)
 return connected_components(V,directed=False,return_labels=True)[1][d.hh]
def mutual(df,col,t,top):
 score=df[col].values
 ok=df.hh.values>=t
 if top>0:
  a=df.i.values;b=df.j.values;k=np.arange(len(a));r=np.r_[k[ok],k[ok]]
  z=pd.DataFrame(dict(s=np.r_[a[ok],b[ok]],score=np.tile(score[ok],2)))
  rank=z.groupby('s').score.rank(method='first',ascending=False).values
  ok=np.bincount(r[rank<=top],minlength=len(a))==2
 return ok
def evalcfg(d,df,q):
 mask=mutual(df,q['feature'],q['hh'],q['top'])&(df[q['feature']].values>=q['cut'])
 c=clusters_for(d,df,mask);m=d.measure(c)
 m['added']=int(mask.sum());m['score']=.5*m['b3F']+.25*m['crossP']+.25*m['crossMacro']
 return c,m,mask
def train(d,df):
 rows=[]
 for key in ['hh','center27','dense27','last','center2','peak','J','IDF','coreJ','profcos']:
  for t in ([20] if key=='hh' else [20,40,60]):
   for top in [0,1,3]:
    ok=mutual(df,key,t,top);sc=df[key].values
    for cut in (np.arange(25,95,2.5) if key=='hh' else np.unique(np.quantile(sc[ok],[0,.15,.3,.45,.55,.65,.75,.8,.85,.9,.925,.95,.975,.99]))):
     mask=ok&(sc>=cut);c=clusters_for(d,df,mask);m=d.measure(c)
     m['score']=.5*m['b3F']+.25*m['crossP']+.25*m['crossMacro']
     rows.append(dict(feature=key,hh=t,top=top,cut=float(cut),**m))
 v=pd.DataFrame(rows);v.to_csv(d.out/'merge_search.csv',index=False)
 w=v[v.b3P>=.95].sort_values('score',ascending=False).groupby('feature').head(1)
 out={r.feature:dict(feature=r.feature,hh=r.hh,top=r.top,cut=r.cut) for r in w.itertuples()}
 Path('sae/merge.json').write_text(json.dumps(out,indent=2))
 print('dev winners',w[['feature','hh','top','cut','b3P','crossP','crossR','score']].round(4).to_string(index=False))
def run(sp):
 d=get(sp);validation(d);df=candidates(d)
 if sp=='dev':train(d,df)
 out=json.load(open('sae/merge.json'))
 res=[];aa=[]
 labels={'MM':d.micro,'HH95':d.hh,'HH90':d.groups(dict(algo='HH',hh=90,cov=.35,graph='cc')),'prior_ESM2':d.oldc}
 # Original post-HH95 direct PLM joining is evaluated separately, without conditioning on SAE
 for key,c in labels.items():res.append(dict(method=key,**d.measure(c)))
 for method,q in out.items():
  c,m,mask=evalcfg(d,df,q);res.append(dict(method=method,**m));labels[method]=c
  df['add_'+method]=mask
 for label,r in [('all',df[df.bothPure]),('multi',df[df.bothPure&(df.size1>=2)&(df.size2>=2)]),('single',df[df.bothPure&(df.size1==1)&(df.size2==1)])]:
  for key in out:aa.append(dict(subset=label,**evalgrp(r.sameSF.values,r[key].values,key)))
 df.to_csv(d.out/'candidate_edges.csv.gz',index=False)
 pd.DataFrame(aa).to_csv(d.out/'edge_auc.csv',index=False)
 pd.DataFrame(dict(sid=d.sid,**labels)).to_csv(d.out/'groups.tsv',sep='\t',index=False)
 res=pd.DataFrame(res);res.to_csv(d.out/'merge.csv',index=False)
 print(res[['method','clusters','b3P','b3F','crossP','crossR','crossMacro']].round(4).to_string(index=False),flush=True)
 if sp!='dev':
  x=pd.read_csv(d.o/'remote_pairs.csv.gz');x=x[x.identity<.2]
  i=x.i.values;j=x.j.values;use=[]
  for m,c in labels.items():
   b=c[i]==c[j]
   use.append(dict(method=m,n=len(b),hit=sum(b),micro=b.mean(),macro=pd.Series(b).groupby(d.sf[i]).mean().mean()))
  pd.DataFrame(use).to_csv(d.out/'merge_low.csv',index=False)
 print('DONE',sp)
if __name__=='__main__':run(sys.argv[1])

