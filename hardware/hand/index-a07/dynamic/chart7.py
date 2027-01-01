from joint7 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle,Rectangle
from matplotlib.transforms import Affine2D
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,'text.color':'#0d3046','axes.titlecolor':'#0d3046','axes.labelcolor':'#0d3046','xtick.color':'#496973','ytick.color':'#496973'})
f=plt.figure(figsize=(14,8),facecolor='#f5f7fa')
f.text(.04,.921,'L4 中间关节   /   同一条排线，在三个角度的平衡形状',fontsize=20,fontweight='bold')
f.text(.04,.88,'取左食指侧视图，尺寸单位 mm。3D 设计保留 11 路铜线，图中只画 0.075 厚的带体。',fontsize=12)
for i,q in enumerate([-60.,0.,120.]):
 ax=f.add_axes([.04+i*.316,.38,.29,.44],aspect='equal')
 p,t,_=solved(4,q)
 ax.add_patch(Circle((0,0),5.965,edgecolor='#a7c1ce',facecolor='white',lw=1.25))
 ax.add_patch(Circle((0,0),2.49,edgecolor='#a7c1ce',facecolor='#e3ebf1'))
 ax.add_patch(Circle((0,0),.94,facecolor='#617483'))
 v=np.column_stack([-np.sin(t),np.cos(t)])*.0375
 s=np.vstack([p-v,(p+v)[::-1]])
 ax.fill(*s.T,facecolor='#d76319',edgecolor='none')
 for x,off,c in [(-2.8,0,'#225277'),(5.5,-q,'#19877b')]:
  ax.add_patch(Rectangle((x-.132,0),.415,1.20,fc=c,transform=Affine2D().rotate_deg(off)+ax.transData))
 ax.set_xlim(-6.4,6.4);ax.set_ylim(-6.4,6.4)
 ax.text(0,-.08,f'{q:g}°',ha='center',va='center',fontsize=13,color='white')
 ax.axis('off')
 ax.text(0,-6.25,['最小圈间净距 0.179','伸直，固定环外径 11.93','最小外侧余量 0.076'][i],ha='center',va='top',fontsize=12)
ax=f.add_axes([.072,.09,.44,.20])
z=[r for r in csv.DictReader(open(D/'form7.csv'))if r['joint']=='4' and .735<float(r['preform'])<.88]
u=np.array([float(r['preform'])for r in z])
g=np.array([float(r['turns_mm'])-.15 for r in z])
h=np.array([float(r['outer_mm'])for r in z])
ax.plot(u,g,'o-',ms=4,color='#d76319',label='圈间距减 0.15')
ax.plot(u,h,'o-',ms=4,color='#19877b',label='外侧余量')
ax.axvline(.79,c='#617483',ls='--',lw=1)
ax.axhline(0,c='#617483',lw=1)
ax.legend(ncol=2,loc='lower left',fontsize=9,frameon=False)
ax.set_xlabel('预成形曲率系数');ax.set_ylabel('余量 / mm')
ax.set_title('只改变预成形，三姿态试算的最差余量',loc='left',pad=8,fontsize=12)
ax.spines[['top','right']].set_visible(False)
ax.spines[['bottom','left']].set_color('#c8d8dc')
f.text(.565,.272,'先确认离开模具后的形状',fontsize=15,fontweight='bold')
f.text(.565,.207,'0.79 是本次假设。降到 0.76，圈间距只剩 0.137。',fontsize=11.5)
f.text(.565,.161,'增至 0.83，排线超出限位环约 0.018。',fontsize=11.5)
f.text(.565,.099,'平面无摩擦弹性杆模型，未覆盖侧向起皱和疲劳。',fontsize=10,color='#496973')
f.savefig(D/'joint4.png',dpi=160)
