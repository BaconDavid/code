set -e
source src/env.sh
p=data/$1
if [ ! -s $p/db_a3m.ffindex ] || [ $(wc -l < $p/db_a3m.ffindex) -ne $(wc -l < $p/micro.tsv) ]; then $PY -u src/profiles.py $1; fi
cd $p
export OMP_NUM_THREADS=16
if [ ! -s db_cs219.ffindex ];then cstranslate -f -x 0.3 -c 4 -I a3m -i db_a3m -o db_cs219 > ../../logs/cs_$1.log 2>&1; fi
wc -l db*ffindex
if [ "$2" = test ]; then
 hhblits -i ../../tmp/a -d db -n 1 -cpu 2 -o sample.hhr -v 2 -Z 200 -B 1 -p 15
 head -22 sample.hhr
 exit
fi
if [ -s hits.ffindex ] && [ $(wc -l < hits.ffindex) -eq $(wc -l < db_a3m.ffindex) ]; then echo "Existing hits, checking in parse.py"; exit 0;fi
echo "$(date) HH start"
hhblits_omp -i db_a3m -d db -n 1 -cpu 16 -o hits -v 1 -Z 250 -B 1 -p 10 -E 100 -norealign
wc -l hits.ffindex;echo "$(date) HH done"

