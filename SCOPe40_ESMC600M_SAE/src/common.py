from core import *
from coreset import clusters
from sklearn.metrics import roc_auc_score,average_precision_score
from scipy.stats import spearmanr,rankdata
from numba import njit
from pathlib import Path
base=Path('sae')
def get(sp):
 d=Data(sp)
 d.out=base/'results'/sp;d.out.mkdir(exist_ok=True)
 ids=pd.Index(pd.read_csv('data/all/labels.tsv',sep='\t',header=None)[1]);ix=ids.get_indexer(d.sid);assert min(ix)>=0
 f=np.load(base/'data/peak.npy',mmap_mode='r')[ix];d.B=(f>0).astype(np.uint8)
 d.idf=np.log((1+d.n)/(1+d.B.sum(0))).astype('f')
 d.peaks=unit(f.astype('f'))
 z=np.load(base/'data/dense.npy',mmap_mode='r')[:,ix]
 d.v=unit(z[0]);d.vc=unit(z[0]-z[0].mean(0));d.last=unit(z[1])
 d.old=pd.read_csv(d.o/'clusters.tsv',sep='\t');assert np.all(d.old.sid==d.sid)
 d.oldc=d.old['HH+PLM'].values
 d.hh=d.old.HH.values
 return d
def pairwise(d,i,j):
 ans=[]
 for l in range(0,len(i),480):
  u=i[l:l+480];v=j[l:l+480]
  x=d.B[u];y=d.B[v];xy=x&y
  ov=xy.sum(1);un=(x|y).sum(1)
  dot=lambda a:(a[u]*a[v]).sum(1)
  ans.append(np.column_stack([ov,ov/un,(xy@d.idf)/((x|y)@d.idf),dot(d.peaks),dot(d.v),dot(d.vc),dot(d.last)]))
 return pd.DataFrame(np.vstack(ans),columns=['common','J','IDF','peak','C27','C27c','C36'])
def evalgrp(y,scores,method):
 return dict(method=method,n=len(y),positive=int(np.sum(y)),auc=roc_auc_score(y,scores),ap=average_precision_score(y,scores),med_pos=np.median(scores[y]),med_neg=np.median(scores[~y]))
def qinterval(df,field,cluster,seed=71):
 a=df.groupby(cluster)[field].agg(['sum','count'])
 rng=np.random.default_rng(seed)
 ix=rng.integers(len(a),size=(3000,len(a)))
 m=a['sum'].values[ix].sum(1)/a['count'].values[ix].sum(1)
 return np.quantile(m,[.025,.975])
def validation(d):
 i=d.B.sum(1);print('QC',d.sp,d.n,len(np.where(d.B.any(0))[0]),np.quantile(i,[0,.05,.5,.95,1]),spearmanr(i,d.len).statistic)
 pd.DataFrame(dict(sid=d.sid,length=d.len,active=i)).to_csv(d.out/'features.csv',index=False)
 pd.DataFrame(dict(feature=np.arange(d.B.shape[1]),freq=d.B.mean(0),idf=d.idf)).to_csv(d.out/'freq.csv',index=False)

