from base import *
import cadquery as cq
step=A4.parent.parent/'outputs/P89-A05/A05.step'
def read():
 src=cq.importers.importStep(str(step)).solids().vals(); rows=old+meta
 assert len(src)==len(rows)
 ss={r[0]:s for r,s in zip(rows,src)}
 assert max(abs(r[-1]-ss[r[0]].Volume())for r in rows)<1e-5
 return ss
if __name__=='__main__':
 from OCP.BRepAdaptor import BRepAdaptor_Surface
 ss=read()
 print('step',len(ss),flush=True)
 cyl=[]
 for n,s in ss.items():
  for f in s.Faces():
   if f.geomType()!='CYLINDER':continue
   o=BRepAdaptor_Surface(f.wrapped).Cylinder()
   r=o.Radius()
   cyl.append([n,r,*o.Location().Coord(),*o.Axis().Direction().Coord(),f.Area()])
 dumpcsv('cyl.csv','part r x y z dx dy dz area',cyl)
 print('cyl',[(n,round(r,6),round(a,3))for n,r,*_,a in cyl if n in ('L1_rotor','L4_rotor')],flush=True)
 rows=[]
 for a,b,g,v in list(csv.reader(open('neighbors.csv',encoding='utf-8-sig')))[1:]:
  if float(g)>1e-7:continue
  if (np.minimum(bb(a)[1],bb(b)[1])-np.maximum(bb(a)[0],bb(b)[0])).min()<1e-8: continue
  vol=ss[a].intersect(ss[b]).Volume()
  rows.append((a,b,v,vol))
  if vol>1e-7:print('overlap',rows[-1],flush=True)
 dumpcsv('stepcheck.csv','part peer mesh_mm3 STEP_mm3',rows)
 print('STEP pairs',len(rows),flush=True)
