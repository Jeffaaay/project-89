import bpy,numpy as np,math,json
from pathlib import Path
b=Path(__file__).resolve().parent
a=np.load(b/'assembly.npz');sc=bpy.context.scene
def W(o):
 v=np.empty(len(o.data.vertices)*3,dtype=np.float32)
 o.data.vertices.foreach_get('co',v)
 return v.reshape((-1,3))@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
o=bpy.data.objects
ds={}
for i in [1,25,49,73,97]:
 sc.frame_set(i)
 for n in ('F2_spiral','F3_spiral','F4_spiral'):
  assert len(o[n].data.shape_keys.key_blocks)==49
  if i==49:assert o[n].data.shape_keys.key_blocks[-1].value>.99
 for j in range(6):
  k='ref'+str(j)
  if i in (1,97):
   dist=np.linalg.norm(W(o[k])-a[k+'_v'],axis=1)
   ds[k]=max(float(dist.max()),ds.get(k,0.))
assert max(ds.values())<.00005
r=dict(meshes=sum(q.type=='MESH' for q in o),frames=sc.frame_end,keys=len(bpy.data.shape_keys),packed=sum(m.packed_file is not None for m in bpy.data.images),max_error_mm=ds)
print(r)
assert r['packed']==18 and r['frames']==97
(b/'readback.json').write_text(json.dumps(r,indent=2))
