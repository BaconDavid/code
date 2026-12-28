import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.font_manager import fontManager as fm
from matplotlib.ticker import PercentFormatter
import pandas as pd,numpy as np
from pathlib import Path
for typ in ['Regular','Bold']:fm.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+typ+'.ttc')
mpl.rcParams.update({'font.family':['DejaVu Sans','Noto Sans CJK JP'],'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':'#4D626D','ytick.color':'#4D626D','text.color':'#173344','axes.labelcolor':'#4D626D','xtick.major.size':0,'ytick.major.size':0})
p=Path('results/test');t=pd.read_csv(p/'summary.csv')
fig,(a,b)=plt.subplots(1,2,figsize=(13.5,4.35),gridspec_kw={'width_ratios':[1.18,1]})
fig.subplots_adjust(left=.057,right=.967,top=.83,bottom=.16,wspace=.39)
blue='#136F79';red='#C85A38';navy='#244261'
for ax in [a,b]:
 ax.set_axisbelow(True)
 ax.grid(axis='y' if ax==a else 'x',color='#DFE6EA',lw=.8)
 ax.set_title('A    代表数量与家族覆盖' if ax==a else 'B    低于 20% 全局一致性的跨家族序列对',loc='left',fontsize=14,weight='bold',pad=20)
for key,color,label,ls in [('Adaptive',blue,'自适应排序','-'),('Repset-ID',navy,'Repset-ID','-'),('Mix-L',red,'论文混合目标','--'),('Random','#849AA6','随机',':')]:
 s=t[t.method==key];a.plot(s.budget,s.Fcov,ls,marker='o',ms=4,lw=2.1,c=color,label=label)
a.set_xticks([.05,.1,.2,.3,.4,.5]);a.set_yticks(np.arange(0,1.01,.2));a.set_ylim(0,1.02)
a.set_xlabel('保留比例');a.xaxis.set_major_formatter(PercentFormatter(1,0));a.yaxis.set_major_formatter(PercentFormatter(1,0))
a.legend(loc='upper left',frameon=False,ncol=1,fontsize=9.3,handlelength=1.8)
a.text(.197,.61,'56.9%',color=blue,weight='bold',ha='right',va='bottom');a.text(.207,.39,'42.0%',color=navy,weight='bold',va='top')
l=pd.read_csv(p/'low_id.csv');l=l[l.level=='<20'].set_index('method');l.loc['HH90',['recall','precision']]=pd.read_csv(p/'hh90_low.csv').iloc[-1][['recall','precision']].values;l=l.loc[['HH','HH90','HH+PLM','Guard']]
y=np.array([3.,2.,1.,0.]);b.set_yticks(y,['HH95','HH90','HH + PLM','互选前三']);b.set_xlim(0,1.12);b.set_ylim(-.52,3.96)
for delta,col,name,color in [(+.159,'recall','召回率',blue),(-.159,'precision','精确率',navy)]:
 b.barh(y+delta,l[col],.24,color=color,label=name)
 for q,v in zip(y,l[col]):b.text(v+.018,q+delta,f'{v:.1%}',va='center',color=color,fontsize=10.5)
b.xaxis.set_major_formatter(PercentFormatter(1,0));b.set_xticks([0,.25,.5,.75,1]);b.legend(frameon=False,loc='upper left',ncol=2,fontsize=10)
fig.savefig('comparison.png',dpi=165,facecolor='white')

