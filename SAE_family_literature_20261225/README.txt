蛋白质语言模型 SAE 与家族分类 ｜ 检索说明
检索日 2026 年 12 月 25 日，Asia/Shanghai。检索区间从 2024 年 1 月 1 日至检索日。日期优先注明所引用的发表版、预印本版或数据库收录时间。预印本的首次公开日期与 DOI 中的日期可能不同。仅写到月或年的记录不补写日。

SAE_family.html 可离线全文筛选，链接指向原文。SAE_family.csv 含相同题录和中文笔记。SAE_family.ris 供文献管理器导入，作者用姓及首字母，会议录使用会议页。条目 34 按数据资源收录。期刊版与预印本合并为一项。期刊和会议的状态按所引版本记载，未对所有预印本另行确认后续发表状态。部分只核实原始摘要，逐条标注。

检索方法
queries.csv 与 search/ 保存三库成功请求的检索式、链接及精简题录。7 个结果集累计 487 条，DOI 小写去前缀、无 DOI 用标题去标点作为键后约 341 条。Crossref 仅取各检索最相关的前 120 条。数据库收录不一致，且同一研究的不同版本可能有多个 DOI。部分附加请求超时或服务限流，未计入。脚本 query.py、supplement.py 保存尝试的检索组。metadata.py 用于核对题录作者与公开数据元信息。

另用公开网页及 arXiv 全文检索，查 PMLR、OpenReview、bioRxiv、PMC、期刊官网、作者代码与模型卡。补检组合包括
("sparse autoencoder" OR "sparse autoencoders" OR "SAE features" OR InterPLM OR InterProt OR ProtSAE) AND
("protein family" OR family-specific OR "domain selectivity" OR Pfam OR clan OR InterPro OR CATH OR SCOPe OR superfamily OR "remote homology" OR clustering OR "set cover" OR "enzyme function")
以及 ESMC-600M、ESMC-6B、ESM-2 分别搭配 Jaccard、retrieval、clustering、HHsearch、HHblits、protein representatives、SAE、linear probe 的组合或关键词追查。网页补检含数据库初检之外的记录，以上条数不是全文筛选流程的总分母。本文属于针对研究问题的范围性检索，无法保证穷尽未收录、新近或题名摘要未提及 SAE 的工作。

纳入与排除
A 直接分析家族成员、家族聚类或特定类别边界。B 结构域、注释、家族内部激活和用 SCOPe 训练。C 专门序列分类、功能与配对任务。D 机制与对照，含跨层转码器和带 SAE 对照的其他方法。E 性质预测延伸阅读。F 不以 SAE 做家族分类的比较对象和综述。G 单独的数据与代码。未将普通自编码器、稀疏注意力、无关 SAE 缩写、仅核酸模型、仅一般生物图像模型、转载或重复题录计作 PLM-SAE 家族分类。限定研究问题相关性，外围应用为选读。
数值保留作者任务、版本和分母。表内数字取自论文或作者报告，不表示做过独立复现。第 14 项复算只检查数字在同分母假设下的相容性。项目对照摘自 12 月 20 日已完成的本地结果，未重跑。