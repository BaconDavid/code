from pathlib import Path
import numpy as np, json, csv
import PLMV_tree_SCUT as sc
from sklearn.metrics import adjusted_rand_score
out=Path('results')
info={}
for tag in ['esm','archive']:
    z=np.load(out/(tag+'_svd.npz'))
    R=z['R'].copy()
    d=json.loads((out/(tag+'_stats.json')).read_text())
    ref=np.array(d['u'])
    truth=ref<d['threshold']
    print(tag, (R<0).sum(),d['path'][:3])
    runs=[]
    for lab,l,r in [('joint',1.,1.),('rbf',1.,0.),('cs',0.,1.),('rbf10',10.,1.),('rbf0.1',.1,1.),('equalmass',R[:,1::2].sum()/R[:,::2].sum(),1.)]:
        data=R.copy()
        if r==0: data=data[:,::2].copy()
        elif l==0:data=data[:,1::2].copy()
        else: data[:,::2]*=l
        u,v,s,cd=sc.SpectralBiCoClustering(data,random_state=42)
        th,conf=sc.th_selection('kde',len(u),64,10,u,1000,'valley')
        pred=u<th
        n=int(np.sum(pred!=truth))
        item=dict(label=lab,shape=list(data.shape),scale=float(l),sigma=float(s),th=float(th),left=int(pred.sum()),right=int((~pred).sum()),diff=min(n,len(u)-n),corr=abs(float(np.corrcoef(ref,u)[0,1])),ari=float(adjusted_rand_score(truth,pred)),u=u.tolist(),zerorows=int((data.sum(1)==0).sum()))
        runs.append(item)
        print(lab, item['left'],item['right'],item['diff'],item['corr'],item['ari'],item['sigma'],item['zerorows'])
    assert runs[0]['diff']==0
    info[tag]=runs
ix=Path('results/ssn/order.txt').read_text().splitlines()
i,j=[ix.index(a) for a in ['VPOD_1195','VPOD_1205']]
B=np.load('results/ssn/nbs.npz')['NBS']
info['nbs']=B[[i,j]][:,[i,j]].tolist()
print('nbs',info['nbs'])
(out/'ablation.json').write_text(json.dumps(info))
with open(out/'ablation.csv','w') as f:
    names=[k for k in runs[0] if k!='u']; w=csv.writer(f);w.writerow(['source']+names)
    for tag in ['esm','archive']:
        for item in info[tag]:w.writerow([tag]+[item[k] for k in names])

