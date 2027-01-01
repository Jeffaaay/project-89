"""Independent B-rep common solids. Rotate in the original STEP coordinates about the exact prescribed axes."""
from alignment import *
import cadquery as cq, sys
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def common(a,b):
 op=BRepAlgoAPI_Common(a.wrapped,b.wrapped)
 assert op.IsDone()
 h=cq.Shape.cast(op.Shape())
 vals=[]
 for s in h.Solids():
  p=GProp_GProps();BRepGProp.VolumeProperties_s(s.wrapped,p,1.e-7)
  vals.append(p.Mass())
 return h,sum(vals),h.isValid(),len(vals)
def evaluate(j,ang,name):
 read=lambda n:cq.Shape.importBrep(str(D/(str(n)+'.brep')))
 a,b=map(read,IDs[j:j+2]);pad=read(23)if j==3 else None
 p=np.array([[-14.5,0,-1.2],[0,0,0],[37.6,0,0],[67.1,0,0]])[j]
 c=org+p@mat;u=mat[2 if j==1 else 1]
 with open(D/(name+'.csv'),'w',newline='')as f:
  w=csv.writer(f);w.writerow('joint deg solids volume_mm3 valid pad_valid pad_mm3'.split())
  for deg in ang:
   g=lambda s:s.rotate(c.tolist(),(c+u).tolist(),deg)
   q,v,ok,n=common(a,g(b))
   h,pv,vv,pn=common(a,g(pad)) if j==3 else (None,0,True,0)
   if deg==-60 and j==3:q.exportBrep(str(D/'inter.brep'))
   w.writerow([j+2,deg,n,v,int(ok),int(vv),pv]);f.flush()
   if len(ang)<16 or deg%15==0:print(j,deg,n,v,ok,pv,flush=True)
if __name__=='__main__':
 j=int(sys.argv[1]);run=len(sys.argv)>2
 scan=[(-60,90),(-40,40),(-60,120),(-60,90)][j]
 evaluate(j,range(scan[0],scan[1]+1)if run else sorted(set([scan[0],scan[1],-30,0,20]+([-50,-42,-39,-36,-35,75,79,80,85]if j==3 else []))),('joint'if run else 'check')+str(j))
