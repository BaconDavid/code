# 同源分组和功能代表序列选择的文献证据表

检索截至 2026 年 12 月 16 日。本表共 44 组，按其与研究问题的关系排列。相近程度是本次查重的判断。每行的文献事实与比较判断分开。作者链接、章节名和检索编号供复核。E 表示 Europe PMC 题录检索，C 是前向引文检索的起始论文或命中批次，W 是网页检索。文献发布日期按能核对的在线发表、会议或卷期标注。

## 最相关的抽样与选代表工作

| 文献与日期 | 文献实际做了什么 | 与本项目的关系和边界 | 复核线索 |
|---|---|---|---|
| 01　[Roca Martinez、Orengo，ECCB C-P.30](https://eccb.org/2026/posters/poster/c-p-30-identification-and-characterization-of-polyurethane-degrading-enzymes-from-mgnify-metagenomes.html)<br>2026 · 会议摘要 | 以三条已知酶在 MGnify 中筛选约八千条候选。用嵌入划功能家族，再用功能决定位置的变化建网络，结合结构和环境信息选二十条。 | **流程高度重合**<br>有目标和锚点。命中数与找回不同功能的数量是两个指标。未核实无种子跨家族分配。 | [UCL 海报手册，第 20 页](https://www.ucl.ac.uk/research-innovation/sites/research_innovation/files/festival_2026_programme_and_posters_information_3.pdf#page=20)<br>`W028 W034` |
| 02　[Chen 等，ProteinClusterTools](https://doi.org/10.1093/molbev/msaf136)<br>2025-06-04 · 期刊方法 | 按同源网络或 ESM-1b 向量建立多层序列邻域。每个选定邻域可取 HMM 最优成员，或最靠近向量均值的真实序列。建树示例还会进一步拆大邻域。 | **流程高度重合**<br>主要验证中心性和序列空间覆盖。多层邻域不等于已经优化实测功能覆盖。 | [软件仓库](https://github.com/johnchen93/ProteinClusterTools)，论文图 5–7 和 Representative Selection from Neighborhoods<br>`C02 E08 W116` |
| 03　[Atallah 等，酶代表集的最大多样性优化](https://doi.org/10.1016/j.biosystems.2023.105105)<br>2022-08、2023-12-29 在线，2024-02 卷期 · 会议及期刊 | 在 SAM、ADH、ATF 数据上用全局比对一致性构造不相似度，以禁忌搜索近似最大化组内两两距离之和。K 设为 100 的实验比较 EC 类别覆盖等。 | **选择目标高度重合**<br>从已有家族中选固定数量。已用功能标签评价序列多样性。仅改用向量距离和 EC 覆盖难以区分。 | [2022 会议版](https://doi.org/10.1109/CIBCB55180.2022.9863021) · [论文摘要](https://pubmed.ncbi.nlm.nih.gov/38160995/) · [seq-mdp 代码](https://github.com/intbio-ncl/seq-mdp)<br>`C01 E02 W099 W171 W177` |
| 04　[Ou 等，Bi-level diversity optimisation for representative protein panel selection](https://doi.org/10.64898/2026.04.17.719243)<br>2026-04-21 · 预印本摘要 | 同一固定大小集合兼顾最小两两距离和所有两两距离之和。可输入不同距离矩阵，四个 Pfam 家族上对照 MaxSum，评价最大序列一致性和 EC 标签覆盖。 | **选择目标高度重合**<br>两个优化目标与先分群再抽样是不同含义。是否实测 PLM 距离及具体家族分配策略暂未核实。 | [纽卡斯尔大学作者存档](https://eprints.ncl.ac.uk/311527) · [Europe PMC](https://europepmc.org/article/PPR/PPR1214143)<br>`C01 C03 C04 W119 W167` |
| 05　[Rosinska 等，EnzymeMiner 2.0](https://doi.org/10.1093/nar/gkag424)<br>2026-07 卷期 · 期刊方法 | 查询序列驱动同源检索。过滤后按选定性质分成所需的 K 组，每组按优先标准选一条。图 2 用最适 pH 展示性质多样性。 | **流程高度重合**<br>有目标查询和用户偏好。相同反应的最适 pH 不同，仍可归入同一催化功能。 | [图 2 与 Selection Wizard](https://pmc.ncbi.nlm.nih.gov/articles/PMC13355053/)<br>`C08 E10 W059` |
| 06　[Moorhoff 等，SelectZyme](https://doi.org/10.64898/2026.03.23.712833)<br>2026-03-25 · 预印本与代码 | 用 PLM、降维、分层密度聚类及树状视图辅助交互选样。报告展示超过十万条序列的稀疏注释多家族案例，围绕已验证锚点挑候选。 | **场景和表征高度重合**<br>已经触及多家族。无人干预的跨家族预算优化和实测覆盖比较暂未核实。 | [作者软件及说明](https://github.com/fmoorhof/SelectZyme) · [预印本摘要存档](https://www.scilit.com/publications/b360909aae9b98c1355bdde905099338)<br>`E03 E10 W022 W031` |
| 07　[Pho 等，PLMView](https://doi.org/10.64898/2026.07.31.742035)<br>2026-08-05 · 预印本方法 | 从同源集合用 MMseqs2 选锚点，再用与锚点的 PLM 关系构建细功能树。解释分叉时从左右子树分别抽样，文中案例各约 64 条用于多序列比对。 | **功能细分高度重合**<br>锚点及解释样本服务于分类和解释。固定预算下最终代表集的实验证据要另测。 | [正文及补充方法](https://www.biorxiv.org/content/10.64898/2026.07.31.742035v1.full) · [作者说明](https://gitlab.lcqb.upmc.fr/Vinh-Son/PLMView/blob/main/README.md)<br>`C06 W055 W103` |
| 08　[Darawsheh 等，EnzymeSifter](https://doi.org/10.1093/bioadv/vbag262)<br>2026-09-03 · 期刊方法 | 从宏基因组候选按用户指定条件过滤，按树分支选综合评分最优的合格成员。示例中用户指定 13 支，4 支无合格成员。 | **流程高度重合**<br>分支数由用户设定。结果以性质优先级和系统发育分散程度衡量。 | [方法及图 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13597120/)<br>`C08 E03 E10 W002` |
| 09　[Dwivedi 等，ViralMap 数据整理](https://doi.org/10.1128/jvi.00757-26)<br>2026-07-28 在线 · 期刊方法 | 先聚类，再用已有位置注释的证据质量与互补性迭代保留多个代表，到达簇内上限或新信息不足时停止。 | **停止条件高度重合**<br>依赖已知残基注释，目标是保留训练标注。不能据此推定能解决无标签功能覆盖。 | [图 2、算法 1 和补充说明 S1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13483385/)<br>`W065 W070 W114` |
| 10　[Kusnezowa、Leichert，宏基因组代表库](https://doi.org/10.1186/s12859-017-1668-y)<br>2017-05-22 · 期刊方法 | 约 610 万条海洋宏基因组预测蛋白。先按已有 HMM 分组，再为剩余序列从头建组。为每个符合条件的家族选一个靠近树中心的代表。 | **混合输入直接先例**<br>涵盖已知与未知蛋白。家族内只选一条，无法单独保障细功能的代表性。 | [流程图 4 和图 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441078/)<br>`C07 W060` |
| 11　[Méheust 等，两阶段家族构建](https://doi.org/10.1186/s12915-022-01348-6)<br>2022-07-05 · 期刊方法 | MMseqs2 建初簇，至少两条成员的簇构建 家族概率模型，再用 HHblits 比较、以概率和覆盖筛边、MCL 合并。 | **同源分组直接先例**<br>输出蛋白家族。经验阈值不证明功能等价，不能据此在家族中只留一条。 | [Protein clustering](https://pmc.ncbi.nlm.nih.gov/articles/PMC9258230/)<br>`W095` |
| 12　[Libbrecht、Bilmes、Noble，Repset](https://doi.org/10.1002/prot.25461)<br>2018-02-01 在线 · 期刊方法 | 代表集优化同时研究设施选址和冗余目标，以 SCOPe 结构域家族覆盖、到最近代表的一致性等评价。 | **选择数学形式先例**<br>先例已涉及相似度变换、组合目标和按预算画覆盖曲线。结构家族覆盖不能替代底物谱覆盖。 | [方法及图 3–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC5835207/)<br>`C03 E01 E04 W174` |
| 13　[Nguyen 等，家族内子模代表选择](https://doi.org/10.1038/s41598-025-85165-1)<br>2025-01-07 · 期刊方法 | 在已有酶家族里选多个代表，并将代表作为 BLAST 查询，考察找回同家族成员及排除其他家族的能力。 | **选择和可变数量先例**<br>找回家族成员与覆盖细反应不同。部分流程在选样中用到检索结果，独立测试应预留。 | [方法及图 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11707169/) · [2025-03-10 致谢勘误](https://www.nature.com/articles/s41598-025-93128-9)<br>`C04 E01 W139 W174` |

## 从共同祖先到精细功能

| 文献与日期 | 文献实际做了什么 | 与本项目的关系和边界 | 复核线索 |
|---|---|---|---|
| 14　[Littmann 等，嵌入细分 FunFam](https://doi.org/10.1093/bioinformatics/btab371)<br>2021-10 卷期 · 期刊方法 | 使用基于 ProtBERT 的 PB-Tucker 和 DBSCAN 再拆已有 FunFam，并与随机聚类比较 EC 纯度，还检查了结合注释。 | **PLM 细分直接先例**<br>已经验证先分群再用嵌入精分。子簇注释纯度和一个受限代表集的覆盖率不同。 | [PubMed 摘要及全文入口](https://pubmed.ncbi.nlm.nih.gov/33978744/)<br>`C06 E06 W061` |
| 15　[Lee 等，GeMMA](https://doi.org/10.1093/nar/gkp1049)<br>2009-11 在线，2010 卷期 · 期刊方法 | 在大超家族内分功能亚家族，评估对 11 个结构基因组学候选超家族的建模覆盖。 | **分层和任务先例**<br>建模可覆盖性与实测功能多样性不同。 | [图 10 及靶点选择分析](https://pmc.ncbi.nlm.nih.gov/articles/PMC2817468/)<br>`W052 W102` |
| 16　[Das 等，FunFHMMer](https://doi.org/10.1093/bioinformatics/btv398)<br>2015-07-02 在线 · 期刊方法 | 按保守位点和特异性决定位置判断聚类树分割，构建超家族内的功能家族。 | **自适应功能细分先例**<br>按功能证据切树已存在。仍需决定总名额和具体序列。 | [方法原文](https://academic.oup.com/bioinformatics/article/31/21/3460/194878)<br>`W102` |
| 17　[Bordin 等，CATH-eMMA](https://doi.org/10.1002/pro.5140)<br>2024-09 卷期 · 期刊方法 | 先以高相似簇代表构建低成本的嵌入或结构距离关系树，回填成员再划分 FunFam。 | **分层和表征先例**<br>计算中间代表与最终筛选的代表不同，原文还讨论了纯度取舍。 | [图 4、图 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11325189/)<br>`C05 E06 W034` |
| 18　[Sillitoe 等及 CATH 4.4，功能家族结构代表](https://doi.org/10.1093/nar/gks1211)<br>2012-11-29 在线、2025 卷期 · 数据库论文 | 一个同源超家族可包含多种功能家族。数据库提供可用的结构代表，并可比较不同功能家族的代表结构。 | **代表层级先例**<br>选取有质量要求的结构域结构，和任意输入 FASTA 的总预算抽样有区别。 | [2013 图 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC3531114/) · [CATH 4.4](https://doi.org/10.1093/nar/gkae1087)<br>`W043 W182` |
| 19　[Knutson 等，TuLIP](https://doi.org/10.1002/pro.3112)<br>2017-03-08 在线 · 期刊方法 | 在有结构信息的超家族里，以活性位点特征进行功能相关分组，再联系更多序列。 | **局部位点先例**<br>已有结构和活性位点提供强信息。对无位点知识的输入应独立分层。 | [活性位点聚类方法](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368075/)<br>`W080 W118` |
| 20　[Eggerichs 等，A²CA](https://doi.org/10.1038/s42004-024-01207-1)<br>2024-06-03 · 期刊实验 | 结合多序列比对、系统树和催化口袋第一层残基性质，从 292 条序列中挑选 8 条酶。 | **功能导向取样先例**<br>需要已有口袋或家族知识。研究对象为特定催化体系。 | [论文](https://www.nature.com/articles/s42004-024-01207-1)<br>`W108 W197` |

## 以实验衡量家族内的功能差异

| 文献与日期 | 文献实际做了什么 | 与本项目的关系和边界 | 复核线索 |
|---|---|---|---|
| 21　[Helbert 等，CAZy 的远缘分支筛选](https://doi.org/10.1073/pnas.1815791116)<br>2019-03 卷期 · 期刊实验 | 作者针对未表征亚家族、与已知家族关系远的成员及未分类序列选样，实际制备 564 种蛋白用于筛查。 | **生物学目标直接先例**<br>跨多个家族，有已知 CAZy 体系与明确的候选优先级。新颖性发现和数据库全面覆盖的权重不同。 | [实验设计、表格与讨论](https://pmc.ncbi.nlm.nih.gov/articles/PMC6442616/)<br>`W090 W098` |
| 22　[Lebreton 等，GH2 功能亚家族](https://doi.org/10.1186/s13068-025-02669-8)<br>2025-07-09 · 期刊实验 | 对 GH2 用网络和紧密中心性分出 23 个亚家族，选择 4 个尚未表征的亚家族共 7 个成员进行生化表征。 | **生物学目标直接先例**<br>紧密中心性在此帮助选择网络分割尺度。不能据此断言每个候选都按中心性自动排名。 | [家族划分与生化表征](https://pmc.ncbi.nlm.nih.gov/articles/PMC12243196/)<br>`C18 W092 W098` |
| 23　[Huang 等，HAD 超家族底物谱](https://doi.org/10.1073/pnas.1423570112)<br>2015-04-06 在线 · 期刊实验 | 在超家族范围使用序列网络、结构和分类分布挑选目标，最终对二百多种酶测底物活性。 | **生物学目标与评价先例**<br>最初入选的目标数与最终有活性矩阵的蛋白数不同。 | [Target selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC4413258/)<br>`W025 W060` |
| 24　[Bastard 等，DUF849](https://doi.org/10.1038/nchembio.1387)<br>2013-11-17 在线，2014 卷期 · 期刊实验 | 在功能未知或认识有限的家族中以代表蛋白探索活性，报告 14 种潜在新催化活性。 | **未知家族验证先例**<br>已对家族的反应类型提出假设，结论不能外推为所有未知蛋白均可分辨。 | [论文摘要](https://pubmed.ncbi.nlm.nih.gov/24240508/)<br>`W012 W196` |
| 25　[Chiang 等，VAE 潜空间选样](https://doi.org/10.1073/pnas.2608891123)<br>2026-09-01 · 期刊实验 | 在酶家族内训练变分自编码器，检验功能分布、与相似性网络的区别，并用潜空间指导未知酶表征。 | **表征与选样先例**<br>家族专用表示也值得比较。未核实跨家族总预算下的自动选样基准。 | [结果和案例](https://pmc.ncbi.nlm.nih.gov/articles/PMC13552915/)<br>`W030 W096` |
| 26　[Berger 等，亚胺还原酶库](https://doi.org/10.1038/s41467-026-76869-7)<br>2026-08-22 在线 · 期刊实验 | 从文献和同源检索收集并筛选候选，在 1,555 条候选中初选 115 条，后续以实测结果等信息迭代扩充。 | **多样性与迭代选样先例**<br>后续各轮获得新增实验数据，和无反馈单轮抽样的比较必须分开。 | [Screening strategy](https://pmc.ncbi.nlm.nih.gov/articles/PMC13594329/)<br>`W188 W198` |

## 较早的算法、数据库与公开方法

| 文献与日期 | 文献实际做了什么 | 与本项目的关系和边界 | 复核线索 |
|---|---|---|---|
| 27　[May，多重比对内选择代表集](https://doi.org/10.1093/protein/14.4.209)<br>2001-04 · 期刊方法 | 根据多序列比对各列的变异信息衡量代表性，先取代表对再贪心增加序列。 | **可变数量与信息保留先例**<br>没有统一固定一致性门槛也可用序列变异选代表。保留全比对变异与保留功能不同。 | [摘要](https://pubmed.ncbi.nlm.nih.gov/11391012/) · [勘误](https://doi.org/10.1093/protein/14.12.1053)<br>`E04 W111` |
| 28　[Thomas 等，PANTHER](https://doi.org/10.1101/gr.772403)<br>2003-09 · 数据库论文 | 以 HMM、序列比对和家族树组织功能家族与亚家族。 | **分类先例**<br>层次式组织功能已很成熟，输出重点是分类。 | [家族和亚家族分类](https://genome.cshlp.org/content/13/9/2129)<br>`W152 W183` |
| 29　[ProtoNet 的全局树和功能切分](https://doi.org/10.1186/1471-2105-5-196)<br>2004-12-14、2014-09-01 · 期刊方法 | 从全局相似性层次树出发，在后续研究中按注释信息选择合适的分割层次。 | **自适应分群先例**<br>使用外部标签与无标签情形有别。按不同层次切树已有文献先例。 | [划分准则](https://doi.org/10.1093/bioinformatics/btu478)<br>`W203 W215` |
| 30　[Yeung 等，嵌入树](https://doi.org/10.1093/bib/bbac619)<br>2023-01 · 期刊方法 | 将嵌入关系构造成邻接树，观察大型超家族的功能分群。 | **PLM 细分先例**<br>把 PLM 向量建树后抽取各分支中心，需要与已有树构建和抽样组合对比。 | [摘要](https://pubmed.ncbi.nlm.nih.gov/36642409/)<br>`E05 W181` |
| 31　[美国公开申请 US20210257056A1](https://patents.google.com/patent/US20210257056A1/en)<br>2021 · 专利申请公开文本 | 在 HMM 候选中聚类后取 HMM 最高分成员，并另以代表网络构建更宽的候选组。 | **流程描述先例**<br>公开示例可说明方法思路已有披露。未评估权利要求、有效性和开放实施问题。 | 实施例 9、10<br>`W056` |

## 检验数据、反例和参照方法

| 文献与日期 | 文献实际做了什么 | 与本项目的关系和边界 | 复核线索 |
|---|---|---|---|
| 32　[Brown 等，SFLD 分层参照集](https://doi.org/10.1186/gb-2006-7-1-r8)<br>2006-01-31 · 原始数据论文 | 历史版本含 5 个超家族、91 个家族、4,887 条序列。大类是共同祖先及共享的机制特征，细类依据具体反应，标注证据等级不齐。 | **评价资源**<br>需标清实验支持、推断与未知。只用同一来源的亚家族训练又测试容易高估结果。 | [Table 1 和附表](https://pmc.ncbi.nlm.nih.gov/articles/PMC1431709/)<br>`W159 W160 W161` |
| 33　[Goldman 等，家族内酶与底物活性矩阵](https://doi.org/10.1371/journal.pcbi.1009853)<br>2022-02-10 · 数据整理与基准论文 | 整理六项酶研究的测量矩阵，包括 BKACE、酯酶和磷酸酶。同一研究内可以比较底物活性组合。 | **评价资源**<br>不同研究的底物、阈值和实验条件不完全相同。各矩阵内单独评价后再取平均。 | [表 1](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009853#pcbi.1009853.t001) · [公开数据仓库](https://github.com/samgoldman97/enzyme-datasets)<br>`W036 W093` |
| 34　[Seffernick 等，高相似异功能反例](https://doi.org/10.1128/JB.183.8.2405-2410.2001)<br>2001-04 · 期刊实验 | 论文报告两种酶有 98% 序列一致性，却催化不同反应。 | **生物学反例**<br>单一反例证明存在例外，无法估计全库发生率。 | [PubMed](https://pubmed.ncbi.nlm.nih.gov/11274097/)<br>`W172` |
| 35　[Addou 等，家族特异的功能迁移界限](https://doi.org/10.1016/j.jmb.2008.12.045)<br>2009-03 卷期 · 期刊研究 | 在 CATH-Gene3D 考察结构域、家族和功能定义对按一致性迁移功能的影响。 | **生物学依据**<br>全局阈值可有统计价值，具体家族和标签仍影响可靠性。 | [摘要](https://pubmed.ncbi.nlm.nih.gov/19135455/)<br>`W105` |
| 36　[Kabir 等，低一致性同源评测](https://doi.org/10.1093/bioadv/vbae119)<br>2024-08-17 · 基准论文 | 在所测 SCOPe 任务中 HHblits 的 AUPRC 领先，前列命中等指标呈现不同排序。 | **反向证据**<br>不能预设 PLM 在远缘同源和功能保留上都胜过 profile。 | [结果](https://pmc.ncbi.nlm.nih.gov/articles/PMC11344590/)<br>`W104 W182` |
| 37　[Liu 等，序列与结构检索评测](https://doi.org/10.1186/s13059-026-04201-z)<br>2026-07-15 · 基准论文 | 把低一致性检索命中的 GO 分子功能一致性与结构层级、结构域复杂性等分开比较。 | **互补证据**<br>检索命中的标签相似度和有限代表集的功能覆盖是两种问题。 | [图 4 与方法](https://link.springer.com/article/10.1186/s13059-026-04201-z)<br>`W158 W160` |
| 38　[Vinod 等，功能多样性的长尾](https://doi.org/10.64898/2026.08.14.744703)<br>2026-08-18 · 预印本摘要 | 不同聚类配置能为部分单例找回关联，单例还可能携带常规聚类漏掉的结构域信号。 | **动机与限制**<br>单例有信息不代表每条都是稀有功能，也不能一律删除。 | [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.08.14.744703v1)<br>`W074` |
| 39　[Buchfink 等，DIAMOND DeepClust](https://doi.org/10.1038/s41592-026-03030-z)<br>2026-03-24 · 期刊方法 | 原文的深度聚类实验中有不预设最低一致性的配置，仍有限制比对显著性和覆盖的标准。 | **必要对照**<br>不能把传统方法全部描述为固定序列一致性阈值。 | [原文](https://www.nature.com/articles/s41592-026-03030-z)<br>`W139` |
| 40　[跨领域的代表选择及群体覆盖](https://doi.org/10.4230/LIPIcs.ICDT.2021.13)<br>2021、2024 · 算法论文 | 已有方法研究分组名额下的最大最小距离，以及资源限制下兼顾整体效用与各组代表性。 | **数学框架先例**<br>跨领域也有按组分配名额的做法。需要明确新的生物学信息及验证。 | [ICDT 2021](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICDT.2021.13) · [TMLR 2024](https://openreview.net/pdf?id=0Hm01Vc8zT)<br>`W145` |
| 41　[Markin 等，PARNAS](https://doi.org/10.1093/sysbio/syad028)<br>2023 · 算法论文 | 在给定树上以广义 k-medoids 和距离半径选代表。 | **系统树对照**<br>在进化距离上优化，需检查和功能分化是否一致。 | [方法摘要](https://pubmed.ncbi.nlm.nih.gov/37208300/)<br>`W110` |
| 42　[Sokolova 等，酶家族功能多样性综述](https://doi.org/10.1002/cbic.70568)<br>2026-10-09 在线 · 综述 | 总结从同源候选、系统树或网络分组、组内选中心到补充位点和分类多样性的常见做法，也讨论嵌入聚类。 | **领域现状**<br>适合判断宽泛方向已有大量先例。综述不能替代原始论文的性能数据。 | [§3.1 Selection of Enzymes](https://pmc.ncbi.nlm.nih.gov/articles/PMC13653115/)<br>`E09 W001 W128` |
| 43　[Pereira 等，大规模蛋白聚类综述](https://doi.org/10.1016/j.sbi.2025.103078)<br>2025-06-13 在线 · 综述 | 概括序列、结构及表示学习对蛋白聚类的影响。 | **领域现状**<br>用来检查候选方法的覆盖面。 | [PubMed](https://pubmed.ncbi.nlm.nih.gov/40517452/)<br>`C05 W175` |
| 44　[nf-core/proteinfamilies](https://doi.org/10.1093/gigascience/giag009)<br>2026 · 流程论文 | 从大规模输入生成家族、建立家族模型并整合注释。 | **第一阶段工程先例**<br>可以构成混合输入的分组基线，单凭分组不能证明抽样保留了功能。 | [GigaScience](https://academic.oup.com/gigascience/article/doi/10.1093/gigascience/giag009/8435307)<br>`W201` |
