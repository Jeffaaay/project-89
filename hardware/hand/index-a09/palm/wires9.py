"""Read original A05 STEP as supplied. Alternative partitions assign each common point once.
No source alteration, conductor rerouting, winding machining or physical fit is implied.
"""
from palm9 import *
from exact import read
import cadquery as cq
def triangles(body,lin=.0003,ang=.075):
 v,f=body.tessellate(lin,ang)
 t=s.tm.Trimesh(np.array([p.toTuple()for p in v]),np.asarray(f),process=False)
 t.merge_vertices(digits_vertex=7)
 t.update_faces(t.nondegenerate_faces(height=1e-10));t.remove_unreferenced_vertices()
 return t
def trial():
 q=read()
 leads=['L1_lead'+str(i)for i in (1,2,3)]
 core=q['L1_stator']
 shell=core;left={};rows=[];shift=[];trirows=[]
 for n in leads:
  v=q[n]; w=v.intersect(core)
  left[n]=v.cut(core)
  shell=shell.cut(v)
  print(n,w.Volume(),left[n].Volume(),len(left[n].Solids()),left[n].isValid(),shell.isValid(),len(shell.Solids()),flush=True)
  for x in [0.,-.02,-.04,-.06,-.08,-.10,-.12,-.14,-.16]:
   test=v.translate((x,0,0))
   # Explicit feed pad matching A07 skin7.py, common y = -8.05.
   h=-2.3+1.2*(int(n[-1])-1)
   pad=cq.Solid.makeBox(.36,.18,.38,(-51.28,-8.23,h-.19))
   match=test.translate((0,-.001,0)).intersect(pad).Volume()/.001
   shift.append([n,x,test.intersect(core).Volume(),test.distance(core),match])
 print('core',core.Volume(),shell.Volume(),shell.isValid(),shell.Area(),flush=True)
 for mode,st,wm in [('stock',core,q),('wire_first',shell,q),('stator_first',core,left)]:
  for n in leads:
   shape=wm[n]
   common=shape.intersect(st).Volume();a=shape.fuse(st)
   face=(shape.Area()+st.Area()-a.Area())*.5
   rows.append([mode,n,core.Volume(),st.Volume(),q[n].Volume(),shape.Volume(),common,face if a.isValid() and common<1e-7 else '',shape.distance(st),int(shape.isValid()),len(shape.Solids()),int(st.isValid()),int(a.isValid())])
   print(mode,n,common,face,flush=True)
 save('wire_options','policy wire stator_ref_mm3 stator_mm3 wire_ref_mm3 wire_mm3 overlap_mm3 shared_area_mm2 gap_mm wire_valid wire_solids stator_valid fuse_valid',rows)
 save('wire_shift','wire shift_x_mm overlap_mm3 gap_mm feed_contact_mm2',shift)
 for n,g in [('raw',core),('cut',shell),*list(left.items())]:
  t=triangles(g)
  data=[n,len(t.vertices),len(t.faces),t.is_watertight,t.is_volume,len(t.split(only_watertight=False)),g.Volume(),t.volume]
  trirows.append(data);print(data,flush=True)
 save('wire_mesh','item vertices faces sealed volume connected step_mm3 mesh_mm3',trirows)
 print('final',flush=True)
if __name__=='__main__':trial()
