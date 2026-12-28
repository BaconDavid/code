set -eu
mkdir -p results/msa
mafft --thread 3 --auto ref/vpod.fasta > results/msa/all.fasta 2>mafft.log
echo "mafft success"
python -u runner.py explain --sequences-dir embed --anchors-dir anchors --repr-space results/esm_comp --out-dir results/msa --prefix vpod --alignment-file results/msa/all.fasta --tree results/esm_tree/tree.pkl --nodes ROOT --PLM facebook/esm2_t36_3B_UR50D --preload-device cuda --use-cuda True --verbose False > explain.log 2>&1 || { tail -18 explain.log; exit 1; }
python -c "import numpy as np; print(np.load('results/msa/vpod_ROOT.npy').shape)"
