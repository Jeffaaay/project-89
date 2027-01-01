from pathlib import Path
import os,sys,itertools,json,time,csv,math
import numpy as np,trimesh as tm,fcl,manifold3d as md
from scipy.spatial.transform import Rotation as R
D=Path(__file__).resolve().parent;os.chdir(D)
W=Path(os.environ.get('WUJI_BODY',D/'ref')).resolve()
P=D/'out'
P.mkdir(exist_ok=True,parents=True)
names=['wrist','proximal','proximal_abd','middle','distal','tip_sensor_frame']
def rot(a,d):return R.from_euler(a,d,degrees=True).as_matrix()
piv=np.array([[-14.5,0,-1.2],[0.,0,0],[37.6,0.,0.],[67.1,0.,0.]])
def hand():
 m=[]
 for j,n in enumerate(names):
  o=tm.load_mesh(W/'meshes/left'/('l_wrist.STL' if not j else 'l_index_finger_'+n+'.STL'))
  v=o.vertices*1.e3
  if not j:v=(v-[24.9179212,3.06011839,-69.2034744])@R.from_quat([.0174242832,-.0855001658,-.0484346372,.995007639]).as_matrix()
  v=v[:,[2,0,1]]*[-1,-1,1]+piv[max(0,min(j-1,3))]
  o.vertices=v;o.fix_normals();m.append(o)
 return m
def fm(t):
 m=fcl.BVHModel();m.beginModel(len(t.vertices),len(t.faces));m.addSubModel(t.vertices.astype(float),t.faces.astype('int32'));m.endModel();return m
def obj(p,x=(0,0,0),r=np.eye(3)):return fcl.CollisionObject(p,fcl.Transform(np.array(r,float),np.array(x,float)))
def gap(u,v):return fcl.distance(u,v,fcl.DistanceRequest(),fcl.DistanceResult())
def solid(t):return md.Manifold(md.Mesh64(np.ascontiguousarray(t.vertices,dtype='float64'),np.ascontiguousarray(t.faces,dtype='uint64')))
def cyl(x,y,z,L,r,ax='x',a=0):
 t=rot('y',90+a) if ax=='x' else rot('x',-90) if ax=='y' else np.eye(3)
 return obj(fcl.Cylinder(r,L),[x,y,z],t)
if __name__=='__main__':
 M=hand();O=[obj(fm(o))for o in M]
 for n,o in zip(names,M):print(n,'closed?',o.is_volume,o.bounds.round(3).tolist(),solid(o).status())
 for i,rx in [(2,range(0,39)),(3,range(38,69)),(0,range(-64,-15,2))]:
  print('*****',names[i])
  for x in rx:
   a=[gap(cyl(x,0,0 if i else -1.2,.1,r),O[i]) for r in [1.5,4,6]]
   if i==3:a+= [gap(cyl(x,0,z,.1,6),O[i])for z in [.5,1.]]
   print(x,*[round(g,2) for g in a])
