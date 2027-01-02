"""Use Blender 4.5 with the saved A11.blend. No writes to the input model."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent
s=bpy.context.scene;s.frame_set(1365);cam=s.camera
s.render.engine='CYCLES';s.render.use_persistent_data=True;s.render.film_transparent=True
s.cycles.samples=9;s.cycles.use_denoising=True;s.cycles.max_bounces=3
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
cam.animation_data_clear();cam.data.animation_data_clear();cam.data.type='ORTHO'
pool={o.name:o for o in s.objects if o.type=='MESH' and not o.hide_render and not o.users_collection[0].hide_render}
def mat(name,rgb,metal=.2,glow=.0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 for k,t in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',.32),('Emission Color',(*rgb,1)),('Emission Strength',glow)]:b.inputs[k].default_value=t
 return m
cu=mat('FPC',(1,.145,.003),.18,.25);vio=mat('clamps',(.34,.09,.67),.22,.08)
gr=mat('plate',(.10,.40,.45),.48);sky=mat('shell',(.60,.70,.78),.22)
red=mat('clash',(.91,.036,.031),.12,.15)
motor=mat('stator',(.66,.187,.047),.57);gold=mat('gold',(.84,.47,.081),.68)
mag=mat('magnet',(.58,.034,.23),.25,.13)
def tint(o,m):
 o.data.materials.clear();o.data.materials.append(m)
for n,o in pool.items():
 o.animation_data_clear()
 if n.endswith('_stator'):tint(o,motor)
 if n.startswith(('F4_','B2_out','B3_out')):tint(o,cu)
 if n.endswith(('_worm','_wheel','_driver','_spur','_wormBack','_wormTip')):tint(o,gold)
 if n.endswith(('magNew','jointMag')):tint(o,mag)
 if n.startswith(('B2_','B3_','F4_','F2_','F3_','B1_','X4_tail','X5_tail','X3_tail')):tint(o,cu)
 if n in ('F4_entry','F4_exit','P_L4_in','P_L4_out'):tint(o,vio)
def mesh(n,v,f,m):
 z=bpy.data.meshes.new(n);z.from_pydata(v,[],f);z.update()
 o=bpy.data.objects.new(n,z);s.collection.objects.link(o);tint(o,m);pool[n]=o
def shot(name,visible,vec,ctr,scale,w,h,move={}):
 for n,o in pool.items():
  o.hide_render=not visible(n)
  if n in move:o.location+=Vector(move[n])
 d=Vector(vec).normalized();e=Vector((0,0,1)).cross(d).normalized();up=d.cross(e)
 cam.matrix_world=Matrix.Translation(Vector(ctr)+240*d)@Matrix((e,up,d)).transposed().to_4x4()
 cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
 for n in move:pool[n].location-=Vector(move[n])
def me(n):
 return (n.startswith(('L1_','L3_','L4_','L5_','T2_','B1_','B0_','B2_','B3_','F2_','F3_','F4_','C_','ARM','MCP','M1_','M3_','M4_','M5_','X4_tail','X5_tail','X3_tail','pulp','piece4_'))
  and not any(k in n for k in ('barrel','nose','statorBond','magBond','cheek','Pilot','Bridge','_seat','glue','epoxy','_stop','_cap','_race','_collar','Bond','bond','tailGlue')) )
if 'routesonly' not in sys.argv:
 shot('index',me,(.055,-1,.38),(18.5,0,0),158,2170,368)
 def group(n):
  if n in ('L4_stator','L4_rotor','L4_shaftNew','L4_frontBearing','L4_rearBearing','L4_magNew','L4_frontDriver','L4_driver'):return 7.3
  if n in ('L3_stator','L3_rotor','L3_shaftNew','L3_frontBearing','L3_rearBearing','L3_magNew','L3_frontDriver','L3_driver'):return -7.3
  if n in ('L4_ICNew','C_card1','M4_C1'):return 3.
  if n in ('L3_ICNew','C_card0','M3_C1'):return -3.
  if n=='C_screen':return 0
 moves={n:(group(n),0,0) for n in pool if group(n)!=None}
 shot('twins',lambda n:n in moves,(.52,-1,.31),(18.8,0,0),37.8,1270,600,moves)
 def output(n):return n in ('L4_jointPCB','L4_jointHead','T4_C1','L4_jointMag','L4_wheel','L4_worm','L4_wormTip','L4_wormBack','L4_keyshaft','L4_spur','L4_driver','L4_stop0','L4_stop1','L4_hub')
 shot('reduce',output,(-.75,-1,.53),(34.7,-1.8,1.75),24,1160,622,{n:(0,-6.5,0)for n in ('L4_jointPCB','L4_jointHead','T4_C1')}|{'L4_jointMag':(0,-3.25,0)})
def local(n):
 return n.startswith(('C_','M3_','M4_','L3_','L4_','L5_','X4_','X5_','ARM4_','B2_out','B3_out')) and not any(k in n for k in ('barrel','nose','statorBond','magBond','Pilot','epoxy','_cap','glue','Mseat','busBond'))
def ref(n):return local(n)or n.startswith('F4_')
view=(-.20,1,.31);ctr=(34.,1,0)
shot('ring',ref,view,ctr,35.5,1100,670)
a=np.load(D.parent/'A06/new6.npz');b=np.load(D.parent/'A06/bands6.npz')
for n in a.files:
 if not (n.startswith('J4_') and n.endswith('_v')):continue
 n=n[:-2]
 if n in ('J4_roof','J4_flange1','J4_foot','J4_stud'):continue
 material=vio if 'clamp' in n else cu if 'tab' in n else gr if n in ('J4_floor','J4_flange-1','J4_drum') else sky
 mesh('ext'+n,a[n+'_v']*[1,-1,1],a[n+'_f'][:,::-1],material)
def strip(name,v,m):
 i=np.arange(len(v)-4);j=i//4*4+(i+1)%4
 mesh(name,v,np.vstack([np.c_[i,j,j+4],np.c_[i,j+4,i+4]]),m)
def trace(n,ps,rad,m):
 grad=np.gradient(ps,axis=0);grad/=np.linalg.norm(grad,axis=1)[:,None]
 e=np.array([0,1,0]);a=np.cross(grad,e);phi=np.arange(10)*np.pi/5
 v=(ps[:,None,:]+rad*(a[:,None,:]*np.cos(phi)[None,:,None]+e*np.sin(phi)[None,:,None])).reshape(-1,3)
 i=np.arange(len(v)-10);j=i//10*10+(i+1)%10
 mesh(n,v,np.vstack([np.c_[i,j,j+10],np.c_[i,j+10,i+10]]),m)
p=np.load(D.parent/'A06/aguard.npy')[0];edge=np.c_[37.6+p[:,0],np.full(len(p),9.92),p[:,1]]
v=b['F4'][0]*[1,-1,1]
strip('ext_fpc',v,cu);trace('ext_hot',edge,.09,cu)
strip('hide_fpc',v-[0,3.07,0],cu);trace('hide_hot',edge-[0,3.07,0],.10,cu)
def alt(n):return local(n) and not n.startswith(('B2_out','B3_out'))
shot('outside',lambda n:alt(n) or n.startswith('ext'),view,ctr,35.5,1100,670)
tint(pool['L4_barrel1'],red);tint(pool['L4_nose'],red)
shot('clash',lambda n:alt(n) or n in ('L4_nose','L4_barrel1') or n.startswith('hide_'),view,ctr,35.5,1100,670)
