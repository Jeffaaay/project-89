import os,sys,json,csv,math,itertools,hashlib
from functools import lru_cache
from pathlib import Path
import numpy as np, trimesh as tm, fcl, manifold3d as md
D=Path(__file__).resolve().parent
os.chdir(D)
A4=D.parent.parent/'A04'; A5=A4.parent/'A05';F5=A5/'flex'
meta,omit,paint=json.load(open(A5/'new.json'))
old = [r for r in json.load(open(A4/'a4.json')) if r[0] not in omit]
parts = {r[0]:r for r in old+meta if not r[0].startswith('Cover')}
A=np.load(A4/'a4.npz'); C=np.load(A5/'new.npz')
Z={r[0]:A for r in old}; Z.update({r[0]:C for r in meta})
F=np.load(F5/'flex.npz'); Z.update({n:F for n,g,c in json.load(open(F5/'flex.json'))})
P=np.load(F5/'pads.npz'); Z.update({n:P for n,g,c in json.load(open(F5/'pads.json'))})
M={}
def mesh(n):
 if n not in M:
  p=Z[n]
  t=tm.Trimesh(p[n+'_v'],p[n+'_f'],process=False)
  if not t.is_volume:t.merge_vertices(digits_vertex=6); t.update_faces(t.nondegenerate_faces(height=1e-8)); t.remove_unreferenced_vertices()
  if t.volume<0:t.invert()
  M[n]=t
 return M[n]
@lru_cache(None)
def bb(n):return mesh(n).bounds
@lru_cache(None)
def V(n):
 t=mesh(n); return md.Manifold(md.Mesh64(np.array(t.vertices,dtype=float),np.array(t.faces,dtype='uint64')))
@lru_cache(None)
def BV(n):
 t=mesh(n); m=fcl.BVHModel(); m.beginModel(len(t.vertices),len(t.faces));m.addSubModel(t.vertices.astype(float),t.faces.astype('int32'));m.endModel();return m
@lru_cache(None)
def obj(n):return tr(n,np.zeros(3))
def tr(n,v):return fcl.CollisionObject(BV(n),fcl.Transform(np.eye(3),np.array(v,float)))
def gap(a,b):return fcl.distance(a,b,fcl.DistanceRequest(),fcl.DistanceResult())
def dumpcsv(n,columns,rows):
 with open(n,'w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f); w.writerow(columns.split()); w.writerows(rows)
if __name__=='__main__':
 import networkx as nx
 rows=[];G=nx.Graph();G.add_nodes_from(parts)
 for a,b in itertools.combinations(parts,2):
  ov=np.minimum(bb(a)[1],bb(b)[1])-np.maximum(bb(a)[0],bb(b)[0])
  if min(ov)<-.51:continue
  g=gap(obj(a),obj(b))
  if g<1e-6:G.add_edge(a,b)
  if g>.51:continue
  v=(V(a)^V(b)).volume() if g<1.e-5 and min(ov)>1e-7 and not (V(a).is_empty() or V(b).is_empty()) else None
  rows.append((a,b,g,v))
 dumpcsv('neighbors.csv','part peer mesh_gap_mm mesh_intersection_mm3',rows)
 dumpcsv('bodies.csv','part type group mode solids CAD_mm3 mesh_mm3 closed minX minY minZ maxX maxY maxZ contact nearest_mm peer',[(n,*row[1:],mesh(n).volume,not V(n).is_empty(),*bb(n).flatten(),G.degree(n),*min([(g,b if a==n else a)for a,b,g,v in rows if n in (a,b)]or[(None,None)]))for n,row in parts.items()])
 print('components',sorted([len(g)for g in nx.connected_components(G)]))
 for n in parts:
  if n.startswith(('L3','L4','L5')) and not n.startswith('L4') and not G.degree(n)==0:continue
  print(n,bb(n).round(3).flatten(),list(G.neighbors(n)),[(a if a!=n else b,round(d,4)) for a,b,d,_ in rows if n in(a,b) and 1e-6<d<.15])
 print('open', [n for n in parts if V(n).is_empty()])
 print('uncertain', [(a,b)for a,b,g,v in rows if v and v>1.e-6])
