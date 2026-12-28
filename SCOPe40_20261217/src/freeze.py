from coreset import *
# Additional robustness experiment: prune weak PLM-assisted edges to mutual top-k profile neighbours
def guard(d,q,cent):
 h=d.h;u=h['query'].values;v=h['target'].values
 ok=(h.coverage.values>=q['cov'])&(h.cols.values>=30)
 hq=h.prob.values;strong=ok&(hq>=q['hh'])
 weak=ok&(hq>=q['weak'])&(cent[u,v]>=q['sim'])&(~strong)
 a,b=u[weak],v[weak];s=cent[a,b]+.002*hq[weak]
 z=mat(a,b,s,d.m);z=z.maximum(z.T).tocsr()
 chosen=set()
 for i in range(d.m):
  lo,hi=z.indptr[i:i+2];neigh=z.indices[lo:hi];score=z.data[lo:hi]
  for j in neigh[np.argsort(-score,kind='stable')[:q['top']]]:chosen.add((i,int(j)))
 g=[(i,j) for i,j in chosen if (j,i) in chosen]
 aa,bb=np.array(g,int).reshape(-1,2).T
 a=np.r_[u[strong],aa];b=np.r_[v[strong],bb]
 net=mat(a,b,np.ones(len(a)),d.m)
 return connected_components(net,directed=False,return_labels=True)[1][d.micro]
if __name__=='__main__':
 d=Data('dev');gs=json.load(open('results/groups.json'));q=gs['HH+PLM'];cent=cos(d.centers(d.vector(q['layer'])));rows=[]
 for top in [1,2,3,5]:
  for w in [30,40,60,80]:
   for s in [.4,.5,.6,.65]:
    cfg=dict(q,weak=w,sim=s,top=top)
    lab=guard(d,cfg,cent);m=d.measure(lab)
    m['score']=.50*m['b3F']+.25*m['crossMacro']+.25*m['crossP']
    rows.append((cfg,m))
 pd.DataFrame([{**x,**y} for x,y in rows]).to_csv('results/dev_guard_search.csv',index=False)
 q,m=max([r for r in rows if r[1]['b3P']>=.9],key=lambda a:a[1]['score']);print('guard',q,m)
 v=pd.read_csv('results/dev_adaptive_search.csv')
 r=v[v.extra>=np.ceil(.1*round(.2*d.n))].sort_values('score',ascending=False).iloc[0]
 cfg={k:float(r[k]) if k!='layer' else r[k] for k in ['layer','blend','alpha','beta','gamma']}
 spec=dict(guard=q,multi=cfg,primary='Adaptive',primary_budget=.20,primary_metric='Fcov',other_budgets=[.05,.1,.30,.50],seeds=10,random_repeats=50,secondary=['SFcov','W2','memberF','b3F','crossP','crossR','crossMacro'])
 Path('results/protocol.json').write_text(json.dumps(spec,indent=2))
 print(spec)

