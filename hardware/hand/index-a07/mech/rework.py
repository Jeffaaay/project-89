from base import *
import cadquery as cq
def cyl(x0,x1,z,r,ri=0):
 v=cq.Solid.makeCylinder(r,x1-x0,(x0,0,z),(1,0,0))
 return v.cut(cyl(x0-.1,x1+.1,z,ri)) if ri else v
S={}; data={}; rows=[]; asm=cq.Assembly(name='A07_changes')
for p,g in zip(['L1','L3','L4','L5'],[0,2,2,3]):
 big=p=='L1'; r=2. if big else .75; z=-1.2 if big else 0.
 a,b=bb(p+'_rotor')[:,0]; a+=.40; b-=.40
 S[p+'_rotorBond']=['film',g,'rotor',cyl(a,b,z,r,r-.005)]
S['L1_frontDriver']=['shaft',0,'rotor',cyl(-43.34,-42.87,-1.2,.575)]
S['L1_outputSeatA']=['bush',0,'fixed',cq.Solid.makeCylinder(2.13,1.70,(-31,-4.70,-1.2),(0,1,0)).cut(cq.Solid.makeCylinder(.953,2.,(-31,-4.8,-1.2),(0,1,0)))]
for n,(c,g,mode,s)in S.items():
 assert s.isValid() and len(s.Solids())==1
 v,f=s.tessellate(.0001,.035); t=tm.Trimesh([a.toTuple() for a in v],f); assert t.is_volume
 data[n+'_v']=np.array(t.vertices); data[n+'_f']=np.array(t.faces)
 rows.append([n,c,g,mode,1,s.Volume()])
 asm.add(s,name=n,color=cq.Color(*[int(paint[c][i:i+2],16)/255 for i in [0,2,4]]))
np.savez('delta.npz',**data)
Path('delta.json').write_text(json.dumps(rows,indent=2))
asm.export('delta.step')
assert len(cq.importers.importStep('delta.step').solids().vals())==len(rows)
print(rows)
