"""Reopen .blend to confirm native geometry, installed poses, markings and moving key."""
import bpy,json,numpy as np
from pathlib import Path
V=Path(__file__).resolve().parent
P=V.parents[1]/'A07'/'visual'
X=np.load(P/'assembly.npz')
Y=np.load(V/'case.npz')
steps=json.load(open(V/'case.json'))
tr=np.loadtxt(V/'poses.csv',skiprows=1,delimiter=',')
scene=bpy.context.scene;O=bpy.data.objects
def world(n):
 o=O[n];vs=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',vs);t=np.array(o.matrix_world)
 return vs.reshape(-1,3)@t[:3,:3].T+t[:3,3]
scene.frame_set(96)
e=max(np.linalg.norm(world('ref'+str(i))-X['ref%d_v'%i],axis=1).max() for i in range(6))
f=max(np.linalg.norm(world(n)-Y[n+'_v'],axis=1).max() for n,*rest in steps if not n.startswith('jig'))
assert e<.00005 and f<.00005
for i,expected in [(1,0),(17,1),(33,2),(43,3),(53,3),(56,3),(81,2),(94,1),(95,0),(97,0),(200,0)]:
 scene.frame_set(i)
 active=[n for n,*rest in steps if n.startswith('jig') and 'tab' not in n and not O[n].hide_render]
 assert len(active)==expected,(i,active)
delta=0.;rads=0.
for i,data in enumerate(tr,97):
 scene.frame_set(i)
 delta=max(delta,abs(O['KEY  •  43 g'].location.z+12.73980968+data[1]))
 for j in range(4):rads=max(rads,abs(O[str(2+j)+' • joint'].rotation_euler[2 if j==1 else 1]-data[j+3]))
 for k in (2,3,4):assert O['F%d_spiral'%k].data.shape_keys.key_blocks[i-96].value>.999
assert delta<.00001 and rads<.00001
r=dict(meshes=sum(s.type=='MESH' for s in O),frames=scene.frame_end,coils=len(bpy.data.shape_keys),pcb_images=sum(s.packed_file is not None for s in bpy.data.images),reference_max_mm=float(e),installed_max_mm=float(f),key_max_mm=float(delta),encoder_max_rad=float(rads))
print(r)
assert r['pcb_images']==18 and r['frames']==268 and r['coils']==3
(V/'readback.json').write_text(json.dumps(r,indent=2))
