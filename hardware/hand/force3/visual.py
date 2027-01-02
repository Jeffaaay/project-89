from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent
sc=bpy.context.scene;O=bpy.data.objects
sc.frame_set(1365)
for o in O:
 o.animation_data_clear()
cam=sc.camera;cam.data.animation_data_clear()
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=sc.render.resolution_y=1080;sc.render.resolution_percentage=100
sc.cycles.samples=6;sc.cycles.use_denoising=True
sc.render.use_persistent_data=True
sc.render.engine='CYCLES'
for obj in O:
 if 'KEY' in obj.name or 'jig' in obj.name:obj.hide_render=True
def shot(row,target,width,name):
 d=Vector((0,-1,0));e=Vector((1,0,0));h=Vector((0,0,1))
 cam.matrix_world=Matrix.Translation(Vector(target)+240*d)@Matrix((e,h,d)).transposed().to_4x4()
 cam.data.ortho_scale=width
 for i,t in enumerate(row[3:7]):
  o=O[str(2+i)+' • joint'];o.rotation_euler[2 if i==1 else 1]=t
 bpy.context.view_layer.update()
 print('FRAME',name,[list(O[str(2+i)+' • joint'].matrix_world.translation) for i in range(4)],flush=True)
 sc.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
old=np.load(P.parent/'A11/control/all.npy',mmap_mode='r')[196362]
new=np.load(P/'sense.npy')
shot(old,(4,0,10),132,'before')
shot(new[1099],(-19,0,-48),140,'after')
