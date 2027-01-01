"""Local contact search and ray witnesses for WUJI LH installation STEP."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from alignment import mat,org,local,a
import numpy as np,csv,cadquery as cq
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from functools import lru_cache
@lru_cache(None)
def read(k):return cq.Shape.importBrep(str(P.parent/(str(k)+'.brep')))
def move(q,d,p):
 c=org+p@mat
 return q.rotate(c.tolist(),(c+mat[1]).tolist(),d)
def vol(q):
 m=GProp_GProps();BRepGProp.VolumeProperties_s(q.wrapped,m,1e-9)
 return m.Mass()
def box(lo,hi):
 plane=cq.Plane((org+np.array(lo)@mat).tolist(),xDir=mat[0].tolist(),normal=mat[2].tolist())
 return cq.Workplane(plane).box(*(np.subtract(hi,lo)),centered=(False,False,False)).val()
def dump(name,header,rows):
 with (P/(name+'.csv')).open('w',newline='')as o:
  w=csv.writer(o);w.writerow(header.split());w.writerows(rows)
def axes():
 rows=[]
 for k,x in [(5,67.1),(22,67.1),(0,-14.5),(6,-14.5)]:
  for r in a[a[:,0]==k]:
   v=local(r[3:6]);u=mat@r[6:]
   if abs(u[1])>.9999999 and abs(v[0]-x)<.01 and 6.9<r[1]<7.3:
    rows.append([k,r[1],r[2],*v,*u])
 dump('axes','id R area x y z ux uy uz',rows)
def probe(q,x,z):
 v=IntCurvesFace_ShapeIntersector();v.Load(q.wrapped,1.e-8)
 ray=gp_Lin(gp_Pnt(*(org+np.array([x,0.,z])@mat)),gp_Dir(*mat[1]));v.Perform(ray,-40,40)
 r=sorted(set(round(v.WParameter(n),9)for n in range(1,v.NbPnt()+1)))
 assert len(r)%2==0
 return list(zip(r[::2],r[1::2]))
def witnesses():
 p=np.array([67.1,0.,0]);rows=[];vs=[]
 for d in (-60,0,89,90):
  f=read(5);g=move(read(22),d,p)
  for x,z in [(65.,.2),(61.804,-4.95)]:
   h=probe(f,x,z);j=probe(g,x,z)
   seg=[(max(i,k),min(l,n))for i,l in h for k,n in j if min(l,n)>max(i,k)]
   rows.append([d,x,z,str(h),str(j),str(seg),sum(b-a for a,b in seg)])
  both=f.intersect(g)
  cut=box([58,4.,-9],[74.5,5.999,7.5])
  m=f.intersect(cut);n=g.intersect(cut)
  v=vol(m.intersect(n));vs.append([d,len(both.Solids()),vol(both),v,vol(m)-vol(m.cut(n))])
  print('B-rep',vs[-1],flush=True)
 dump('rays','deg x z intervals5 intervals22 shared_Y_mm length_mm',rows)
 dump('common','deg n uncut_mm3 window_common_mm3 window_difference_mm3',vs)
def angles():
 # Windows selected around the first non-seat contact sites from position scans.
 specs=[(5,22,79,1,[60.8,4.90,-5.91],[63.0,5.97,-4.72]),(5,22,-35,-1,[65.8,-1.5,6.90],[67.65,1.5,7.65]),(0,6,79,1,[-21.8,-7.7,-5.6],[-20.7,-5.4,-4.3]),(0,6,79,1,[-21.8,6.81,-5.6],[-20.7,7.6,-4.3]),(0,6,-58,-1,[-21.7,-1.35,4.2],[-20.5,1.35,5.8])]
 rows=[]
 for A,B,d0,sign,lo,hi in specs:
  p=np.array([67.1,0.,0.]) if A else np.array([-14.5,0.,-1.2])
  ob=box(lo,hi);f=read(A).intersect(ob);g=move(read(B),d0,p).intersect(ob)
  assert f.isValid()and g.isValid()
  gap=lambda t:f.distance(move(g,sign*t,p))
  low=-1.2;high=.1
  assert gap(low)>1.e-6 and gap(high)<1.e-6
  for _ in range(20):
   m=.5*(low+high)
   if gap(m)>1.e-6: low=m
   else:high=m
  print('distance',A,lo[1],d0+sign*low,d0+sign*high,flush=True)
  rows.append([A,B,sign,lo[1],hi[1],d0+sign*low,d0+sign*high,gap(low-.05),gap(high+.05)])
 dump('angles','fixed moving sign Y0 Y1 clear_deg near_deg before_005_mm after_005_mm',rows)
if __name__=='__main__':axes();angles();witnesses()
