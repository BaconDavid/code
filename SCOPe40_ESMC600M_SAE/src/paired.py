from common import *
d=get('test');validation(d)
t=pd.read_csv(d.out/'candidate_pairs.csv.gz')
t=t[t.pid<.2].copy();t['len']=d.len[t.j.values]
def match(t,types,hard=True):
 group=[];rng=np.random.default_rng(440)
 for q,r in t.groupby('i'):
  # Match target lengths within factor 1.25 and identity within .03 relative to remote positive
  x=r[['j','pid','len','type']].values;anchors=np.flatnonzero(x[:,3]==1)
  if not len(anchors):continue
  sel=[]
  for h in types:
   if h==1:sel.append(anchors);continue
   ix=np.flatnonzero(x[:,3]==h)
   if not len(ix):break
   ld=np.abs(np.log(x[anchors,2,None]/x[ix,2]));pdif=np.abs(x[anchors,1,None]-x[ix,1])
   cost=ld/.22314+pdif/.03
   if hard:cost[(ld>np.log(1.25))|(pdif>.03)]=1e6
   if not hard:cost=rng.random(cost.shape)
   best=cost.argmin(1);sel.append(np.where(cost.min(1)<1e6,ix[best],-1))
  if len(sel)!=len(types):continue
  valid=np.flatnonzero((np.array(sel)>=0).all(0))
  if len(valid):
   h=rng.choice(valid)
   for tag,v in zip(types,sel):group.append((q,int(x[v[h],0]),tag,x[v[h],1]))
 z=pd.DataFrame(group,columns=['i','j','type','pid'])
 return z
rows=[];detail=[]
for scheme,types,hard in [('four',[0,1,2,3],True),('sameFold',[1,2],True),('differentFold',[1,3],True),('raw',[0,1,2,3],False)]:
 z=match(t,types,hard);i=z.i.values;j=z.j.values
 if not len(z):continue
 s=pairwise(d,i,j)
 z['len']=d.len[j];z['sf']=d.sfs[i];z['fold']=d.folds[i];z['scheme']=scheme;z['sid1']=d.sid[i];z['sid2']=d.sid[j]
 z=pd.concat([z,s],axis=1);detail.append(z)
 print(scheme,z.groupby('type')[['pid','len','common','J','IDF','peak','C27','C27c','C36']].median().round(4).to_string(),flush=True)
 for tag in [k for k in [2,3] if k in types]:
  sub=z[z.type.isin([1,tag])];labels=sub.type.values==1
  q=z[z.type==1];b=z[z.type==tag];assert np.all(q.i.values==b.i.values)
  basewin=(q.C27.values>b.C27.values).astype(float)
  for key in s.columns:
   v=q[key].values-b[key].values
   x=pd.DataFrame(dict(win=(v>0)+.5*(v==0),fold=q.fold.values))
   x['diff']=x.win-basewin
   lo,hi=qinterval(x,'win','fold');dl,du=qinterval(x,'diff','fold')
   rows.append(dict(scheme=scheme,negative=tag,folds=q.fold.nunique(),sf=q.sf.nunique(),win=x.win.mean(),lo=lo,hi=hi,diff27=x['diff'].mean(),diffLo=dl,diffHi=du,**evalgrp(labels,sub[key].values,key)))
pd.DataFrame(rows).to_csv(d.out/'matched_auc.csv',index=False)
v=pd.concat(detail,ignore_index=True)
v.to_csv(d.out/'matched_pairs.csv.gz',index=False)
v.groupby(['scheme','type'])[['pid','len','common','J','IDF','peak','C27','C27c','C36']].median().to_csv(d.out/'matched_summary.csv')
print('DONE')
