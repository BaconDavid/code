import os,sys,json,torch,numpy as np, csv
from runner import safe_load
from pathlib import Path
from Bio import SeqIO
import PLMV_compare as p, PLMV_explain as e
base=Path(os.environ['PLMBASE'])
out=Path('results')
q='VPOD_1195'
a_id='VPOD_1205'
model=safe_load(base/'src/cons_models/Mulan/mulan_esm.ckpt','cuda')
with torch.inference_mode():
    a,m=p.get_anc_cons_score('anchors',a_id+'.pt',torch.device('cuda'),torch.device('cuda'),model,'',0,None)
    att=model([a.unsqueeze(0)]*4,output_attentions=True).attention[0]
    b=torch.load('embed/'+q+'.pt',weights_only=True).cuda().float()
    print(a.shape,b.shape,att.shape,m.shape)
    kernels=[(n,v.in_channels,v.out_channels,v.kernel_size[0],v.padding[0]) for n,v in model.named_modules() if isinstance(v,torch.nn.Conv1d)]
    print(kernels[:15])
    r=p.compute_similarity_matrix_plain_rbf(a,b)
    c=p.pairwise_cos_sim(a,b)
    val=m*r+m*c
    path=e.get_ali_path(a,b,m)
    fr,fc=e.get_weight_residues_seq_anc(a,b,m)
    def npy(t): return t.detach().cpu().numpy()
    m,att,fr,fc,r,c,val=map(npy,[m,att,fr,fc,r,c,val])
    np.savez_compressed(out/'pair.npz',RBF=r,CS=c,SM=val,mask=path,m=m,fr=fr,fc=fc,attention=att)
seqs={rec.id:str(rec.seq) for rec in SeqIO.parse('ref/vpod.fasta','fasta')}
z=json.load(open(out/'esm_stats.json'))
k=z['offset']
rd=z['rd'][z['rows'].index(q)]
coeff=np.array(z['weights'])*rd*z['cd'][k:k+2]/z['s2']
ix,jx=np.where(path==1)
assert np.all(np.diff(ix)>0) and np.all(np.diff(jx)>0)
assert np.allclose([fr.sum(),fc.sum()],z['rawrow'],atol=1.e-5)
assert np.allclose(att[0].mean((0,1))*len(a),m[:,0],atol=1e-5)
h=coeff[0]*fr+coeff[1]*fc
def stats(x):
    return np.percentile(x,[0,5,50,95,100]).tolist()+[int((x<0).sum()),int((x==0).sum())]
def record(i,j):
    return dict(i=int(i)+1,j=int(j)+1,aa=seqs[a_id][i],bb=seqs[q][j],m=float(m[i,0]),r=float(r[i,j]),c=float(c[i,j]),val=float(val[i,j]),fr=float(fr[j]),fc=float(fc[j]),h=float(h[j]))
pairs=[record(i,j) for i,j in zip(ix,jx)]
info=dict(A=list(a.shape),B=list(b.shape),att=list(att.shape),kernels=kernels,stats={nm:stats(t) for nm,t in zip(['m','RBF','CS','SM'],[m,r,c,val])},mSum=float(m.sum()),path=int(path.sum()),sums=[float(fr.sum()),float(fc.sum())],coeff=coeff.tolist(),hsum=float(h.sum()),probe=pairs[int(np.argmax(m[ix,0]))],attmaxerror=float(abs(att.sum(-1)-1).max()))
print(info)
info.update(pairs=pairs)
(out/'pair.json').write_text(json.dumps(info))
with open(out/'pair_path.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(pairs[0]))
    w.writeheader();w.writerows(pairs)
np.savetxt(out/'anchor_m.csv',np.c_[np.arange(1,len(a)+1),m[:,0]],delimiter=',',header='i,m',comments='',fmt=['%d','%.10g'])
