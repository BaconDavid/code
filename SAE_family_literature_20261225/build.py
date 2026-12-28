from pathlib import Path
import csv,json,re,html,glob,collections,zipfile
H=html.escape
raw=Path('evidence.txt').read_text().strip().splitlines()
r=[line.split('|') for line in raw]
assert all(len(z)==13 for z in r)
groups={'A':'家族归类与聚类','B':'结构域与特征解释','C':'功能与专门分类','D':'方法与对照','E':'延伸阅读','F':'非 SAE 主方法与综述','G':'配套基准'}
count=collections.Counter(a[0] for a in r)
head=['编号','主题','题目','作者简写','日期及版本','发表载体','特征','研究对象','论文报告或摘要','可比性与限制','原文定位','原文','补充来源','代码或模型']
rows=[[f'{i:02d}',groups[a],*xs] for i,(a,*xs) in enumerate(r,1)]
def export(file,rows):
 with open(file,'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
export('SAE_family.csv',[head]+rows)
auth={x['doi']:x['authors'] for x in json.load(open('authors.json'))}
extra={9:'Parsan N|Yang DJ|Yang JJ',10:'Villegas Garcia EN|Ansuini A',11:'Setlur S|Mihajlovic D|Lee D',14:'Hu Y|Cheng W|Wang J|Liu Y',16:'Liu X|Lei H|Liu Y|Liu Y|Hu W',18:'Hatua A|Babjac AN|Hoarfrost A',20:'Tsui D|Talreja K|Saeedi D|Aghazadeh A',21:'Hinjos D|Urcelay L',22:'Singh AN',25:'Kim S|Ha D',26:'Tsui D|Talreja K|Aghazadeh A',31:'Ofer D|Perets O|Linial M|Rappoport N',34:'Zhang X'}
doi={1:'10.64898/2026.06.03.729735',2:'10.1101/2025.02.06.636901',3:'10.64898/2026.05.29.727021',4:'10.1101/2025.10.02.680154',5:'10.1101/2025.08.22.671739',6:'10.1038/s41467-026-77333-2',7:'10.1073/pnas.2506316122',8:'10.1038/s41592-025-02836-7',12:'10.1093/bioinformatics/btag923',13:'10.64898/2026.08.20.746077',15:'10.21203/rs.3.rs-11803377/v1',16:'10.1609/aaai.v40i1.37044',17:'10.1093/bib/bbag637',19:'10.64898/2026.09.27.754758',23:'10.64898/2026.11.19.767884',24:'10.64898/2026.05.12.724593',27:'10.1093/bioinformatics/btag685',28:'10.64898/2026.12.11.773404',29:'10.64898/2026.08.28.747907',30:'10.64898/2026.05.12.724472',32:'10.64898/2026.07.31.742035',33:'10.64898/2026.03.04.709491',34:'10.6084/m9.figshare.33402301'}
rist=[]
for i,(g,t,a,d,v,m,q,res,lim,where,url,more,code) in enumerate(r,1):
 names=extra[i].split('|') if i in extra else auth[doi[i]]
 typ='JOUR' if i in [6,7,8,12,17,27] else 'CPAPER' if i in [2,4,16,25] else 'DATA' if i==34 else 'UNPB'
 lines=['TY  - '+typ,'TI  - '+t]
 for name in names:
  surname,init=name.rsplit(' ',1)
  lines.append('AU  - '+surname+', '+' '.join(l+'.' for l in init))
 lines+=['PY  - '+d[:4],'UR  - '+url]
 if i in doi and i not in (2,4):lines+=['DO  - '+doi[i]]
 if typ in ['JOUR','CPAPER']:lines+=['T2  - '+v.split('，')[0]]
 if more:lines+=['L2  - '+more]
 lines+=['N1  - '+d+' / '+v+' / '+where+'。'+res+' '+lim+(' '+code if code else ''),'KW  - '+groups[g],'ER  - ']
 rist.append('\n'.join(lines))
Path('SAE_family.ris').write_text('\n\n'.join(rist)+'\n')
logs=[]; keys=set()
for fn in sorted(glob.glob("search/*.json")):
 j=json.load(open(fn)); key=Path(fn).stem
 db={'pmc':'Europe PMC','alex':'OpenAlex','cross':'Crossref'}[key[:-1]]
 for t,di,*_ in j['results']:
  keys.add((di or re.sub(r'\W+','',t or '')).lower().replace('https://doi.org/',''))
 logs.append([key,db,len(j['results']),j['query'],j['url']])
export('queries.csv',[['编号','数据库','保存记录数','检索式','检索链接']]+logs)
nraw=sum(i[2] for i in logs)
note=f'''蛋白质语言模型 SAE 与家族分类 ｜ 检索说明
检索日 2026 年 12 月 25 日，Asia/Shanghai。检索区间从 2024 年 1 月 1 日至检索日。日期优先注明所引用的发表版、预印本版或数据库收录时间。预印本的首次公开日期与 DOI 中的日期可能不同。仅写到月或年的记录不补写日。

SAE_family.html 可离线全文筛选，链接指向原文。SAE_family.csv 含相同题录和中文笔记。SAE_family.ris 供文献管理器导入，作者用姓及首字母，会议录使用会议页。条目 34 按数据资源收录。期刊版与预印本合并为一项。期刊和会议的状态按所引版本记载，未对所有预印本另行确认后续发表状态。部分只核实原始摘要，逐条标注。

检索方法
queries.csv 与 search/ 保存三库成功请求的检索式、链接及精简题录。7 个结果集累计 {nraw} 条，DOI 小写去前缀、无 DOI 用标题去标点作为键后约 {len(keys)} 条。Crossref 仅取各检索最相关的前 120 条。数据库收录不一致，且同一研究的不同版本可能有多个 DOI。部分附加请求超时或服务限流，未计入。脚本 query.py、supplement.py 保存尝试的检索组。metadata.py 用于核对题录作者与公开数据元信息。

另用公开网页及 arXiv 全文检索，查 PMLR、OpenReview、bioRxiv、PMC、期刊官网、作者代码与模型卡。补检组合包括
("sparse autoencoder" OR "sparse autoencoders" OR "SAE features" OR InterPLM OR InterProt OR ProtSAE) AND
("protein family" OR family-specific OR "domain selectivity" OR Pfam OR clan OR InterPro OR CATH OR SCOPe OR superfamily OR "remote homology" OR clustering OR "set cover" OR "enzyme function")
以及 ESMC-600M、ESMC-6B、ESM-2 分别搭配 Jaccard、retrieval、clustering、HHsearch、HHblits、protein representatives、SAE、linear probe 的组合或关键词追查。网页补检含数据库初检之外的记录，以上条数不是全文筛选流程的总分母。本文属于针对研究问题的范围性检索，无法保证穷尽未收录、新近或题名摘要未提及 SAE 的工作。

纳入与排除
A 直接分析家族成员、家族聚类或特定类别边界。B 结构域、注释、家族内部激活和用 SCOPe 训练。C 专门序列分类、功能与配对任务。D 机制与对照，含跨层转码器和带 SAE 对照的其他方法。E 性质预测延伸阅读。F 不以 SAE 做家族分类的比较对象和综述。G 单独的数据与代码。未将普通自编码器、稀疏注意力、无关 SAE 缩写、仅核酸模型、仅一般生物图像模型、转载或重复题录计作 PLM-SAE 家族分类。限定研究问题相关性，外围应用为选读。
数值保留作者任务、版本和分母。表内数字取自论文或作者报告，不表示做过独立复现。第 14 项复算只检查数字在同分母假设下的相容性。项目对照摘自 12 月 20 日已完成的本地结果，未重跑。'''
Path('README.txt').write_text(note)
def link(url,title):
 return f'<a target="_blank" rel="noopener" href="{H(url,quote=True)}">{H(title)} ↗</a>' if url else ''
cards=''
for i,(g,t,a,d,v,m,q,res,lim,where,url,more,code) in enumerate(r,1):
 b=link(url,'来源')+link(more,'补充来源')+link(code,'代码或数据')
 cards+=f'''<article id="r{i}" data-g="{g}"><div class="meta"><b>{i:02d}　{groups[g]}</b>　{H(a)}　·　{d}　·　{H(v)}</div>
<h3>{H(q)}</h3><div class="title">{link(url,t)}</div><div class="model">{H(m)}</div><div class="split"><div><small>原文报告</small>{H(res)}</div><div><small>可比性与限制</small>{H(lim)}</div></div><footer><div>{H(where)}</div><div class="links">{b}</div></footer></article>'''
buttons='<button class="on" data-id="*">全部 '+str(len(r))+'</button>'+''.join(f'<button data-id="{g}">{d} {count[g]}</button>' for g,d in groups.items())
page=r'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SAE 能帮助识别蛋白质家族吗？ · 2026-12-25</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f4ef;color:#1b3032;font:16px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}main{width:min(1030px,94%);margin:32px auto 76px}header,article,section,details{padding:25px 31px;margin:15px 0;border:1px solid #d9e0da;border-radius:15px;background:white}header{color:#fbfbef;background:#0f3e40;padding:34px}h1,h2,h3{line-height:1.27;margin:8px 0 14px;letter-spacing:-.02em}h1{font-size:clamp(26px,4vw,43px)}h3{font-size:21px}p{margin:9px 0}header .meta,header a{color:#b8f3dc}header p{max-width:840px}a{color:#076761;text-underline-offset:.22em}a:hover{color:#bd5e27}.meta,footer{font-size:14px;color:#556965}.meta b{color:#09706d}.split{display:grid;grid-template-columns:1.2fr 1fr;gap:20px}.split div+div{background:#f7f4ed;padding:11px 15px;border-radius:10px}.split div:first-child{padding:11px 0}.title{font-size:16px;font-weight:550;line-height:1.4}.model{margin:9px 0 2px;color:#586665;font-size:15px}small{display:block;color:#116959;font-weight:700;letter-spacing:.07em}footer,.links{display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between}footer{border-top:1px solid #e2ebe4;margin-top:14px;padding-top:13px}.links a{white-space:nowrap}h2{font-size:22px}button,input{border-radius:8px;background:white;color:#114747;padding:8px 12px;border:1px solid #b4ccc3;font:inherit;font-size:14px;margin:3px 2px;cursor:pointer}input{cursor:text;width:100%;margin:0 0 8px;font-size:16px}button.on,button:hover{background:#124d4f;color:white}summary{cursor:pointer;font-weight:650;line-height:1.5}table{border-collapse:collapse;margin:15px 0;width:100%;font-size:15px;line-height:1.55;text-align:left}th,td{border-bottom:1px solid #d7e0dc;padding:9px 9px;vertical-align:top}th{background:#f1f6f2}td:first-child{min-width:119px;font-weight:600}.scroll{overflow-x:auto}article:target{outline:3px solid #e39a51}pre{white-space:pre-wrap;word-break:break-word;font:inherit;font-size:14px}nav{display:flex;gap:18px;flex-wrap:wrap;margin-top:17px}.m{color:#76451e;font-weight:700}.numbers{font-variant-numeric:tabular-nums}#status{font-size:14px;color:#385a5a}#topbtn{position:fixed;bottom:12px;right:14px;padding:7px 14px;background:#104949;color:#fff;border-radius:18px;text-decoration:none;font-size:14px}
@media(max-width:680px){.split{grid-template-columns:1fr;gap:6px}header,section,article,details{padding:17px}main{margin-top:10px}.meta{font-size:13px}header{padding:20px}h3{font-size:19px}}
@media print{body{font-size:11pt;background:white}main{width:100%;margin:0}#tools,#topbtn,nav{display:none}header{background:white;color:black}article{break-inside:avoid}details,article,section,header{padding:10px}a,header a{color:#185151}}
</style>
<main id="top"><header><div class="meta">蛋白质代表序列研究　/　证据核查　·　2024-01-01 — 2026-12-25</div>
<h1>SAE 能帮助识别蛋白质家族吗？</h1>
<p>已有研究用单个特征判定家族成员，用多特征相似度检索远缘结构域，也有大规模聚类并选择中心的先例。更具体的问题是，面对相同折叠的干扰项，SAE 能否帮助 HMM 合并正确的超家族，并让少量代表保留更多分支？</p>
<nav><a href="#main">关键证据</a><a href="#ours">本地实验与方法</a><a href="#tools">检索 34 项记录</a><a href="#method">检索范围</a></nav></header>
<section id="main"><h2>三种常被混在一起的结果</h2>
<div class="scroll"><table><thead><tr><th>要回答的问题</th><th>论文实际测了什么</th><th>结论能走多远</th></tr></thead><tbody>
<tr><td>一个特征能认出一个家族吗？</td><td><a href="#r2">02 · Adams，2025</a> 在已知 InterPro 标签下，逐个检查能识别家族成员的特征。</td><td>有家族选择性。F1 &gt; 0.7 是挑选特征的标准。</td></tr>
<tr><td>同一家族的蛋白共享特征吗？</td><td><a href="#r1">01 · Candido，2026</a> 超过 88% 的受测 Pfam 家族内部，成对 Jaccard 的中位数超过 0.6。</td><td>已知同一家族时的相似性分布。反向由高相似性推断同源还取决于候选集与负例。</td></tr>
<tr><td>特征能跨越一个 family 吗？</td><td><a href="#r4">04 · Silberg，2025</a> 有些特征更符合跨多个家族的 Pfam clan。</td><td>支持分层假设。<a href="https://pfam-docs.readthedocs.io/en/latest/glossary.html#clan">Pfam 的 clan</a> 与 SCOPe 超家族不一一对应。</td></tr>
</tbody></table></div>
<h3>同一项工作还区分了跨家族共享与家族特异</h3><p><a href="https://www.biorxiv.org/content/10.64898/2026.06.03.729735v1.full.pdf#page=85">Candido 等，2026，附录 A.4.4.1</a> 先从特征描述中筛出与激酶有关的特征，再检查每个已知家族里全体成员都激活了哪些特征。一个特征在七个家族都满足条件，作者将它归为普遍共享。只在一个家族满足条件，就归为家族特异。这一步已知家族边界，也依赖特征文本筛选。对未知簇仍需独立验证。</p><h3>重点读图 S41B</h3>
<p>在 65,534 个 CATH S95 域构成的检索库里，作者关注全局一致性低于 30% 的同拓扑目标。对每个查询，逐个找到它的正确目标，检查从第一名读到该目标时的累计精确率是否至少为 90%。达标的目标数除以所有正确目标数，再对查询平均，得到图中的命中率。</p>
<p class="numbers"><b>SAE 余弦 70%　·　SAE Jaccard 66%　·　原始 ESMC 余弦 64%　·　Foldseek 65%　·　MMseqs 12%。</b> 这是 <a href="https://www.biorxiv.org/content/10.64898/2026.06.03.729735v1.full.pdf#page=97">图 S41，2026-06</a> 的读数。<a href="https://cathdb.info/wiki/doku/?id=faq">CATH 的 T 层</a>指拓扑，H 层另要求同源关系。这些百分数不能直接解释成超家族聚类召回率。</p>
<p>同一篇论文的 <a href="https://www.biorxiv.org/content/10.64898/2026.06.03.729735v1.full.pdf#page=100">附录 A.5.4</a> 是另一项实验。聚类时对常见特征做筛选，用近似检索找候选，再核对中心与成员的相似度。聚类中心不承担固定总预算下保留多个亚支的任务。</p>
<p class="m">解读建议</p><p>查一个簇为什么应该合并时，同时看看特征落在什么位置。<a href="#r4">04</a> 的 8 个特征反映同一 clan 的不同局部区域，<a href="#r22">22</a> 的 28 个特征却可来自同一局部模式。相同数量的共享特征可能代表不同数量的独立信息。</p></section>
<details id="conflict"><summary>核对记录　·　Hu 等 2026 年 v1 中，88.50% 与约 70.01% 的差异</summary><p><a href="https://arxiv.org/html/2606.12209v1#S2.SS3">表 1、表 2 与图 2</a> 给出二值 SAE 分类结果。表 1 中 974 个测试样本的 Top-5 是 88.50%。图 2 说有 BLAST 命中的六组为 594、80、44、28、19、86，另有无命中的 123 条。若表 2 的六个比例适用这六组，再加无命中结果，加权均值为</p><pre>(594×.656 + 80×.720 + 44×.788 + 28×.864 + 19×.907 + 86×.955 + 123×.621) / 974 ≈ 70.01%</pre><p>正文另称分组大小在 64 到 287 之间，表 2 首组却有 594 条。两处统计范围是否相同暂未核实。复算只说明这些数字按上述解释无法同时成立，未确定哪项有误。</p></details>
<section id="ours"><h2>回到 SCOPe40 · 项目已有结果</h2>
<p>以下为 2026-12-20 已有实验的解读。实验使用 <a href="https://huggingface.co/biohub/ESMC-600M-sae-layer27-k64-codebook16384">ESMC-600M 第 27 层 SAE</a>，每个残基最多保留 64 个激活。整条蛋白取所有残基的并集后可以远超 64 个特征。文献 01 使用 6B 的另一套字典。</p>
<h3>从一条序列到一个超家族候选簇</h3>
<p>MMseqs2 找近邻，按邻居数、长度排序后取中心及未分组的一跳邻居。每个初簇用 MAFFT 建立多序列比对，单成员簇直接建 profile。HH-suite 的 HHblits 做单轮 HMM–HMM 比较。实验保留至少 30 个匹配列且覆盖较长代表至少 35% 的命中。</p>
<p><b>HH95</b> 将 HH Probability ≥ 95 的边连成分量。<b>HH90</b> 把门槛放宽至 90。<b>HH95 加 SAE 峰值</b> 先保留 HH95，两个簇之间还需有 HH Probability 至少 20 的候选命中，才考虑补边。逐序列取每个 SAE 维度的最大激活并归一化，再在簇内取平均并归一化。两簇中心余弦至少 0.826416 才补边，最后取连通分量。该阈值仅适用于本次开发设置。</p>
<p>因为具有传递性，一个错误桥接可能合并两个大簇。因此下表按最终同簇的域对评测。只看全局序列一致性低于 20%、已知且不同 family 的域对。90,660 对同 superfamily 域是正例。</p>
<div class="scroll"><table><thead><tr><th>合并方法</th><th>精确率</th><th>召回率</th><th>按超家族平均召回</th><th>错误合并对</th></tr></thead><tbody>@@LOW@@</tbody></table></div>
<p>按上述远缘口径，SAE 峰值相对 HH90 多找回 82 对、少错合 123 对。超家族等权时召回提高 2.17 个百分点，项目重采样区间为 0.70 至 3.65。若所有域对等权，召回只提高 0.09 个百分点。若改为全体域对，HH95 加 SAE 峰值的精确率和召回率为 98.43% 和 48.12%。三者分母不同。</p><p><b>全库检查提示结果不稳定。</b> 扩大到包含开发集在内的 15,177 条域，远缘配对精确率和召回率变为 SAE 峰值 73.04% 与 21.10%，HH90 为 70.90% 与 24.12%。这次 SAE 峰值的召回较低。全库和测试集互相重叠，不算独立验证。<a href="local/all_low.csv">全库原表</a></p><p>其他合并对照中，中心化 ESMC 用去掉总体均值后的稠密向量。软 Jaccard 对比两个簇中各特征激活的成员比例，取逐维较小值的总和除以较大值的总和。稀有度加权版降低全库常见特征的权重，激活频率余弦版对加权后的频率向量计算余弦。旧 ESM-2 在原始小簇之间对 HH 至少 40 的命中再要求第 26 层中心余弦至少 0.50。</p>
<p>另外，在 1,353 组匹配了长度和低一致性的比较中，同一家族、同超家族不同家族、同折叠不同超家族、不同折叠的二值 SAE Jaccard 中位数依次为 <b>0.386、0.266、0.216、0.171</b>。这些中位数描述了趋势。若直接照搬 6B 的 0.6，将会跳过大量有价值的远缘候选。</p>
<small>原表　<a href="local/low.csv">远缘域对</a>　<a href="local/merge.csv">全体域对</a>　<a href="local/matched_summary.csv">四组匹配</a>　<a href="local/macro_diff.csv">差值区间</a></small>
</section>
<details id="selector"><summary>第二阶段　·　代表序列算法分别怎么选？在相同预算下效果怎样？</summary>
<p>下表取已有测试。9,998 个候选域里选 4,482 个代表，查询与代表按 SAE 峰值余弦排名。575 条查询在原始候选库中存在远缘目标。P@5 是前五中符合远缘条件的比例，R@5 的分母是压缩前全部远缘目标，Hit@5 是前五至少命中一个远缘目标的查询比例。</p>
<div class="scroll"><table><thead><tr><th>选择方法</th><th>原理和步骤</th><th>P@5</th><th>R@5</th><th>Hit@5</th></tr></thead><tbody>
<tr><td>Repset-ID</td><td>全局逐条加入代表。计算每条序列能找到多相似的代表，求总和，再减掉代表之间重复的相似性。两项都用序列一致性。</td><td>24.90%</td><td>14.27%</td><td>63.79%</td></tr>
<tr><td>Mix-L</td><td>用比对显著性转换的相似度衡量覆盖，用一致性惩罚重复，并给长度一个小奖励。</td><td>23.63%</td><td>14.54%</td><td>59.93%</td></tr>
<tr><td>V2 分支保护</td><td>拟合原库给查询提供的 PLM 信号，以及删去最强命中后剩余的信号。删空小分支会增加代价。</td><td>26.57%</td><td>14.83%</td><td>65.39%</td></tr>
<tr><td>旧混合最远点</td><td>使用原配额和序列一致性、ESM-2 混合距离，反复加入距已有代表集合最远的成员。</td><td>29.15%</td><td>16.28%</td><td>69.22%</td></tr>
<tr><td>原 Radius</td><td>按混合距离扩充代表，直到成员到最近代表的距离足够小。留出实验按新增距离排序配平预算。</td><td>29.01%</td><td>17.68%</td><td>69.74%</td></tr>
<tr><td>合并后 Radius</td><td>将上游换为 HH95 加 SAE 峰值合并，继续使用上面的混合距离和覆盖半径规则。</td><td>29.32%</td><td>18.06%</td><td>71.13%</td></tr>
<tr><td>原 SAE 共现</td><td>按全库稀有度和簇内差异放大少数特征。用不同数量的代表重建整簇特征共现矩阵，比较误差。用动态规划分配总预算并保留重建用的点。</td><td>25.70%</td><td>15.44%</td><td>68.00%</td></tr>
<tr><td>同配额设施选址</td><td>沿用共现模型分出的每簇名额。每一步加入让所有成员与最近代表的相似度总和提升最多的候选。</td><td>27.93%</td><td>16.60%</td><td>70.09%</td></tr>
<tr><td>配额加最远点</td><td>继续用同一组名额。先找与全簇相似度总和最大的实际成员，随后反复找与最近代表最远的成员，直到用完名额。</td><td>33.04%</td><td>18.80%</td><td>75.30%</td></tr>
<tr><td>全局 SAE 设施选址</td><td>直接在整个库按最大新增覆盖选择，不给每个簇预留名额。</td><td>21.67%</td><td>13.05%</td><td>57.91%</td></tr>
<tr><td>全局 SAE 最远点</td><td>在整个库内持续填补离现有代表最远的区域，不按簇分名额。</td><td>26.26%</td><td>14.97%</td><td>67.30%</td></tr>
<tr><td>按大小加最远点</td><td>每簇有一个名额，其余按剩余成员数分配，再用 SAE 最远点。</td><td>30.71%</td><td>17.99%</td><td>72.52%</td></tr>
<tr><td>同配额稠密最远点</td><td>保留原有 SAE 配额，换成中心化 ESMC 稠密向量衡量距离。</td><td>32.49%</td><td>18.52%</td><td>73.22%</td></tr>
<tr><td>HH90 加配额和最远点</td><td>先以 HH90 合并，随后按相同共现分配规则和 SAE 最远点重新选代表。</td><td>33.04%</td><td>17.54%</td><td>72.35%</td></tr>
<tr><td>旧 ESM-2 加配额和最远点</td><td>改用旧 ESM-2 辅助合并，再重新分配名额并用 SAE 选代表。</td><td>32.56%</td><td>18.54%</td><td>72.87%</td></tr>
<tr><td>中心化 ESMC 加配额和最远点</td><td>改用中心化 ESMC 合并，再重新分配名额并用 SAE 选代表。</td><td>33.60%</td><td>18.72%</td><td>74.96%</td></tr>
</tbody></table></div>
<p>前两项是本项目对 <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5835207/">Libbrecht 等，2018</a> 目标的适配，使用单轮 BLASTP 与自写贪心，未原样复跑作者迭代 PSI-BLAST。原始对照共取 10 种并列处理顺序的均值。共现选点、同配额设施选址和配额加最远点三行都用 HH95 加 SAE 合并。选择最远点后，原共现损失可能变大，未建立一般的 coreset 近似误差保证。</p>
<p><b>只改变上游分组。</b> 为满足 HH95 每簇至少一个代表，留出实验另用 4,571 个名额，保持配额规则、选点和排序器相同。HH95 与 HH95 加 SAE 的 P@5 分别为 33.60% 和 32.21%，R@5 为 18.60% 和 18.66%，Hit@5 为 72.00% 和 74.78%。三个差值区间均跨零。组合方法的提升无法全部归于 SAE 合并。</p>
<p><b>局限。</b> 留出查询参与了上游分簇，测试结果在挑选组合时已被查看。数据标签只衡量结构分类关系。要验证功能多样性，仍需独立的 EC 或其他功能注释。</p>
<small>原表　<a href="local/overview.csv">等预算结果</a>　<a href="local/parent_control_probe.csv">上游分组对照</a>　<a href="local/parent_control_ci.csv">配对区间</a></small>
</details>
<section><h2>建议怎样验证新的贡献</h2>
<p><b>一、验证弱边。</b> 将查询所属 family 完整留出，再按同超家族不同 family 定义正例。把同 fold 不同 superfamily 作为困难负例，按长度和一致性匹配。分别报告候选边召回上限、加边后的精确率与最终同簇对的精确率，定位错误传递。</p>
<p><b>二、比较同样的错误代价。</b> 固定候选集合，在开发集给单独 HH、HH 加原始 ESMC、HH 加 SAE 三组各选满足同一精确率目标的阈值。冻结后报告测试集实际精确率、远缘召回和超家族等权结果。单独报告随机负例与困难负例。</p>
<p><b>三、验证代表价值。</b> 固定合并结果、代表总数和外部排序器，逐一更换分配名额与簇内选点的规则。补充家族覆盖和功能覆盖相对于代表数量的曲线。先固定相同目标覆盖率，再问少用了多少个代表。评估无正例查询的误报，并按超家族做配对重采样。</p></section>
<details id="method"><summary>检索范围、版本与纳入规则</summary><pre>@@LOG@@</pre>@@LOGST@@</details>
<section id="tools"><h2>文献与资源</h2><p>从家庭归类到功能评测，按与问题的关系排列。点击题目可打开原始来源。可搜索期刊、模型、关键词或图表编号。</p><input id="search" placeholder="例如 Pfam、InterPro、ESMC、CATH 或 SCOPe" aria-label="检索文献"><div id="btn">@@BUTTONS@@</div><div id="status" aria-live="polite"></div></section>
<div id="cards">@@ALL@@</div>
<a id="topbtn" href="#tools">↑ 筛选</a></main>
<script>
const list=Array.from(document.querySelectorAll('article')),search=document.getElementById('search'),buttons=Array.from(document.querySelectorAll('button'));
let g='*';
function apply(){
 let arr=search.value.trim().toLowerCase().split(/\s+/),n=0;
 buttons.forEach(b=>{b.classList.toggle('on',g===b.dataset.id);b.setAttribute('aria-pressed',g===b.dataset.id)});
 list.forEach(c=>{c.hidden=!((g==='*'||c.dataset.g===g)&&arr.every(w=>c.textContent.toLowerCase().includes(w)));if(!c.hidden)n++});
 document.getElementById('status').textContent=n?'显示 '+n+' / '+list.length+' 项':'没有匹配项，请清空关键词或选择全部';
}
buttons.forEach(b=>b.onclick=()=>{g=b.dataset.id;apply()});
search.addEventListener('input',apply);
function showHash(){let t=document.getElementById(location.hash.slice(1));if(t&&t.hidden){g='*';search.value='';apply();t.scrollIntoView()}if(t&&t.tagName==='DETAILS')t.open=true}
window.addEventListener('hashchange',showHash);apply();showHash()
</script></html>'''.replace('家庭归类','家族归类')
import shutil
base=Path('../SCOPe40_ESMC600M_SAE')
Path("local").mkdir(exist_ok=True)
for dr,names in [(base/'results/test','low merge macro_diff matched_summary'),(base/'integrated/test','overview parent_control_probe parent_control_ci')]:
 for name in names.split():shutil.copyfile(dr/(name+'.csv'),'local/'+name+'.csv')
shutil.copyfile(base/'results/all/low.csv','local/all_low.csv')
lg=dict(HH95='HH95',HH90='HH90',prior_ESM2='旧 ESM-2',center27='中心化 ESMC',J='SAE 软 Jaccard',peak='SAE 峰值余弦',IDF='稀有度加权',profcos='激活频率余弦')
low=''
for a in csv.DictReader(open('local/low.csv')):
 low+='<tr><td>'+lg.get(a['method'],a['method'])+'</td>'+''.join('<td>{:.2%}</td>'.format(float(a[b])) for b in ('prec','recall','macro'))+'<td>'+a['fp']+'</td></tr>'
page=page.replace('@@ALL@@',cards).replace('@@LOG@@',H(note)).replace('@@LOGST@@','<div class="links">'+''.join(link(x[-1],x[0]+' · '+str(x[2])) for x in logs)+'</div>').replace('@@BUTTONS@@',buttons).replace('@@LOW@@',low)
assert '@@' not in page and page.count('<article ')==len(r)==34 and page.count('ER  -')==0
Path('SAE_family.html').write_text(page)
files=[Path(name) for name in ['SAE_family.html','SAE_family.ris','SAE_family.csv','queries.csv','README.txt','authors.json','evidence.txt','query.py','supplement.py','metadata.py','build.py']]+list(Path('search').glob('*.json'))+list(Path('local').glob('*.csv'))
with zipfile.ZipFile('SAE_family_sources.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for x in files:z.write(x)
print(len(r),count,'refs, unique',len(keys),'of',nraw,'RIS',len(rist),'zip',len(files))

