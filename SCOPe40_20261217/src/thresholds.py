from adaptive import *
from freeze import guard
def main(sp):
 d=Data(sp);cfg=json.load(open('results/groups.json'))
 groups={};q=cfg['HH'];rows=[];sels=[]
 for h in [30,40,50,60,70,75,80,85,90,95,98,99]:
  groups['HH'+str(h)]=d.groups(dict(q,hh=h))
 cent=cos(d.centers(d.vector('26')))
 groups['Gate']=d.groups(cfg['HH+PLM'],cent)
 # Mutual top three with HH probability only.
 v=json.load(open('results/protocol.json'))['guard']
 groups['Guard']=guard(d,v,cent)
 groups['HH-Mutual']=guard(d,dict(v,sim=0.),np.zeros_like(cent))
 groups['MM']=d.micro
 for n,c in groups.items():rows.append(dict(method=n,**d.measure(c)))
 pd.DataFrame(rows).to_csv(d.o/'thresholds.csv',index=False)
 ids=cos_id(d);esm=similarity(d,'26')
 s=.7*ids+.3*esm;q=json.load(open('results/adaptive.json'))
 k=int(pd.read_csv(d.o/'radius.csv').iloc[-1].k)
 for n in ['MM','HH40','HH95','Gate','Guard']:
  g=groups[n]
  for mode,v in [('id',ids),('hybrid',s)]:
   a=adapt(setup(g,v),v,k,q)
   for t in [round(.2*d.n),k]:
    sels.append(dict(method=n,sim=mode,**d.coverage(a[:t])))
 pd.DataFrame(sels).to_csv(d.o/'factorial.csv',index=False)
 if sp=='test':print(pd.DataFrame(rows)[['method','clusters','largest','b3P','b3F','crossP','crossR','crossMacro']].round(4).to_string(index=False));print(pd.DataFrame(sels).query('k==2263')[['method','sim','Fhit','W2']].round(4).to_string(index=False))
if __name__=='__main__':main(sys.argv[1])

