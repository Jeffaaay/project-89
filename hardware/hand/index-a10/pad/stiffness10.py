"""Rigid-adherend, distributed linear spring approximation of the complete six-component load.
No asserted glue properties. All angles in degrees on output. Force histories are inherited A09 simulations.
"""
from pad10 import *
ORG=np.array([72.,-6.73,0.])
def loads():
 rows=[]
 for nm in ['movie_0.8','trace_0.8','trace_0.6']:
  with (P9/'anchor'/(nm+'_detail.csv')).open() as fp:
   x=[r for r in csv.DictReader(fp)if r['model']=='A09']
  array=np.array([[float(r[k])for k in 'row t_s force_N local_x local_y local_z Fx_N Fy_N Fz_N'.split()]for r in x])
  P=array[:,3:6]-ORG;F=array[:,6:9]
  rows.append((nm,array,P,F,np.column_stack((F,np.cross(P,F)))))
 return rows
def B(p):
 x,y,z=p-ORG
 return np.array([[1,0,0,0,z,-y],[0,1,0,-z,0,x],[0,0,1,y,-x,0]],float)
def makepads(t,w,variant='all'):
 out=[]
 for sgn in [-1,1]:
  for a,b,c,d,label in [(69.24,74.56,-6.96,-6.50,'main'),(75.30,75.89,-6.76,-6.36,'nose')]:
   if label=='nose' and variant=='no_nose':continue
   if sgn==1 and variant=='one_half':continue
   out.append((np.array([(a+b)/2,(c+d)/2,sgn*1.24]),np.array([(b-a)/2,(d-c)/2,0]),2,sgn,t,label))
  if w>0 and variant!='no_cheek' and not(variant=='one_half' and sgn==1):
   out.append((np.array([71.83,-7.04,.62*sgn]),np.array([2.57,0,.46]),1,-1,w,'side'))
 return out
def response(t,w,variant='all',dz=0.,dy=0.,pitch=0.,roll=0.,e=1000.,nu=.35):
 K=np.zeros((6,6));stress=[];hlist=[];area=0.
 delta=np.array([0.,dy,dz]);om=np.deg2rad([roll,pitch,0])
 for p,a,n,side,H,label in makepads(t,w,variant):
  ux,uy=np.flatnonzero(a!=0)
  A=4*a[ux]*a[uy];area+=A
  # Two-point Gaussian quadrature per in-plane axis; exact for uniform thickness and linear rigid motion.
  for v,est in [(1/np.sqrt(3.),True),(1.,False)]:
   for x,y in itertools.product([-v,v],repeat=2):
    pos=p.copy();pos[ux]+=x*a[ux];pos[uy]+=y*a[uy]
    dis=delta+np.cross(om,pos-piv[3])
    h=H-side*dis[n]
    if h<.001:return None
    d=np.eye(3)*e/(2*(1+nu));d[n,n]=e
    m=B(pos)
    if est:K+=m.T@d@m*(A*.25/h)
    else:stress.append((d@m/h,n,side,label));hlist.append(h)
 return np.linalg.inv(K),stress,min(hlist),max(hlist),area
def assess(L,t,w,variant='all',dz=0.,dy=0.,pitch=0.,roll=0.,e=1000.,nu=.35):
 res=response(t,w,variant,dz,dy,pitch,roll,e,nu)
 if not res:return []
 inv,st,hmin,hmax,area=res
 rows=[]
 for nm,a,P,F,W in L:
  U=W@inv.T;dg=U[:,:3]+np.cross(U[:,3:],P)
  lag=np.sum(F*dg,axis=1)/a[:,2]
  stresses=[0.]*3;maxstrain=0
  idx=lag.argmax()
  for op,n,sgn,name in st:
   sig=U@op.T
   z=sig[:,n]*sgn
   shear=np.sqrt(np.maximum(0.,np.sum(sig**2,axis=1)-z*z))
   stresses=np.maximum(stresses,[z.max(),-z.min(),shear.max()])
  rows.append([nm,t,w,variant,dz,dy,pitch,roll,e,nu,len(a),area,hmin,hmax,a[:,2].max(),float(lag[idx]),int(a[idx,0]),np.linalg.norm(dg,axis=1).max(),np.rad2deg(abs(U[:,4]).max()),np.rad2deg(np.linalg.norm(U[:,3:],axis=1).max()),*stresses,max(stresses[0:2])/e,stresses[2]*2*(1+nu)/e,np.max(abs(U@np.linalg.inv(inv).T-W))])
 return rows
fields='trace t_mm side_mm state dz_mm dy_mm pitch_deg roll_deg E_MPa nu samples area_mm2 min_gap_mm max_gap_mm peak_N lag_mm lag_row total_disp_mm pitch_from_load_deg tilt_total_deg tension_MPa compression_MPa shear_MPa max_normal_strain max_shear_strain equilibrium_residual'
def screen():
 L=loads()
 r=[]
 for t,w in itertools.product([.04,.07,.10,.13,.16,.20],[0.,.10,.14,.18]):
  q=assess(L,t,w);r+=q
  if t==.13 or w==.14:
   print(t,w,'trace peak',np.round(q[1][15:25],5),flush=True)
 save10('linear',fields,r)


def selected():
 L=loads();r=[]
 for e in [20.,100.,500.,1000.,2000.]:
  for v in ['all','one_half','no_nose','no_cheek']:
   r+=assess(L,T10,W10,v,e=e)
 save10('sensitivity',fields,r)
 for v in r:
  if v[0]=='trace_0.8' and (v[3]=='all' or v[8]==1000.): print('material',v[3],v[8],np.round(v[15:25],5))
 r=[]
 for t,w in [(.13,.14),(.16,.10),(.16,.14),(.20,.14)]:
  for z,y,roll,pitch in itertools.product([-.05,.05],[-.05,.05],[-.1,.1],[-.25,.25]):
   r+=assess(L,t,w,'all',z,y,pitch,roll)
 save10('linear_corners',fields,r)
 for nm,a,*_ in L:
  pick=[u for u in r if u[0]==nm and u[1:3]==[T10,W10]]
  print(nm,'corner maxima',np.round(np.max([u[15:25]for u in pick],axis=0),5))
if __name__=='__main__':screen();selected()
