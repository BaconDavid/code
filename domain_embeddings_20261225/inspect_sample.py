from pathlib import Path
import pickletools as pt,zipfile,re,struct,math,csv,json,hashlib
f=Path("search/milex.src")
with zipfile.ZipFile(f) as z:
 data=z.read('dataset_samples.npy')
assert data.startswith(b'\x93NUMPY\x01\x00')
offset=10+struct.unpack('<H',data[8:10])[0]
# Inspect opcodes in the public sample, without deserializing objects or executing any of them.
packets=[(typ.name,v) for typ,v,_ in pt.genops(data[offset:])]
names=[(i,v) for i,(t,v) in enumerate(packets) if t=='SHORT_BINUNICODE' and re.fullmatch('[A-Z][A-Z\\d]{5,9}',v)]
out=[]
domain_rows=[]
for k,(index,name) in enumerate(names):
 end=names[k+1][0] if k+1<len(names) else len(packets)
 arg=packets[index:end]
 num=next(v for t,v in arg if t=='BININT1')
 payload=[v for t,v in arg if t in ('BINBYTES','SHORT_BINBYTES') and len(v)>=16]
 assert [len(v) for v in payload]==[16*960*8,480*8,16,1280*4]
 x=struct.unpack('<15360d',payload[0]);g=struct.unpack('<480d',payload[1]);mask=list(payload[2]);es=struct.unpack('<1280f',payload[3])
 assert sum(mask)==min(16,max(num,1))
 assert all(math.isfinite(y) for y in (*x,*es,*g))
 valid=[x[i*960:i*960+480] for i in range(16) if mask[i]]
 diff=max(abs(x[i*960+480+j]-g[j]) for i in range(16) if mask[i] for j in range(480))
 assert diff==0
 for j,vec in enumerate(valid): domain_rows.append([name, j+1, *vec])
 out.append([name,num,sum(mask),len(valid[0]),len(g),len(es),sum(mask)+1,sum(mask),diff])
print(out)
print('SHA256',hashlib.sha256(f.read_bytes()).hexdigest())
with open('verified_example.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['作者示例编号','dct_count','有效槽位','局部指纹维数','全局指纹维数','ESM2整链维数','load_features 中含全链的有效行数','MIL-BC 与 MIL-BC+ 实际传入注意力的有效行数','有效行后半段与全链指纹最大绝对差']);w.writerows(out)

with open('MIL_BC_domain_vectors.csv','w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['Entry','local_domain_index']+['dct_%03d'%j for j in range(1,481)]);w.writerows(domain_rows)
print(len(domain_rows),'local vectors retained')
