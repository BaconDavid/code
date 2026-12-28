from paper_ids import *
import sys,unicodedata,difflib
s3='https://pmc-oa-opendata.s3.amazonaws.com/'
special={
 3:['https://journals.plos.org/ploscompbiol/article/file?id=10.1371/journal.pcbi.1012929&type=printable'],
 6:['https://mdpi-res.com/d_attachment/biology/biology-15-02136/article_deploy/biology-15-02136.pdf','https://www.mdpi.com/2079-7737/15/22/2136/pdf'],
 7:[papers[7][8]+'.full.pdf','https://www.biorxiv.org/content/10.64898/2026.08.28.747864v1.full.pdf'],
 12:['https://journals.plos.org/ploscompbiol/article/file?id=10.1371/journal.pcbi.1014969&type=printable'],
 13:[papers[13][8]+'.full.pdf'],
 16:['https://www.biorxiv.org/content/10.1101/2025.10.28.685005v1.full.pdf'],
 22:['https://mdpi-res.com/d_attachment/algorithms/algorithms-14-00028/article_deploy/algorithms-14-00028.pdf','https://www.mdpi.com/1999-4893/14/1/28/pdf'],
}
def candidates(i,pm):
 if pm:
  pm=pm.split('.')[0]
  yield s3+pm+'.1/'+pm+'.1.pdf'
  try:
   root=E.fromstring(req(s3+'?list-type=2&prefix='+pm+'.',15))
   for it in root.iter():
    if it.tag.endswith('Key') and re.fullmatch(r'PMC\d+\.\d+/PMC\d+\.\d+\.pdf',it.text or ''):yield s3+it.text
  except Exception:pass
 if i in [10,11,25,36]:yield papers[i][8].replace('/abs/','/pdf/')
 for v in special.get(i,[]):yield v
 if i in [23,29,35]:yield 'https://www.nature.com/articles/'+doi[i].split('/')[1]+'.pdf'
 if i in [24,38]:yield 'https://link.springer.com/content/pdf/'+doi[i]+'.pdf'
 if pm:yield 'https://europepmc.org/articles/'+pm+'?pdf=render'
 if i in doi:
  try:
   htmltxt=req('https://doi.org/'+doi[i],14,2000000).decode('utf-8','ignore')
   for m in re.findall(r'<meta [^>]*citation_pdf_url[^>]*>',htmltxt,re.I):
    v=re.search('content=["\x27]([^"\x27]+)',m)
    if v and v.group(1).startswith('https://'):yield html.unescape(v[1])
  except Exception:pass
def norm(t):
 return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',t.lower()))
def do(i,urls=None):
 row=papers[i];done=st/f'{i:02}.json'
 if done.exists():return
 pm={int(k):v for k,v in json.loads((st/'ids.json').read_text()).items()}.get(i)
 if not urls:urls=candidates(i,pm)
 seen=set()
 for url in urls:
  if url in seen:continue
  seen.add(url)
  try:
   b=req(url,23)
   if b'%PDF-' not in b[:200]: raise ValueError('nonPDF:'+str(len(b)))
   raw=st/f'{i:02}.pdf';raw.write_bytes(b)
   info=subprocess.check_output(['pdfinfo',str(raw)],stderr=subprocess.DEVNULL,timeout=10).decode(errors='ignore')
   n=int(re.search(r'Pages:\s*(\d+)',info)[1])
   text=subprocess.check_output(['pdftotext','-f','1','-l','2',str(raw),'-'],stderr=subprocess.DEVNULL,timeout=12).decode(errors='ignore')
   clean=norm(text);tit=norm(row[3]);titlematch=tit in clean
   words=set(re.findall(r'[a-z0-9]{4,}',row[3].lower()))
   frac=round(sum(w in clean for w in words)/max(1,len(words)),3)
   (st/f'{i:02}.txt').write_text(text)
   if n<2 or (not titlematch and frac<0.6):raise ValueError('title review '+str(frac)+' '+text[:60])
   meta=dict(id=i,title=row[3],doi=doi.get(i,''),pmcid=pm,url=url,n=n,size=len(b),sha=hashlib.sha256(b).hexdigest(),match=titlematch,words=frac)
   done.write_text(json.dumps(meta,ensure_ascii=False))
   print('OK',i,n,'pages',titlematch,frac,url[:78],flush=True)
   return
  except Exception as e:
   print('TRY',i,str(e)[:90],url[:75],flush=True)
 print('MISSING',i,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(7) as t:list(t.map(do,([int(v) for v in sys.argv[1:]] or list(papers))))

