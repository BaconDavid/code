#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source src/env.sh
mkdir -p logs data results tmp
mode="${1:-cached}"
if [ "$mode" = full ]; then
  if [ ! -s data/astral40.fa ];then bash src/get.sh;fi
  echo 'e6d3213b38225f617966686809fa5531f0de6a7d00d01692477476a1493ab037  data/astral40.fa'|sha256sum -c -
  "$PY" src/prep.py
  "$E/ESM3/bin/python" src/embed.py
  for a in dev test all; do
    if [ ! -s data/$a/mm.tsv ];then bash src/mm.sh "$a"; fi
    bash src/search.sh "$a"
    bash src/paper_search.sh "$a"
    bash src/hh.sh "$a"
  done
  "$PY" src/parse.py dev test all
  "$PY" src/tune_groups.py
  "$PY" src/coreset.py
  "$PY" src/adaptive.py
  "$PY" src/freeze.py
  sha256sum results/{adaptive,groups,protocol,select}.json >results/frozen.sha256
elif [ "$mode" = cached ];then
  sha256sum -c results/frozen.sha256
else
  echo "Use full or cached";exit 2
fi
"$PY" src/baselines.py
for a in dev test all; do
  "$PY" src/bench.py "$a"
  "$PY" src/extended.py "$a"
  "$PY" src/controls.py "$a"
  if [ "$a" != dev ];then
    "$PY" src/remote.py "$a"
    "$PY" src/negatives.py "$a"
  fi
done
"$PY" src/radius.py
for a in dev test all;do
  for script in ablate thresholds hh90 finish; do "$PY" src/"$script".py "$a"; done
done
"$PY" src/audit.py
"$PY" src/plot.py

