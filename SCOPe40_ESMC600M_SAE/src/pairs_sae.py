from core import *
from Bio import Align
from Bio.Align import substitution_matrices
from multiprocessing import Pool
import re
def identity(pair):
 i,j=pair
 a=al.align(seq[i],seq[j])[0]
 return a.counts().identities,a.shape[1]
def work(sp):
 global seq,al
 d=Data(sp);o=Path('sae/results')/sp;o.mkdir(exist_ok=True)
 seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',s) for s in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 al=Align.PairwiseAligner(mode='global')
 al.substitution_matrix=substitution_matrices.load('BLOSUM62');al.open_gap_score=-10;al.extend_gap_score=-.5
 # Same anchors for all four alternatives. Require a known partner of every class.
 rng=np.random.default_rng(62177);records=[]
 folds=np.unique(d.folds,return_inverse=True)[1].ravel()
 for i in np.where(d.ok&(d.fc[d.fam]>=2)&(d.fsf>=2))[0]:
  a=(d.fam==d.fam[i]);a[i]=False
  b=d.ok&(d.sf==d.sf[i])&(d.fam!=d.fam[i])
  c=d.ok&(d.sf!=d.sf[i])&(folds==folds[i])
  e=d.ok&(folds!=folds[i])
  if not c.any():continue
  for typ,x in enumerate([a,b,c,e]):
   candidates=np.flatnonzero(x)
   # sample partners, then match target length in the analysis step
   for j in rng.choice(candidates,size=min(len(candidates),20 if typ<2 else 28),replace=False):
    records.append((int(i),int(j),typ))
 df=pd.DataFrame(records,columns=['i','j','type'])
 ij=sorted(set((min(i,j),max(i,j)) for i,j,t in records))
 print(sp,'anchors',df.i.nunique(),'candidates',len(records),'unique',len(ij),flush=True)
 with Pool(10) as pool:results=pool.map(identity,ij,chunksize=72)
 scores={q:n/L for q,(n,L) in zip(ij,results)}
 df['pid']=[scores[min(i,j),max(i,j)] for i,j,t in records]
 df.to_csv(o/'candidate_pairs.csv.gz',index=False)
 print(sp,df.groupby('type').pid.describe(),flush=True)
if __name__=='__main__':work(sys.argv[1])

