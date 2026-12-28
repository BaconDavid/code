from get_full import *
def curlsrc(url,timeout=30,cap=64000000):
 if not url.startswith('https://'):raise ValueError
 r=subprocess.run(['curl','--silent','--show-error','--fail','--max-time','48','--connect-timeout','24','--location','--max-filesize',str(cap),'--proto','=https',url],capture_output=True,timeout=55)
 if r.returncode:raise ValueError(r.stderr.strip()[:135])
 return r.stdout
import get_full
get_full.req=curlsrc
def alt(i,arr):
 do(i,arr)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(lambda a:alt(*a),[(17,['https://seq2fun.dcmb.med.umich.edu/papers/2020_18.pdf','https://zhanggroup.org/papers/2020_18.pdf']),(4,['https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf','https://academic.oup.com/bioinformatics/advance-article-pdf/doi/10.1093/bioinformatics/btag948/75124831/btag948.pdf']),(32,['https://academic.oup.com/nar/advance-article-pdf/doi/10.1093/nar/gkag1208/73491379/gkag1208.pdf'])]))
