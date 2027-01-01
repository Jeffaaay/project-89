"""Blender 4.5. Workcell animation from the actual ordered feed file followed by the 240 Hz arch trace."""
from pathlib import Path
V=Path(__file__).resolve().parent
src8=(V.parents[1]/'A08'/'visual/draw8.py').read_text(encoding='utf8')
src8=src8.replace("exec(compile(src.split",'''src=src.replace("imgpath=Path('../electronics/textures')/(tag+'_'+side+'.png')","imgpath=(V/'textures/M5_B.png') if tag=='M5' and side=='B' else Path('../electronics/textures')/(tag+'_'+side+'.png')")
exec(compile(src.split''')
exec(compile(src8.split('for n,c,g,v,i in rr:')[0].replace('P89-A08','P89-A11').replace('A08   •','A11   •').replace('A08  ·','A11  ·'),'init','exec'))
sc.name='P89   /   A11   •   One index'
steps=[v for v in json.load(open(V.parents[1]/'A09/stages.json')) if v['path']!='preformed']
steps.extend(v for v in json.load(open(V.parents[1]/'A09/palm/steps.json')) if v['path']!='preformed')
assert len(steps)==141
stride=9;pre=stride*len(steps);end=pre+319
form=np.load(V.parents[1]/'A09/visual/formed.npz')
for n,c,g,v,i in rr:
 if i==0:
  if n in O:bpy.data.objects.remove(O.pop(n),do_unlink=True)
  h=G[8]
 elif i==212:h=J
 else:
  jig=n.startswith('jig');h=J if jig else H
  if jig:c='tape' if '_tab' in n else 'tool'
  elif c=='skin':c=['','base','prox','mid','dist'][g]
  elif c=='adh':c='fix'
 o=mesh(n,sk[n+'_v'],sk[n+'_f'],c,h);O[n]=o;colls[n]=h
 attach(o,joints[g])
 if i<255:continue
 parts[n]=(i,v)
 a1,a2,a3,a4=[f+pre for f in schedule[i]]
 show(o,a1,a4 if jig else end)
 move(o,[(a1,20.),(a2,0.)]+([(a3,0.),(a4,20.)] if jig else []),v)
for c in [W,E,L]:c.hide_render=c.hide_viewport=True
for n in [k[:-2]for k in form.files if k.endswith('_v') and k[:-2] not in O]:
 O[n]=mesh(n,form[n+'_v'],form[n+'_f'],'metal' if n.startswith('Rivet')else 'stop',J)
final=set(steps[-1]['fixed']+steps[-1]['moving'])
assert len(final)==263
active=set();seen=set()
def switch(n,vis,t):
 o=O[n]
 for f,x in [(t-1,vis),(t,not vis)]:
  for k in ('hide_render','hide_viewport'):
   setattr(o,k,x);key(o,k,f)
def position(n,t,v):
 o=O[n];o.location=Vector(v);key(o,'location',t)
def posed(d,n,moving):
 if moving and n.startswith('Rivet'):return n+{'form_inside':'0','form_outside':'1'}.get(d['path'],'')
 if not moving and '_Tcap' in n and d['label']=='joint sensor onto ledge':return n+'straight'
 return n
ix={}
for idx,d0 in enumerate(steps):
 t=1+idx*stride;te=t+stride-1
 st=d0['id'];ix[st]=t
 sc.timeline_markers.new(str(st)+'   '+d0['label'],frame=t)
 state={};q0=d0.get('jig_offset',{})
 for role in ['moving','fixed']:
  mov=role=='moving'
  for n in d0[role]:
   p=np.zeros(3)
   if q0 and (n in q0['names'] or n.startswith('X5_')):p+=q0['mm']
   state[posed(d0,n,mov)]=(p+d0['start'] if mov else p,p)
 if st in (212,213,214,222,223,241,241.5):
  for n,twin in [('jig_base','L4_keyshaft'),('jig_slide','L5_keyshaft')]:state[n]=state[twin]
 now=set(state)
 for n in now-active:switch(n,True,t)
 for n in active-now:switch(n,False,t)
 for n,(a0,b0) in state.items():
  position(n,t,a0);position(n,te,b0)
 active=now;seen|=now
assert active==final
for n in final:position(n,pre+1,(0,0,0))
for a0 in bpy.data.actions:
 for curve in a0.fcurves:
  if curve.data_path=='location':
   for k in curve.keyframe_points:k.interpolation='LINEAR'
for f,t in [(1,'Core'),(6,'Root -Y'),(21,'Root +Y'),(36,'Lower'),(55,'Upper'),(67,'Release'),(97,'Prepare'),(169,'Start'),(199,'II'),(229,'III'),(259,'IV'),(289,'V')]:sc.timeline_markers.new(t,frame=pre+f)
tail='def boxkey():'+src8.split('def boxkey():')[1].split('sc.frame_start=')[0]
exec(compile(tail.replace('show(ko,97)','show(ko,pre+97,end)').replace(',97):',',pre+97):').replace(',96)',',pre+96)'),'motion','exec'))
gear_data=np.loadtxt(V/'gear.csv',delimiter=',',skiprows=1)
for i in range(4):
 o=shaft[i,1];orig=o.location.copy()
 key(o,'location',pre+96)
 for f,row in enumerate(gear_data,pre+97):
  o.rotation_euler.x=row[2*i]*[20,13,13,13][i];key(o,'rotation_euler',f)
  o.location=orig+Vector((row[2*i+1],0,0));key(o,'location',f)
sc.frame_start=1;sc.frame_end=end;sc.render.fps=24
def shot(label,f,v=(.018,-1,.20),cp=(24,0,3),w=181,x=1152,y=532):
 sc.frame_set(f);snap(label,v,cp,w,x,y)
# These are nested copper details of B3_out_pad, in a separate inspection collection.
cu=np.load(V/'metal.npz')
C10=col('08  /  M5 端子末端截面  ·  在第 1365 帧单独查看')
C10.hide_render=C10.hide_viewport=True
detail=[]
for n in cu.files:
 if not n.endswith('_v'):continue
 tag=n[:-2]
 o=mesh(tag,cu[n],cu[tag+'_f'],'metal',C10);attach(o,joints[3]);detail.append(o)
# Auxiliary fixture at the end of station 58 and static, nested copper at the assembled datum.
for filename,title,is_jaw in [('sensor/grip','09  /  T2 夹具 · 工位 58 终点',True),('flex/terminal_overlay','10  /  卷带内部铜 · 仅第 1365 帧',False),('flex/bond_partition','11  /  夹内粘层分区 · 仅第 1365 帧',False)]:
 group=col(title);group.hide_render=group.hide_viewport=True
 coords=np.load(V.parent/(filename+'.npz'))
 for nm in coords.files:
  if not nm.endswith('_v'):continue
  n=nm[:-2];o=mesh('study_'+n,coords[nm],coords[n+'_f'],'tool' if is_jaw else 'metal' if 'terminal'in filename else 'fix',group)
  if is_jaw:O[n]=o;jaw11=group
if 'save' in sys.argv:
 sc.frame_set(pre+1);aim((.02,-1,.2),(24,0,3),181,1920,916)
 exec('for screen in bpy.data.screens:'+src8.split('for screen in bpy.data.screens:')[1].split(' sc.render.filepath=')[0])
 sc.render.filepath='//A11-';sc.cycles.samples=12
 bpy.context.preferences.filepaths.save_version=0
 tx=bpy.data.texts.new('A11.txt')
 tx.write('A11 | Fixed wrist. Start at 1 for 141 workcell motions. Switches between independent workcells.\n1270 = complete core. 1275 to 1365 = shell closure. 1366 to 1588 = 0.8 N nominal key at 1/10 speed.\nHide collection 03 to inspect inside. C11 feedback, rigid reduction. Tooth stress and backlash not simulated. 01 shows original meshes. 04 shows bench board.\nPreforms, bonding, tooling approach and forming forces not simulated in this viewport. Outer conflicts at extreme angles. Research only.\n')
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/'A11.blend'),compress=True)
if 'detail' in sys.argv:
 sc.frame_set(pre+96)
 sc.cycles.samples=16
 U.hide_render=True
 for n,o in O.items():
  o.animation_data_clear();o.hide_render=True
 C10.hide_render=False;C10.hide_viewport=False
 snap('contact8',(1,-.66,.44),(48.645,.934,.934),2.94,1660,1040)
 snap('contact2',(1,-.66,.44),(48.645,.934,.934),.77,1412,1010)
 C10.hide_render=True
 def clean10(names,n,v,center,w,x=1480,y=976):
  for a,o in O.items():o.hide_render=a not in names
  snap(n,v,center,w,x,y)
 clean10(['L4_rotor','L4_driver','L4_spur','L4_worm','L4_wheel','L4_wormBack','L4_wormTip','L4_collar1','L4_collar2','L4_support1','L4_support2','L4_keyshaft','ARM4_drive'],'unit',(.56,-1,.63),(32.,0,1.4),30.5)
 clean10(['L4_driver','L4_spur','L4_worm','L4_wheel','L4_wormBack','L4_wormTip','L4_collar1','L4_collar2','L4_keyshaft'],'worm',(.35,-1,.47),(34.,0,1.9),18.)
 clean10(['piece4_neg','bondTip_neg','pulp_neg'],'bed',(.23,-.77,.97),(73.,-4.,-1.),15.5)
 O['bondTip_neg'].location=(0,0,1.68)
 clean10(['piece4_neg','bondTip_neg','pulp_neg'],'bond',(.12,-.84,.77),(72.,-4.,-.3),14.2)
if 'draft' in sys.argv:
 sc.cycles.samples=4;sc.cycles.use_denoising=False
 for f in (1,39,95,160,183,204):shot('v'+str(f),pre+f,x=850,y=410)
 for st in (212,241,241.5):shot('z'+str(st),ix[st]+3,(-.48,-.63,.64),(52,0,0),36,800,475)
 H.hide_render=True
 shot('inside',pre+183,x=850,y=410)
if 'movie' in sys.argv:
 sc.cycles.use_denoising=False;sc.cycles.samples=5
 for f in list(range(97,320,2))+[1]+list(range(6,97,3))+[96]:
  shot('r%03d'%f,pre+f)
if 'inside' in sys.argv:
 sc.cycles.samples=5;sc.cycles.use_denoising=False
 for n in ('pulp_neg','pulp_pos'):
  H.objects.unlink(O[n]);G[4].objects.link(O[n])
 H.hide_render=True
 for f in range(97,320,2):shot('x%03d'%f,pre+f)


if 'plates' in sys.argv:
 sc.cycles.samples=13
 for f in (1,38,59,96):
  shot('p'+str(f),pre+f,(-.17,-1,.56),(19,0,0),173,2120,1010 if f in (38,59)else 495)
 for f in (157,185):
  shot('s'+str(f),pre+f,(.04,-1,.18),(28,0,5),178,1720,794)
 shot('shoe',ix[255.4]+3,(-.54,-.72,-.66),(-47.,0,-6),27,1100,880)
 for st in (212,241,241.5):
  shot('j'+str(st),ix[st]+(5 if st==212 else 4),(-.65,-.46,.74),(52,0,-1),47,1260,865)
 H.hide_render=True
 shot('skeleton',pre+185,(.04,-1,.18),(28,0,5),178,1720,794)
 H.hide_render=False;U.hide_render=True
 sc.frame_set(pre+96)
 for n,o in O.items():
  o.animation_data_clear()
 def focus(label,check,view,ctr,width,x,y,mods={}):
  for n,o in O.items():
   o.hide_render=not check(n)
   if n in mods:o.location=mods[n]
  snap(label,view,ctr,width,x,y)
  for n in mods:O[n].location=(0,0,0)
 def electric(n):return n in final and (colors.get(n) in ('junction','clip','pcb','sensor','capIC','mag','flex','power','stop','metal')or n.startswith('T2_')or n.endswith('keyshaft'))
 focus('electric',electric,(.05,-1,.35),(17.25,0,0),162,2550,386)
 focus('mech',lambda n:n in final and (colors.get(n) not in ('frame','cap','lid','film','shim','skin') or n.endswith('support1') or n.startswith('ARM')),(.05,-1,.35),(17.25,0,0),162,2550,386)
 focus('pair',lambda n:n.startswith(('L2_','MCP_303','ARM2_elbow')),(.5,.7,.55),(-13,0,0),22,1180,880,{'L2_sleeve':(0,-2,0),'ARM2_elbow':(0,-2,0)})
 focus('tip',lambda n:n in ['piece4_neg','bondTip_neg','pulp_neg','ARM5_drive','L5_keyshaft'],(.27,-.48,1),(75,-1,1.),23,1280,930,{'ARM5_drive':(0,0,3),'L5_keyshaft':(0,0,3)})
 focus('anchor',lambda n:n in ['piece4_neg','bondTip_neg','pulp_neg'],(.22,-.54,1),(75,-2,-2.),16,1280,930)
 focus('m5',lambda n:n in ['L5_board','L5_tailSensor','M5_C1','L5_rotor','X5_tail','X5_cableBond','X5_Mseat0','X5_Mseat1','ARM4_drive','B3_out','B3_out_pad'],(-.56,-.79,.52),(52,0,0),14,1200,910)
 focus('ex4',lambda n:n.startswith('X4_T') or n in ('L4_jointPCB','L4_jointHead','T4_C1','L4_jointMag','L4_cheek0'),(-1,.54,.41),(37.8,-.15,0),15.6,1680,951,{'L4_cheek0':(0,-2.,0),'X4_Tseat':(0,-1.7,0),'L4_jointMag':(0,5.5,0),'X4_Tcap0':(0,1.50,0),'X4_Tcap1':(0,1.5,0)})
 focus('coil',lambda n: n.startswith(('F4_','P_L4_','L4_key','L4_jointMag','Cover4','L4_wheel','L4_stop','L4_seat')),(-.82,1,.33),(37.6,4.,0),27.3,1400,882,{'Cover4_1':(0,6.,0),'Cover4_0':(0,-5.,0)})
 focus('disk',lambda n:n in ('L4_ICNew','C_card1','M4_C1','C_card0','C_screen','C_epoxy','L3_ICNew','M3_C1','L4_magNew','L3_magNew','X4_ACF'),(1,-1,.53),(18.8,0,0),22,1040,786,{n:(k,0,0)for k,P in [(4.,['L4_ICNew','C_card1','M4_C1']),(-4.,['C_card0','M3_C1','L3_ICNew']),(7.,['L4_magNew']),(-7.,['L3_magNew'])]for n in P})

 focus('rootprobe',lambda n:n.startswith('T2_') or n in ('MCP_rail','MCP_stop1'),(-.58,-.95,.69),(-17.7,-1.5,-.9),14.8,1380,854,{'T2_mag':(0,-1.9,0),'T2_bond':(0,-1.9,0),'MCP_stop1':(0,-1.9,0)})
 jaw11.hide_render=False
 focus('probejaw',lambda n:n.startswith(('T2_','Jaw_'))or n=='MCP_rail',(-.43,-.36,.90),(-18.1,-1.7,-.80),14.6,1380,854)
 jaw11.hide_render=True
 focus('probefoot',lambda n:n.startswith('T2_') or n=='MCP_rail',(-.31,-.09,.92),(-19.8,-2.7,-1.2),5.2,1310,798,{'MCP_rail':(0,-.53,0),'T2_foot':(0,-.24,0)})
