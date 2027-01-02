import bpy, numpy as np,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;S.frame_set(1365)
data={};names={};deps=bpy.context.evaluated_depsgraph_get()
for ob in S.objects:
 if ob.type!='MESH' or ob.hide_render or ob.users_collection[0].hide_render:continue
 o=ob.evaluated_get(deps);m=o.to_mesh();m.calc_loop_triangles()
 v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);T=np.array(o.matrix_world)
 i=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',i)
 data[ob.name+'_v']=v.reshape(-1,3)@T[:3,:3].T+T[:3,3];data[ob.name+'_f']=i.reshape(-1,3)
 names[ob.name]=ob.parent.name if ob.parent else ''
 o.to_mesh_clear()
np.savez(D/'scene.npz',**data)
(D/'links.json').write_text(json.dumps(names,ensure_ascii=False),encoding='utf8')
print('n',len(names))
