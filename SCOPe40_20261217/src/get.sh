set -e
u=https://scop.berkeley.edu/downloads/scopeseq-2.08/astral-scopedom-seqres-gd-sel-gs-bib-40-2.08.fa
curl -fsSL --retry 2 --max-time 150 "$u" -o data/astral40.fa
echo "$u" > data/source.url
head -3 data/astral40.fa; grep -c '^>' data/astral40.fa; sha256sum data/astral40.fa > data/source.sha256
