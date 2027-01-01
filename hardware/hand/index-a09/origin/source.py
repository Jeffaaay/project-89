"""Use the official left-hand STEP only as an independent reference; keep supplier geometry local."""
import cadquery as cq, numpy as np, csv, os,hashlib
from pathlib import Path
from OCP.BRepAdaptor import BRepAdaptor_Surface
P=Path(__file__).resolve().parent
src=Path(os.environ.get('WUJI_STEP',P/'left.step'))
def shapes():
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='2e7221e3eb4e5f844bdc17d6fe946afeba75fc458881c5b239b8a4352fb715f7'
 v=cq.importers.importStep(str(src)).solids().vals()
 assert len(v)==28
 return v
if __name__=='__main__':
 v=shapes();a=[];b=[]
 for i,s in enumerate(v):
  if i not in (0,4,5,6,22,23,7,8,9,20,21):continue
  print(i,flush=True)
  s.exportBrep(str(P/(str(i)+'.brep')))
  for f in s.Faces():
   if f.geomType()!='CYLINDER':continue
   h=BRepAdaptor_Surface(f.wrapped).Cylinder()
   a.append([i,h.Radius(),f.Area(),*h.Location().Coord(),*h.Axis().Direction().Coord()])
  p,t=s.tessellate(.002,.045)
  np.savez_compressed(P/(str(i)+'.npz'),v=np.array([y.toTuple()for y in p]),f=t)
  b.append([i,s.Volume(),s.Area(),*s.Center().toTuple(),s.isValid()])
 for name,head,r in [('cyl','solid r area x y z dx dy dz',a),('solids','solid volume area x y z valid',b)]:
  with open(P/(name+'.csv'),'w',newline='')as f:w=csv.writer(f);w.writerow(head.split());w.writerows(r)
