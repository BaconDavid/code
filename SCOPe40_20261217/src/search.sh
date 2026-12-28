set -e
source src/env.sh
p=data/$1
echo "$1 $(date)"
if [ ! -s "$p/b.tsv" ]; then
makeblastdb -dbtype prot -in $p/seq.fa -out $p/blastdb
blastp -db $p/blastdb -query $p/seq.fa -evalue 0.01 -max_target_seqs 5000 -max_hsps 1 -num_threads 14 -outfmt "6 qseqid sseqid pident evalue bitscore qstart qend sstart send" -out $p/b.tmp
mv $p/b.tmp $p/b.tsv
fi
echo "blast done $(date)"

