set -e
export PYTHONPATH=src:v2/src
"$PY" v2/src/blocks.py "$1"
p=v2/$1
k=$(grep -c '^>' "$p"/primary.fa)
"$PY" v2/src/standalone.py "$p"/inputs.npz "$p"/auto_check.tsv
"$PY" v2/src/standalone.py "$p"/inputs.npz "$p"/primary_check.tsv --k "$k"
"$PY" v2/src/verify.py "$1"

