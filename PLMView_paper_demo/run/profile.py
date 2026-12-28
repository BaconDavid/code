from Bio import SeqIO
from pathlib import Path
import numpy as np,csv,json
out=Path("results")
s=json.load(open(out/'esm_stats.json'))
align={r.id:str(r.seq).upper() for r in SeqIO.parse(out/'msa/all.fasta','fasta')}
seq={r.id:str(r.seq) for r in SeqIO.parse('ref/vpod.fasta','fasta')}
assert all(align[k].replace('-','')==seq[k] for k in align)
h=np.load(out/'msa/vpod_ROOT.npy')
gaps=np.array([list(row) for row in align.values()])=='-'
assert gaps.shape==h.shape and np.count_nonzero(h[gaps])==0
u=np.array([s['u'][s['rows'].index(k)] for k in align])
left=u<s['threshold']
assert left.sum()==s['left']
diff=abs(h.sum(1)-u)
l=h[left].mean(0);r=h[~left].mean(0);g=gaps[left].sum(0);f=gaps[~left].sum(0)
delta=l-r;scale=abs(delta).max();fc=delta/scale
i=list(align).index('VPOD_1195');j=list(align).index('VPOD_1205')
obj=dict(shape=h.shape,meanerr=float(diff.mean()),maxerr=float(diff.max()),qsum=float(h[i].sum()),qu=float(u[i]),ngap=int(gaps[i].sum()),nGaps=int(gaps.sum()),maxcol=int(np.argmax(abs(delta)))+1,scale=float(scale))
idx=np.argmax(abs(delta))
print(obj)
print('top',l[idx],r[idx],g[idx],f[idx],fc[idx], 'test0',h[i,np.where(~gaps[i])[0][0]])
obj.update(L=l.tolist(),R=r.tolist(),LG=g.tolist(),RG=f.tolist(),FC=fc.tolist(),Q=align['VPOD_1195'],A=align['VPOD_1205'],qh=h[i].tolist(),ah=h[j].tolist(),sums=h.sum(1).tolist(),order=list(align))
(out/'msa/profile.json').write_text(json.dumps(obj))
with open(out/'msa/position.csv','w') as file:
    w=csv.writer(file);w.writerow(['MSA_column','left_mean','right_mean','left_gaps','right_gaps','delta','normalized_FC_L_minus_R','VPOD_1195','h_1195','VPOD_1205','h_1205'])
    for k in range(len(fc)):w.writerow([k+1,l[k],r[k],g[k],f[k],delta[k],fc[k],obj['Q'][k],h[i,k],obj['A'][k],h[j,k]])
with open(out/'msa/check.csv','w') as file:
    w=csv.writer(file);w.writerow(['seq','sum_h','u2','abs_error','group'])
    for k,x,y,dx,side in zip(align,h.sum(1),u,diff,left):w.writerow([k,x,y,dx,'L' if side else 'R'])
P=np.load(out/'pair.npz')
att=P['attention'][0]
m=P['m'][:,0]
def scan(t):
    return np.round(t,8).tolist()
z=np.stack([att.mean(1),att[:,0,:]],axis=0)
def tr(s):
    return np.where(s)[0].tolist()
def supplement():
    z0=dict(kernelMean=z[0].tolist(),firstChannel=z[1].tolist(),aa=seq['VPOD_1205'],bb=seq['VPOD_1195'],m=m.tolist())
    for key in ['SM','RBF','CS']:
        mat=P[key]; rows=np.arange(364)
        z0[key]=(np.round(255*mat/mat.max()).astype('uint8')).tolist()
        z0[key+'_max']=float(mat.max())
    return z0
(out/'pairmap.json').write_text(json.dumps(supplement(),separators=(',',':')))
print('missing A B',np.where(P['mask'].sum(1)==0)[0]+1,np.where(P['mask'].sum(0)==0)[0]+1, 'A1 means',z[0,:,0])
print('A1 mapping',np.where(~gaps[i])[0][0]+1)
print('blasts',len(list(open(out/'ssn/vpod.blast.tsv'))))

