set -eu
source src/env.sh
p=data/$1
if [ ! -s "$p/paper.tsv" ];then
blastp -db $p/blastdb -query $p/seq.fa -dbsize 100000000 -evalue 0.01 -max_target_seqs 5000 -max_hsps 1 -num_threads 12 -outfmt "6 qseqid sseqid pident evalue bitscore qstart qend sstart send" -out $p/paper.tmp
mv $p/paper.tmp $p/paper.tsv
fi
wc -l $p/paper.tsv;date

