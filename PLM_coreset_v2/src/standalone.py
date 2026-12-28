"""Run a weighted coreset on preclustered PLM/BLAST blocks. No SCOPe labels needed."""
from pathlib import Path
import argparse,json,sys
import numpy as np,pandas as pd
from types import SimpleNamespace
from guard import candidates,select,apply
from engine import params
def inputs(path):
 x=np.load(path);bounds=x['bounds'];sid=x['sid'];p=SimpleNamespace(d=SimpleNamespace(n=len(sid)),n=len(sid),blocks=[])
 o=0;cursor=0;data=x["data"]
 for n in bounds:
  g=np.arange(cursor,cursor+n);cursor+=n
  if n==1:z=None
  else:
   l,r,h=data[:,o:o+n*n].reshape(3,n,n);o+=n*n;z=(l,r,r,h)
  p.blocks.append((g,n,z))
 assert o==x['data'].shape[1] and cursor==p.n
 p.lab=np.repeat(np.arange(len(bounds)),bounds)
 return p,sid
def main():
 x=argparse.ArgumentParser(description=__doc__)
 x.add_argument('blocks');x.add_argument('out');x.add_argument('--k',type=int);x.add_argument('--price',type=float,default=4.97190784204392)
 cfg=x.parse_args();p,sid=inputs(cfg.blocks)
 v=candidates(p,params(power=4,lam=.25,rho=.5),mode='tight',weight=1.,gap=4.)
 if cfg.k is not None:
  if not len(p.blocks)<=cfg.k<=p.n:raise ValueError('budget must be between the group count and number of records')
  w,d=select(p,*v,0.,cfg.k)
 else:
  qs=np.array([1+np.argmin(c+cfg.price*np.arange(1,len(c)+1)) for c in v[0]])
  w,d=apply(p,v[1],qs)
 pd.DataFrame(dict(sid=sid,cluster=p.lab,representative=sid[d],weight=w)).to_csv(cfg.out,sep='\t',index=False)
 print('weighted representatives',sum(w>0),'total weight',sum(w))
if __name__=='__main__':main()

