from finalrun import *
# Additional matched-control diagnostic: equal price per extra slot, same solver.
# Do not reselect parameters. Report both coverage and masked reconstruction under a common evaluation weighting.
def run(sp):
 p=Pool(sp,True);o=p.o;d=p.d
 z=np.load(o/'probe2.npz');arr={}
 for k in ['Protected','FL','NoBranch','NoBackup','HybridFF','MMD']:
  w=z[k];arr[k]=makeweights(p,np.flatnonzero(w))[0]
 # Held-out external biological test on all labelled support queries across the WHOLE split, no cluster restrictions.
 known=pd.read_csv(d.o/'remote_pairs.csv.gz')
 i=known.i.values;j=known.j.values
 q=np.flatnonzero(z['Protected_dest']<0)
 assert len(q)==p.Q
 b=(known.identity<.2).values
 rows=[]
 for subtype,mask in [('lt20',b),('lt20_noBLAST',b&~known.blastHit.values)]:
  adj=csr_matrix((np.ones(mask.sum()),(i[mask],j[mask])),shape=(d.n,d.n))
  M=(adj+adj.T)[q].tocsr();M=M[:,z['Protected_dest']>=0];m=np.asarray(M.sum(axis=1)).ravel();ix=m>0
  allw={k:z[k] for k in ['Protected','FL','NoBranch','NoBackup','HybridFF','MMD','OnlyID'] if k in z.files}
  allw['nearest']=arr['Protected']
  for k,w in allw.items():
   assert np.all(w[q]==0)
   x=w[z['Protected_dest']>=0];r=M@x;h=M@(x>0).astype(float)
   top=M.multiply(x[None,:]).max(axis=1).toarray().ravel()
   y=(np.abs(r-m)/(m+1))
   t=(np.abs(r-top-m+1)/m.clip(min=1))
   l=m>=2
   rows.append(dict(source=subtype,method=k,n=ix.sum(),n2=l.sum(),sf=len(set(d.sf[q[ix]])),recall=(h[ix]>0).mean(),backup=(h[l]>=2).mean(),error=y[ix].mean(),delete=t[ix].mean()))
 df=pd.DataFrame(rows);df.to_csv(o/'external_labels.csv',index=False)
 print(df.round(4).to_string(index=False))
if __name__=='__main__':run(sys.argv[1])

