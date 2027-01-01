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
pre=141*9
scene.frame_set(pre+96)
e=max(np.linalg.norm(world('ref'+str(i))-X['ref%d_v'%i],axis=1).max() for i in range(6))
f=max(np.linalg.norm(world(n)-Y[n+'_v'],axis=1).max() for n,*rest in steps if not n.startswith('jig'))
assert e<.00005 and f<.00005
for i,expected in [(1,0),(17,1),(33,2),(43,3),(53,3),(56,3),(81,2),(94,1),(95,0),(97,0),(200,0)]:
 scene.frame_set(i+pre)
 active=[n for n,*rest in steps if n.startswith('jig') and 'tab' not in n and not O[n].hide_render]
 assert len(active)==expected,(i,active)
delta=0.;rads=0.
for i,data in enumerate(tr,97):
 scene.frame_set(i+pre)
 delta=max(delta,abs(O['KEY  •  43 g'].location.z+12.73980968+data[1]))
 for j in range(4):rads=max(rads,abs(O[str(2+j)+' • joint'].rotation_euler[2 if j==1 else 1]-data[j+3]))
 for k in (2,3,4):assert O['F%d_spiral'%k].data.shape_keys.key_blocks[i-96].value>.999
assert delta<.00001 and rads<.00001
r=dict(meshes=sum(s.type=='MESH' for s in O),frames=scene.frame_end,coils=len(bpy.data.shape_keys),pcb_images=sum(s.packed_file is not None for s in bpy.data.images),reference_max_mm=float(e),installed_max_mm=float(f),key_max_mm=float(delta),encoder_max_rad=float(rads))
print(r)
assert r['pcb_images']==18 and r['frames']==pre+319 and r['coils']==3
steps=[x for x in json.load(open(V.parents[1]/'A09/stages.json'))+json.load(open(V.parents[1]/'A09/palm/steps.json')) if x['path']!='preformed']
assert len(steps)==141
e1=0.;count=0
for j,s in enumerate(steps):
 for fi in (0,8):
  scene.frame_set(1+j*9+fi)
  for k in ('fixed','moving'):
   for n in s[k]:
    if n.startswith('Rivet_') and k=='moving':n+={'form_inside':'0','form_outside':'1'}.get(s['path'],'')
    if '_Tcap' in n and k=='fixed' and s['label']=='joint sensor onto ledge':n+='straight'
    assert not O[n].hide_render and not O[n].hide_viewport,(s['id'],n,fi)
    v=np.zeros(3)
    if fi==0 and k=='moving':v+=s['start']
    off=s.get('jig_offset')
    if off and (n in off['names'] or n.startswith('X5_')):v+=off['mm']
    e1=max(e1,abs(np.array(O[n].location)-v).max());count+=1
assert e1<.00001,e1
r.update(feed_count=len(steps),position_checks=count,worst_offset_mm=float(e1))
gears=np.loadtxt(V/'gear.csv',delimiter=',',skiprows=1)
err=0.
for fi,row in enumerate(gears):
 scene.frame_set(pre+97+fi)
 for l in range(4):
  o=O['drive '+str(l)+' • 1']
  err=max(err,abs(row[2*l]*[20,13,13,13][l]-o.rotation_euler.x),abs(o.location.x-[-31,0,37.6,67.1][l]-row[2*l+1]))
assert err<.00001,err
r.update(checked_worm_states=4*len(gears),max_worm_error_mm_or_rad=float(err))
print('validated',r)
(V/'readback.json').write_text(json.dumps(r,indent=2))
