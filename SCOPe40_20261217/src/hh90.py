from radius import *
import itertools
import negatives as neg
from multiprocessing import Pool
from Bio import Align
from Bio.Align import substitution_matrices
import re
def main(sp):
 d,s,c,p=init(sp);k=int(pd.read_csv(d.o/'radius.csv').iloc[-1].k)
 h=d.groups(dict(algo='HH',hh=90,cov=.35,graph='cc'));q=json.load(open('results/adaptive.json'))
 a=adapt(setup(h,s),s,k,q)
 base=d.o;out=[]
 for t in [round(d.n*.20),k]:out.append(dict(method='Adaptive-HH90',**d.coverage(a[:t])))
 val=select([(g[x],np.r_[2.,gain[1:]]) for g in clusters(h) for x,gain in [local(s[np.ix_(g,g)],False)]],.26)
 out.append(dict(method='Radius-HH90',**d.coverage(val)))
 pd.DataFrame(out).to_csv(base/'hh90_selection.csv',index=False)
 if sp=='dev':return
 z=pd.read_csv(base/'remote_pairs.csv.gz');z['HH90']=h[z.i]==h[z.j]
 neg.seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',v) for v in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 neg.aligner=Align.PairwiseAligner(mode='global');neg.aligner.substitution_matrix=substitution_matrices.load('BLOSUM62')
 neg.aligner.open_gap_score=-10;neg.aligner.extend_gap_score=-.5
 pairs=[(i,j) for g in clusters(h) for i,j in itertools.combinations(g[d.ok[g]],2) if d.sf[i]!=d.sf[j]]
 with Pool(5) as pool:err=np.array(pool.map(neg.identity,pairs,chunksize=75))
 rows=[]
 for subset,part,fp in [('all',z,len(err)),('<20',z[z.identity<.2],sum(err<.2))]:
  tp=part.HH90.sum();rows.append(dict(subset=subset,total=len(part),tp=tp,fp=fp,precision=tp/(tp+fp),recall=tp/len(part),macro=part.groupby('sf').HH90.mean().mean()))
 pd.DataFrame(rows).to_csv(base/'hh90_low.csv',index=False)
 print('done',sp,flush=True)
if __name__=='__main__':main(sys.argv[1])

