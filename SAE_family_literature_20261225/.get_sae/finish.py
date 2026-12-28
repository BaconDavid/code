from grab import *
from collections import Counter
from html import escape as h
D=dir/'文献清单'
D.mkdir(exist_ok=True)
def finish(i):
 r=rows[i];p=path(i)
 src=r[11] if i!=25 else 'https://openreview.net/forum?id=H0GotyksG4'
 if not p.exists():
  return [f'{i:02}',r[2],r[3],'待 OpenReview 浏览器验证','','','','',src,'https://openreview.net/pdf?id=H0GotyksG4','']
 stat=json.loads((tmp/f'{i:02}.ok').read_text())
 chk=hashlib.sha256(p.read_bytes()).hexdigest()
 assert chk==stat['sha256']
 ok,meta=verify(i,p)
 assert ok and meta[0]==stat['metrics'][0]
 last=sp.run(['pdftotext','-f',str(meta[0]),'-l',str(meta[0]),str(p),'-'],capture_output=True,timeout=25)
 assert last.returncode==0 and b'%%EOF' in p.read_bytes()[-4096:]
 ref=stat['u']
 if 'arxiv.org' in ref:
  doc=(tmp/f'{i:02}.head').read_text();v=re.search(r'arXiv:([0-9.]+v\d+)',doc)
  version='arXiv '+v[1] if v else 'arXiv 预印本'
 elif 'biorxiv.org' in ref:version='bioRxiv '+re.search(r'v(\d+).full',ref)[0].split('.')[0]
 elif i==23:version='bioRxiv v1 · PMC'
 elif 'opendata' in ref:version='期刊版 · PMC'
 elif i in [2,4]:version='会议版 · PMLR'
 elif i==5:version='作者公开稿 · UMass'
 elif i==34:version='公开基准手稿 · GitHub'
 elif i==25:version='GenBio 工作坊 · OpenReview'
 else:version='Research Square v1'
 if i==32:version+=' · 已有本地副本'
 if i==8:version+=' · 2024 年预印本'
 return [f'{i:02}',r[2],r[3],'已核验',version,p.name,meta[0],p.stat().st_size,src,ref,chk]
with cf.ThreadPoolExecutor(4) as pool:data=list(pool.map(finish,range(1,len(rows))))
with (D/'下载核对表.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['编号','论文','作者','状态','版本或出处','本地文件','页数','字节','论文页','PDF 来源','SHA-256']);w.writerows(data)
for f in ['SAE_family.ris','SAE_family.csv']:
 shutil.copyfile(f,D/f)
verified=[r for r in data if r[-1]]
assert len(verified)==len(set(r[-1] for r in verified))
(D/'SHA256SUMS.txt').write_text(''.join(r[-1]+'  '+r[5]+'\n' for r in verified))
pages=sum(x[6] for x in verified)
total=sum(x[7] for x in verified)
info=f'{len(verified)} / {len(data)} 份 PDF 已核验 · {pages:,} 页 · {total/(1024*1024):.1f} MiB'
htmlstr='''<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1"><title>SAE 论文索引</title><style>
body{margin:30px auto;padding:0 16px;max-width:970px;background:#f2f5f5;color:#213534;font:16px/1.55 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}header{background:#0d4143;color:white;padding:24px;border-radius:15px}h1{font-size:26px;margin:0 0 9px}header a{color:#bdebdc}a{color:#0b6365;text-underline-offset:3px}b{color:#93551b}article{margin:11px 0;padding:18px;border-radius:12px;background:white;border:1px solid #d8e0de}article>a{font-size:17px;font-weight:600}small{display:block;color:#496763;margin:4px 0}input{width:100%;padding:12px;font:inherit;border:1px solid #b5c9c3;border-radius:10px;box-sizing:border-box;margin-top:14px}p{margin:5px 0}span{display:inline-block;min-width:2em;color:#577}
</style><header><h1>蛋白质语言模型与 SAE 论文</h1>'''+info+'''<p>2026-12-25　·　点击题目打开本地全文。文件名年份沿用研究清单的发表年份。</p><a href="文献清单/下载核对表.csv">核对表</a>　<a href="文献清单/SAE_family.ris">RIS 题录</a>　<a href="文献清单/SAE_family.csv">中文文献笔记</a></header><input type=search placeholder="搜索题名、作者、方法或编号" oninput="document.querySelectorAll('article').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(this.value.toLowerCase()))">'''
for i,t,au,st,ve,f,pg,sz,src,url,ck in data:
 target=up.quote(f) if ck else src
 stat=ve+' · '+str(pg)+' 页' if ck else st
 htmlstr+=f'<article><small>{i}　{h(au)}　·　{h(stat)}</small><a href="{h(target)}">{h(t)}</a><p>{h(rows[int(i)][7])}</p><small><a href="{h(src)}">原始来源</a>　<a href="{h(url)}">在线 PDF</a></small></article>'
htmlstr+='</html>'
(dir/'00 - SAE 论文索引.html').write_text(htmlstr)
out('result',info,'missing',[r[0] for r in data if not r[-1]],'distinct hashes',len(set(r[-1] for r in verified)))
out('extra files',[p.name[:60] for p in dir.iterdir() if p.name not in [r[5] for r in verified]])

