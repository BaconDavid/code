set -eu
cd results
mkdir -p ssn
makeblastdb -in ../ref/vpod.fasta -dbtype prot -out ssn/vpod.db >ssn/db.log
blastp -query ../ref/vpod.fasta -db ssn/vpod.db -outfmt "6 qseqid sseqid bitscore qlen slen length evalue" -evalue 1000 -max_target_seqs 1000000 -num_threads 4 -out ssn/vpod.blast.tsv
python - <<'PY'
import numpy as np
from Bio import SeqIO
from scipy.cluster.hierarchy import linkage,to_tree
from scipy.spatial.distance import squareform
from pathlib import Path
names=[r.id for r in SeqIO.parse('../ref/vpod.fasta','fasta')]
ix={x:i for i,x in enumerate(names)}
B=np.zeros((len(ix),len(ix)))
for line in open('ssn/vpod.blast.tsv'):
    q,t,b,ql,tl,L,e=line.split()
    i,j=ix[q],ix[t];B[i,j]=max(B[i,j],float(b)/float(ql))
assert np.all(B.diagonal()>0)
D=np.clip(1-np.maximum(B,B.T)/np.sqrt(np.outer(B.diagonal(),B.diagonal())),0,1)
np.fill_diagonal(D,0)
Z=linkage(squareform(D),method="average")
print('SSN',B.shape,'nonzero',(B>0).sum(),'finite',np.isfinite(D).all(), 'distance min incl diag, max',D.min(),D.max())
def nw(t,y):
    r=names[t.id] if t.is_leaf() else '('+nw(t.left,t.dist)+','+nw(t.right,t.dist)+')'
    return r+':'+str(y-t.dist)
tree=to_tree(Z)
print(tree.left.count,tree.right.count)
Path('ssn/average.nhx').write_text(nw(tree,tree.dist)+';')
Path('ssn/order.txt').write_text('\n'.join(names))
np.savez_compressed('ssn/nbs.npz',NBS=B,D=D,Z=Z)
PY
