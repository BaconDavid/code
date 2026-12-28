from core import *
from Bio import Align
from Bio.Align import substitution_matrices
from multiprocessing import Pool
import re,itertools
def identity(pair):
 i,j=pair
 aln=aligner.align(seq[i],seq[j])[0]
 cnt=aln.counts()
 return cnt.identities,aln.shape[1]
if __name__=='__main__':
 d=Data(sys.argv[1]);d.seq()
 seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',s) for s in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 aligner=Align.PairwiseAligner(mode='global')
 aligner.substitution_matrix=substitution_matrices.load('BLOSUM62')
 aligner.open_gap_score=-10;aligner.extend_gap_score=-.5
 ix=np.flatnonzero(d.ok);z=ix[np.argsort(d.sf[ix])]
 blocks=np.split(z,np.where(np.diff(d.sf[z])!=0)[0]+1)
 pairs=[(i,j) for g in blocks for i,j in itertools.combinations(g,2) if d.fam[i]!=d.fam[j]]
 assert len(pairs)==sum(d.denom)
 print('checking',len(pairs),identity(pairs[0]),flush=True)
 with Pool(10) as pool: v=np.array(pool.map(identity,pairs,chunksize=160))
 i,j=np.array(pairs).T
 clusters=pd.read_csv(d.o/'clusters.tsv',sep='\t')
 assert np.all(clusters.sid==d.sid)
 single=np.bincount(d.micro)[d.micro]==1
 blast=mat(d.bi,d.bj,d.pid,d.n);blast=blast.maximum(blast.T)
 df=pd.DataFrame(dict(i=i,j=j,sf=d.sfs[i],matching=v[:,0],aligned=v[:,1],identity=v[:,0]/v[:,1],blastHit=(blast[i,j].A1>0),hasSingle=single[i]|single[j]))
 for k in ['MM','HH','PLM','HH+PLM','Guard']:
  c=clusters[k].values;df[k]=c[i]==c[j]
 df.to_csv(d.o/'remote_pairs.csv.gz',index=False)
 rows=[]
 for label,keep in [('all',df.i>=0),('id<20',df.identity<.2),('20<=id<30',(df.identity>=.2)&(df.identity<.3)),('id>=30',df.identity>=.3),('noBLAST',~df.blastHit),('oneOrMoreSingle',df.hasSingle),('multiOnly',~df.hasSingle)]:
  part=df[keep]
  for k in ['MM','HH','PLM','HH+PLM','Guard']:
   r=part.groupby('sf')[k].mean()
   rows.append(dict(subset=label,algo=k,n=len(part),hit=part[k].sum(),recall=part[k].mean(),sfs=len(r),macroR=r.mean()))
 c=pd.DataFrame(rows);c.to_csv(d.o/'remote.csv',index=False);print(c[c.algo.isin(['HH','HH+PLM','Guard'])].round(4).to_string(index=False))

