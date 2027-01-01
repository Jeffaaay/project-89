"""Exact STEP and NPZ export for an alternative, nonoverlapping vendor CAD material partition."""
from wires9 import *
def export():
 q=read();st=q['L1_stator'];out={};spec=[];ass=cq.Assembly(name='L1_partition')
 names=['L1_lead%d'%i for i in (1,2,3)]
 solids=[];probes=[]
 for n in names:
  first=q[n];cut=first.cut(st);solids.append(cut)
  assert cut.isValid() and len(cut.Solids())==1
  t=triangles(cut,lin=.00008,ang=.035)
  assert t.is_volume and t.body_count==1
  out[n+'_v']=np.array(t.vertices);out[n+'_f']=np.array(t.faces)
  spec.append(s.parts[n][:4]);ass.add(cut,name=n)
 dest=OUT/'leads9.step'
 ass.export(str(dest));parts=cq.importers.importStep(str(dest)).solids().vals()
 assert len(parts)==3
 for n,p in zip(names,solids):
  raw=q[n];z=-2.3+1.2*(int(n[-1])-1)
  test=min(parts,key=lambda b:abs(b.Center().z-z))
  pad=cq.Solid.makeBox(.36,.18,.38,(-51.28,-8.23,z-.19))
  touch=test.translate((0,-.001,0)).intersect(pad).Volume()/.001
  loss=raw.Volume()-test.Volume()-raw.intersect(st).Volume()
  hit=st.intersect(test).Volume();outside=test.cut(raw).Volume()
  assert test.isValid() and abs(hit)<1e-7 and abs(loss)<1e-7 and abs(outside)<1e-7
  fused=st.fuse(test)
  probes.append([n,test.Volume(),loss,hit,outside,touch,test.distance(st),fused.isValid(),len(fused.Solids())])
 print('steps',probes,flush=True)
 np.savez_compressed(OUT/'leads9.npz',**out)
 (OUT/'leads9.json').write_text(json.dumps(spec,indent=1))
 save('roundtrip','lead cleaned_wire_mm3 stock_union_balance_mm3 stator_overlap_mm3 outside_original_wire_mm3 feed_area_mm2 stator_gap_mm fuse_is_valid fused_lumps',probes)
if __name__=='__main__':export()
