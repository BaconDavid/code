from pathlib import Path
import sys,numpy as np,torch,time,esm
torch.set_num_threads(2)
t0=time.time()
model,ab=esm.pretrained.load_model_and_alphabet_local(str(Path.home()/'.cache/torch/hub/checkpoints/esm2_t33_650M_UR50D.pt'))
model=model.eval().half().cuda()
print('model',torch.__version__,torch.cuda.get_device_name(),time.time()-t0,flush=True)
collate=ab.get_batch_converter()
seqs=Path('data/all/seq.fa').read_text().splitlines()[1::2]
rows=sorted([(i,s[j:j+1000]) for i,s in enumerate(seqs) for j in range(0,len(s),1000)],key=lambda z:len(z[1]))
out=np.zeros((3,len(seqs),1280),np.float32)
layers=[15,26,33]
i=0;st=0
with torch.inference_mode():
 while i<len(rows):
  j=i+1
  while j<len(rows) and j-i<96 and (len(rows[j][1])+2)*(j-i+1)<=5400:j+=1
  _,_,x=collate(rows[i:j])
  y=model(x.cuda(),repr_layers=layers)['representations']
  mask=(torch.arange(x.shape[1],device='cuda')[None,:]<torch.tensor([len(s)+1 for _,s in rows[i:j]],device='cuda')[:,None])
  mask[:,0]=False
  v=torch.stack([(y[l].float()*mask[:,:,None]).sum(1) for l in layers]).cpu().numpy()
  for k,(idx,s) in enumerate(rows[i:j]):out[:,idx]+=v[:,k]
  del y
  i=j
  if i>=st+500 or i==len(rows): print(i,len(rows),round(time.time()-t0,1),flush=True);st=i
out/=np.array([len(s) for s in seqs])[None,:,None]
assert np.isfinite(out).all()
np.save('data/all/esm.npy',out)
lut={z.split()[1]:i for i,z in enumerate(Path('data/all/labels.tsv').read_text().splitlines())}
for part in ['dev','test']:
 idx=[lut[z.split()[1]] for z in Path('data/'+part+'/labels.tsv').read_text().splitlines()]
 np.save('data/'+part+'/esm.npy',out[:,idx])
print('DONE',time.time()-t0)
