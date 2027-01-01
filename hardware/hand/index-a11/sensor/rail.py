import os,sys,json,csv
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh as tm; import manifold3d as md
root=Path(__file__).resolve().parents[2]
m,om,_=json.loads((root/'A05/new.json').read_text())
rows=[r for r in json.loads((root/'A04/a4.json').read_text()) if r[0] not in om]+m
s=cq.importers.importStep(str(root.parent/'outputs/P89-A05/A05.step')).solids().vals()
assert len(s)==len(rows)
pairs=[]
for n in ['MCP_rail','L1_palmStrut']:
 ix=[v[0]for v in rows].index(n)
 assert abs(s[ix].Volume()-rows[ix][-1])<1e-5
 p=np.load(root/('A05/new.npz'if n in [v[0]for v in m]else'A04/a4.npz'))
 t=tm.Trimesh(p[n+'_v'],p[n+'_f']); q=md.Manifold(md.Mesh64(np.array(t.vertices,dtype=float),np.array(t.faces,dtype='uint64')))
 assert q.status()==md.Error.NoError
 pairs.append([s[ix],q])
(a,x),(b,y)=pairs;r=[]
for i in range(251):
 delta=(0,-i*.025,0)
 u=a.translate(delta)
 r.append([i*.025,(x.translate(delta)^y).volume(),u.intersect(b).Volume()])
print(len(r),np.max(r,axis=0),sum(row[1]>1.e-7 for row in r),sum(row[2]>1.e-7 for row in r))
with Path(__file__).with_name('rail.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['offset_mm','mesh_mm3','STEP_mm3']);w.writerows(r)
