from stress import *
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as PlotPoly
from matplotlib import font_manager
from shapely.affinity import affine_transform
plt.rcParams.update({'font.family':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,'svg.fonttype':'none','pdf.fonttype':42})
f=design('twin',.027,.190)[1]
def contours(g):
 return [r for r in sh.get_parts(g)if isinstance(r,sh.Polygon)]
def factory():
 b={}
 for k,u in fresh['pads'].items():
  if u['l']!='B':continue
  y,z=u['c'];w,h=u['wh'];p=rotate(sh.box(y-w*.5,z-h*.5,y+w*.5,z+h*.5),u['ang'],origin=(y,z))
  b[k]=p.buffer(.015,join_style=2)
 layouts={'M5_BMask_rect':b,'tip10_face':dict(zip(names,f)),'cover_only_test':dict(zip(names,[rect(c,.10,.16)for c in C[:8]]+list(F[8:])))}
 arrays={}
 for label,parts in layouts.items():
  head=['G04 P89 A10 design overlay only. Positive openings. Units mm. Origin M5 x100 y100.*','%FSLAX46Y46*%','%MOMM*%','%LPD*%','%ADD10C,0.001*%','D10*','G01*']
  arrays[label]={}
  for n,g in parts.items():
   arrays[label][n]=[]
   for q in contours(g):
    coords=np.array(q.exterior.coords);arrays[label][n].append(coords.tolist())
    head+=['G04 '+n+'*','G36*']
    for i,(a,b)in enumerate(np.rint((coords+100.)*1.e6).astype(int)):
     head.append('X%dY%dD0%d*'%(a,b,2 if i==0 else 1))
    head.append('G37*')
  head.append('M02*')
  (D/(label+'.gbr')).write_text('\n'.join(head)+'\n')
 (D/'windows.json').write_text(json.dumps(arrays,indent=1))
def flat(g):
 return affine_transform(g,[*T[0],*T[1],0,0])
def draw(ax,g,c,e='none',lw=1,alpha=1,z=2):
 for h in contours(g):
  ax.add_patch(PlotPoly(np.array(flat(h).exterior.coords),closed=True,facecolor=c,edgecolor=e,linewidth=lw,alpha=alpha,zorder=z))
def style(ax,x,y):
 ax.set_xlim(*x);ax.set_ylim(*y);ax.set_aspect('equal')
 ax.set_facecolor('#f0f5f8')
 for h in ax.spines.values():h.set_visible(False)
 ax.tick_params(length=0,labelsize=8,colors='#465f71',pad=5)
 ax.set_xlabel('沿焊盘间距方向 / mm',fontsize=9,color='#536575')
def plate_plot():
 fig=plt.figure(figsize=(14,8.1),facecolor='#fcfcfc')
 fig.text(.055,.928,'M5 末端压接    |    11 对端子与背面绝缘窗',fontsize=21,fontweight='bold',color='#112d42')
 fig.text(.056,.875,'A10    单位 mm     •     从压接面看，图中两排沿 135° 展平     •     青色是 M5 露铜，金色是排线端铜，深色是同网搭接',fontsize=11,color='#456276')
 ax=fig.add_axes([.065,.17,.514,.60]);style(ax,(-.96,.96),(1.00,2.17))
 ax.set_title('A    终位覆盖  /  8 路信号与供电，3 路相线',loc='left',fontsize=13,pad=15,color='#112d42')
 for n,p,g,c in zip(names,expose(new),f,C):
  draw(ax,p,'#8bced4');draw(ax,g,'#e39f45');draw(ax,p.intersection(g),'#184d67')
  draw(ax,window(P[names.index(n)],.015),'none','#438297',.9,z=3)
  t,h=c@T;ax.text(t,h-.24,n,ha='center',fontsize=9,color='#19364e')
 for j,(h,title)in enumerate([(old,'B    原入线会碰到相邻端子'),(new,'C    折点内收，保持原 15 µm 外扩')]):
  z=fig.add_axes([.634,.537-j*.37,.325,.257]); style(z,(-.004,.391),(1.18,1.433))
  z.set_title(title,loc='left',fontsize=11,pad=9,color='#112d42')
  cross=0.
  for i in [4,5]:
   shift=lambda g:translate(rotate(g,-.5,(0,0)),.05,-.05)
   p=shift(expose(h)[i]);draw(z,p,'#8bced4');draw(z,shift(P[i].buffer(.015)),'none','#438297',1)
   draw(z,f[i],'#e39f45');draw(z,f[i].intersection(p),'#184d67')
   bad=p.intersection(f[9-i]);draw(z,bad,'#d62d34','#bb2027',1,z=4);cross+=bad.area
  hotspot=np.array([.16,1.376])
  if j==0:z.annotate('错接',xy=hotspot,xytext=(.32,1.392),fontsize=10,ha='center',color='#ad1e25',arrowprops=dict(arrowstyle='->',color='#ad1e25'))
  z.text(.385,1.19,f'异网 {cross*1e6:.1f} µm²',ha='right',fontsize=8,color='#ad1e25' if j==0 else '#18545b')
 fig.text(.065,.108,'信号端改为双条，各 27 × 190 µm，间距 56 µm，深 12 µm。三相仍用 96 µm 方端。',fontsize=10,color='#244456')
 fig.text(.065,.061,'右图将 M5 板移 Y +50 µm、Z −50 µm，绕 X 转 −0.5°。图示为几何投影，未计胶粒、电流拥挤或压接可靠性。',fontsize=10,color='#244456')
 fig.savefig(D/'layout.svg');fig.savefig(D/'layout.png',dpi=145);plt.close(fig)
if __name__=='__main__':factory();plate_plot()
