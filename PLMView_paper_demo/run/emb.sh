set -eu
python -u - <<'PY'
import torch,esm,os,json,time,sys
from Bio import SeqIO
from pathlib import Path
st=time.time()
seq={r.id:str(r.seq) for r in SeqIO.parse("ref/vpod.fasta","fasta")}
anc={r.id:str(r.seq) for r in SeqIO.parse("ref/vpod_anchors.fasta","fasta")}
print("N K lengths",len(seq),len(anc),min(map(len,seq.values())),max(map(len,seq.values())),sum(map(len,seq.values())),sum(map(len,anc.values())))
assert all(seq[k]==s for k,s in anc.items())
print("ESM available memory",torch.cuda.mem_get_info())
if torch.cuda.mem_get_info()[0] < 16*1024**3: raise RuntimeError('insufficient GPU space')
path=Path.home()/'.cache/torch/hub/checkpoints/esm2_t36_3B_UR50D.pt'
model,abc=esm.pretrained.load_model_and_alphabet_local(str(path))
model=model.eval().cuda()
print('loaded',time.time()-st)
def run(items):
 converter=abc.get_batch_converter()
 for n in range(0,len(items),4):
  batch=items[n:n+4]
  missing=[(k,s) for k,s in batch if not Path('embed',k+'.pt').exists()]
  if not missing:continue
  tokens=converter(missing)[2].cuda()
  rep=model(tokens,repr_layers=[36])['representations'][36]
  if not n: print('first',[(p[0],len(p[1])) for p in missing],'tokens',list(tokens.shape),'output',list(rep.shape))
  for i,(k,s) in enumerate(missing):
   x=rep[i,1:len(s)+1].float().cpu().contiguous()
   assert x.shape==(len(s),2560) and torch.isfinite(x).all()
   torch.save(x,'embed/'+k+'.pt')
  if not n%40: print(n,time.time()-st)
with torch.inference_mode():
 run(sorted(seq.items(),key=lambda k:len(k[1])))
for k in anc:
 p=Path('anchors',k+'.pt')
 if not p.exists():p.symlink_to('../embed/'+p.name)
print('done',len(list(Path('embed').glob('*.pt'))),len(list(Path('anchors').glob('*.pt'))),time.time()-st)
PY
