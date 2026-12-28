import urllib.request,concurrent.futures as cf,json,pathlib,hashlib
files={
'milmodels':'omics-ai/enzyme-mil/main/code/models.py',
'milprocess':'omics-ai/enzyme-mil/main/code/process.py',
'milinfer':'omics-ai/enzyme-mil/main/code/infer.py',
'milex':'omics-ai/enzyme-mil/main/example/example.npz',
'ds':'mgtools/DCTdomain/main/src/make_db.py',
'dr':'mgtools/DCTdomain/main/README.md',
'df':'mgtools/DCTdomain/main/src/fingerprint.py',
'ted':'psipred/tedlm/main/util.py',
'tedembe':'psipred/tedlm/main/scripts/run_embeddings.py',
'zps':'moses-lab/zero-shot-protein-segmentation/main/README.md',
'psalm':'Protein-Sequence-Annotation/PSALM/main/README.md',
'palm':'WGLab/PALM/main/README.md',
'cat':'Mouret-Orfeu/CATHe2/main/README.md',
'protoc':'gabriellecohn/ProtoCol/main/README.md',
'dpc':'dmmiller597/contrasted/main/README.md',
'dsmod':'mgtools/DCTdomain/main/src/database.py'}
def getter(kv):
 k,u=kv
 try:
  url='https://raw.githubusercontent.com/'+u
  r=urllib.request.urlopen(url,timeout=29);b=r.read()
  p=pathlib.Path('search')/(k+'.src')
  p.write_bytes(b)
  print(k,len(b),flush=True)
 except Exception as e:print(k,e,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as p:list(p.map(getter, files.items()))

