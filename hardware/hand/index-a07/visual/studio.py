import bpy,math,numpy as np,json,sys
from pathlib import Path
from mathutils import Matrix,Vector
Z=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='P89  |  A07';sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.001;sc.unit_settings.length_unit='MILLIMETERS'
sc.render.engine='CYCLES';sc.render.use_persistent_data=True;sc.cycles.samples=18;sc.cycles.max_bounces=5
pref=bpy.context.preferences.addons['cycles'].preferences
try:
 pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):sc.cycles.device='GPU'
except:pass
sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('ambient');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.83,.89,1,1);bg.inputs[1].default_value=.80
def col(n,p=None):
 c=bpy.data.collections.new(n);(p or sc.collection).children.link(c);return c
def obj(n,m,c):
 o=bpy.data.objects.new(n,m);c.objects.link(o);return o
rig=col('Lights  /  Camera')
for i,(pos,w,tint) in enumerate([((-.48,.85,1.45),32,(1,.95,.86)),((1.3,-.28,.54),21,(.95,1,1)),((-.50,-1,.65),28,(.85,.92,1)),((.15,.8,-.68),9,(.79,.94,1))]):
 l=bpy.data.lights.new('area','AREA');l.shape='DISK';l.size=122;l.color=tint;l.energy=w*161**2
 o=obj('Softbox',l,rig);o.location=Vector((22,0,0))+Vector(pos)*161;o.rotation_euler=(Vector((22,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
C=bpy.data.cameras.new('camera');C.type='ORTHO';C.clip_end=2000;C.clip_start=.1;cam=obj('Camera',C,rig);sc.camera=cam
palette=json.load(open(Z/'colors.json'))
def color(v):return (*[(int(v[j:j+2],16)/255)**2.2 for j in (0,2,4)],1)
mat={}
for n,t in palette.items():
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=color(t);a=m.node_tree.nodes.get('Principled BSDF').inputs
 a['Base Color'].default_value=color(t);a['Metallic'].default_value=.55 if n in ['metal','steel','Cu','Au','gold']else .16;a['Roughness'].default_value=.385
 mat[n]=m
def mesh(n,v,f,m,g):
 a=bpy.data.meshes.new(n)
 a.vertices.add(len(v));a.vertices.foreach_set('co',v.astype('float32').ravel())
 a.loops.add(f.size);a.loops.foreach_set('vertex_index',f.astype('int32').ravel())
 a.polygons.add(len(f));a.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='int32'));a.update(calc_edges=True)
 a.materials.append(mat[m]);a.shade_smooth();a.set_sharp_from_angle(angle=math.radians(36))
 c=obj(n,a,g);c.color=mat[m].diffuse_color;return c
def aim(vec,t,w,W,H):
 d=Vector(vec).normalized();e=Vector((0,0,1)).cross(d).normalized();h=d.cross(e)
 cam.matrix_world=Matrix.Translation(Vector(t)+240*d)@Matrix((e,h,d)).transposed().to_4x4()
 C.ortho_scale=w;sc.render.resolution_x=W;sc.render.resolution_y=H
def snap(name,*args):
 aim(*args);sc.render.filepath=str(Z/(name+'.png'));bpy.ops.render.render(write_still=True)
