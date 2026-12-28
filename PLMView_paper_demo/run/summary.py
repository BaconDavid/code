from pathlib import Path
import sys,json,torch,numpy as np,pickle,zipfile,csv
import ete3
from Bio import SeqIO
import PLMV_tree_SCUT as sc
def summarize(src,tag):
    path=Path("results",tag+"_tree")
    out=Path("results")
    # Load only the tree created by this run
    tree=pickle.load(open(path/'tree.pkl','rb'))
    read=lambda f:[s[:-3] for s in (src/f).read_text().splitlines()]
    ids,anc=read("sequences_used.txt"),read("anchors_used.txt")
    R=torch.load(src/"repr_space_mat.pt",map_location="cpu",weights_only=True).numpy()
    named=[a+':'+m for a in anc for m in ('RBF','CS')]
    assert len(set(ids))==364 and R.shape==(364,406) and len(anc)==203
    print(tag,'R',R.shape,R.min(),R.max(),(R<0).sum(),R[:,0::2].mean(),R[:,1::2].mean(),tree.name)
    with open(out/(tag+"_R.csv"),"w") as f:
        w=csv.writer(f);w.writerow(['query']+named)
        for k,r in zip(ids,R):w.writerow([k]+list(r))
    def extract(n,full=False):
        active=set(n.get_leaf_names())
        ii=np.array([i for i,k in enumerate(ids) if k in active])
        names=[ids[i] for i in ii]
        data=R[ii].copy()
        data[data<0]=0
        rs=data.sum(1)
        an=(np.where(rs>0,1/np.sqrt(rs),0)[:,None]*data)*n.cd
        coords=an@n.V/n.S
        left,right=n.children
        assert set(k for i,k in enumerate(names) if coords[i]<n.th)==set(left.get_leaf_names())
        out0=dict(node=n.name,size=len(names),left=len(left),right=len(right),threshold=float(n.th),s2=float(n.S),conf=float(n.support),leftname=left.name,rightname=right.name)
        if full:
            u,s,vt=sc.randomized_svd(an,n_components=2,n_iter=5,random_state=42)
            th,conf=sc.th_selection('kde',len(names),64,10,u[:,1],1000,'valley')
            print('rootcheck',s,'maxerr',abs(u[:,1]-coords).max(), 'U',u.shape,'Vt',vt.shape,th,conf)
            print('split',out0)
            assert np.allclose(u[:,1],coords,atol=1e-4)
            out0.update(error=float(abs(u[:,1]-coords).max()),sv=s.tolist(),u_shape=list(u.shape),Vt_shape=list(vt.shape),rows=names,u=coords.tolist(),v=n.V.tolist(),cd=n.cd.tolist(),rd=(1/np.sqrt(rs)).tolist())
            with open(out/(tag+'_root.csv'),'w') as f:
                w=csv.writer(f);w.writerow(['name','row_sum','u2','threshold','margin','child'])
                for name,row,co in zip(names,rs,coords): w.writerow([name,row,co,n.th,co-n.th, 'L' if co<n.th else 'R'])
            np.savez_compressed(out/(tag+'_svd.npz'),R=R,M=an,U=u,S=s,Vt=vt,projections=an@vt.T,th=n.th,rows=np.array(ids),features=np.array(named))
        if 'VPOD_1195' in names:
            j=names.index('VPOD_1195')
            out0.update(test=float(coords[j]),testside='L' if coords[j]<n.th else 'R')
            if full:
                k=anc.index('VPOD_1205')*2
                sl=slice(k,k+2)
                out0.update(offset=k,rawrow=data[j,sl].tolist(),normrow=an[j,sl].tolist(),weights=n.V[sl].tolist(),parts=(an[j,sl]*n.V[sl]/n.S).tolist(),cell=[float(rs[j]),float(data[:,k].sum())])
                with open(out/(tag+'_VPOD_1195.csv'),'w') as f:
                    w=csv.writer(f);w.writerow(['feature','R','M','v2','M*v2/sigma2'])
                    for a,b,c,d in zip(named,data[j],an[j],n.V):w.writerow([a,b,c,d,c*d/n.S])
                print('probe',{t:out0[t] for t in ['test','testside','rawrow','normrow','weights','parts']})
        return out0
    a=extract(tree,True)
    a.update(nAnchor=len(anc),anchors=anc,stats={m:[float(np.min(data)),float(np.median(data)),float(np.mean(data)),float(np.max(data)),int(np.count_nonzero(data==0))] for m,data in [('RBF',R[:,::2]),('CS',R[:,1::2])]})
    a['path']=[extract(n) for n in reversed((tree&'VPOD_1195').get_ancestors()) if len(n)>=3 and hasattr(n,'cd')]
    print('path',[(l['node'],l['size'],l['left'],l['right']) for l in a['path']])
    a['clades']=len(tree)
    print("nonleaf lacking cd",[(n.name,len(n)) for n in tree.traverse() if not n.is_leaf() and not hasattr(n,'cd')][:8])
    print("num nodes with cd",len([n for n in tree.traverse() if hasattr(n,'cd')]))
    def sets(t):
        return {frozenset(x.get_leaf_names()) for x in t.traverse() if not x.is_leaf() and x!=t}
    z=zipfile.ZipFile('VPOD_wt.zip')
    for nt,npath in [('paper','PLMView/vpod.nhx'),('nbs','SSN/vpod_SSN_average_nbs.nhx')]:
        ref=ete3.Tree(z.read('VPOD_wt/output_trees/'+npath).decode().strip(),format=1)
        assert set(ids)==set(ref.get_leaf_names())
        a[nt+'_common']=len(sets(ref)&sets(tree))
        print(nt,'common',a[nt+'_common'])
    if Path('results/ssn/average.nhx').is_file():
        nbs=ete3.Tree('results/ssn/average.nhx',format=1)
        a['SSN_root']=[len(ch) for ch in nbs.children]
        a['SSN_repro']=len(sets(ref)&sets(nbs))
        a['SSN_vs_tree']=len(sets(nbs)&sets(tree))
        a['SSN_pair']=[float(np.load('results/ssn/nbs.npz')[m][ix] ) for m in ['NBS','D'] for ix in [tuple(Path('results/ssn/order.txt').read_text().splitlines().index(k) for k in ('VPOD_1195','VPOD_1205'))]]
        print(a['SSN_root'],a['SSN_repro'],a['SSN_vs_tree'],a["SSN_pair"])
    (out/(tag+'_stats.json')).write_text(json.dumps(a,indent=1))
if __name__=='__main__':
    tag=sys.argv[1]
    summarize(Path("ref" if tag=="archive" else "results/esm_comp"),tag)

