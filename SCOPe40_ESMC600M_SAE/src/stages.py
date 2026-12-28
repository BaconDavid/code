from common import *
from multiprocessing import Pool
from Bio import Align
from Bio.Align import substitution_matrices
import re
def ident(pair):
 i,j=pair;z=al.align(seq[i],seq[j])[0];return z.counts().identities/z.shape[1]
def low(d,groups):
 global al,seq
 seq=[re.sub('[^ARNDCQEGHILKMFPSTWYVBZX]','X',s) for s in (d.p/'seq.fa').read_text().splitlines()[1::2]]
 al=Align.PairwiseAligner(mode='global');al.substitution_matrix=substitution_matrices.load('BLOSUM62')
 al.open_gap_score=-10;al.extend_gap_score=-.5
 labels=['HH95','HH90','prior_ESM2','center27','J','peak','IDF','profcos']
 zz=set();n=d.n
 for key in labels:
  c=groups[key].values
  for g in clusters(c):
   v=g[d.ok[g]]
   if len(v)<2:continue
   a,b=np.triu_indices(len(v),1);a=v[a];b=v[b];x=d.sf[a]!=d.sf[b];zz.update((a[x]*n+b[x]).tolist())
 ix=np.array(sorted(zz),int);i=ix//n;j=ix%n
 print('low negatives',len(i),flush=True)
 with Pool(8) as pool:v=np.array(pool.map(ident,zip(i,j),chunksize=110))
 pd.DataFrame(dict(i=i,j=j,pid=v)).to_csv(d.out/'negative_pairs.csv.gz',index=False)
 z=pd.read_csv(d.o/'remote_pairs.csv.gz');z=z[z.identity<.2];a=z.i.values;b=z.j.values
 rows=[]
 for key in labels:
  c=groups[key].values;hit=c[a]==c[b];fp=sum((c[i]==c[j])&(v<.2));tp=sum(hit);prec=tp/(tp+fp);rec=tp/len(hit)
  rows.append(dict(method=key,total=len(hit),tp=tp,fp=fp,prec=prec,recall=rec,macro=pd.Series(hit).groupby(d.sf[a]).mean().mean(),F1=2*prec*rec/(prec+rec)))
 pd.DataFrame(rows).to_csv(d.out/'low.csv',index=False);print(pd.DataFrame(rows).round(4).to_string(index=False))
def stages(d,g):
 # Boolean bitsets, no pair sampling.
 sizes=d.B.sum(1).astype(np.int64);B=np.packbits(d.B,axis=1);table=np.array([x.bit_count() for x in range(256)],np.uint8)
 def J(i,j):
  o=np.concatenate([table[B[a]&B[b]].sum(1) for a,b in zip(np.array_split(i,1+len(i)//3000),np.array_split(j,1+len(j)//3000))])
  return o/(sizes[i]+sizes[j]-o)
 rows=[];ex=[]
 for name,prev in [('MM',None),('HH95','MM'),('prior_ESM2','HH95'),('center27','HH95'),('peak','HH95')]:
  c=g[name].values
  data=[];a=[];b=[]
  for cid,v in enumerate(clusters(c)):
   if len(v)<2:continue
   t=d.B[v].mean(0);u=(t>0).sum()
   data.append((name,cid,len(v),len(set(d.sf[v])),int(sum(t>=.8)),int(sum(t>=.5)),int(sum(t==1)),u,np.mean(sizes[v])))
   i,j=np.triu_indices(len(v),1);a.extend(v[i]);b.extend(v[j])
  ex.extend(data);a=np.asarray(a);b=np.asarray(b);x=J(a,b)
  diff=(g[prev].values[a]!=g[prev].values[b]) if prev else np.ones(len(a),bool)
  correct=d.sf[a]==d.sf[b]
  for k,mask in [('all',np.ones(len(x),bool)),('new',diff),('new_correct',diff&correct),('new_wrong',diff&~correct)]:
   if mask.any():
    col=x[mask];rows.append(dict(stage=name,kind=k,n=len(col),median=np.median(col),mean=col.mean(),p25=np.quantile(col,.25),p75=np.quantile(col,.75),macroMean=pd.Series(col).groupby(c[a[mask]]).mean().mean(),clusters=len(np.unique(c[a[mask]]))))
 t=pd.DataFrame(ex,columns=['stage','cluster','n','sf','core80','core50','unanimous','union','meanActive']);t.to_csv(d.out/'within.csv',index=False)
 # independent ESMC features on previous ESM2 merged pairs
 e=pd.read_csv(d.out/'candidate_edges.csv.gz')
 e=e[e.bothPure];out=[]
 for name,x in [('pooled',e),('weak40',e[e.hh>=40]),('both_multi',e[(e.size1>1)&(e.size2>1)])]:
  for (join,hit),z in x.groupby(['old2','sameSF']):
   out.append(dict(subset=name,priorJoined=join,sameSF=hit,n=len(z),hh=z.hh.median(),J=z.J.median(),IDF=z.IDF.median(),coreJ=z.coreJ.median(),peak=z.peak.median()))
 pd.DataFrame(out).to_csv(d.out/'prior_groups.csv',index=False)
 t=pd.DataFrame(rows);t.to_csv(d.out/'stage_pairs.csv',index=False);print(t.round(4).to_string(index=False),flush=True)
if __name__=='__main__':
 d=get(sys.argv[1]);g=pd.read_csv(d.out/'groups.tsv',sep='\t');stages(d,g)
 if d.sp!='dev':low(d,g)
 print('DONE',d.sp)

