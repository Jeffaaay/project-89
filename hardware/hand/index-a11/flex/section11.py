"""Dimensioned insight view from actual 3-D sections. Millimetres."""
from flex11 import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import trimesh as tm
import shapely as sh, shapely.ops
mpl.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,'font.size':10})
fig,axes=plt.subplots(1,2,figsize=(11.7,5.7),gridspec_kw={'width_ratios':[1,1.30]})
ink='#112d47';muted='#476481';gold='#d47808';green='#007c76';red='#a43f20';gray='#d9e6eb'
fig.subplots_adjust(top=.82,bottom=.19,left=.07,right=.98,wspace=.25)
fig.text(.04,.919,'F4  卷带与入口夹',fontsize=18,color=ink,fontweight='bold')
fig.text(.04,.863,'PIP 轴  ·  3 根相线 + 8 根信号与供电线  ·  单位 mm  ·  预成形数字候选',color=muted)
ax=axes[0]
for rad,color in [(5.965,'#ecf1f2'),(2.49,'white')]:
 ax.add_patch(mp.Circle((0,0),rad,fc=color,ec='#c4d0d2',lw=.8))
for q,clr in [(-60,red),(30,ink),(120,green)]:
 p,t,_=j.solved(4,q)
 ax.plot(*p.T,lw=1.55,label=f'{q:+}°',color=clr)
 ax.scatter(*p[-1],color=clr,s=18)
ax.add_patch(mp.Rectangle((-2.932,0),.422,.68,color=gold,zorder=6))
ax.annotate('固定入口',xy=(-2.8,.32),xytext=(-.36,.85),arrowprops=dict(arrowstyle='->',color=gold),color=ink,ha='center')
ax.text(0,-.5,'最小圈隙\n0.179',color=ink,ha='center',va='center')
ax.axis('equal');ax.set_xlabel('X 相对轴心');ax.set_ylabel('Z 相对轴心')
ax.legend(loc='upper center',bbox_to_anchor=(.5,1.061),ncol=3,frameon=False,fontsize=9)
ax=axes[1]
def section(m,fc,z=1):
 pt=j.pt(4,-2.8,0,j.centers[4]+.46)
 seg=tm.intersections.mesh_plane(m,j.basis(4)[2],pt)
 if len(seg)==0:return
 X=np.round(((seg-pt)@j.basis(4).T)[:,:,:2],7)
 for p in sh.ops.polygonize([sh.LineString(line)for line in X]):
  xy=np.array(p.exterior.coords)
  ax.fill(xy[:,1],xy[:,0],fc=fc,ec=fc,lw=.4,zorder=z)
section(j.clip(4,0),gray)
section(j.spiral(4,0),'#b6ccda',2)
for n,c in [('terminal_overlay',gold),('bond_partition',green)]:
 z=np.load(D/(n+'.npz'))
 for a in z:
  if not a.endswith('_v')or not a.startswith(('F4_spiral_','F4_in_','F4_entry_')):continue
  section(tm.Trimesh(z[a],z[a[:-2]+'_f'],process=False),c,4)
ax.axvline(0,ls='--',color=muted,lw=.9)
ax.text(.006,.232,'切点',ha='left',color=ink)
for xx,lab,col in [(.011,'旧 11 µm',red),(.1084,'新 108.4 µm',ink)]:
 ax.plot([xx,xx],[.029,.194 if xx>.1 else .113],ls=':',color=col)
 ax.annotate(lab,zorder=9,xy=(xx,.179 if xx>.1 else .044),xytext=((.148 if xx>.1 else -.046),(.205 if xx>.1 else .135)),arrowprops=dict(arrowstyle='->',color=col),color=col)
ax.annotate('双面粘层 15 µm',zorder=9,xy=(.469,-.045),xytext=(.307,-.098),arrowprops=dict(arrowstyle='->',color=green),color=green)
ax.annotate('连续铜',zorder=9,xy=(.03,-.015),xytext=(-.025,-.09),arrowprops=dict(arrowstyle='->',color=gold),color=gold)
ax.set_xlim(-.055,.665);ax.set_ylim(-.128,.27);ax.set_xlabel('沿夹口 +Z');ax.set_ylabel('沿入口法向 +X')
ax.text(.5,1.03,'真实网格剖切   Y = 6.560',color=ink,ha='center',transform=ax.transAxes)
for ax in axes:
 ax.spines[['right','top']].set_visible(False)
 for b in ['bottom','left']:ax.spines[b].set_color(muted)
 ax.tick_params(colors=muted)
fig.text(.04,.046,'左图为中心线，行程端点分别为 −60° 和 +120°。右图横纵比例不同，入口夹和卷带轮廓不变。疲劳、粘接与压合工艺未验证。',color=muted,fontsize=9.3)
fig.savefig(D/'section.png',dpi=175,facecolor='white')
