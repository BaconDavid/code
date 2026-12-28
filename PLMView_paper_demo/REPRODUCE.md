# VPOD 复跑与核对

从 `PLMView_paper_demo/` 开始。只看结果可直接打开 `run/results/`，无需安装模型。文件名前缀 `archive` 表示从作者发布的相似度矩阵建树，`esm` 表示用同一批序列和锚点重新计算 ESM2-3B 表示、相似度和树。两条流程的树、投影参数与比对列号分别使用。

## 1. 离线核对作者归档

数据来源为 [Zenodo 记录 20555097](https://doi.org/10.5281/zenodo.20555097)，清单见 `data/zenodo.json`。在同级新目录运行以下命令，后续步骤继续用这个终端。此步只需 Bash 和 Python 3 标准库。

```bash
set -e
DEMO="$(pwd -P)"
mkdir ../vpod_replay
cd ../vpod_replay
mkdir data ref results embed anchors
cp "$DEMO"/run/*.py "$DEMO"/run/*.sh "$DEMO"/archive_check.py .
cp "$DEMO"/data/VPOD_wt.zip .
ln -s ../VPOD_wt.zip data/VPOD_wt.zip
cp "$DEMO"/data/{repr_space_mat.pt,anchors_used.txt,sequences_used.txt,vpod.fasta,vpod_anchors.fasta} ref/
python3 -B - <<'PY'
from pathlib import Path
from zipfile import ZipFile
from hashlib import md5
archive = Path('VPOD_wt.zip')
assert md5(archive.read_bytes()).hexdigest() == 'aa79e367c2d9c5153611b04e3e372f05'
with ZipFile(archive) as z:
    for f in Path('ref').iterdir():
        folder = 'input' if f.suffix == '.fasta' else 'PLMV_comparison'
        assert f.read_bytes() == z.read(f'VPOD_wt/{folder}/{f.name}'), f.name
print('VPOD_wt.zip 与 5 个输入文件核对通过')
PY
python3 -B archive_check.py
```

`archive_check.py` 从压缩包读取树、FASTA 和数值型 NPY，重新计算各分叉两组均值与功能分数，写入新目录的 `archive_summary.json`。可与示例目录同名文件核对。已附的 `I277_lesson.json` 是 I277 的独立展示数据，行顺序为先左后右，列号从 1 开始。功能分数按论文用左减右，作者绘图脚本用右减左。

## 2. 准备运行环境

在已有原仓库和 `glm` 环境的 Linux 主机上设置下列路径。将 `PLMBASE` 替换为原仓库绝对路径，目录内应有 `src/`、`deps/` 及与当前 Python 匹配的已编译 CPU Cython 比对扩展。

```bash
conda activate glm
export PLMBASE=/path/to/PLMView
export PYTHONPATH="$PLMBASE/deps:$PLMBASE/src:$PLMBASE"
```

本次版本见 `run/versions.txt`，含主要源码和 MuLAN 权重的 SHA-256。Python 包为 torch 2.1.1+cu121、fair-esm 2.0.0、NumPy 1.23.5、Biopython 1.79、scikit-learn 1.7.0、SciPy 1.10.1、ete3 3.1.3。外部程序为 BLAST+ 2.5.0+ 和 MAFFT 7.526。版本文件未记录 Python 小版本。原仓库、编译扩展和模型缓存需另备。

## 3. 从作者矩阵建树与复核 SSN

```bash
bash ssn.sh
python "$PLMBASE"/src/PLMV_tree_SCUT.py --repr-space ref --out-dir results/archive_tree --seed 42 --verbose False
python summary.py archive
```

- `ssn.sh` 依赖 `makeblastdb`、`blastp`、Biopython、NumPy 和 SciPy。它从 `ref/vpod.fasta` 独立构建序列相似性网络并进行平均连接聚类。已存 `results/ssn/{nbs.npz,order.txt,average.nhx}`。只复核作者矩阵可跳过此步，随后摘要将略过本次 SSN 结果。
- 原仓库建树脚本读取 `ref/` 中的矩阵和两个名称列表。此步无需重新生成嵌入。树见 `results/archive_tree/tree.nhx`。接着 `summary.py archive` 使用本次建树产生的 `tree.pkl` 及根目录的 `VPOD_wt.zip`，核对投影坐标、阈值和子树成员。

## 4. 从序列复跑 ESM2-3B

这部分使用 CUDA。脚本启动时检查至少 16 GiB 空闲显存。fair-esm 使用本地缓存 `~/.cache/torch/hub/checkpoints/esm2_t36_3B_UR50D.pt` 及配套的 `esm2_t36_3B_UR50D-contact-regression.pt`。MuLAN 权重位于 `$PLMBASE/src/cons_models/Mulan/mulan_esm.ckpt`。完整流程先执行第 3 节的三条命令。

```bash
bash emb.sh
bash compare.sh
python summary.py esm
python pair.py
bash explain.sh
python profile.py
python ablation.py
```

| 步骤 | 依赖与操作 | 已保存的输出（相对 `run/results/`） |
|---|---|---|
| `emb.sh` | 读取两份 FASTA，提取第 36 层残基表示。生成 `embed/`，在 `anchors/` 创建 203 个软链接 | 中间嵌入仅复跑时生成 |
| `compare.sh` | 依赖嵌入、MuLAN 和 CPU 比对扩展。重写工作目录的 `runner.py`，以 `weights_only=True` 读取 MuLAN 权重，调用原仓库比较与建树脚本 | `esm_comp/` 的名称列表与日志、`esm_tree/tree.nhx` |
| `summary.py esm` | 读取新矩阵及本次生成的树，核对根节点的截断 SVD。两条流程使用相同后缀 | `{archive,esm}_R.csv`、`*_root.csv`、`*_svd.npz`、`*_stats.json`、`*_VPOD_1195.csv` |
| `pair.py` | 读取嵌入、MuLAN 和 `esm_stats.json`，复算单对比对路径并检查残基分数之和 | `pair.npz`、`pair.json`、`pair_path.csv`、`anchor_m.csv` |
| `explain.sh` | 用 MAFFT 对全体序列比对，调用 `runner.py explain`，依赖本次 ESM 树、矩阵与嵌入 | `msa/all.fasta`、`msa/vpod_ROOT.npy` |
| `profile.py` | 读取根节点摘要、比对、残基贡献和 `pair.npz`。最后还会读取 `ssn.sh` 产生的 `ssn/vpod.blast.tsv` | `msa/check.csv`、`msa/position.csv`、`msa/profile.json`、`pairmap.json` |
| `ablation.py` | 读取两条流程的 `*_svd.npz`、`*_stats.json` 以及 SSN 数组与顺序文件，依赖原仓库 SCUT 模块 | `ablation.csv`、`ablation.json` |

## 5. 无需 GPU 的快速检查

在新目录中直接读取已保存的结果。这里仅依赖 NumPy。

```bash
python - "$DEMO/run/results" <<'PY'
import sys, numpy as np
from pathlib import Path
root = Path(sys.argv[1])
for label in ('archive', 'esm'):
    with np.load(root / (label + '_svd.npz'), allow_pickle=False) as d:
        assert d['R'].shape == d['M'].shape == (364, 406)
        u2 = d['M'] @ d['Vt'][1] / d['S'][1]
        print(label, 'SVD 投影最大误差', np.max(np.abs(u2 - d['U'][:, 1])))
check = np.genfromtxt(root / 'msa/check.csv', delimiter=',', skip_header=1, usecols=(1,2))
print('各行残基贡献之和与树坐标的最大误差', np.max(np.abs(check[:,0]-check[:,1])))
PY
```

已存的 NPZ 和 CSV 足以复核投影。完整复跑需要本次新生成的树对象、ESM 矩阵、嵌入和 BLAST 明细，这些中间文件未随 `run/results/` 打包。仅将自己本次建树产生的 `tree.pkl` 交给摘要和解释脚本。
