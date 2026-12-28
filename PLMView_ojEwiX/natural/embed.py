from pathlib import Path
import esm,torch,json
seqs={p.stem:''.join(p.read_text().splitlines()[1:]) for p in sorted(Path('.').glob('*.fasta'))}
print([(k,len(v)) for k,v in seqs.items()])
assert len(seqs)>=2 and all(50<len(v)<500 and set(v)<=set('ACDEFGHIKLMNPQRSTVWY') for v in seqs.values())
Path('seqs.json').write_text(json.dumps(seqs,indent=2))
path=Path.home()/'.cache/torch/hub/checkpoints/esm2_t36_3B_UR50D.pt'
model,abc=esm.pretrained.load_model_and_alphabet_local(str(path))
model=model.eval().cuda()
with torch.inference_mode():
    for name,s in seqs.items():
        toks=abc.get_batch_converter()([(name,s)])[2].cuda()
        emb=model(toks,repr_layers=[36])['representations'][36][0,1:-1].float().cpu().contiguous()
        assert emb.shape==(len(s),2560)
        print(name,emb.shape,emb.norm(dim=-1).mean().item())
        torch.save(emb,name+'.pt')
