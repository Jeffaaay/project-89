"""Find first geometric contact for each driving flank, fixed output and no support deflection."""
from full9 import *
def go():
 from scipy.spatial.transform import Rotation
 a=np.load(D.parent/'A07/visual/assembly.npz')
 rows=[];r2=[]
 for i,s in enumerate(('L1','L3','L4','L5')):
  def b(n):return fm(tm.Trimesh(a[s+'_'+n+'_v'],a[s+'_'+n+'_f']))
  p0=np.array([[-31,0,-1.2],[0,0,0],[37.6,0,0],[67.1,0,0.]])[i]
  p1=p0+np.array([[0,0,4.65],[0,3.4,0],[0,0,3.4],[0,0,3.4]])[i]
  ratio=[20,13,13,13][i]; gear=104 if not i else 52
  def pose(b,p,ax,angle):
   R=Rotation.from_euler(ax,angle,degrees=True).as_matrix()
   return obj(b,p-R@p,R)
  for mode in (0,1):
   worm=b('worm' if mode==0 else 'driver')
   driven=b('wheel' if mode==0 else 'spur')
   def onset(q):
    right=pose(driven,p0 if mode==0 else p1,('z'if i==1 else 'y')if mode==0 else 'x',(-q if i==1 else q) if mode==0 else q*ratio)
    def hit(delta):
     l=pose(worm,p1 if mode==0 else p0,'x',(q+delta)*(ratio if mode==0 else -gear))
     return bool(fcl.collide(l,right,fcl.CollisionRequest(),fcl.CollisionResult()))
    assert not hit(0),(s,mode,q)
    res=[]
    for sg in (-1,1):
     lo=0.;hi=(2 if mode==0 else .2)
     assert hit(sg*hi),(s,mode,q)
     for k in range(12):
      mid=(lo+hi)*.5
      if hit(sg*mid):hi=mid
      else:lo=mid
     res.append(lo)
    return res
   v=[]
   for q in np.arange(96)/96*(180/ratio if mode==0 else 360/(gear*(12 if i else 15))):
    left,right=onset(q)
    rows.append([s,mode,q,left,right,left+right]);v.append([left,right,left+right])
   r2.append([s,mode,*np.min(v,axis=0),*np.max(v,axis=0)])
   print(r2[-1],flush=True)
 log('flank','unit spur centre_deg neg_deg pos_deg total_deg',rows)
 log('bound','unit spur min_neg min_pos min_total max_neg max_pos max_total',r2)
if __name__=='__main__':go()
