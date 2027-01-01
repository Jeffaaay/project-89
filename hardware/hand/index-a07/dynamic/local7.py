from joint7 import *
from pathlib import Path
import itertools, manifold3d as md, fcl, shapely as sh
from scipy.spatial.transform import Rotation as R
from scipy.stats import qmc
from collections import Counter
from functools import lru_cache
a4=B.parent/'A04'
meta,om,_=json.load(open(B/'new.json'))
data={}
M={};G={}
def readmesh(p,n):
 t=tm.Trimesh(p[n+'_v'],p[n+'_f'],process=False)
 t.merge_vertices(digits_vertex=6); t.update_faces(t.nondegenerate_faces(height=1e-8));t.remove_unreferenced_vertices()
 return t
for src,records in [(a4/'a4.npz',json.load(open(a4/'a4.json'))),(B/'new.npz',meta)]:
 z=np.load(src)
 for n,c,g,r,*_ in records:
  if n in om:continue
  M[n]=readmesh(z,n)
  G[n]=(7+2*["L1","L3","L4","L5"].index(n[:2])+int(r=="worm")) if r in ("worm","rotor")else 5 if r=='crank'else 6 if r=='rod'else g
dyn=parts()
for n,(g,c,m)in dyn.items():M[n]=m;G[n]=g
def solid(t):return md.Manifold(md.Mesh64(np.ascontiguousarray(t.vertices,dtype='float64'),np.ascontiguousarray(t.faces,dtype='uint64')))
def fm(t):
 m=fcl.BVHModel();m.beginModel(len(t.vertices),len(t.faces));m.addSubModel(t.vertices.astype(float),t.faces.astype('int32'));m.endModel();return m
def obj(p,x=(0,0,0),r=np.eye(3)):return fcl.CollisionObject(p,fcl.Transform(np.array(r,float),np.array(x,float)))
def gap(u,v):return fcl.distance(u,v,fcl.DistanceRequest(),fcl.DistanceResult())
def hit(u,v):return bool(fcl.collide(u,v,fcl.CollisionRequest(),fcl.CollisionResult()))
@lru_cache(None)
def solid0(n):return solid(M[n])
@lru_cache(None)
def bv(n):return fm(M[n])
@lru_cache(None)
def ob(n):return obj(bv(n))
def annular(k,c,ri=2.48,ro=5.99,w=1.5):
 T=np.eye(4);T[:3,:3]=basis(k).T;T[:3,3]=pt(k,0.,0.,c)
 t=tm.creation.annulus(r_min=ri,r_max=ro,height=w,transform=T,sections=144)
 if t.volume<0:t.invert()
 return t
def table(name,cols,rows):
 with open(D/name,'w',newline='')as f:
  wr=csv.writer(f);wr.writerow(cols.split());wr.writerows(rows)
def nearby(a,b):
 return np.min(np.minimum(a[1],b[1])-np.maximum(a[0],b[0]))
def compare():
 rows=[]
 for n,m in M.items():
  if n not in dyn:continue
  for b,u in M.items():
   if b==n or nearby(m.bounds,u.bounds)<-.21:continue
   d=gap(ob(n),ob(b))
   if d<.21:
    v=(solid0(n)^solid0(b)).volume() if d<1e-5 else 0.
    rows.append([n,b,d,v])
    if d<.0851:print(n,b,round(d,6),round(v,9))
 table('pairs7.csv','part other distance_mm overlap_mm3',rows)
 rows=[]
 for k in [3,4]:
  for c in [6.10,5.07]:
   for n in ('spiral','ring_lo','ring_hi','cavity'):
    t=annular(k,c)if n=='cavity' else M[f'F{k}_spiral' if n=='spiral' else f'Cover{k}_{int((n=="ring_hi")^(k==3))}'].copy().apply_translation((c-6.10)*basis(k)[2])
    for b,u in M.items():
     if b in dyn or b.startswith('Cover') or nearby(t.bounds,u.bounds)<1e-6:continue
     v=(solid(t)^solid0(b)).volume()
     if v>1e-5:rows.append([k,c,n,b,v]);print(*rows[-1])
 table('inward.csv','joint center_mm part other overlap_mm3',rows)
def poseinsert():
 rows=[];delayed={2:{'P_L2_out','ARM2_elbow','L2_keyshaft','MCP_stop0','L3_keyshaft','L3_stop0','L3_stop1'},3:{'P_L3_in'},4:{'P_L4_out'}}
 for k in [2,3,4]:
  a=[n for n in M if n.startswith(('F'+str(k)+'_','Cover'+str(k)+'_'))]
  for d in np.linspace(5,0,51):
   offset=d*basis(k)[2]*(-1 if k==2 else 1)
   hits=[]
   for n in a:
    p=obj(bv(n),offset)
    for b,u in M.items():
     if b in a or nearby(M[n].bounds+offset,u.bounds)<2e-6:continue
     if hit(p,ob(b)):
      v=(solid0(n).translate(offset)^solid0(b)).volume()
      if v>1e-7:hits.append(b)
   rows.append([k,d,' '.join(sorted(set(hits))),' '.join(sorted(set(hits)-delayed[k]))])
  print('insert',k,Counter(r[2]for r in rows[-51:]),Counter(r[3]for r in rows[-51:]),flush=True)
 table('insert7.csv','joint offset_mm allhits stagedhits',rows)
if __name__=='__main__':compare();poseinsert()
