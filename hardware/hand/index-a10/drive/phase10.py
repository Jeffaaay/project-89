"""Use separate geometric contact maps for the two gear pairs. Rotation in output-equivalent radians."""
from pathlib import Path
import sys,csv
import numpy as np
from scipy.spatial.transform import Rotation
import fcl,trimesh as tm
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'A09'))
from envelope9 import fm,obj
def maps(i,n=192):
 a=np.load(D.parents[1]/'A07/visual/assembly.npz')
 name=['L1','L3','L4','L5'][i]
 p=np.array([[-31.,0,-1.2],[0.,0,0],[37.6,0,0],[67.1,0,0]])[i]
 d=p+[0,3.4 if i==1 else 0,4.65 if not i else 0 if i==1 else 3.4]
 def make(n):
  z=name+'_'+n
  return tm.Trimesh(a[z+'_v'],a[z+'_f'])
 ma,mb,mw,mf=[fm(make(n))for n in ['driver','spur','worm','wheel']]
 def turn(m,p,v,shift=0,ax='x'):
  r=Rotation.from_euler(ax,v).as_matrix()
  return obj(m,p-r@p+[shift,0,0],r)
 def touch(o,v):
  return bool(fcl.collide(o,v,fcl.CollisionRequest(),fcl.CollisionResult()))
 ratio=13 if i else 20;net=52 if i else 104;R=2.6 if i else 3.875
 out=[]
 for k in range(n):
  w=k*2*np.pi/n/(net*(12 if i else 15))
  q=k*np.pi/n/ratio
  pair=turn(mb,d,w*ratio)
  joint=turn(mf,p,(-q if i==1 else q),ax='z' if i==1 else 'y')
  row=[k,w,q]
  for which,x in enumerate([0,-.025,-.0125,0,.0125,.025]):
   def clash(b):
    if which==0:return touch(pair,turn(ma,p,-(w+b)*net))
    return touch(joint,turn(mw,d,(q-x/R+b)*ratio,x))
   assert not clash(0),(i,k,x)
   for sign in [-1,1]:
    lo=0.;hi=.0016 if not which else .025
    assert clash(sign*hi)
    for _ in range(16):
     m=(lo+hi)/2
     if clash(m*sign):hi=m
     else:lo=m
    row.append(sign*lo)
  out.append(row)
 with open(D/f'flank{i}.csv','w',newline='')as f:
  a=csv.writer(f);a.writerow('i w_rad q_rad s_neg s_pos'.split()+[f'wm{j}_{t}' for j in range(5)for t in ['neg','pos']]);a.writerows(out)
 print(name,len(out),np.degrees(np.ptp(np.array(out)[:,5::2],axis=1)).max(),flush=True)
if __name__=='__main__':maps(int(sys.argv[1]))
