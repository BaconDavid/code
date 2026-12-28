from pathlib import Path
import json,csv,math,struct,base64,statistics
data={}
rows=[]
def read(p):return list(csv.reader(p.open()))
def mat(p):return [[float(v) for v in line] for line in read(p)]
for root in [Path('natural'),Path('.')]:
    seqs=json.loads((root/'seqs.json').read_text())
    for row in csv.DictReader((root/'results/stats.csv').open()):
        b=row['target']
        if float(row['penalty']) or (root==Path('.') and b not in ['random200','long_insert','insert','random150']): continue
        a=row['anchor']
        folder=root/'results'/b
        M=mat(folder/'m.csv')
        path=mat(folder/'path.csv')
        record=dict(a=seqs[a],b=seqs[b],base=folder.as_posix(),weight=[v[0] for v in M],path=[i*len(seqs[b])+j for i,line in enumerate(path) for j,v in enumerate(line) if v],gaps=row['gap_chars'],runs=row['gap_runs'],extra=row['extra_gaps'],alignment=(folder/'alignment.txt').read_text().splitlines()[1:3])
        data[b]=record
        assert len(record['path'])==int(row['pairs'])
        for k in ['cos','rbf','SM']:
            values=[x for line in mat(folder/(k+'.csv')) for x in line]
            assert len(values)==len(seqs[a])*len(seqs[b])
            assert all(math.isfinite(v) for v in values)
            key=base64.b64encode(struct.pack('<%df'%len(values),*values)).decode()
            scores=sorted(values)
            q=statistics.quantiles(scores,n=100,method='inclusive')
            summary=[min(scores),q[4],q[49],q[94],max(scores),sum(x<0 for x in scores),sum(x==0 for x in scores),sum(0<x<1e-6 for x in scores),statistics.mean(scores),statistics.mean(values[i] for i in record['path'])]
            record[k]=[key,summary]
            rows.append([a,b,k,len(values),*summary,row['pairs'],row['gap_chars'],row['gap_runs']])
with open('distribution.csv','w') as f:
    w=csv.writer(f)
    w.writerow('anchor target measure cells min p05 median p95 max negative zero positive_below_1e-6 mean mean_on_path matched_pairs gap_chars gap_runs'.split())
    w.writerows(rows)
for key in ('P05814','P02668','P02754','P02662','P02663'):
    if key in data:
        o=data[key]
        print(key,o['gaps'],o['runs'],o['extra'])
        for k in ['cos','rbf','SM']:print(k,' '.join('%.5g'%x for x in o[k][1]))
page=Path('view.tpl').read_text().replace('@@DATA@@',json.dumps(data,separators=(',',':')))
Path('distribution.html').write_text(page)

