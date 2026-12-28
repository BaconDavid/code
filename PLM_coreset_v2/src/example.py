from finalrun import *
def run(sp):
 p=Pool(sp);o=p.o;d=p.d;v,alpha,params,cfg=chains(p)
 tag=pd.read_csv(o/'auto_quota.csv')
 price=json.load(open('v2/price.json'))['price']
 rows=[]
 for i,curve in enumerate(v[0]):
  for j,cost in enumerate(curve):
   rows.append(dict(cluster=i,size=len(curve),q=j+1,loss=cost,total=cost+(j+1)*price,chosen=tag.quota[i]==j+1))
  assert np.argmin(curve+price*np.arange(1,len(curve)+1))+1==tag.quota[i]
 pd.DataFrame(rows).to_csv(o/'loss_curves.csv',index=False)
 for size in range(5,45):
  t=tag[tag.n==size]
  if 1 in t.quota.values and max(t.quota)>=3:
   print('contrast',sp,size)
   for i in [t.quota.idxmin(),t.quota.idxmax()]:
    curve=v[0][i];print(i,tag.quota[i],curve[:5].round(2),(curve+price*np.arange(1,size+1))[:5].round(2))
   break
if __name__=='__main__':run(sys.argv[1])

