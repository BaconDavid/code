from paper_ids import *
prefix='https://ftp.ebi.ac.uk/pub/databases/pmc/'
def see(s):
 try:
  f=st/('ftp_'+s.replace('/','-'))
  if not f.exists():f.write_bytes(req(prefix+s,24,3500000))
  a=re.findall('href="([^"]+)"',f.read_text(errors='replace'))
  print(s,len(a),a[5:18],a[-3:] if len(a)>18 else '',flush=True)
 except Exception as e:print(s,e,flush=True)
def seeall(paths):
 with cf.ThreadPoolExecutor(4) as t:list(t.map(see,paths))
if __name__=='__main__':seeall(['preprints/','pdf/','article-html/PPR/','rendered_pages/','manuscripts/','article-html/PPR/01/2/7/9/'])
