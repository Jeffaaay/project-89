"""Find first geometric contact for each driving flank, fixed output and no support deflection."""
import sys,csv,numpy as np, fcl,trimesh as tm
from pathlib import Path
D=Path(__file__).resolve().parent
def fm(m):
 b=fcl.BVHModel();b.beginModel(len(m.vertices),len(m.faces));b.addSubModel(m.vertices,m.faces);b.endModel();return b
def obj(m,t,r):return fcl.CollisionObject(m,fcl.Transform(r,t))
def go():
 from scipy.spatial.transform import Rotation
 a=np.load(D.parent/'A07/visual/assembly.npz')
 rows=[];r2=[]
 for i,s in enumerate(('L1','L3','L4','L5')):
  if i!=int(sys.argv[1]):continue
  def b(n):return fm(tm.Trimesh(a[s+'_'+n+'_v'],a[s+'_'+n+'_f']))
  p0=np.array([[-31,0,-1.2],[0,0,0],[37.6,0,0],[67.1,0,0.]])[i]
  p1=p0+np.array([[0,0,4.65],[0,3.4,0],[0,0,3.4],[0,0,3.4]])[i]
  ratio=[20,13,13,13][i]; gear=104 if not i else 52
  def pose(b,p,ax,angle):
   R=Rotation.from_euler(ax,angle,degrees=True).as_matrix()
   return obj(b,p-R@p,R)
  worm,gearA,gearB,wheel=map(b,['worm','driver','spur','wheel'])
  def advance(m,p,ang,off):
   R=Rotation.from_euler('x',ang,degrees=True).as_matrix()
   return obj(m,p-R@p+[off,0,0],R)
  def flank(q,sg):
   out=pose(wheel,p0,'z'if i==1 else 'y',-q if i==1 else q)
   ax=.025
   def first(f,hi):
    lo=0.
    assert not f(0.)
    assert f(hi)
    for _ in range(13):
     mid=.5*(lo+hi)
     if f(mid):hi=mid
     else:lo=mid
    return lo
   def clash(l,r):return fcl.collide(l,r,fcl.CollisionRequest(),fcl.CollisionResult())>0
   # If the first rotation fits, the screw may also translate as its driven flank changes.
   def trial(d):
    x=-sg*min(ax,d*np.pi/180*(2.60 if i else 3.875))
    return clash(advance(worm,p1,(q+d*sg)*ratio,x),out)
   d=first(trial,2.5)
   x=-sg*min(ax,d*np.pi/180*(2.60 if i else 3.875))
   assert abs(abs(x)-.025)<1.e-8,(q,d,x)
   right=advance(gearB,p1,(q+sg*d)*ratio,x)
   def pin(t):return clash(advance(gearA,p0,-(q+sg*(d+t))*gear,0),right)
   t=first(pin,.15)
   return d,t,d+t
  data=[]
  for k in range(96):
   q=k*180./ratio/96
   z=[q,*flank(q,-1),*flank(q,1)]
   data.append(z)
  with open(D/('envelope'+str(i)+'.csv'),'w',newline='')as f:
   w=csv.writer(f);w.writerow('q_deg worm_neg spur_neg total_neg worm_pos spur_pos total_pos'.split());w.writerows(data)
  print(s,np.min(data,axis=0),np.max(data,axis=0),flush=True)
if __name__=='__main__':go()
