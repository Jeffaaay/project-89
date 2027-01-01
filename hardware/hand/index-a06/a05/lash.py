from check import *
from scipy.spatial.transform import Rotation
def turn(part,p,ax,d):
 r=Rotation.from_rotvec(ax*np.deg2rad(d)).as_matrix()
 return obj(BV(part),p-r@p,r)
def onset(fn,sgn,full):
 assert not fn(0.)
 lo=0.;hi=full*.5
 if not fn(sgn*hi):return np.nan
 for _ in range(14):
  m=(lo+hi)/2
  if fn(sgn*m):hi=m
  else:lo=m
 return hi
def main():
 out=[]
 for i,pre in enumerate(['L1','L3','L4','L5']):
  p=np.array([-31.,0.,-1.2]) if i==0 else piv[i]
  a=np.array([-1.,0.,0.]) if i==1 else np.array([1.,0.,0.])
  z=np.array([0.,0.,1.])if i==1 else np.array([0.,1.,0.])
  d=p+[[0.,0.,4.65],[0.,3.4,0.],[0.,0.,3.4],[0.,0.,3.4]][i]
  nt=26 if i else 40;r=2.60 if i else 3.875
  for j in range(8):
   res=[]
   for spur in (True,False):
    f=j/8
    da=360/(12 if i else 15) if spur else 180
    db=-360/(48 if i else 78) if spur else 360/nt
    left=turn(pre+('_driver'if spur else '_worm'),p if spur else d,a,da*f)
    def chk(delta):
     right=turn(pre+('_spur'if spur else '_wheel'),d if spur else p,a if spur else z,db*f+delta)
     return fcl.collide(left,right,fcl.CollisionRequest(),fcl.CollisionResult())>0
    e=[onset(chk,s,abs(db))for s in (-1,1)];res.append(sum(e))
    if not spur and i in (0,2):print(pre,j,*e,flush=True)
   teeth=res[0]*2/nt+res[1]
   out.append([pre,j,*res,teeth,teeth+np.degrees(.05/r),teeth+np.degrees(.02/r)])
 with open('lash.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['part','phase_i','spur_deg','wheel_deg','tooth_only_deg','plus_050_deg','plus_020_deg']);w.writerows(out)
 for m in ['L1','L3','L4','L5']:
  a=np.array([r[2:]for r in out if r[0]==m]);print(m,a.min(0),a.max(0),flush=True)
if __name__=='__main__':main()
