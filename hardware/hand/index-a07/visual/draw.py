import sys,os
from pathlib import Path
D=Path(__file__).resolve().parent;os.chdir(D)
exec((D/'studio.py').read_text(encoding='utf-8'))
dest=D.parent.parent.parent/'outputs/P89-A07'
dest.mkdir(exist_ok=True,parents=True)
bpy.data.texts.load(str(D/'NOTICE.txt'),internal=True)
sc.name='P89   /   A07   •   Four-axis index'
sc.cycles.samples=10
a=np.load('assembly.npz');meta=json.load(open('assembly.json'));bands=np.load('bands.npz')
R=col('00   /   A07  ·  机构与电气')
G=[col(s,R)for s in ['00  掌内四杆','01  指根屈伸','02  侧摆与近节','03  中节','04  末节','05  卷带与固定排线','06  八个读头及固定','07  动力传动','08  支架和轴承']]
E=col('01  /  WUJI 2.3  ·  原始外形')
W=col('02  /  掌部原始边界')
H=col('03  /  内加工与分壳')
L=col('04  /  桌面驱动板  ·  单独显示')
O={};colors={};colls={}
piv=[(-14.5,0,-1.2),(0,0,0),(37.6,0,0),(67.1,0,0)]
d=(-31,0,-1.2)
def axis(n,p,par=None):
 o=obj(n,None,rig);o.empty_display_type='PLAIN_AXES';o.empty_display_size=.62;o.location=p;bpy.context.view_layer.update()
 attach(o,par);bpy.context.view_layer.update();return o
def attach(o,par):
 if par:o.parent=par;o.matrix_parent_inverse=par.matrix_world.inverted()
joints=[None]
for i,p in enumerate(piv):joints.append(axis(str(i+2)+' • joint',p,joints[-1]))
crank=axis('L1 • input',d)
shaft={}
for i,p in enumerate([d]+piv[1:]):
 for k in range(2):
  z=[(0,0,4.65),(0,3.4,0),(0,0,3.4),(0,0,3.4)][i]
  shaft[i,k]=axis('drive '+str(i)+' • '+str(k),Vector(p)+k*Vector(z),joints[[0,2,2,3][i]])
for ss in ('out','coil','shaft','worm','gear','seat','metal','stop'):
 mat[ss].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.49
bdef=json.load(open('../electronics/endpoints.json'))
ids={'L1_palmPCB':'M1','C_card0':'M3','C_card1':'M4','L5_board':'M5','T2_pcb':'T2','L3_jointPCB':'T3','L4_jointPCB':'T4','L5_jointPCB':'T5','bench':'BENCH'}
def apply_copper(o,tag):
 spec=bdef.get(tag,{'u':[1,0,0],'v':[0,1,0],'origin':[0,0,0],'N':[0,0,1]})
 u,v,z=map(lambda x:Vector(spec[x]),('u','v','N'));p=Vector(spec['origin'])
 scale=(100,22) if tag=='BENCH' else [2*spec['outer_r']]*2
 m=o.data;layer=m.uv_layers.new(name='PCB local')
 for side in ['F','B']:
  imgpath=Path('../electronics/textures')/(tag+'_'+side+'.png')
  mm=mat['pcb'].copy();mm.name=tag+' copper '+side
  tex=mm.node_tree.nodes.new('ShaderNodeTexImage')
  tex.image=bpy.data.images.load(str(imgpath.resolve()));tex.image.pack()
  mm.node_tree.links.new(tex.outputs[0],mm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
  m.materials.append(mm)
 for tri in m.polygons:
  if abs(tri.normal.dot(z))<.94:continue
  tri.material_index=1 if tri.normal.dot(z)>0 else 2
  for k in tri.loop_indices:
   x=m.vertices[m.loops[k].vertex_index].co-p
   layer.data[k].uv=(.5+x.dot(u)/scale[0],.5+x.dot(v)/scale[1])
for n,c,g,role,*_ in meta:
 colors[n]=c
 h=W if n=='ref0' else E if n.startswith('ref')else L if n.startswith('bench') else H if n.startswith(('case','skin')) else G[5] if c in ('clip','flex','power','junction','adh')or n.startswith('Cover')else G[6] if c in ('mag','sensor','pcb','capIC','stop') else G[7] if c in ('coil','rotor','gear','worm','shaft','out') else G[8] if c in ('lid','frame','bush','seat')else G[g]
 o=mesh(n,a[n+'_v'],a[n+'_f'],c,h);O[n]=o;colls[n]=h
 if n in ids:apply_copper(o,ids[n])
 par=crank if role=='crank' else shaft[['L1','L3','L4','L5'].index(n[:2]),int(role=='worm')] if role in ('rotor','worm') else joints[g]
 attach(o,par)
for name in bands.files:
 o=O[name];o.shape_key_add(name='Home')
 for j in range(1,49):
  k=o.shape_key_add(name='Bend '+str(j));k.data.foreach_set('co',bands[name][j].astype('float32').ravel())
  for f in {1+j,97-j}:
   for t,x in [(f-1,0),(f,1),(f+1,0)]:k.value=x;k.keyframe_insert(data_path='value',frame=t)
def turn(t):return Matrix.Rotation(math.radians(t),3,'Y')@Vector((0,0,2.65))
def key(o,n,f):o.keyframe_insert(data_path=n,frame=f)
for frame in range(1,98):
 u=(1-math.cos((frame-1)*math.pi/48))/2
 q=[26*u,16*math.sin(2*math.pi*u),62*u,34*u]
 for i,t in enumerate(q):
  h=joints[i+1];h.rotation_euler[2 if i==1 else 1]=math.radians(t);key(h,'rotation_euler',frame)
  for k,ratio in enumerate(([-104,-52,-52,-52][i],[20,13,13,13][i])):
   o=shaft[i,k];o.rotation_euler.x=math.radians(ratio*t);key(o,'rotation_euler',frame)
 crank.rotation_euler.y=math.radians(q[0]);key(crank,'rotation_euler',frame)
 O['PALM_302'].location=turn(q[0]-15)-turn(-15);key(O['PALM_302'],'location',frame)
sc.frame_start=1;sc.frame_end=97;sc.render.fps=24
for f,t in [(1,'Stretch'),(25,'Swing'),(49,'Flex'),(97,'Return')]:sc.timeline_markers.new(t,frame=f)
def shot(name,frame,check,vec,cp,w,W,H,mods={}):
 sc.frame_set(frame)
 for n,o in O.items():
  o.hide_render=not check(n)
  if n in mods:o.location=mods[n]
 bpy.context.view_layer.update()
 snap(name,vec,cp,w,W,H)
 for n in mods:O[n].location=(0,0,0)
def inner(n):return colls[n] not in (H,L,E,W)
def wire(n):return inner(n)and(colors[n] in ('junction','clip','pcb','sensor','capIC','mag','flex','power','stop','metal') or n.startswith('T2_') or n.endswith('keyshaft'))
def thin(n):return inner(n) and (colors[n] not in ('frame','cap','lid','film','shim') or n.endswith('support1') or n.startswith('ARM'))
def outside(n):return colls[n]==E
if 'detail' in sys.argv:
 for n,fun in [('s',outside),('m',lambda n:thin(n)or n=='ref5'),('w',wire),('b',inner)]:
  shot('fit'+n,1,fun,(.05,-1,.35),(17.25,0,0),162,2430,370)
if 'revised' in sys.argv:
 shot('board',1,lambda n:colls[n]==L,(0,-.45,1),(0,0,0),105,2100,506)
 shot('facefit',1,outside,(.08,-1,.46),(10.8,0,0),151,2416,446)
 shot('j4fold',49,lambda n: n.startswith(('F4_', 'L4_key','L4_wheel','L4_joint','L4_hub','L4_worm','L4_stop','L4_seat')),(.33,1,.44),(32.,2.,-22.8),20,1180,946)
 shot('boardfix',1,lambda n: n.startswith('X4_T') or n in ('L4_jointPCB','L4_jointHead','T4_C1','L4_cheek0','X4_tail'),(.26,1,.25),(37.52,-3.,0),6.6,1060,823)
if 'still' in sys.argv:
 shot('face',1,outside,(.08,-1,.47),(35.8,0,0),123,2170,468)
 shot('line',1,thin,(.08,-1,.46),(10.8,0,0),151,2416,448)
 shot('wires',1,wire,(.04,-1,.44),(10.8,0,0),151,2416,446)
 shot('body',1,inner,(.08,-1,.35),(10.8,0,0),151,2416,446)
 shot('bend', 41,thin,(.06,-1,.37),(-3,0,-25),127,1540,1056)
 shot('j4',1,lambda n: n.startswith(('F4_','P_L4_','B2_out','B3_out','L4_key','L4_wheel','L4_joint','L4_hub','L4_worm','L4_stop','L4_seat')),(-.28,1,.43),(37.6,3.,0),20,1180,946)
 shot('board',1,lambda n:colls[n]==L,(0,-.48,1),(0,0,0),106,2120,510)
 shot('tail',1,lambda n: n.startswith('X4_') or n in ('L4_jointPCB','L4_jointHead','L4_jointMag','L4_cheek0','C_card1','L4_ICNew','M4_C1','T4_C1','L4_magNew'),(-.32,.87,.53),(28.40,-2,0.),25,1360,762)
 shot('roll',1,lambda n: n.startswith(('F4_','P_L4_','L4_key','L4_jointMag','Cover4','L4_wheel','L4_stop','L4_seat')),(-.82,1,.33),(37.6,4.,0),27.3,1400,882,{'Cover4_1':(0,6.,0),'Cover4_0':(0,-5.,0)})
 shot('t4',1,lambda n: n.startswith('X4_T') or n in ('L4_jointPCB','L4_jointHead','T4_C1','L4_jointMag','L4_cheek0'),(-.6,1,.42),(37.6,-2.5,0),8.8,1090,784)
 shot('t4ex',1,lambda n: n.startswith('X4_T') or n in ('L4_jointPCB','L4_jointHead','T4_C1','L4_jointMag','L4_cheek0'),(-1,.54,.41),(37.8,-.15,0),15.6,1680,951,{'L4_cheek0':(0,-2.,0),'X4_Tseat':(0,-1.7,0),'L4_jointMag':(0,5.5,0),'X4_Tcap0':(0,1.50,0),'X4_Tcap1':(0,1.5,0)})
 shot('caps',1,lambda n: (inner(n) and n.startswith(('L3_','L4_','X3_','X4_','C_','B2_','F3_','F4_','Cover3','Cover4'))) or n.startswith('case2_'),(.32,-1,.48),(18.8,0,0),56,1570,1175,{n:(0,0,11.1 if 'dorsal' in n else -11.1) for n in O if n.startswith('case2')})
 shot('disk',1,lambda n:n in ('L4_ICNew','C_card1','M4_C1','C_card0','C_screen','C_epoxy','L3_ICNew','M3_C1','L4_magNew','L3_magNew','X4_ACF'),(1,-1,.53),(18.8,0,0),22,1040,786,{n:(k,0,0)for k,P in [(4.,['L4_ICNew','C_card1','M4_C1']),(-4.,['C_card0','M3_C1','L3_ICNew']),(7.,['L4_magNew']),(-7.,['L3_magNew'])] for n in P})
if 'movie' in sys.argv:
 sc.cycles.samples=4;sc.cycles.use_denoising=False
 for f in range(1,50,2):
  for z,check in [('e',outside),('i',lambda n:thin(n) or n=='ref5')]:
   shot(z+('%02d'%f),f,check,(.025,-1,.25),(17.,0,-33),165,1080,624)
if 'lids' in sys.argv:
 for n,o in O.items():o.hide_render=True
 A=np.load('../lidparts.npz')
 seq=json.load(open('../lidparts.json'))
 for n,cl,g,_,vec,idn in seq:
  o=mesh(n,A[n+'_v'],A[n+'_f'],'stop' if idn==232 else cl,H)
  O[n]=o;attach(o,joints[g]);colls[n]=H
 def shown(n):
  if n.startswith(('ref','bench','skin','case0','case4')):return False
  return True
 mods={n:tuple(Vector(vec)*(6.7 if idn==232 else 18. if idn<257 else 11.8)) for n,cl,g,_,vec,idn in seq}
 mods.update({n:(0,0,11.8 if 'dorsal' in n else -11.8) for n in O if n.startswith(('case2','case3'))})
 shot('spread',1,shown,(-.27,-1,.50),(31,0,0),135,2480,1040,mods)
 shot('closed',1,shown,(-.27,-1,.50),(31,0,0),135,2480,563)
 for n in list(O):
  if n.startswith('skin')or n=='case4_forkSocket':
   bpy.data.objects.remove(O.pop(n),do_unlink=True)
if 'save' in sys.argv:
 sc.frame_set(1)
 for n,o in O.items():o.hide_render=False;o.hide_set(False)
 for c in [E,W,H,L]:c.hide_viewport=True;c.hide_render=True
 aim((-.12,-1,.27),(12,0,-29),172,1788,1200)
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
    v.clip_start=.02;v.clip_end=2000;v.region_3d.view_distance=140;v.region_3d.view_perspective='ORTHO';v.region_3d.view_location=Vector((15,0,-23));v.region_3d.view_rotation=cam.matrix_world.to_quaternion()
 sc.render.filepath='//A07-';sc.cycles.samples=12
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/'A07.blend'),compress=True)
