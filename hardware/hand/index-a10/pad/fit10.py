"""Outline-preserving clearance comparison. Local fixture error = displaced arm relative to rigidly fixtured halves."""
from pad10 import *

def placement(dx=0.,dy=0.,dz=0.,pitch=0.,roll=0.,yaw=0.):
 r=T(rot('z',yaw)@rot('y',pitch)@rot('x',roll),piv[3])
 r[:3,3]+=np.array([dx,dy,dz])
 return r
def fitpose(a,geo,pose,checkpath=False):
 arm=a.shape['ARM5_drive'].transform(pose[:3]);A=obj(fm(asmesh(arm)))
 hits=[];ming=100.;trials=0;fails=0
 for tag,k in [('neg',-1),('pos',1)]:
  shell=geo['piece4_'+tag][0]
  tests=np.arange(0.,2.001,.025) if checkpath else [0.]
  q=fm(asmesh(shell))
  for step in tests:
   trials+=1;shift=(0,0,k*step);u=obj(q,shift)
   if step==0:ming=min(ming,gap(u,A))
   elif not fcl.collide(u,A,fcl.CollisionRequest(),fcl.CollisionResult()):continue
   z=(shell.translate(shift)^arm).volume()
   if abs(z)>EPS:
    hits.append([tag,step,z]);fails+=1;break
 return [trials,fails,ming,max([abs(v[-1])for v in hits],default=0.)]
def combinations():
 for u in itertools.product([-1,1],repeat=5):
  yield tuple(np.array(u)*[.05,.05,.05,.25,.10])
def dimension(a):
 rows=[]
 cases=[(j,.14)for j in [.04,.07,.10,.13,.16,.20]]
 for t,w in cases:
  b=design(a,t,w)
  for u in combinations():
   rows.append([t,w,*u,*fitpose(a,b,placement(*u))])
  p=[v for v in rows if v[0]==t]
  print('corner',t,sum(v[-3]==0 for v in p),len(p),min(v[-2]for v in p),flush=True)
 save10('envelope','t w dx dy dz pitch_y roll_x pose_pairs failed_faces min_rigid_gap_mm peak_mm3',rows)
def selected(a):
 b=load10();rows=[]
 # Only crop away portions beyond every displaced arm AABB. The moving halves translate outward.
 for name in ['piece4_pos','piece4_neg']:b[name]=(b[name][0]^rect(67.8,76.6,-7.85,-5.65,-4.,4.),*b[name][1:])
 def run(kind,level,dx=0.,dy=0.,dz=0.,pitch=0.,roll=0.,yaw=0.):
  u=[dx,dy,dz,pitch,roll,yaw]
  rows.append([kind,level,*u,*fitpose(a,b,placement(*u),True)])
 for h in [.005,.025,.05,.08,.12,.15,.16,.17,.2]:
  for z in [-h,h]:run('z',h,dz=z)
 for h in [.05,.10,.25,.5,1.,1.1,1.5]:
  for z in [-h,h]:run('pitch',h,pitch=z);run('roll',h,roll=z);run('yaw',h,yaw=z)
 for h in [.025,.05,.08,.10,.15]:
  for i,j in itertools.product([-1,0,1],repeat=2):
   if i or j:run('xy',h,dx=i*h,dy=j*h)
 for u in combinations():run('mixed',.05,*u)
 save10('paths','group level dx dy dz pitch_y roll_x yaw_z pose_pairs failed_faces min_rigid_gap_mm peak_mm3',rows)
 for key,h in sorted(set((v[0],v[1])for v in rows)):
  data=[v[-3]for v in rows if v[:2]==[key,h]]
  print('paths',key,h,sum(x==0 for x in data),len(data),flush=True)
if __name__=='__main__':
 a=base10()
 if 'select'in sys.argv:selected(a)
 else:dimension(a)
