"""Replay with actual input pinion angle as boundary condition for the intermediate shaft.
Do not adjust the measured motor or output angles. Log the residual rigid worm overlap."""
from envelope9 import *
from scipy.spatial.transform import Rotation
def eval_mesh(i):
 a=np.load(D.parent/'A07/visual/assembly.npz')
 name=['L1','L3','L4','L5'][i]
 p=np.array([[-31.,0,-1.2],[0.,0,0],[37.6,0,0],[67.1,0,0]])[i]
 d=p+[0,3.4 if i==1 else 0,4.65 if not i else 0 if i==1 else 3.4]
 def make(n):
  n=name+'_'+n
  mesh=tm.Trimesh(a[n+'_v'],a[n+'_f'])
  return fm(mesh)
 ma,mb,mw,mf=map(make,['driver','spur','worm','wheel'])
 def turn(m,p,v,shift=0,ax='x'):
  r=Rotation.from_euler(ax,v).as_matrix()
  return obj(m,p-r@p+[shift,0,0],r)
 def touch(o,v):
  return bool(fcl.collide(o,v,fcl.CollisionRequest(),fcl.CollisionResult()))
 ratio=13 if i else 20;net=52 if i else 104
 trace=np.loadtxt(D/'visual/poses.csv',skiprows=1,delimiter=',')
 out=[]
 for j,row in enumerate(trace):
  q,r=row[i+3],row[i+11]
  motor=turn(ma,p,-net*r)
  joint=turn(mf,p,(-q if i==1 else q),ax='z' if i==1 else 'y')
  def dx(w):return np.clip(-(w-q)*(2.6 if i else 3.875),-.025,.025)
  def clash(w):return touch(motor,turn(mb,d,w*ratio,dx(w)))
  # Approach the driven tooth from the free centre, up to the first touching configuration.
  v=np.sign(r-q);lo=0.;hi=min(np.radians(.1),abs(r-q))
  assert not clash(r)
  if not clash(r-hi*v):lo=hi
  else:
   for _ in range(14):
    mid=(lo+hi)/2
    if clash(r-mid*v):hi=mid
    else:lo=mid
  w=r-lo*v
  def wh(s):return touch(joint,turn(mw,d,s*ratio,dx(s)))
  hit=wh(w)
  assert not clash(w)
  u=w
  if hit:
   lower=q;upper=w;assert not wh(q)
   for _ in range(12):
    m=(lower+upper)/2
    if wh(m):upper=m
    else:lower=m
   u=lower
  out.append([j,q,r,w,dx(w),lo,int(hit),u,abs(w-u)*(2.6 if i else 3.875)*1000])
 with open(D/('mesh'+str(i)+'.csv'),'w',newline='')as f:
  a=csv.writer(f);a.writerow('time_index q_rad r_rad w_rad x_mm spur_rad flank_intersection contact_rad arc_excess_um'.split());a.writerows(out)
 print(name,len(out),sum(z[-3]for z in out),max(z[-1]for z in out))
def combine():
 u=np.column_stack([np.loadtxt(D/f'mesh{i}.csv',skiprows=1,delimiter=',')[:,3:5] for i in range(4)])
 np.savetxt(D/'visual/gear.csv',u,delimiter=',',header='w1_rad,x1_mm,w3_rad,x3_mm,w4_rad,x4_mm,w5_rad,x5_mm',comments='')
if __name__=='__main__':
 if sys.argv[1]=='join':combine()
 else:eval_mesh(int(sys.argv[1]))
