from archive_check import ZipFile, ARCHIVE, TOP, NBS, PLM, TREES, parse_tree
from pathlib import Path
import csv, json, math, sys
from collections import Counter
base=Path(__file__).resolve().parent
out=base/'run/results'
get=lambda f:json.loads((out/f).read_text())
P=get('pair.json')
M=get('pairmap.json')
D=get('msa/profile.json')
Z=get('ablation.json')
I=json.loads((base/'I277_lesson.json').read_text())
def put(path,fields,rows):
    with open(out/path,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)
def rf(x):
    return float('%.9g'%float(x))
def calc():
    with ZipFile(ARCHIVE) as z:
        lines=z.read(TOP+'iTOL_annotation/GeneFam.txt').decode().splitlines()
        names=dict(zip(lines[6].split()[1:],lines[7].split()[1:]))
        labels={i:names[c] for i,c in [ln.split() for ln in lines[9:] if ln.strip()]}
        trees={name:parse_tree(z.read(TREES+p).decode()) for name,p in [('published',PLM),('ssn_reference',NBS)]}
    trees.update({name:parse_tree((out/f).read_text()) for name,f in [('archive','archive_tree/tree.nhx'),('esm','esm_tree/tree.nhx'),('ssn','ssn/average.nhx')]})
    cohorts=[]
    for name,(root,nodes,_,cl) in trees.items():
        assert len(root.leaves)==364 and len(cl)==362
        for lab in sorted(set(labels[k] for k in root.leaves)):
            group=frozenset(k for k in root.leaves if labels[k]==lab)
            n=max((t for t in nodes if t.leaves<=group),key=lambda t:len(t.leaves))
            cohorts.append([name,lab,len(group),*[len(ch.leaves & group) for ch in root.children],len(n.leaves),int(group in cl),n.name])
        print(name,[len(ch.leaves) for ch in root.children],len(cl & trees['published'][3]),len(cl & trees['ssn_reference'][3]))
    assert trees['ssn'][3]==trees['ssn_reference'][3]
    assert trees['archive'][0].children[0].leaves==trees['published'][0].children[0].leaves
    put('families.csv',['tree','label','n','root_left','root_right','largest_pure_branch','all_form_one_subtree','branch_id'],cohorts)
    put('family_by_id.csv',['protein','gene_family','author_root','archive_root','esm_root','ssn_root'],([k,labels[k]]+['L' if k in trees[name][0].children[0].leaves else 'R' for name in ('published','archive','esm','ssn')] for k in sorted(trees['published'][0].leaves)))
    assert abs(D['qsum']-D['qu'])<1e-6 and D['maxerr']<1e-6
    pair={p['j']:p for p in P['pairs']}
    lookup={b+1:c for b,c in enumerate([t for t,u in enumerate(D['Q']) if u!='-'])}
    assert len(lookup)==365 and lookup[205]==308
    rows=[]
    line=[]
    for j,c in lookup.items():
        p=pair.get(j,{})
        i=p.get('i',0)
        if i:
            assert M['aa'][i-1]==p['aa'] and M['bb'][j-1]==p['bb']
            assert abs(p['m']*(p['r']+p['c'])-p['val'])<2e-6
            assert abs(p['m']-sum(t[i-1] for t in M['kernelMean'])*364/3)<2e-6
        assert D['Q'][c]==M['bb'][j-1]
        data=[j,M['bb'][j-1],i or None,p.get('aa','-')]+[t[i-1] if i else None for t in M['kernelMean']]+[p.get(k) for k in ['m','r','c','val']]+[p.get(k,0.) for k in ['fr','fc','h']]+[c+1,D['qh'][c],D['FC'][c]]
        rows.append(data)
        line.append([rf(x) if isinstance(x,float) else x for x in data])
    put('trace_1195.csv',['B_position','B_residue','A_position','A_residue','mean_k1','mean_k5','mean_k9','m_A','RBF','CS','SM','f_RBF','f_CS','h_from_anchor_1205','MSA_column','h_from_all_anchors','FC'],rows)
    assert abs(sum(x[13] for x in rows)-P['hsum'])<1e-7
    assert all(abs(sum(x[11+t] for x in rows)-P['sums'][t])<2e-6 for t in [0,1])
    # profiles, indexed by their own MSA
    def prof(n,arr):
        return [[rf(x[t]) if isinstance(x[t],float) else x[t] for x in arr] for t in range(n)]
    q,a=map(I['ids'].index,['VPOD_1195','VPOD_1205'])
    cols=[prof(630,[D[x] for x in ['L','R','LG','RG','FC','Q','A','qh','ah']]),prof(388,[I['left_mean'],I['right_mean'],I['left_gaps'],I['right_gaps'],I['fc'],I['alignment'][q],I['alignment'][a],I['h'][q],I['h'][a]])]
    assert cols[1][29][4]==-1 and cols[1][368][5:7]==['S','S']
    put('I277_columns.csv',['j','left','right','gap_left','gap_right','fc','B','A','h_B','h_A'],([i+1]+c for i,c in enumerate(cols[1])))
    sets=[]
    for tag in ['esm','archive']:
        d=get(tag+'_stats.json')
        i=d['rows'].index('VPOD_1195')
        data=list(csv.DictReader((out/(tag+'_VPOD_1195.csv')).open()))
        assert abs(sum(float(x['M*v2/sigma2']) for x in data)-d['test'])<1e-6
        print(tag,d['path'][0],d['offset'],d['weights'],d['cd'][42:44],d['rd'][i])
        put(tag+'_path.csv',['node','size','threshold','sigma2','query_u','side','left','right'],([m[k] for k in ('node','size','threshold','s2','test','testside','left','right')] for m in d['path']))
        entries=[]
        for opt in Z[tag][:5]:
            u=opt['u']
            assert len(u)==364
            entries.append([opt['left'],opt['right'],opt['diff'],rf(opt['sigma']),rf(opt['th']),[rf(x) for x in u],i])
        sets.append(entries)
    return dict(p=line,c=cols,s=sets)
if __name__=='__main__':
    visual=calc()
    if len(sys.argv)>1:
        folder=Path(sys.argv[1])
        text=folder.read_text()
        assert 'VPOD_PAYLOAD' in text
        folder.write_text(text.replace('VPOD_PAYLOAD',json.dumps(visual,ensure_ascii=False,separators=(',',':'))))
        print('bytes',folder.stat().st_size)
