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
for o in O:
 if o.type=='MESH':
  if o.name.startswith(('PALM_','MCP_303','Rivet_','L1_wheel','L1_hub')):print('PART',o.name,o.hide_render)
  if not o.name.startswith(('PALM_','MCP_303','Rivet_','L1_wheel','L1_hub')):o.hide_render=True
  elif 'Rivet' in o.name and not o.hide_render:
   c=bpy.data.materials.new('coral');c.diffuse_color=(.95,.12,.025,1);o.data.materials.clear();o.data.materials.append(c)
  elif o.name=='PALM_302':
   c=bpy.data.materials.new('link');c.diffuse_color=(.024,.51,.4,1);o.data.materials.clear();o.data.materials.append(c)
d=Vector((.18,1,.43)).normalized();e=Vector((0,0,1)).cross(d).normalized();h=d.cross(e)
cam.matrix_world=Matrix.Translation(Vector((-24.,1,-.8))+240*d)@Matrix((e,h,d)).transposed().to_4x4()
cam.data.ortho_scale=28
sc.render.resolution_x=1250;sc.render.resolution_y=480
sc.render.filepath=str(P/'crank.png');bpy.ops.render.render(write_still=True)
