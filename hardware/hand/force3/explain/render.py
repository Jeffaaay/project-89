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
def shot(tag,names,v,target,w,y):
 for o in O:
  if o.type=='MESH':o.hide_render=o.name not in names
 d=Vector(v).normalized();e=Vector((0,0,1)).cross(d).normalized();h=d.cross(e)
 cam.matrix_world=Matrix.Translation(Vector(target)+240*d)@Matrix((e,h,d)).transposed().to_4x4()
 cam.data.ortho_scale=w
 sc.render.resolution_x=1300;sc.render.resolution_y=y
 sc.render.filepath=str(P/(tag+'.png'));bpy.ops.render.render(write_still=True)
def l(ls):return ['L4_'+i for i in ls.split()]
shot('drive',l('rotor shaftNew frontDriver driver spur worm wormBack wormTip wheel hub collar1 collar2 support1 support2 keyshaft')+['ARM4_drive'],(.32,-1,.5),(36,0,1),35,545)
shot('worm',l('driver spur worm wormBack wormTip wheel hub collar1 collar2 support1 support2 keyshaft'),(.15,-1,.24),(34,0,1.8),18,780)
shot('flex',[o.name for o in O if o.name.startswith(('F4_','P_L4','B2_out','B3_in','L4_keyshaft','L4_stop','L4_joint','L4_hub','X4_tail','L4_stator','L4_mag','M4_','L4_IC','X4_Mseat','L4_rotor'))],(.42,1,.55),(31,0,0),34,620)
shot('motor',l('rotor stator magNew ICNew shaftNew frontDriver driver nose frontBearing rearBearing')+['C_card1','C_card0','C_screen','C_epoxy']+[o.name for o in O if o.name.startswith(('M4_','X4_Mseat','X4_tail'))],(-.57,-1,.38),(26,0,0),24,835)
shot('tip',['piece4_neg','bondTip_neg','pulp_neg','ARM5_drive','L5_keyshaft'],(.15,-1,.65),(75,0,-2),24,820)
shot('board',l('ICNew')+['C_card0','C_card1','C_screen','C_epoxy']+['X4_tail','X4_Mseat0','X4_Mseat1','M4_C1'],(1,-.28,.27),(20,0,0),17,1090)
