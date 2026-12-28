from core import *
from Bio import Align
from Bio.Align import substitution_matrices
from multiprocessing import Pool
import re,itertools
def identity(pair):
 i,j=pair
 aln=aligner.align(seq[i],seq[j])[0]
 return aln.counts().identities/aln.shape[1]
if __name__=='__main__':
 d=Data(sys.argv[1])
 seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',s) for s in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 aligner=Align.PairwiseAligner(mode='global')
 aligner.substitution_matrix=substitution_matrices.load('BLOSUM62')
 aligner.open_gap_score=-10;aligner.extend_gap_score=-.5
 t=pd.read_csv(d.o/'clusters.tsv',sep='\t')
 x=pd.read_csv(d.o/'remote_pairs.csv.gz');pos=x[x.identity<.2]
 keys=['MM','HH','HH+PLM','Guard'];neg=set()
 for key in keys:
  for _,g in t[d.ok].groupby(key):
   neg.update((i,j) for i,j in itertools.combinations(g.index,2) if d.sf[i]!=d.sf[j])
 pairs=sorted(neg);print('negatives',len(pairs))
 with Pool(8) as pool: v=np.array(pool.map(identity,pairs,chunksize=160))
 i,j=np.array(pairs).T;rows=[]
 for key in keys:
  z=t[key].values;fp=z[i]==z[j]
  for cond,mask,px in [('all',np.ones(len(v),bool),x),('<20',v<.2,pos)]:
   tp=px[key].sum();err=sum(fp&mask);rows.append(dict(method=key,level=cond,tp=tp,fp=err,precision=tp/(tp+err),recall=tp/len(px)))
 z=pd.DataFrame(rows);z.to_csv(d.o/'low_id.csv',index=False);print(z)

