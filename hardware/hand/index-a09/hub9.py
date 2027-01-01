"""Positive transfer by integral crank and arm stock. End sleeve has a finite cylindrical bonding gap."""
from pathlib import Path
import os,sys,math,csv,json
D=Path(__file__).resolve().parent;A=D.parent/'A07'
sys.path.insert(0,str(A/'mech'))
import cadquery as cq, numpy as np
from exact import read
os.chdir(D)
def run():
 q=read();print('nominal',flush=True)
 arm=cq.importers.importStep(str(D/'end'/'arm9.step')).solids().val()
 q['ARM4_drive']=arm
 shaft=cq.Solid.makeCylinder(.94,10,(-14.5,-7.8,-1.2),(0,1,0))
 def cut(r):return cq.Solid.makeCylinder(r,12,(-14.5,-8.0,-1.2),(0,1,0))
 q['L2_sleeve']=q['L2_keyshaft'].cut(cut(.955));q['L2_keyshaft']=shaft
 sleeve=q['L2_sleeve']
 a=cq.Solid.makeCylinder(.955,1.01,(-14.5,-7.56,-1.2),(0,1,0))
 film=a.cut(cut(.94))
 q['L2_fill']=film
 ass=cq.Assembly(name='Drive_transfer_components')
 rows=[];z={};joined=[]
 for u,v in [('L1_output','PALM_301'),('L2_keyshaft','MCP_303'),('L2_sleeve','ARM2_elbow'),('L4_keyshaft','ARM4_drive'),('L5_keyshaft','ARM5_drive')]:
  p,b=q[u],q[v];g=p.fuse(b).clean()
  area=(p.Area()+b.Area()-g.Area())*.5
  assert len(g.Solids())==1 and g.isValid() and area>1 and abs(p.Volume()+b.Volume()-g.Volume())<1e-6
  ass.add(g,name=u+'_'+v);joined.append(g)
  print(u,v,area,g.Volume(),flush=True)
  rows.append([u,v,round(g.Volume(),9),round(area,9)])
 for n in ('L2_sleeve','L2_keyshaft','L2_fill'):
  g=q[n];v,f=g.tessellate(.00005,.035)
  z[n+'_v']=np.array([p.toTuple()for p in v]);z[n+'_f']=np.asarray(f,np.int32)
 for name,g in [('L2_fill',film)]:ass.add(g,name=name)
 ass.export(str(D/'drive.step'));s=cq.importers.importStep(str(D/'drive.step')).solids().vals()
 assert len(s)==6 and all(e.isValid()for e in s)
 assert abs(sum(o.Volume()for o in s)-sum(o.Volume()for o in joined)-film.Volume())<1e-6
 np.savez_compressed(D/'drive.npz',**z)
 with open('stock.csv','w',newline='')as f:w=csv.writer(f);w.writerow('body same_stock mm3 former_joint_mm2'.split());w.writerows(rows)
 trials=[]
 for x in (0,.005,.010,.014,.015,.016,.02,.04):
  for y in (-.4,-.20,-.08,0,.04):
   t=sleeve.translate((x,y,0))
   v=t.intersect(shaft).Volume()
   trials.append([x,y,round(.015-x,5),v])
 with open('coupling.csv','w',newline='')as f:w=csv.writer(f);w.writerow('offset_x step_y radial_left_mm overlap_mm3'.split());w.writerows(trials)
 req=[]
 for n,T in [('rated_proxy',.25*(3/.55)*104*.78),('older_light',126.2489253),('older_heavy',346.8189312)]:
  for w in (1.17,1.01,.75,.25):
   for coeff in (1.,.75,.50):
    req.append([n,T,w,coeff,T/(2*math.pi*.94**2*w*coeff),2*T/(math.pi*.94**3)])
 with open('transfer.csv','w',newline='')as f:w=csv.writer(f);w.writerow('case T_Nmm length_mm coverage min_bond_MPa spindle_max_torsion_MPa'.split());w.writerows(req)
 # The original vendor overlap zone must not be removed or silently counted as free space.
 with open('embedded.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow('wire against volume_mm3 x0 x1 y0 y1 z0 z1'.split())
  for i in (1,2,3):
   n='L1_lead%d'%i
   h=q[n].intersect(q['L1_stator']);b=h.BoundingBox()
   w.writerow([n,'L1_stator',h.Volume(),b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax])
 print('valid',len(s),film.Volume(),flush=True)
if __name__=='__main__':run()
