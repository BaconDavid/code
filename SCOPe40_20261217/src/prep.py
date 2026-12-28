from pathlib import Path
import collections, re, random,hashlib
raw=Path("data/astral40.fa").read_text().strip().split('\n>')
rec=[]
for r in raw:
 h,*body=r.strip().splitlines()
 sid,tag=h.lstrip('>').split()[:2]
 s=''.join(body).upper()
 assert s and len(tag.split('.'))==4,(h,s)
 s=re.sub('[^A-Z]','X',s)
 rec.append((sid,tag,s))
print('raw',len(rec),collections.Counter(t.split('.')[0] for a,t,b in rec),collections.Counter(len(b)//250 for a,t,b in rec),max(len(b) for a,t,b in rec),len(set(a for a,t,b in rec)),len(set(s for a,t,s in rec)))
random.Random(44121).shuffle(rec)
splits=collections.defaultdict(list)
for a,t,s in rec:
 fold='.'.join(t.split('.')[:2])
 key=int(hashlib.sha256(('coreset17/'+fold).encode()).hexdigest(),16)%4
 splits['dev' if key==0 else 'test'].append((a,t,s))
for name,rows in list(splits.items())+[('all',rec)]:
 p=Path('data')/name;p.mkdir(exist_ok=True)
 with (p/'seq.fa').open('w') as f,(p/'labels.tsv').open('w') as g:
  for ix,(a,t,s) in enumerate(rows):
   print(f'>q{ix}\n{s}',file=f);print(ix,a,t,len(s),sep='\t',file=g)
 print(name,len(rows),'zero',sum(t.endswith('.0') for a,t,s in rows),'sf',len(set(t.rsplit('.',1)[0] for a,t,s in rows)),'family',len(set(t for a,t,s in rows)))

