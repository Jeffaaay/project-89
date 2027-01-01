"""Blender 4.5. Reuse validated A07 electronics, materials, UVs and axes."""
from pathlib import Path
import sys,os
V=Path(__file__).resolve().parent
P7=V.parents[1]/'A07'/'visual'
src=(P7/'draw.py').read_text(encoding='utf-8')
exec(compile(src.split('for name in bands.files:')[0].replace("D=Path(__file__).resolve().parent","D=P7").replace("P89-A07","P89-A08").replace("read_text(encoding='utf-8'))","read_text(encoding='utf-8').replace('Z=Path(__file__).resolve().parent','Z=P7'))").replace("A07  ·", "A08  ·"),'A07','exec'))
Z=V
sc.name='P89   /   A08   •   Build and play'
sc.frame_set(1);H.name='03  /  壳片和固定'
for n in list(O):
 if n.startswith(('case2','case3','case4','skin')):
  bpy.data.objects.remove(O.pop(n),do_unlink=True)
J=col('05  /  临时压合夹具');U=col('06  /  琴键')
B=col('07  /  内部接合面放大显示用')
sk=np.load(V/'case.npz');rr=json.load(open(V/'case.json'));parts={}
def key(o,k,f):o.keyframe_insert(data_path=k,frame=f)
def show(o,a,b=269):
 for f,v in [(a-1,1),(a,0),(b,0),(b+1,1)]:
  for k in ('hide_render','hide_viewport'):
   setattr(o,k,bool(v));key(o,k,f)
def move(o,a,v):
 for f,h in a:
  o.location=Vector(v)*h;key(o,'location',f)
def tint(n,c,r=.33):
 m=mat['skin'].copy();m.name=n;m.diffuse_color=color(c)
 bs=m.node_tree.nodes.get('Principled BSDF').inputs
 bs['Base Color'].default_value=color(c);bs['Roughness'].default_value=r
 mat[n]=m
tint('tool','158F87');tint('tape','EE935D');tint('whitekey','FAF8EC')
tint('prox','DEE8F0');tint('mid','B5CADB');tint('dist','ECF3FA');tint('base','92B1CB')
# Same-side panels travel in unison. Root release after both barrel closures.
schedule={255:(6,19,84,94),256:(21,34,73,83),257:(36,48,49,54),258:(55,66,67,72)}
for n,c,g,v,i in rr:
 jig=n.startswith('jig');h=J if jig else H
 if jig:c='tape' if '_tab' in n else 'tool'
 elif c=='skin':c=['','base','prox','mid','dist'][g]
 elif c=='adh':c='fix'
 o=mesh(n,sk[n+'_v'],sk[n+'_f'],c,h);O[n]=o;colls[n]=h;parts[n]=(i,v)
 attach(o,joints[g])
 a1,a2,a3,a4=schedule[i]
 show(o,a1,a4 if jig else 269)
 move(o,[(a1,20.),(a2,0.)]+([(a3,0.),(a4,20.)] if jig else []),v)
for c in [W,E,L]:c.hide_render=c.hide_viewport=True
def boxkey():
 bpy.ops.mesh.primitive_cube_add(size=1)
 o=bpy.context.active_object;o.name='KEY  •  43 g';o.dimensions=(66,22,7.6)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 U.objects.link(o);o.data.materials.append(mat['whitekey'])
 return o
ko=boxkey();show(ko,97)
def turn(t):return Matrix.Rotation(math.radians(t),3,'Y')@Vector((0,0,2.65))
tr=np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)
for fi,row in enumerate(tr,97):
 q=row[3:7];r=row[11:15]
 for i,t in enumerate(q):
  h=joints[i+1];h.rotation_euler[2 if i==1 else 1]=t;key(h,'rotation_euler',fi)
  for k,ratio in enumerate(([-104,-52,-52,-52][i],[20,13,13,13][i])):
   o=shaft[i,k];o.rotation_euler.x=ratio*r[i];key(o,'rotation_euler',fi)
 crank.rotation_euler.y=q[0];key(crank,'rotation_euler',fi)
 O['PALM_302'].location=turn(math.degrees(q[0])-15)-turn(-15);key(O['PALM_302'],'location',fi)
 ko.location=(77.46191266,-.00035031,-12.73980968-row[1]);key(ko,'location',fi)
# Assembly is at the exact zero-angle pose.
for o in [*joints[1:],*shaft.values(),crank]:
 o.rotation_euler=(0,0,0);key(o,'rotation_euler',96)
O['PALM_302'].location=(0,0,0);key(O['PALM_302'],'location',96)
with np.load(V/'rolling.npz')as coils:
 for n in coils.files:
  o=O[n];o.shape_key_add(name='Home');v=coils[n]
  for f,u in enumerate(v,97):
   k=o.shape_key_add(name='Trace '+str(f))
   k.data.foreach_set('co',u.ravel())
   for t,val in [(f-1,0),(f,1),(f+1,0)]:k.value=val;k.keyframe_insert(data_path='value',frame=t)
sc.frame_start=1;sc.frame_end=268;sc.render.fps=24
for f,t in [(1,'01  CORE'),(6,'02  -Y'),(21,'03  +Y'),(36,'04  -Z'),(55,'05  +Z'),(67,'06  Release'),(97,'07  Rest'),(118,'I'),(148,'II'),(178,'III'),(208,'IV'),(238,'V')]:sc.timeline_markers.new(t,frame=f)
def shot(label,f,v=(-.23,-1,.42),cp=(24,0,0),w=185,x=1184,y=520):
 sc.frame_set(f);snap(label,v,cp,w,x,y)
if 'save' in sys.argv:
 sc.frame_set(1);aim((-.23,-1,.42),(24,0,0),185,1920,894)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
    v.clip_start=.02;v.clip_end=2000;v.region_3d.view_distance=140;v.region_3d.view_perspective='ORTHO';v.region_3d.view_location=Vector((23,0,0));v.region_3d.view_rotation=cam.matrix_world.to_quaternion()
 sc.render.filepath='//A08-';sc.cycles.samples=12
 bpy.context.preferences.filepaths.save_version=0
 tx=bpy.data.texts.new('A08.txt')
 tx.write('A08    /    Space to play. Home position to five 8 Hz strokes at one tenth speed.\n01-02 outer reference, 04 bench board hidden by default. Hide 03 for cutaway.\nSource meshes retained as references. Cut seams overlap at DIP. Not a physical fit or safety release.\n')
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/'A08.blend'),compress=True)
if 'draft' in sys.argv:
 sc.cycles.use_denoising=False;sc.cycles.samples=4
 for f in (1,9,25,39,57,66,95,131):
  shot('v'+str(f),f,x=804,y=362)
if 'refresh' in sys.argv:
 sc.cycles.samples=10
 for f in (97,134):
  shot('kl'+str(f),f,(.08,-1,.2),(58,0,-9.5),115,1790,660)
 H.hide_render=True;shot('bare',134,(.08,-1,.2),(58,0,-9.5),115,1790,660)
 H.hide_render=False
 sc.cycles.samples=4;sc.cycles.use_denoising=False
 for f in range(97,269,2):
  shot('r%03d'%f,f,(.06,-1,.18),(28,0,-9),182)
if 'plates' in sys.argv:
 sc.cycles.samples=13
 for f in (1,39,57,96):
  shot('p'+str(f),f,(-.16,-1,.48),(21,0,0),163,2420,1110 if f in (39,57)else 530)
 for f in (97,134):
  shot('kl'+str(f),f,(.08,-1,.2),(58,0,-9.5),115,1790,660)
 shot('closejaw',10,(-.68,-.7,.72),(-6,0,0),54,1430,1000)
 shot('topjaw',26,(.5,1,.7),(-4,0,0),54,1430,1000)
 shot('bridge',46,(-.56,-.45,-.77),(36,0,0),118,1830,722)
 H.hide_render=True
 shot('bare',134,(.08,-1,.2),(58,0,-9.5),115,1790,660)
 H.hide_render=False
 for n,o in O.items():
  if colls[n] in (E,L,W,J,H):continue
  o.hide_render=n not in ['ARM5_drive','ARM2_elbow','L5_barrel0','L5_barrel1','L3_barrel0','L4_barrel1','B2_in','X3_tail']
 # freeze newly bonded parts at zero, remove selected covers in the inspection views
 sc.frame_set(96)
 for n in parts:
  o=O[n];o.animation_data_clear();o.hide_render=True
 ko.hide_render=True;U.hide_render=True
 def select(names,tag,v,cp,w):
  for n in parts:O[n].hide_render=n not in names
  snap(tag,v,cp,w,1470,1040)
 select(['root1_neg','root1_seat0','root1_seat1','root1_bond0','root1_bond1','root2_neg','bondLip_pos','bondLip_neg'], 'socket',(.64,.77,.39),(-5,0,-1),35)
 select(['root2_neg','root2_pos','bondLip_pos','bondLip_neg'], 'edge',(1,-.66,.6),(9.94,0,0),23.7)
 select(['piece4_neg','bondTip_pos','bondTip_neg','pulp_neg'], 'tip',(.12,-.57,1),(75,-3,0),13.5)
if 'movie' in sys.argv:
 sc.cycles.use_denoising=True;sc.cycles.samples=6
 for f in list(range(1,97,2))+[96]:
  if f<97:shot('m%03d'%f,f)
  else:shot('m%03d'%f,f,(.06,-1,.18),(28,0,-9),182)
