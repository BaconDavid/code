# 带权序列 coreset 原型

报告为 REPORT.html，公式用 MathML。建议从 all/auto.fa、all/auto_assignment.tsv、all/auto_quota.csv 以及 all/loss_curves.csv 开始看。primary 是与旧版 Radius 等预算的对比，auto 是价格自动定量。assignment 中 weight 大于零即入选，权重含自身，未入选行保留去向。不要用不同数据划分的簇编号直接连接。价格是开发集规模校准结果，未保证适用于其他数据库。

## 离线重跑选择器

下载包里包含已聚类且不带 SCOPe 标签的簇内分数。进入本目录，在装有 numpy、pandas、scipy、scikit-learn、threadpoolctl 和 numba 的 Python 环境运行以下命令。服务器用的是已有 mamba 环境 proteinclustertools。各库版本见 versions.txt。

```bash
python src/standalone.py all/inputs.npz my_auto.tsv
python src/standalone.py test/inputs.npz my_fixed.tsv --k 4614
python src/standalone.py dev/inputs.npz my_price.tsv --price 5
```

输出行按簇排列。与交付的 assignment 文件比较时应先按 sid 排序。仅选代表无需 GPU、标签或全量 PLM。输入 npz 的 sid 是按簇连续存放的域标识，bounds 是各簇大小，data 的三个通道为第 15、26 层非负余弦与对称 BLAST 局部 identity。每个非单成员簇的 n×n 矩阵按行展平后拼接，单成员簇不占矩阵空间。第 33 层不提供给选择器。实现对大簇的合并搜索约为大小的三次方。本次最大簇 458 条，未评估更大规模。

## 从服务器缓存复算整个比较

完整工作区在 /mnt/yizhou/ai_coresets。上游是 data 和 results 文件夹，原始 PLM 权重、嵌入和搜索库不在本包。服务器根目录先加载 source src/env.sh，再设置 export PYTHONPATH=src:v2/src。各步都会写结果，在独立副本中复跑时须调整 env.sh 的目录。复算顺序见下。这里用 $PY 表示该解释器。

```bash
$PY v2/src/engine.py
for sp in dev test all; do $PY v2/src/compare.py "$sp"; done
for mode in pair raw tight seed link; do $PY v2/src/guard.py "$mode"; done
$PY v2/src/freeze.py
for sp in dev test all; do $PY v2/src/finalrun.py "$sp"; done
$PY v2/src/validate.py
for sp in test all; do
  for cmd in repeat addcheck paper_probe; do $PY v2/src/"$cmd".py "$sp"; done
done
for sp in dev test all; do
  $PY v2/src/example.py "$sp"
  bash v2/src/standalone_test.sh "$sp"
done
```

## 目标函数与审计

- src/engine.py 实现第一轮 masked response 与 strongest deletion，src/guard.py 的 branch 计算新目标及逐步代价，dynamic 执行簇间预算 DP。src/finalrun.py 写出同预算、自动预算、消融和对照。开发集选择第一轮的分数为 0.5 Fcov + 0.2 W2 − 0.15 valMass − 0.15 valDel，第二轮为 Fcov + 0.15 W2 − 0.055 valMass − 0.055 valDel。W2 是多家族超家族中保留至少两个已知家族的比例。对应 dev_grid.csv 与 guard_grid.csv。全局常数价格在 0.001 至 50 的 301 个对数等距点中寻找开发集总数最接近 1466 的一个。
- primary.csv 给出固定预算的家族覆盖和同簇同配额对照。global.csv 是论文基线各次的均值。low_identity.csv 记录按序列对与按超家族统计。intervals.csv 为家族覆盖率配对差。NoBranch 不使用删空项，NoBackup 仅关闭删除项，NoMask 关闭两个遮蔽信号项及额外远缘加权。NoPLM 同时改变近邻和转移规则。OldRadius 沿用旧名单重算两层近邻权重，RadiusNative 保留其原始分配。MMD 为响应矩阵列构成特征的等权核均值逐步逼近，FL 使用相同的 A 矩阵。对照未逐个等量调参。
- probe2.csv、probe_ci.csv 为留出查询的信号及同簇标签误差。label_del 只看簇内至少一条跨家族未命中关系的查询，标签计数分母为原始目标加 1。support_ci.csv、support_by_query.csv 把范围扩展到全部候选簇，直接按全局 identity 低于 20% 的 SCOPe 跨家族标签计数。external_labels.csv 额外限制了 BLAST 未命中。PLM 误差与真实标签保留是不同问题。selection.csv、query.csv 仅用于第一轮归档。
- 留出方案保证查询不入选，查询的 PLM 分数行列不参与簇内合并，但沿用先前分组和中心化，非完全独立。BLAST 未命中按原始库双方向 E 值 0.01 筛选。一切家族相关结果均在选择后评估。logs/validate 记录数值与分配检查，logs/verify* 记录脱离标签后的重跑核对。服务器保存更多日志和逐次数组。独立选择脚本首次读取缺省评测层时报错，已修复，输入只使用第 15、26 层和 BLAST。

