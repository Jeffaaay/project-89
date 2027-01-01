"""Reassemble affected conductors, rerun A07 staged feed; do not write in A07."""
import os,sys
sys.dont_write_bytecode=True
from geom import D,A,np,tm,json,read,save
from collections import defaultdict
import manifold3d as md
def install():
 sys.path.insert(0,str(A/'mech'))
 try:
  import staged as s
  s.full() # loads the original parts and blank fasteners
 finally:os.chdir(D)
 s.validate.special=s.revised
 s.Z['feed_motor']=s.Z['feed_signal']=np.load(A/'shell7.npz')
 patches=dict(np.load(D/'overlay.npz'))
 constituents={**dict(np.load(A/'dynamic/busCu.npz')),**dict(np.load(A/'dynamic/copper.npz')),**patches}
 labels=[n[0]for n in json.loads((A/'dynamic/continuous.json').read_text())]
 base=np.load(A/'dynamic/continuous.npz')
 parts=defaultdict(list)
 for r in read('dynamic/unionparts.csv'):parts[r['conductor']].append(r['part'])
 changed={n for n,items in parts.items() if any(tag+'_v'in patches for tag in items)}
 assert len(changed)==18
 for n in labels:
  s.Z[n]=base
  if n in changed:
   solids=[md.Manifold(md.Mesh64(np.ascontiguousarray(constituents[k+'_v'],dtype=float).round(9),np.ascontiguousarray(constituents[k+'_f'],dtype='uint64'))) for k in parts[n]]
   u=md.Manifold.batch_boolean(solids,md.OpType.Add)
   assert u.status()==md.Error.NoError
   m=u.to_mesh64();s.M[n]=tm.Trimesh(m.vert_properties[:,:3].copy(),m.tri_verts.copy(),process=False)
  assert s.mesh(n).is_volume and s.mesh(n).body_count==1 and not s.V(n).is_empty(),n
 print('single solids',len(labels),'rebuilt',len(changed),flush=True)
 def nets(names):
  tags=[k for ref,k in [('B0_palm','proximal'),('B2_out','distal'),('X3_tail','X3'),('X4_tail','X4'),('X5_tail','X5')] if ref in names]
  return [n for n in labels if n.split('_')[0] in tags]
 plan=json.loads((A/'mech/sequence-cofeed-staged.json').read_text())
 old=read('mech/cofeed-staged-cu.csv')
 result=[]
 for d in plan:
  if d['path']=='preformed':continue
  m=d['moving'];b=d['fixed'];mc=nets(m);bc=nets(b)
  for first,second in [(mc,b+bc),(m,bc)]:
   if not first or not second:continue
   ref=old[len(result)]
   assert [float(ref[k])for k in ['id','moving','installed']]==[d['id'],len(first),len(second)]
   h,check,num=s.shift({**d,'moving':first,'fixed':second},.1,True)
   err=[r for r in h if r[-1] in ['blocked','unresolved']]
   assert int(ref['samples'])==num
   effected=int(bool(changed.intersection(first+second)))
   if not effected:assert int(ref['bbox_pairs'])==check
   result.append(dict(id=d['id'],step=d['label'],changed_present=effected,positions=num,pair_positions_A07=int(ref['bbox_pairs']),pair_positions_A08=check,contacts=len(h),fail=len(err)))
   print(d['id'],check,len(err),flush=True)
   assert not err,err
 assert len(result)==len(old)
 save('install',result)
 print('ids',len(set(r['id'] for r in result)),'affected',len(set(r['id'] for r in result if r['changed_present'])))
 print('pair positions',sum(r['pair_positions_A07']for r in result),sum(r['pair_positions_A08']for r in result))
 gaps=[]
 for dx in [0,.04,.069,.070]:
  gap_mm=s.gap(s.tr('X5_tail',[dx,0,0]),s.obj('ARM4_drive'))
  board_mm=s.gap(s.tr('L5_board',[dx,0,0]),s.obj('B3_out_pad'))
  gaps.append(dict(x_mm=dx,tail_to_arm_mm=gap_mm,board_to_terminal_mm=board_mm))
 print(gaps)
 save('clearance',gaps)
def seating():
 import fcl
 from scipy.spatial.transform import Rotation
 from shapely.geometry import Polygon
 def model(v,f):
  m=fcl.BVHModel();m.beginModel(len(v),len(f));m.addSubModel(np.asarray(v,float),np.asarray(f,np.int32));m.endModel();return m
 def moved(p,t):return fcl.CollisionObject(p,fcl.Transform(np.eye(3),np.array(t,float)))
 e=json.loads((A/'electronics/endpoints.json').read_text())['M5']
 d=np.load(A/'dynamic/busCu.npz')
 patch=np.load(D/'overlay.npz')
 pad={};lead={}
 for k,b in e['pads'].items():
  if not k.startswith('J1.'):continue
  n=b['net'];w,h=b['wh'];x,y,z=b['xyz']
  r=Rotation.from_euler('z',b['deg'],degrees=True).as_matrix()[:2,:2]
  poly=Polygon(np.array([[-w,-h],[w,-h],[w,h],[-w,h]])*.5@r.T+[y,z])
  t=tm.creation.extrude_polygon(poly,.018,engine='manifold')
  T=np.eye(4);T[:3,:3]=np.eye(3)[:,[1,2,0]];T[0,3]=x;t.apply_transform(T)
  pad[n]=model(t.vertices,t.faces)
  name='B3_out_pad_'+n
  assert name+'_v' not in patch
  lead[n]=model(d[name+'_v'],d[name+'_f'])
 sep=x-max(patch[k][:,0].max()for k in patch.files if k.endswith('_v'))
 assert sep>5.5 and len(pad)==11
 rows=[];baseline=read('dynamic/seating7.csv')
 for mode in ['flat','axial']:
  dx=.04 if mode=='axial' else 0
  path=[(dx,h)for h in np.arange(8.25,-.0001,-.025)]
  if dx:path+=[(x0,0)for x0 in np.arange(.035,-.0001,-.005)]
  for x0,y0 in path:
   pads={n:moved(p,[x0,0,0])for n,p in pad.items()}
   wires={n:moved(p,[0,y0,0])for n,p in lead.items()}
   hits=[[],[]]
   for n,p in pads.items():
    for k,w in wires.items():hits[int(k!=n)].append(fcl.distance(p,w,fcl.DistanceRequest(),fcl.DistanceResult()))
   row=dict(mode=mode,offset_mm=x0,y_mm=y0,closest_mm=min(hits[0]),other_mm=min(hits[1]),right=sum(z<1e-7 for z in hits[0]),wrong=sum(z<1e-7 for z in hits[1]))
   ref=baseline[len(rows)]
   assert row['mode']==ref['mode'] and all(abs(row[k]-float(ref[k]))<1e-7 for k in row if k!='mode')
   rows.append(row)
  sub=[r for r in rows if r['mode']==mode]
  print(mode,len(sub),sum(bool(r['wrong'])for r in sub),max(r['wrong'] for r in sub),min(r['other_mm']for r in sub),sub[-1]['right'],sep)
 save('seating',rows)
if __name__=='__main__':install();seating()
