from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import trimesh
import manifold3d as man
import fcl
from scipy.spatial.transform import Rotation
import csv
base=Path(__file__).resolve().parent
xml=base.parent.parent/'r26verify/motion/wuji/mjcf/left.xml'
tree=ET.parse(xml)
assert tree.getroot().get('model')=='wujihand2_3-left'
def vec(node,key):
    return np.fromstring(node.attrib[key],sep=' ')
mid=tree.find(".//body[@name='l_index_finger_middle']")
dst=mid.find("body[@name='l_index_finger_distal']")
tip=dst.find("body[@name='l_index_finger_tip_sensor_frame']")
j=dst.find('joint')
p=vec(dst,'pos')*1e3
assert (vec(j,'pos')==0).all() and dst.get('quat')==None and tip.get('quat')==None and (vec(tip,'pos')==0).all()
ax=vec(j,'axis')
mn,mx=np.rad2deg(vec(j,'range'))
def read_mesh(node):
    key=node.get('name')
    assert all(g.get('mesh')==key and g.get('pos') is None and g.get('quat') is None for g in node.findall('geom'))
    f=xml.parent/tree.find('compiler').get('meshdir')/tree.find(f"asset/mesh[@name='{key}']").get('file')
    t=trimesh.load_mesh(f,process=False).apply_scale(1e3)
    v,i=np.unique(t.vertices,axis=0,return_inverse=True)
    return trimesh.Trimesh(v,i.reshape(-1,3),process=False)
def solid(t):
    s=man.Manifold(man.Mesh64(np.array(t.vertices),np.array(t.faces,dtype=np.uint64)))
    print(t.is_watertight,s.status(),s.volume(),s.num_tri(),flush=True)
    assert s.status()==man.Error.NoError
    return s
def bvh(t):
    b=fcl.BVHModel(); b.beginModel(len(t.faces),len(t.vertices)); b.addSubModel(t.vertices,t.faces); b.endModel()
    return b
def pair(b1,b2,rot):
    x,y=fcl.CollisionObject(b1),fcl.CollisionObject(b2,fcl.Transform(rot,p))
    ans=fcl.DistanceResult()
    d=fcl.distance(x,y,fcl.DistanceRequest(enable_nearest_points=True),ans)
    return d,ans.nearest_points
def matrix(deg):
    return Rotation.from_rotvec(ax*np.deg2rad(deg)).as_matrix()
if __name__=='__main__':
    A,B,C=map(read_mesh,[mid,dst,tip])
    print('mesh faces', len(A.faces),len(B.faces),len(C.faces),flush=True)
    a,b,c=map(solid,[A,B,C])
    fa,fb,fc=map(bvh,[A,B,C])
    print('fixed distal/tip', (b^c).volume())
    angles=np.r_[mn,np.arange(np.ceil(mn),np.floor(mx)+1),mx]
    with (base/'dip.csv').open('w',newline='') as fp:
        w=csv.writer(fp); w.writerow(['q_deg','mid_dist_mm','mid_tip_mm','mid_dist_mm3','mid_tip_mm3','mid_dist_bounds_mm','mid_tip_bounds_mm'])
        for ang in angles:
            R=matrix(ang); tr=np.column_stack([R,p])
            d,pts=pair(fa,fb,R); e,pts2=pair(fa,fc,R)
            u=a^b.transform(tr); v=a^c.transform(tr)
            assert u.status()==man.Error.NoError and v.status()==man.Error.NoError
            row=[ang,d,e,u.volume(),v.volume(),u.bounding_box() if not u.is_empty() else '',v.bounding_box() if not v.is_empty() else '']
            if ang in (mn,0,mx) or ang%15==0: print(row,pts,pts2,flush=True)
            w.writerow(row)
