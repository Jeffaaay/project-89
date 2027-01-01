"""Contact projections, local rigid manufacturing offsets and two-station statics (not FEA)."""
from anchor9 import *
def contact(ck,b,ver):
 arm=ck.mesh('ARM5_drive');r=[];tab=[]
 for tag,s in [('neg',-1),('pos',1)]:
  p=b['piece4_'+tag][0];film=b['bondTip_'+tag][0]
  p0=arm.translate((0,0,.001*s))
  hard=p0^p;end=p0^film
  cut=74.70 if ver=='A08' else 72.00
  prox=hard^rect(66,cut,-9,-5,-2,2);dist=hard-prox
  m=[]
  for name,x in [('prox',prox),('dist',dist),('film',end),('film_back',film.translate((0,0,.001*s))^p)]:
   area=x.volume()/.001;mid=asmesh(x).center_mass
   r.append([ver,tag,name,area,*mid]);m.append((area,mid))
  tab.append(m)
 return r,tab
def placement(ck,b,ver):
 arm=ck.mesh('ARM5_drive');rows=[]
 sh=[b['piece4_'+n][0] for n in ['neg','pos']];film=[b['bondTip_'+n][0]for n in ['neg','pos']]
 def one(tag,label,dx=0,dy=0,dz=0,ang=0):
  r=T(rot('y',ang),piv[3]);r[:3,3]+=np.array([dx,dy,dz])
  a=arm.transform(r[:3])
  h=sum(max((a^m).volume(),0)for m in sh)
  z=sum(max((a^m).volume(),0)for m in film)
  areas=[None,None];pads=[None,None]
  if not dz and not ang and max(h,z)<=1e-7:
   for j,s in enumerate([-1,1]):
    u=a.translate((0,0,.001*s));areas[j]=(u^sh[j]).volume()/.001;pads[j]=(u^film[j]).volume()/.001
  rows.append([ver,tag,label,dx,dy,dz,ang,h,z,int(max(z,h)<=1e-7),*areas,*pads])
 one('nominal',0)
 for h in [.01,.025,.05,.06,.08,.10,.15]:
  for i,j in itertools.product([-1,0,1],repeat=2):
   if i or j:one('xy',h,i*h,j*h)
 for h in [-.070,-.050,-.025,-.010,-.005,.005,.010,.025,.050,.070]:one('z',abs(h),dz=h)
 for h in [-.50,-.25,-.10,-.05,-.02,.02,.05,.10,.25,.50]:one('pitch',abs(h),ang=h)
 return rows
def pressure(schedule,b):
 tr=np.loadtxt(base/'visual'/'poses.csv',delimiter=',',skiprows=1)
 rows=[];peaks=[];cases=[]
 for frame,x in enumerate(tr,97):
  t=frames(np.degrees(x[3:7]))[4]
  key=rect(44.46191266,110.46191266,-11.00035031,10.99964969,-16.53980968-x[1],-8.93980968-x[1]).transform(np.linalg.inv(t)[:3])
  # Nominal force line passes through centroid of geometrical penetration, not a contact pressure measurement.
  event=solid(S[5])^key
  z=event.volume();hard=sum(max((b['piece4_'+n][0]^key).volume(),0.) for n in ['neg','pos'])
  if z<=1e-7:rows.append([frame,float(x[0]),z,hard]+[None]*7);continue
  c=asmesh(event).center_mass;n=t[2,:3]
  depth=(-8.93980968-x[1])-solid(S[5]).transform(t[:3]).bounding_box()[2]
  rows.append([frame,float(x[0]),z,hard,depth,*c,*n]);peaks.append([depth,frame,*c,*n])
 save9('contact','frame sec overlap_mm3 piece4_mm3 depth_mm px py pz nx ny nz',rows)
 print('pad',len(rows),len(peaks),sum(x[3]>1e-7 for x in rows),max(peaks),flush=True)
 for peak in peaks:
  depth,frame,*w=peak;c=np.array(w[:3]);n=np.array(w[3:])
  for ver,m in schedule.items():
   # Key pushes +Z. Negative cap distal land takes +Z on arm; positive cap proximal land returns -Z.
   A,B=m[1][0],m[0][1]
   span=B[1][0]-A[1][0]
   for f in [.6,3.]:
    F=f*n;Rdist=(c[0]*F[2]-c[2]*F[0]-A[1][0]*F[2])/span;Rprox=F[2]-Rdist
    torque=np.cross(c-piv[3],F)
    # Residual moment must be borne by the other components, not by this one-axis simplification.
    residual=torque-np.cross(A[1]-piv[3],[0.,0.,Rprox])-np.cross(B[1]-piv[3],[0.,0.,Rdist])
    cases.append([ver,frame,f,depth,*F,A[0],B[0],span,Rprox,Rdist,abs(Rprox)/A[0],abs(Rdist)/B[0],*torque,*residual])
 save9('statics','version frame key_N depth_mm Fx Fy Fz prox_mm2 distal_mm2 span_mm Rprox_N Rdist_N prox_avg_MPa dist_avg_MPa Mx_Nmm My_Nmm Mz_Nmm residual_x_Nmm residual_y_Nmm residual_z_Nmm',cases)
 for ver in schedule:
  print('deep',max((x for x in cases if x[0]==ver and x[2]==3.),key=lambda m:m[3]))
  print('worst',max((x for x in cases if x[0]==ver and x[2]==3.),key=lambda m:max(m[12:14])))
if __name__=='__main__':
 ck,g,b=start();rows=[];allp=[];schedule={}
 for ver,geo in [('A08',b),('A09',{**b,**load9()})]:
  a,m=contact(ck,geo,ver);rows+=a;schedule[ver]=m
  r=placement(ck,geo,ver);allp+=r
  for category,d in sorted(set((u[1],u[2])for u in r if u[1]=='xy')):
   p=[u for u in r if u[1]==category and u[2]==d]
   print(ver,category,d,sum(u[9]for u in p),len(p),min((u[10]for u in p if u[9]),default=None),min((u[12]for u in p if u[9]),default=None))
  for category in ['z','pitch']:
   p=[u for u in r if u[1]==category]; print(ver,category,sum(u[9] for u in p),len(p),max(u[7] for u in p))
 save9('areas','version side type projected_mm2 x y z',rows)
 save9('tolerance','version category level dx dy dz about_y_deg rigid_overlap_mm3 film_overlap_mm3 pass_hard_and_film neg_rigid_mm2 pos_rigid_mm2 neg_film_mm2 pos_film_mm2',allp)
 pressure(schedule,{**b,**load9()})
