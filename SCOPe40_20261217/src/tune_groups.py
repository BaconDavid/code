from core import *
d=Data('dev')
print('labels',d.F,d.S,(d.denom>0).sum(),flush=True)
rows=[]
def evaluate(q,c=None):
 lab=d.groups(q,c);m=d.measure(lab)
 m['score']=.50*m['b3F']+.25*m['crossMacro']+.25*m['crossP']
 rows.append((q,m));return m
base=dict(algo='MM',hh=90,cov=.5)
print('MM',evaluate(base))
for h in [50,70,85,90,95,98]:
 for cov in [.35,.5,.65]:
  for gr in ['cc',.05,.15]:
   evaluate(dict(algo='HH',hh=h,cov=cov,graph=gr))
def best(algo,layer=None):
 valid=[(q,m) for q,m in rows if q['algo']==algo and (layer is None or q['layer']==layer) and m['b3P']>=.90]
 return max(valid or [(q,m) for q,m in rows if q['algo']==algo],key=lambda a:a[1]['score'])
q,m=best('HH');print('HH',q,m,flush=True)
for layer in ['33','26','avg','mix']:
 c=cos(d.centers(d.vector(layer)))
 for h in [.5,.6,.7,.75,.8,.85,.9]:
  for gr in ['cc',.1]:
   evaluate(dict(algo='PLM',hh=90,cov=.5,layer=layer,add=h,graph=gr),c)
 print(layer,'PLM',best('PLM',layer),flush=True)
 for cfg in [q,dict(hh=95,cov=.5,graph='cc'),dict(hh=90,cov=.5,graph=.08)]:
  for weak,sim in [(30,.35),(40,.5),(60,.5),(60,.65),(75,.3),(90,1.1)]:
   for add in [1.1,.8,.72,.65]:
    evaluate(dict(cfg,algo='HH+PLM',layer=layer,weak=weak,sim=sim,add=add),c)
 print(layer,'comb',best('HH+PLM',layer),flush=True)
chosen={a:best(a)[0] for a in ['MM','HH','PLM','HH+PLM']}
q=chosen['HH+PLM']
chosen['HH matched']=dict(algo='HH',hh=q['hh'],cov=q['cov'],graph=q['graph'])
print('CHOSEN',chosen,flush=True)
pd.DataFrame([{**x,**y} for x,y in rows]).to_csv('results/dev_group_search.csv',index=False)
Path('results/groups.json').write_text(json.dumps(chosen,indent=2))

