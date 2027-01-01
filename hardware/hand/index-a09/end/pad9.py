from end9 import *
from scipy.spatial.transform import Rotation
import shapely as sh
from shapely.affinity import translate,rotate
from feed9 import reg
def seats():
 def model(v,f):
  m=fcl.BVHModel();m.beginModel(len(v),len(f));m.addSubModel(np.asarray(v,float),np.asarray(f,np.int32));m.endModel();return m
 def moved(p,t):return fcl.CollisionObject(p,fcl.Transform(np.eye(3),np.array(t,float)))
 e=json.loads((A/'electronics/endpoints.json').read_text())['M5']
 data=np.load(A/'dynamic/busCu.npz')
 p3={};w3={};p={};w={}
 for k,b in e['pads'].items():
  if not k.startswith('J1.'):continue
  n=b['net'];width,h=b['wh'];x,y,z=b['xyz']
  r=Rotation.from_euler('z',b['deg'],degrees=True).as_matrix()[:2,:2]
  poly=sh.Polygon(np.array([[-width,-h],[width,-h],[width,h],[-width,h]])*.5@r.T+[y,z]);p[n]=poly
  t=tm.creation.extrude_polygon(poly,.018,engine='manifold')
  T=np.eye(4);T[:3,:3]=np.eye(3)[:,[1,2,0]];T[0,3]=x;t.apply_transform(T)
  p3[n]=model(t.vertices,t.faces)
  name='B3_out_pad_'+n
  v,f=data[name+'_v'],data[name+'_f']
  w3[n]=model(v,f)
  tri=v[f];w[n]=sh.union_all([sh.Polygon(t[:,1:])for t in tri[np.all(np.abs(tri[:,:,0]-x)<1e-7,axis=1)]])
 rows=[];sums=[]
 for dx in [0,.04,.10,.15,.20]:
  path=[(dx,y0)for y0 in np.arange(8.25,-.0001,-.025)]
  if dx:path+=[(k*.005,0.)for k in reversed(range(round(dx/.005)))]
  for x0,y0 in path:
   pads={n:moved(o,[x0,0,0])for n,o in p3.items()}
   wires={n:moved(o,[0,y0,0])for n,o in w3.items()}
   hits=[[],[]]
   for n,a in pads.items():
    for k,b in wires.items():hits[int(k!=n)].append(s.gap(a,b))
   row=dict(standoff=dx,x=x0,y=y0,right_gap=min(hits[0]),wrong_gap=min(hits[1]),right=sum(z<1e-7 for z in hits[0]),wrong=sum(z<1e-7 for z in hits[1]))
   rows.append(row)
  sub=[r for r in rows if r['standoff']==dx]
  sums.append(dict(standoff=dx,positions=len(sub),failed=sum(bool(r['wrong'])for r in sub),worst_pairs=max(r['wrong']for r in sub),closest_cross=min(r['wrong_gap']for r in sub),seated=sub[-1]['right']))
  print(sums[-1],flush=True)
 save('seats',rows);save('seats_summary',sums)
 ref={n:poly.intersection(w[n]).area for n,poly in p.items()}
 other={n:sh.union_all([g for a,g in w.items()if a!=n])for n in w}
 rows=[]
 for um in [0,10,15,20,25,30,35,40,50,60,75,100]:
  for angle in [0,.10,.25,.50,1.0]:
   rows0=[]
   for sign in ([-1,1] if angle else [1]):
    for du,dv in ([z for z in itertools.product([-1,0,1],repeat=2) if any(z)] if um else [(0,0)]):
     for n,poly in p.items():
      new=translate(rotate(poly,sign*angle,origin=(0,0)),du*.001*um,dv*.001*um)
      f=new.intersection(w[n]).area/ref[n]
      bad=new.intersection(other[n]).area>1e-9
      rows0.append((f,int(bad)))
   rows.append(dict(um=um,deg=angle,n=len(rows0),retained=min(z[0]for z in rows0),weak=sum(z[0]<.5-1e-6 for z in rows0),open=sum(z[0]<1e-8 for z in rows0),cross=sum(z[1]for z in rows0)))
 save('registration',rows)
def gaps():
 old=s.V(arm);reg()
 rows=[]
 for n in ['A08','A09']:
  if n=='A08':put('old_leg',old)
  key='old_leg' if n=='A08' else arm
  for dx in np.arange(0, .405,.005):
   r=fcl.DistanceResult()
   d=fcl.distance(s.obj(key),s.tr(tail,[dx,0,0]),fcl.DistanceRequest(enable_nearest_points=True),r)
   vv=(s.V(key)^s.V(tail).translate([dx,0,0])).volume() if d<1e-7 else 0.
   rows.append(dict(arm=n,dx=dx,tail_mm=d,cross_mm3=vv,x=r.nearest_points[0][0],y=r.nearest_points[0][1],z=r.nearest_points[0][2]))
 save('gaps',rows)
 A0=[float(r['barrel_bond_mm2']) for r in csv.DictReader((E/'exact.csv').open())if float(r['dx'])==0]
 rows=[]
 for load in csv.DictReader((A.parent/'A05/force/head.csv').open(encoding='utf-8-sig')):
  if load['axis']!='PIP':continue
  t=float(load['joint_mNm']);r=math.hypot(53.5-37.6,1.24)
  rows.append(dict(load=load['load'],torque_mNm=t,rmax_mm=r,lower_MPa_A08=t/(r*A0[0]),lower_MPa_A09=t/(r*A0[1])))
 save('bond',rows)
if __name__=='__main__':
 from end9 import put
 gaps();seats()
