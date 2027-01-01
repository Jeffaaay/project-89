from pathlib import Path
import os,sys,itertools,json,time,csv,math
import numpy as np,trimesh as tm,fcl,manifold3d as md
from scipy.spatial.transform import Rotation as R

from functools import lru_cache
import shapely as sh
ROOT=Path(__file__).resolve().parent
D=Path(os.environ.get('P89_A05', ROOT.parent / 'a05')).resolve()
A04=Path(os.environ.get('P89_A04', D / 'base')).resolve()
W=Path(os.environ.get('WUJI_BODY', ROOT / 'inputs')).resolve()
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
C=np.array([-31.,0.,-1.2])
def T(r,p):return np.vstack([np.column_stack([r,p-r@p]),[0,0,0,1]])
I=np.eye(4)
def frames(q):
 a=[I]
 for i,t in enumerate(q):a.append(a[-1]@T(rot('z' if i==1 else 'y',t),piv[i]))
 a.append(T(rot('y',q[0]),C))
 z=rot('y',-15)[:,2]*2.65;a.append(I.copy());a[-1][:3,3]=a[1][:3,:3]@z-z
 for i,p in enumerate([C,*piv[1:]]):
  h=a[[0,2,2,3][i]]
  for f in (0,1):
   ctr=p+np.array([[0,0,4.65],[0,3.4,0],[0,0,3.4],[0,0,3.4]])[i]*f
   a.append(h@T(rot('x',q[i]*([20,13,13,13]if f else [-104,-52,-52,-52])[i]),ctr))
 return np.array(a)
from xml.etree import ElementTree as et
def tree():
    wrist=et.parse(W/'mjcf/left.xml').find(".//body[@name='l_wrist']")
    M={'wrist':hand()[0]}
    def add(item,r=np.eye(3),t=np.zeros(3)):
        name=item.attrib['name']
        a=np.fromstring(item.attrib.get('pos','0 0 0'),sep=' ')*1000
        b=np.fromstring(item.attrib.get('quat','1 0 0 0'),sep=' ')
        t=t+r@a;r=r@R.from_quat(np.roll(b,-1)).as_matrix()
        u=tm.load_mesh(W/'meshes/left'/(name+'.STL'))
        v=u.vertices*1000@r.T+t
        v=(v-[24.9179212,3.06011839,-69.2034744])@R.from_quat([.0174242832,-.0855001658,-.0484346372,.995007639]).as_matrix()
        u.vertices=v[:,[2,0,1]]*[-1,-1,1]+piv[0]
        u.fix_normals();M[name]=u
        for child in item.findall('body'):add(child,r,t)
    for item in wrist.findall('body'):add(item)
    return M
