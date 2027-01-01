import os,sys,json,itertools,csv,math
from pathlib import Path
sys.dont_write_bytecode=True
E=Path(__file__).resolve().parent
A=E.parents[1]/'A07'
B=A.parent/'A08'
sys.path.insert(0,str(A/'mech'))
import staged as s
s.full();os.chdir(E)
np=s.np;md=s.md;tm=s.tm;fcl=s.fcl
s.validate.special=s.revised
plan=json.loads((A/'mech/sequence-cofeed-staged.json').read_text())
q={r['id']:r for r in plan}
arm='ARM4_drive';tail='X5_tail'
def save(path,rows):
 with (E/(path+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def cutter(right=51.67,y=-6.46,r=.08):
 x=right-r
 return np.array([[51.17,y],*[[x+r*math.cos(t),y+r+r*math.sin(t)] for t in np.linspace(-np.pi*.5,0,33)],[right,-4.46],[51.17,-4.46]])
def cut(right=51.67):
 clip=md.CrossSection([cutter(right)]).extrude(4).translate([0,0,-2])
 return s.V(arm)-clip
def put(n,m):
 d=m.to_mesh64();s.M[n]=tm.Trimesh(d.vert_properties[:,:3].copy(),d.tri_verts.copy(),process=False)
 assert s.M[n].is_volume and s.M[n].body_count==1
def make():
 u=cut();tag='cut_ARM4';put(tag,u)
 m=s.mesh(tag)
 assert (u-s.V(arm)).volume()<1e-9
 np.savez_compressed(E/'arm9.npz',ARM4_drive_v=m.vertices,ARM4_drive_f=m.faces)
 print('mesh',s.V(arm).volume(),u.volume(),m.is_volume,m.body_count)
 import cadquery as cq
 import exact
 raw=exact.read();old=raw[arm];barrel=raw['L5_barrel0']
 tool=(cq.Workplane('XY',origin=(0,0,-2)).moveTo(51.17,-6.46).lineTo(51.59,-6.46).radiusArc((51.67,-6.38),-.08)
     .lineTo(51.67,-4.46).lineTo(51.17,-4.46).close().extrude(4).val())
 new=old.cut(tool)
 print("STEP",old.Volume(),new.Volume(),old.Volume()-new.Volume(),"mesh",s.V(arm).volume()-u.volume())
 assert abs((old.Volume()-new.Volume())-(s.V(arm).volume()-u.volume()))<.003
 assert new.isValid() and len(new.Solids())==1
 cq.exporters.export(new,str(E/'arm9.step'))
 back=cq.importers.importStep(str(E/'arm9.step')).solids().val()
 assert back.isValid() and abs(new.Volume()-back.Volume())<1e-7
 (E/'arm9.json').write_text(json.dumps([[*s.parts[arm][:-1],new.Volume()]],indent=2))
 rows=[]
 for name,bracket in [('A08',old),('A09',back)]:
  for dx in [0.,.04,.07,.10,.15,.20,.25]:
   barrel2=barrel.translate((dx,0,0))
   v=barrel2.intersect(bracket).Volume()
   a=(barrel2.Area()+bracket.Area()-barrel2.fuse(bracket).Area())/2
   rows.append(dict(arm=name,dx=dx,bracket_mm3=bracket.Volume(),barrel_bond_mm2=a,intersection_mm3=v))
   assert v<1e-7
  print(name,rows[-1],flush=True)
 save('exact',rows)
if __name__=='__main__':make()
