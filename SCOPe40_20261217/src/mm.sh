set -e
source src/env.sh
p=data/$1
mmseqs easy-search $p/seq.fa $p/seq.fa $p/mm.tsv tmp/mm$1 -s 7.5 -e 1 --max-seqs 2000 --threads 14 --format-output "query,target,pident,evalue,bits,qcov,tcov" -v 1
echo "MM done $(date)";wc -l $p/mm.tsv

