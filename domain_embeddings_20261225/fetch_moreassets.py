from save_archive import *
def dl(i):
 p=st/f'tedextra{i}.zip'
 try:
  r=subprocess.run(['curl','--fail','--silent','--show-error','--connect-timeout','20','--max-time','190','--output',str(p),'https://www.ebi.ac.uk/europepmc/webservices/rest/PPR1279196/supplementaryFiles'+(['','?includeInlineImage=true'][i%2])],capture_output=True,timeout=200)
  print(i,r.returncode,r.stderr[:85],flush=True)
  if p.exists():readit(p)
 except Exception as e:print(e,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as t:list(t.map(dl,[2,3]))
