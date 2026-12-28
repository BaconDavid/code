import sys, csv, time, json
from pathlib import Path
import numpy as np,torch
import PLMV_compare as pl
from mulan import LightAttModel,MulanConfig
def safe_load(path,device):
    ck=torch.load(path,map_location=device,weights_only=True)
    model=LightAttModel(MulanConfig(**ck["config"])).to(device)
    model.load_state_dict(ck['state_dict'])
    return model.eval()
LightAttModel.from_pretrained=staticmethod(safe_load)
for t in range(150):
    if Path("trial9.pt").exists(): break
    time.sleep(4)
for name,group in [('anchors',['short','long']),('seq',json.loads(Path('seqs.json').read_text()))]:
    folder=Path(name)
    folder.mkdir(exist_ok=True)
    for item in group:
        dest=folder/(item+'.pt')
        if not dest.exists(): dest.symlink_to('../'+item+'.pt')
out=Path("official")
sys.argv=['PLMV_compare.py','--anchors-dir','anchors','--sequences-dir','seq','--out-dir',str(out),'--PLM','facebook/esm2_t36_3B_UR50D','--use-cuda','False','--verbose','False','--force','true']
assert pl.main()==0
cols=[x[:-3] for x in (out/'anchors_used.txt').read_text().splitlines()]
rows=[x[:-3] for x in (out/'sequences_used.txt').read_text().splitlines()]
R=torch.load(out/'repr_space_mat.pt',weights_only=True).numpy()
assert R.shape==(len(rows),2*len(cols))
with open(out/'R.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['sequence']+[a+'_'+c for a in cols for c in ('RBF','CS')])
    for b,r in zip(rows,R):w.writerow([b]+list(r))
print(cols,rows,R)
for n in range(50):
    if Path('results/trial9/alignment.txt').exists():break
    time.sleep(2)
errs=[]
for row in csv.DictReader(open('results/stats.csv')):
    if float(row['penalty']):continue
    a,b=row['anchor'],row['target']
    i=cols.index(a)*2
    rr=R[rows.index(b),i:i+2]
    dr=Path('results')/b
    m=np.loadtxt(dr/'m.csv')[:,None]
    p=np.loadtxt(dr/'path.csv',delimiter=',')
    actual=[(m*p*np.loadtxt(dr/(mat+'.csv'),delimiter=',')).sum()/m.sum() for mat in ['rbf','cos']]
    errs.append(max(abs(rr-actual)))
print('compared',len(errs),'max absolute error',max(errs))
assert len(errs)==17 and max(errs)<1e-5

