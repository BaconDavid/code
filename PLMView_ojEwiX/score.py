"""Run from the PLMView checkout with PYTHONPATH=deps:src:. (CPU Cython alignment)."""
from pathlib import Path
import sys, csv, json, re
import numpy as np
import torch
import PLMV_compare as pl
from mulan import MulanConfig,LightAttModel
from aligner.alignment_cython import compute_alignment,compute_ali_mat

seqs=json.loads(Path('seqs.json').read_text())
torch.set_num_threads(2)
unit='--unit' in sys.argv
out=Path('uniform' if unit else 'results')
out.mkdir(exist_ok=True)
def load(f):
    return torch.load(f,map_location='cpu',weights_only=True)
if not unit:
    ck=load('src/cons_models/Mulan/mulan_esm.ckpt')
    print(ck['config'])
    model=LightAttModel(MulanConfig(**ck['config'])).eval()
    print(model.load_state_dict(ck['state_dict'],strict=True))

def alignment(a,b,path):
    u=v=''
    i=j=0
    for r,c in zip(*np.where(path)):
        assert r>=i and c>=j
        u+=a[i:r]+'-'*(c-j)+a[r]
        v+='-'*(r-i)+b[j:c]+b[c]
        i,j=r+1,c+1
    u+=a[i:]+'-'*(len(b)-j)
    v+='-'*(len(a)-i)+b[j:]
    assert u.replace('-','')==a and v.replace('-','')==b and len(u)==len(v)
    return u,v

@torch.inference_mode()
def run(name,targets):
    a=seqs[name]
    if unit:
        x=load(name+'.pt')
        w=torch.ones((len(a),1))
    else:
        x,w=pl.get_anc_cons_score('.',name+'.pt','cpu','cpu',model,'',0,None)
        att=model([x[None]]*4,output_attentions=True).attention[0][0]
        print('attention',att.shape,'m',w[:8].T)
        assert torch.allclose(att.mean((0,1))*len(a),w[:,0])
        np.save(out/(name+'_attention.npy'),att.numpy())
    assert abs(w.sum().item()-len(a))<1e-4
    for t in targets:
        b=seqs[t]
        y=load(t+'.pt')
        cos=pl.pairwise_cos_sim(x,y)
        rbf=pl.compute_similarity_matrix_plain_rbf(x,y)
        sm=(w*rbf+w*cos).numpy()
        assert np.isfinite(sm).all()
        pre=out/t
        pre.mkdir(exist_ok=True)
        def save(label,ary,fmt='%.9g'):
            np.savetxt(pre/(label+'.csv'),ary,fmt=fmt,delimiter=',')
        save('m',w.numpy())
        save('cos',cos.numpy())
        save('rbf',rbf.numpy())
        save('SM',sm)
        dp=sm.copy()
        cs=(w*cos).numpy().copy()
        compute_ali_mat(dp,cs,*dp.shape)
        save('DP',dp)
        desc=[]
        for g in [0,0.05,0.1,0.2,0.5]:
            # Per gap cost g is equivalent to adding 2g per match, up to a constant.
            val=sm.copy()
            if g: val+=2*g
            path=np.zeros_like(val,dtype=np.int32)
            compute_alignment(path,val,*val.shape)
            n=int(path.sum())
            gaps=len(a)+len(b)-2*n
            u,v=alignment(a,b,path)
            runs=sum(len(re.findall('-+',s)) for s in (u,v))
            internal=sum(s.strip('-').count('-') for s in (u,v))
            assert gaps==u.count('-')+v.count('-')
            total=sm[path==1].sum(dtype=np.float64)
            assert np.isclose(total+2*g*n,val[-1,-1],atol=1e-4,rtol=5e-6)
            if g==0:
                np.testing.assert_allclose(dp,val,rtol=1e-6,atol=1e-6)
                assert np.isclose(cs[-1,-1],(w*cos).numpy()[path==1].sum(),rtol=1e-5,atol=1e-5)
                save('path',path,'%d')
                print(t, 'SM range',sm.min(),sm.mean(),sm.max(),'rbf mean',rbf.mean().item(),'cos mean',cos.mean().item(),'pairs,gaps,runs',n,gaps,runs)
                if len(a)<10: print(u,v,sep='\n')
            desc.extend([f'g={g} pairs={n} gaps={gaps} runs={runs}',u,v,''])
            writer.writerow([name,t,len(a),len(b),g,n,gaps,gaps-abs(len(a)-len(b)),internal,runs,
                total-g*gaps,sm.min(),sm.mean(),sm.max(),cos.mean().item(),rbf.mean().item(),
                (dp[-1,-1]-cs[-1,-1])/w.sum().item() if not g else '',cs[-1,-1]/w.sum().item() if not g else ''])
        (pre/'alignment.txt').write_text('\n'.join(desc))

with (out/'stats.csv').open('w') as f:
    writer=csv.writer(f)
    writer.writerow('anchor target lenA lenB penalty pairs gap_chars extra_gaps internal_gaps gap_runs objective SMmin SMmean SMmax cos_mean rbf_mean simRBF simCS'.split())
    run('short',['short','insert','shift','other'])
    run('long',['long','long_insert','random200','random150']+[f'trial{k}' for k in range(1,10)])

