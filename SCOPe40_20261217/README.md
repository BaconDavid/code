# SCOPe40 代表序列实验包

2026-12-17，原始目录位于 server-via-jumper 的 `/mnt/yizhou/ai_coresets`。先打开 REPORT.html，图和样式已嵌入。REPORT.md 是同一版文字。推荐的完整分配序列集在 results/all/Radius.fa。对应的 Radius_quota.csv 与 Radius_assign.tsv 给出每簇名额和每条序列的去向。完整输出保留在服务器。

## 复算

本次复用了服务器的 mamba 环境。src/env.sh 记录解释器和 HH-suite 数据路径，results/versions.txt 最后一行是本地 ESM‑2 模型校验值。没有往原环境安装包。运行前请为复算建立独立目录并复制 src 和输入，避免覆盖本次记录。src/env.sh 首行写有服务器原路径，迁移时请将该行改成副本路径，并根据机器调整环境变量。下载包内无模型权重或大型中间文件。

- 从缓存重新评估时，在服务器项目副本中运行 `bash src/reproduce.sh cached`。需要已有的 data/{dev,test,all} 输入、序列搜索结果、HH 命中、向量和 results 下冻结的四个 JSON 与 frozen.sha256。
- 从原始数据复算时，在含 src 的独立空目录中设置好相同软件环境、模型权重及字体，运行 `bash src/reproduce.sh full`。将下载官方 FASTA 并校验 SHA256，按顺序运行。原始实验有并行步骤，开发集 HH 检索使用 12 线程，统一脚本使用 16 线程。硬件和数值并列顺序可能影响个别结果。原始各阶段已运行，统一入口经语法检查，未从头再次执行。
- `src/audit.py` 检查输入摘要、划分、FASTA、同簇分配、预算及低 identity 对计数。`logs/audit` 为实际记录。开发集 HH 检索完成后旧脚本尾部有 shell 报错，已修正。用 parse.py 检查了三组 profile 的索引、长度、各域归属和自命中，见 logs/parse.log。
- `src/plot.py` 生成报告图。REPORT.md 记录本次实验，重复实验不会自动改写结论。

## 文件含义

每个集合目录名称为 dev、test 或 all。文件中所列的整数索引对应 data 下同集合 labels.tsv 的零基行号，压缩包内也提供索引映射。簇编号只在该集合及该聚类版本内有效。公开序列来源见 data/source.url，原文件摘要见 data/source.sha256。

|文件|含义|
|---|---|
|clusters.tsv|域 ID、SCOPe 层级标签和不同聚类的簇编号|
|summary.csv / all_raw.csv|固定预算均值和逐次结果，含补充论文基线|
|selection.csv|第一轮输出，保留每种方法自身的 extra、multiHit 等配额统计|
|thresholds.csv / factorial.csv|HH 阈值扫描与选择阶段是否用 PLM 的交叉实验|
|remote.csv / low_id.csv / hh90_low.csv|跨家族召回、误合并及 HH90 追加对照|
|radius.csv / radius_control.csv / radius_ablation.csv|自动定量、同预算或同配额结果、混合相似度消融|
|paired.csv / radius_paired.csv|Adaptive 或 Radius 减去对照，lo、hi 为覆盖率差区间|
|fixed_radius_hh90.csv|相同总数、相同簇内混合评分的 HH90 对照|
|Radius_assign.tsv|sid 是域 ID，group 为预测簇，representative 为其代表，selected 表示自己入选，score 为混合分数|
|Radius_quota.csv|size 为簇大小，selected 为入选数量|
|orders_plus.npz|服务器保存每种固定预算方法和重复的顺序，EveryCluster 只适用于 50%|

Fhit、SFhit 是已知家族和超家族覆盖个数，Fcov、SFcov 是比例。Fsingle 和 Fmulti 分别按仅一条和至少两条的已知家族计算。memberF 是已覆盖家族占已知域的比例。W2 是多家族超家族中至少两个不同已知家族被选中的比例。Fwithin 对这些超家族的家族覆盖率等权平均。crossP、crossR 只统计明确且不同家族的序列对。B³ 逐域统计其所在簇和真实超家族交集占各自大小的比例，再平均并取调和均值。HH 表示 HH95，Gate 表示 HH+PLM，Guard 表示弱命中互选。HH90 对照在单独 CSV。Repset-RP 在两个目标均用 Rankprop，Mix 只在设施选址用 Rankprop，Mix-L 再加长度。Matched 与 Blocked 分别为在相同混合相似度上做全局及屏蔽跨簇联系后的子模贪心。

SHA256SUMS 包含下载包内全部数据、脚本和报告的校验值。原始输入和大体积中间文件可在服务器查看。

