from pathlib import Path
import json,numpy as np,torch,time,os,hashlib,sys
from safetensors.torch import load_file
from esm.models.esmc import ESMC
from esm.pretrained import get_esmc_model_tokenizers
from importlib.metadata import version
out=Path('sae/data');out.mkdir(exist_ok=True)
start=time.monotonic()
def log(*v):print(round(time.monotonic()-start,1),*v,flush=True)
def check(f,sha):
 h=hashlib.sha256()
 with open(f,'rb') as g:
  for x in iter(lambda:g.read(2**22),b''): h.update(x)
 assert h.hexdigest()==sha;log('verified',str(f),sha)
torch.set_num_threads(3)
device='cuda:0';log(torch.cuda.get_device_name(),torch.__version__,version('esm'))
pre=Path.home()/'.cache/huggingface/hub/models--EvolutionaryScale--esmc-600m-2024-12/snapshots/7b9acd43a0736e7d5027ac3eb8a011783ecc4590/data/weights/esmc_600m_2024_12_v0.pth'
sae=Path('sae/weights/layer_27.safetensors')
check(sae,'5e93c230aa200876cb300377c8e22a141a7e2e316c6a3b962b2a78c4518535db')
W=load_file(str(sae));log('sae shapes',{k:tuple(v.shape) for k,v in W.items()})
E=W['W_enc'].to(device);b=W['b_dec'].to(device);assert E.shape==(1152,16384)
check(pre,'8ef856e1a237ee3f995442df997a962e70057faadecf38fc0c8561bd3c2f4324')
model=ESMC(d_model=1152,n_heads=18,n_layers=36,tokenizer=get_esmc_model_tokenizers())
model.load_state_dict(torch.load(pre,map_location='cpu',weights_only=True));model.eval().to(device)
seq=Path('data/all/seq.fa').read_text().splitlines()[1::2];n=len(seq);length=np.array(list(map(len,seq)))
idx=np.argsort(length,kind='stable');log('domains',n,'residues',sum(length),'max',max(length))
def forward(ids,amp=True,verify=False):
 s=[seq[i] for i in ids];L=np.array([len(a) for a in s])
 t=model._tokenize(s);pad=t==model.tokenizer.pad_token_id
 assert np.array_equal((~pad).sum(1).cpu().numpy(),L+2)
 ok=~pad;ok[:,0]=False;ok[torch.arange(len(ids),device=device),torch.tensor(L+1,device=device)]=False
 with torch.autocast('cuda',dtype=torch.float16,enabled=amp):
  h=model.embed(t)
  for j,blk in enumerate(model.transformer.blocks,1):
   h=blk(h,pad,None,None,torch.ones_like(t))
   if j==27:target=h.clone()
  last=model.transformer.norm(h)
  if verify:
   z,_,hs=model.transformer(model.embed(t),sequence_id=pad)
   torch.testing.assert_close(hs[26],target);torch.testing.assert_close(z,last)
 X=target[ok].float()
 assert torch.isfinite(X).all() and torch.isfinite(last).all()
 V=X-X.mean(-1,keepdim=True);V=V/(V.std(-1,keepdim=True)+1e-5)
 y=torch.relu((V-b)@E);w,k=y.topk(64,dim=-1)
 if verify:
  rec=w.new_zeros((len(w),16384)).scatter_(1,k,w)@W['W_dec'].to(device)+b
  log('SAE test residual',float((rec-V).square().mean()),'avg active',float((w>0).sum(1).float().mean()))
  assert torch.isfinite(rec).all()
 a=ok.float().unsqueeze(-1);lens=a.sum(1)
 return [(u.float()*a).sum(1)/lens for u in (target,last)],k,w
arr=np.zeros((2,n,1152),np.float32);peak=np.zeros((n,16384),np.float16)
with torch.inference_mode():
 a=idx[np.linspace(100,n-100,6,dtype=int)]
 (hf,kf,wf)=forward(a,False,True);(ht,kt,wt)=forward(a,True)
 test=float(((kf[:,:,None]==kt[:,None,:]).any(2)).float().mean())
 log('fp32 vs autocast token overlap',test,'cosine',torch.nn.functional.cosine_similarity(hf[0],ht[0]).cpu().tolist())
 amp=test>=.97
 log('using AMP',amp)
 i=0;step=0
 while i<n:
  j=i+1
  while j<n and j-i<100 and (j-i+1)*(length[idx[j]]+2)<=4800 and (j-i+1)*(length[idx[j]]+2)**2<4800000:j+=1
  ids=idx[i:j]
  h,k,w=forward(ids,amp)
  arr[:,ids]=torch.stack(h).cpu().numpy()
  ix=torch.as_tensor(np.repeat(np.arange(len(ids)),length[ids]),device=device)
  q=w.new_zeros((len(ids),16384))
  q.reshape(-1).scatter_reduce_(0,(ix[:,None]*16384+k).reshape(-1),w.reshape(-1),reduce='amax')
  peak[ids]=q.half().cpu().numpy()
  if step==0 or step%40==0 or j==n:log('finished',j,'of',n,'len',length[ids[-1]],'active',round(float((q>0).sum(1).float().mean()),1))
  i=j;step+=1
assert np.isfinite(peak).all() and np.isfinite(arr).all() and np.all((peak>0).sum(1)>0)
np.save(out/'dense.npy',arr);np.save(out/'peak.npy',peak)
log('DONE',arr.shape,peak.shape,'features present',int((peak>0).any(0).sum()),'peak',float(peak.max()))

