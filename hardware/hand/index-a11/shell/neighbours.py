"""All 20 adjacent visual links in the common WUJI left hand frame. No modifications to index poses.
Middle flex only is an environment alternative, independent of the fixed-neighbour requirement."""
import csv,sys,numpy as np,trimesh as tm, fcl
from pathlib import Path
from functools import lru_cache
from xml.etree import ElementTree as ET
from scipy.spatial.transform import Rotation
from scipy.stats import qmc
D=Path(__file__).resolve().parent;W=D.parents[1];U=W/'r26verify/motion/wuji'
def transform(e):
 m=np.eye(4)
 m[:3,:3]=Rotation.from_quat(np.roll(np.fromstring(e.get('quat','1 0 0 0'),sep=' '),-1)).as_matrix()
 m[:3,3]=np.fromstring(e.get('pos','0 0 0'),sep=' ')*1000.
 return m
def turn(a,k):
 m=np.eye(4)
 m[:3,:3]=Rotation.from_rotvec(k*a*np.pi/180.).as_matrix()
 return m
def fm(m):
 b=fcl.BVHModel();b.beginModel(len(m.vertices),len(m.faces));b.addSubModel(m.vertices,m.faces);b.endModel();return b
wrist=ET.parse(U/'mjcf/left.xml').find(".//body[@name='l_wrist']")
A=np.eye(4);A[:3,:3]=np.array([[0,0,-1],[-1,0,0],[0,1,0]])
A[:3,3]=[-14.5,0,-1.2];A=A@np.linalg.inv(transform(wrist.find("body[@name='l_index_finger_proximal']")))
class Digit:
 def __init__(self,el):
  self.name=el.get('name');self.name=self.name.split('_')[1]
  self.r=[];self.B=[];self.v=[]
  for b in el.iter('body'):
   m=tm.load_mesh(U/'meshes/left'/(b.get('name')+'.STL'));m.apply_scale(1000.)
   self.B.append(fm(m));self.v.append(m)
   j=b.find('joint')
   self.r.append((transform(b),np.fromstring(j.get('axis'),sep=' ') if j is not None else np.zeros(3)))
  assert len(self.r)==5
  bb=np.array([m.bounds for m in self.v])
  self.mean=bb.mean(1);self.h=np.ptp(bb,axis=1)/2
 def pose(self,q):
  out=[];t=A
  for (T,a),b in zip(self.r,(*q,0.)):
   t=t@T@turn(b,a);out.append(t)
  tt=np.array(out);R=tt[:,:3,:3];P=tt[:,:3,3]
  z=(R@self.mean[:,:,None])[:,:,0]+P
  return (z,(abs(R)@self.h[:,:,None])[:,:,0],[fcl.CollisionObject(c,fcl.Transform(r,p)) for c,r,p in zip(self.B,R,P)],tt)
dig={u.name:u for u in [Digit(b)for b in wrist.findall('body')]}
rest={k:d.pose(np.zeros(4))for k,d in dig.items()}
index=dig['index']
req=fcl.DistanceRequest()
def closest(a,b,cap=1.):
 lo=np.linalg.norm(np.maximum(abs(a[0][:,None,:]-b[0][None,:,:])-a[1][:,None,:]-b[1][None,:,:],0),axis=-1)
 best=[cap,0,0]
 for flat in np.argsort(lo.ravel()):
  i,j=divmod(int(flat),5)
  if lo[i,j]>=best[0]:break
  dst=fcl.distance(a[2][i],b[2][j],req,fcl.DistanceResult())
  if dst<best[0]:best=[max(0.,dst),i+1,j+1]
  if best[0]<=1e-8:break
 return best
other=['thumb','ring','pinky']
@lru_cache(None)
def middle(q):
 m=dig['middle'].pose((q,0.,0.,0.))
 return m,min(closest(m,rest[n])[0]for n in other)
def posture(q):
 a=index.pose(q)
 return a,*(closest(a,rest[n])[0]for n in ['middle',*other])
def check(i,q,cap):
 a,dm,dt,dr,dp=posture(q)
 options=[]
 if dm<cap:
  for trial in (5,10,15,20,25,30,35,40,45,50):
   for side in (1,-1):
    b,others=middle(trial*side)
    dst=closest(a,b)[0]
    if min(dst,others)>=cap:options.append((side*trial,dst,others))
   if options:break
 val,near,ring=max(options,key=lambda z:min(z[1:]),default=(0.,dm,middle(0)[1]))
 return [i,*q,dm,dt,dr,dp,val,near,ring,int(dm<cap),int(min(near,ring)<cap),int(min(near,ring,dt,dr,dp)<cap)]
def get():
 q=np.vstack([np.loadtxt(W/'A10'/('grid%d.csv'%j),skiprows=1,delimiter=',',usecols=range(5))for j in range(3)])
 q=q[np.argsort(q[:,0])]
 assert np.all(q[:,0]==np.arange(705))
 return q[:,1:]
def save(n,cols,data):
 with open(D/(n+'.csv'),'w',newline='') as f:
  x=csv.writer(f);x.writerow(cols.split());x.writerows(data)
def validate():
 ref=np.load(W/'A07/visual/assembly.npz')
 for i,(m,t) in enumerate(zip(index.v,rest['index'][3]),1):
  b=(m.vertices@t[:3,:3].T+t[:3,3])
  assert np.max(abs(np.array([b.min(0),b.max(0)])-np.array([ref[f'ref{i}_v'].min(0),ref[f'ref{i}_v'].max(0)])))<1.e-5
def main():
 validate()
 cap=.2
 tr=np.loadtxt(D.parent/'control/poses.csv',delimiter=',',skiprows=1)
 for n,q in [('fixed',get()),('reserve',np.array([-60,-40,-60,-60])+qmc.Sobol(4,scramble=True,seed=110118).random_base2(8)*[150,80,180,150]),('playing',np.degrees(tr[:,3:7]))]:
  data=np.array([check(i,v,cap)for i,v in enumerate(q)])
  save(n,'i flex side pip dip middle_mm thumb_mm ring_mm pinky_mm mid_flex_deg moved_gap_mm moved_vs_rest_mm needs_move mid_failed any_failed',data)
  print(n,len(data),'touch',(data[:,5:9]<1e-7).sum(0),'clearance',data[:,5:9].min(0),data[:,-3:].sum(0),abs(data[:,9]).max(),flush=True)
if __name__=='__main__':main()
