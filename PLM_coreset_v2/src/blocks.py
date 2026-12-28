from engine import *
p=Pool(sys.argv[1]);o=p.o
ids=np.concatenate([g for g,m,z in p.blocks]);blocks=np.array([m for g,m,z in p.blocks])
data=np.concatenate([np.stack([z[0],z[1],z[-1]]).reshape(3,-1) for g,m,z in p.blocks if m>1],axis=1)
np.savez_compressed(o/'inputs.npz',sid=p.d.sid[ids],bounds=blocks,data=data)

