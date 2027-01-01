from joint7 import *
import itertools
import shapely as sh
from local7 import solid,fm,obj,gap,nearby,table,M
from collections import Counter
from scipy.spatial.transform import Rotation
import math
from tail7 import loc
def load(name):
 ar=np.load(D/(name+'.npz'))
 return {n:tm.Trimesh(ar[n+'_v'],ar[n+'_f'],process=False)for n,*_ in json.load(open(D/(name+'.json')))}
def patch(m,axis,plane):
 tri=m.triangles
 face=tri[np.all(abs(tri[:,:,axis]-plane)<1e-6,axis=1)]
 return sh.union_all([sh.Polygon(t[:,[j for j in range(3)if j!=axis]])for t in face])
def parea(a,b,axis,x):
 return patch(a,axis,x).intersection(patch(b,axis,x)).area
def endboard(cu):
 e=json.load(open(D.parent/'electronics/endpoints.json'))
 rows=[];coinc=[]
 for r in csv.DictReader(open(D.parent/'electronics/pinout.csv')):
  n=r['board'];ref=r['ref.pin'];k=r['net'];i=int(n[1])if n!='BENCH'else -1
  if n not in ['M1','M3','M4','M5','T3','T4','T5']or ref[:2]not in ('J1','J2'):continue
  f=e[n]
  name=('X'+str(i)+'_tail'if ref[:2]=='J2'or n[0]=='T'else {'M1':'B0_palm_pad','M3':'B2_in_pad','M4':'B2_out_pad','M5':'B3_out_pad'}[n])
  u,v,w,h,angle=[float(r[key])for key in('u_mm','v_mm','w_mm','h_mm','ccw_deg')]
  R=Rotation.from_euler('z',angle,degrees=True).as_matrix()[:2,:2]
  C=np.array(f['origin'])-np.array(f['N'])*(f['t']if r['face']=='B'else 0.)
  pts=np.array([[-w,-h],[w,-h],[w,h],[-w,h]])*.5@R.T
  axis=np.argmax(abs(np.array(f['N'])))
  polygon=(pts+[u,v])@np.array([f['u'],f['v']])+C
  poly=sh.Polygon(polygon[:,[j for j in range(3)if j!=axis]])
  good=k==f['pads'][ref]['net']
  for tag,m in cu.items():
   if tag.rsplit('_',1)[0]!=name:continue
   lead=patch(m,axis,C[axis])
   area=lead.intersection(poly).area
   if k==tag.split('_')[-1]:rows.append([n,ref,tag,good,area,lead.area,w*h,area>1e-5])
   elif area>1e-8:coinc.append([n,ref,tag,area])
 print('J1 J2',len(rows),'contact',sum(r[-1]for r in rows),'matches',sum(r[3]for r in rows),'min',min(rows,key=lambda x:x[4]),'wrong',coinc)
 table('pcb7.csv','board ref wire net_ok area_mm2 copper_mm2 pad_mm2 contact',rows)
 rows=[]
 for i in [3,4,5]:
  u=M[f'L{i}_stator'].copy().apply_transform(np.linalg.inv(loc(i)))
  for j,phase in enumerate('UVW'):
   n=f'X{i}_tail_{phase}{i}'
   m=cu[n].copy().apply_transform(np.linalg.inv(loc(i)))
   area=parea(m,u,1,-6.1)
   rows.append([n,area,*patch(m,1,-6.1).bounds])
 print('motor',len(rows),min(rows,key=lambda x:x[1]))
 table('motor7.csv','wire area_mm2 minX minZ maxX maxZ',rows)
def mate(cu):
 rows=[]
 for k in centers:
  for n,l,*_ in leads(k):
   a='F'+str(k)+'_in_'+n
   b='F'+str(k)+'_out_'+n
   c=f'F{k}_spiral_{n}'
   for f,g in [(a,c),(b,c)]:
    overlap=(solid(cu[f])^solid(cu[g])).volume()
    rows.append([f,g,'union',overlap,overlap>1.e-8])
   for f,g,x in [(a,{2:'B0_palm_',3:'B1_roof_',4:'B2_out_'}[k]+n,piv[k-2,0]-2.77),(b,{2:'B1_elbow_',3:'B2_in_',4:'B3_out_'}[k]+n,piv[k-2,0]+5.79)]:
    area=parea(cu[f],cu[g],0,x)
    rows.append([f,g,'face',area,area>1e-6])
 for a,b,x,k in [('B0_palm_pad','B0_palm',-53.28,2),('B1_elbow','B1_roof',-8.31,3),('B2_in','B2_in_pad',18.35,3),('B2_out','B2_out_pad',19.25,4),('B3_out','B3_out_pad',48.43,4)]:
  for n,*_ in leads(k):
   f=a+'_'+n;g=b+'_'+n
   area=parea(cu[f],cu[g],0,x)
   rows.append([f,g,'face',area,area>1e-6])
 for n in ['3V3','GND','SDA','SCL']:
  a='B0_palm_'+n;b='B0_tap_'+n
  v=(solid(cu[a])^solid(cu[b])).volume()
  rows.append([a,b,'union',v,v>1e-8])
 print('mate',len(rows),sum(r[-1] for r in rows),'face',min((r for r in rows if r[2]=='face'),key=lambda r:r[3]),'bad',[r for r in rows if not r[-1]][:5],flush=True)
 table('mates7.csv','a b type area_mm2_or_volume_mm3 matched',rows)
def full(cu):
 models={n:obj(fm(m))for n,m in cu.items()}
 rows=[];count=0
 for a,b in itertools.combinations(cu,2):
  count+=1
  if nearby(cu[a].bounds,cu[b].bounds)<-.03:continue
  dd=gap(models[a],models[b])
  if dd>.03:continue
  same=a.split('_')[-1]==b.split('_')[-1]
  rows.append([a,b,dd,same])
 print('test',count,len(rows),'different min',min((r for r in rows if not r[-1]),key=lambda r:r[2]),'cross',[r for r in rows if not r[-1]and r[2]<1.e-6][:10])
 table('net7.csv','a b gap_mm same',rows)
if __name__=='__main__':
 cu={**load('busCu'),**load('tailCu'),**load('copper')}
 print('count',len(cu),'checks',Counter((m.is_volume,m.body_count)for m in cu.values()))
 endboard(cu);mate(cu);full(cu)
