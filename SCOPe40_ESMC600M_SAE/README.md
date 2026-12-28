# SCOPe40 代表序列与远缘检索

2026-12-20 · 在 server-via-jumper 的 /mnt/yizhou/ai_coresets/sae 运行。入口是 REPORT.html 或 REPORT.md，正文数据均取自同目录 results。解压后保持相对路径，方便查看原始数据。

## 结果文件

- results/test 对应测试集，results/all 含开发和测试集，results/dev 为参数筛选。
- results/all/sameQ_FF.fa 与配套 TSV 为 SAE 共现配额加 SAE 最远点，coreset.fa 为原始共现选择，prop_FF.fa 用剩余大小分配名额。每个文件 6,107 条。名单不含分数阈值承诺，weight 表示簇大小除以名额。
- overview.csv 的 P、R、hit、kept1、kept2 属于留出查询实验，retrieval_k 为检索预算。k、hits、Fcov 属于完整分区的家族覆盖实验。空值为该表未合并的结果。
- open_summary.csv 为直接排名，rank_summary.csv 仅看已知跨家族且一致性低于 20% 的候选。四个口径合并在 four_conditions.csv。各自有逐查询和差值表。open_ci 的方向为 A 减 B，rank_ci 和 selection_interval 为原共现选择减参照，family_FF_ci 为配额＋最远点减参照。条件差值见 conditions_ci。
- top5.csv.gz 保存部分重点方法和未压缩对照逐查询前五名。q、target、i、j 为当前分区内的零起始行号。labels.tsv 没有表头，依次为行号、SCOPe ID、分类、长度。retrieval_sets.npz 的 q 是留出的全部域，train 为候选域，其余键为每次选中的分区行号。family_sets.npz 为完整分区的等量代表。positive_pid.csv.gz 是未压缩的正例，negative_pairs.csv.gz 是聚类误合并候选。
- SAEjoint 或 joint 是原共现方案，sameQ_FF 为同配额最远点，sameQ_FL 为同配额设施选址，prop_FF 为按剩余大小分配。C27c 表示中心化后归一化的残基均值，C27 为直接归一化，SAE 为峰值归一化。sameQ_C27FF 选点用中心化 ESMC 与零截断相似度，排名器独立指定。Protected、HybridFF 为 V2 缓存。
- matched_pairs 中 type 0、1、2、3 分别表示同家族、同超家族不同家族、同 fold 不同超家族、不同 fold。candidate_edges 的 bothPure 和 sameSF 只作事后分析，sameSF 要在 bothPure 为真时解读。low.csv 为聚类对指标。

## 在原服务器复算

结果包可离线审阅，复跑依赖上次项目的输入和缓存。包不分发模型、峰值张量、完整 BLAST 和 HH 搜索文件。upstream.sha256 为所用上游文件的核对清单。运行以下命令会重新生成同名结果。建议先保留原始包。

~~~bash
cd /mnt/yizhou/ai_coresets
source src/env.sh
export PYTHONPATH=sae/src:src:v2/src
sha256sum -c sae/upstream.sha256
sha256sum -c sae/features.sha256
# 若需重新推理，使用原 mamba 环境和缓存的两个权重
# "$E/Shenzhen_GLM/bin/python" sae/src/embed.py
"$PY" sae/src/pairs_sae.py test
"$PY" sae/src/paired.py
for sp in dev test all
do
  for step in cluster stages select_sae audit_sae
  do
    "$PY" "sae/src/$step.py" "$sp"
  done
done
for sp in test all
do
  for step in retrieval unrestricted check known
  do
    "$PY" "sae/src/$step.py" "$sp"
  done
done
for step in family reference summary
do
  "$PY" "sae/src/$step.py"
done
~~~

权重版本见 src/embed.py、src/fetch.sh 和 weights/archive.json。SAE 镜像清单列出 LFS 标识，模型推理前额外校验两个权重。若更换 GPU 或精度，微小的并列顺序可能变化。versions.txt 是上游运行环境，当前 ESMC 版本见 logs/model，数值计算在 proteinclustertools 环境中执行。V2 基线重选逻辑见 src/paper_probe.py。聚类完全基于已有 HH 命中和本轮特征。复算脚本默认在服务器项目根目录执行。

