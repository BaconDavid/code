"""Additional experiment only. Match first cell on either boundary as in the CPU source."""
import numpy as np
from pathlib import Path
import csv
def best(S,opening):
    m,n=S.shape
    d=np.full((m,n,3),-np.inf)
    prev=np.zeros((m,n,3),dtype=np.int8)
    d[:,0,0]=S[:,0]-opening
    d[0,:,0]=S[0,:]-opening
    d[0,0,0]=S[0,0]
    for i in range(1,m):
        for j in range(1,n):
            for k,(r,c) in enumerate(((i-1,j-1),(i-1,j),(i,j-1))):
                a,b,e=d[r,c]
                v=(a,b,e) if k==0 else ((a-opening,b,e-opening) if k==1 else (a-opening,b-opening,e))
                top=max(v)
                d[i,j,k]=top+(S[i,j] if k==0 else 0)
                prev[i,j,k]=v.index(top)
    i,j=m-1,n-1
    k=d[i,j].argmax()
    score=d[i,j,k]
    path=[]
    while i>0 and j>0:
        if k==0:path.append((i,j))
        i,j,k=i-(k!=2),j-(k!=1),prev[i,j,k]
    path.append((i,j))
    runs=int(i+j>0)
    last=(m,n)
    for i,j in path:
        runs+=int(last[0]-i>1)+int(last[1]-j>1)
        last=i,j
    assert abs(sum(S[p] for p in path)-runs*opening-score)<1e-5
    return len(path),m+n-2*len(path),runs,score
with open('opening.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['target','cost_per_run','pairs','gap_chars','runs','score'])
    for name in ['insert','long_insert','random200','random150']:
        S=np.loadtxt('results/'+name+'/SM.csv',delimiter=',')
        for opening in [0,0.02,0.05,0.1,0.2,0.5]:
            row=best(S,opening)
            if not opening:
                P=np.loadtxt('results/'+name+'/path.csv',delimiter=',')
                assert abs((S*P).sum()-row[-1])<1e-4
            w.writerow([name,opening,*row])
            if name=='random200':print(opening,*row)

