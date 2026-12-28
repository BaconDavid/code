import torch,esm,random,json
from pathlib import Path
rng=random.Random(42)
def seq(n):
    return ''.join(rng.choices("ACDEFGHIKLMNPQRSTVWY",k=n))
a='ACDEFGHI'
x=seq(150)
samples={'short':a, 'insert':'ACDWWWEFGHI','shift':'ACDEHIFG','other':'KLMNPQRS',
         'long':x,'long_insert':x[:75]+seq(50)+x[75:], 'random150':seq(150),'random200':seq(200)}
samples.update({f'trial{k}':seq(150) for k in range(1,10)})
Path('seqs.json').write_text(json.dumps(samples,indent=2))
path=Path.home()/'.cache/torch/hub/checkpoints/esm2_t36_3B_UR50D.pt'
print(esm.__file__,path.stat().st_size, flush=True)
model,abc=esm.pretrained.load_model_and_alphabet_local(str(path))
model=model.eval().cuda()
print("loaded",flush=True)
with torch.inference_mode():
    for name,s in samples.items():
        toks=abc.get_batch_converter()([(name,s)])[2].cuda()
        emb=model(toks,repr_layers=[36])["representations"][36][0,1:-1].float().cpu().contiguous()
        assert emb.shape==(len(s),2560)
        print(name,emb.shape,emb.norm(dim=-1).mean().item(),flush=True)
        torch.save(emb,name+'.pt')

