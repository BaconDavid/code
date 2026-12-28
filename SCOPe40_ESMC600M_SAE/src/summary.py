from pathlib import Path
import pandas as pd,numpy as np
from html import escape
p=Path('sae')
for split in ['test','all']:
 o=p/'results'/split
 def get(name):return pd.read_csv(o/(name+'.csv'))
 frame=[]
 for cond,z in [('all',get('open_summary.csv'.replace('.csv','')).query("ranker=='SAE' and cut==5")),('knownOnly',get('known').query("condition=='knownOnly'")),('knownDiffFam',get('known').query("condition=='knownDiffFam'")),('remoteOnly',get('rank_summary').query("ranker=='SAE' and cut==5"))]:
  z=z[['method','P','R','hit']].copy()
  z['pool']=cond;frame.append(z)
 df=pd.concat(frame)
 df.to_csv(o/'four_conditions.csv',index=False)
 z=frame[0].merge(get('composition').drop(columns=['P','R']),on='method')
 sel=get('selection_interval')
 alt=get('extra')
 for k in alt.itertuples():
  sel.loc[len(sel)]=dict(method='SAEjoint' if k.method=='joint' else k.method,hits=k.Fhit,Fcov=k.Fcov,k=k.k)
 z=z.merge(sel[['method','k','hits','Fcov']],on='method',how='left')
 z['retrieval_k']=get('open_summary').budget.iloc[0]
 z['query_count']=get('open_summary').Q.iloc[0]
 z.to_csv(o/'overview.csv',index=False)
 if split!='test':continue
 sub=get('conditions_ci').query("method=='sameQ_FF' and baseline=='Repset-ID'")
 lines=['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="343" viewBox="0 0 940 343" font-family="Arial, sans-serif" font-size="15" fill="#233e51">','<rect width="940" height="343" fill="#f6fafb" rx="12"/>']
 def text(x,y,t,fill='#233e51',a='start',sz=15,b=400):lines.append(f'<text x="{x}" y="{y}" font-weight="{b}" text-anchor="{a}" fill="{fill}" font-size="{sz}">{escape(t)}</text>')
 text(23,35,'SAE 自适应配额＋最远点，较 Repset-ID 的变化',sz=20,b=700)
 text(916,35,'单位为百分点，横线为 95% 区间','#5f7480','end',14)
 for i,(k,cond) in enumerate(zip(['all','knownOnly','knownDiffFam','remoteOnly'],['全部代表','只看已知家族','再排除同一家族','再限定一致性低于 20%'])):
  text(23,114+54*i,cond,sz=15)
 for j,(key,label,color) in enumerate([('P','Precision@5','#006d68'),('R','Recall@5','#914318')]):
  x=208+j*366
  text(x+145,73,label,color,'middle',17,700)
  def pixel(d):return x+(4+d)*16
  for tick in [-4,0,4,8,12]:
   X=pixel(tick);c='#708891' if tick==0 else '#dfe9ed'
   lines.append(f'<path d="M{X} 85 V292" stroke="{c}" stroke-width="1.25"/>')
   text(X,316,str(tick),'#53717a','middle',14)
  for i,k in enumerate(['all','knownOnly','knownDiffFam','remoteOnly']):
   u=sub[(sub.metric==key)&(sub.condition==k)].iloc[0]
   y=109+54*i;a=pixel(u.lo*100);b=pixel(u.hi*100);mid=pixel(u.delta*100)
   lines.append(f'<path d="M{a} {y} H{b} M{a} {y-5} v10 M{b} {y-5} v10" stroke="{color}" stroke-width="2.2"/><circle cx="{mid}" cy="{y}" r="5.5" fill="{color}"/>')
   text(x+332,y+5,f'{u.delta*100:+.2f}',color,'end',15,700)
 lines.append('</svg>')
 (p/'comparison.svg').write_text('\n'.join(lines))
print('PASS')
