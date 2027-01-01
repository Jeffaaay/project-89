"""Check replacement geometry against A08 core, original jigs, articulated links and live flex."""
from anchor9 import *
from tool8 import Rig8,equipment
def setup():
 a=Rig8(True)
 os.chdir(out9)
 a.parts.update(load9())
 for n,m in load9().items():a.attach(n,m[0])
 return a
def assembly():
 a=setup();r=a.static()
 save9('seated','name existing volume_mm3 overlap',r);print('static',len(r),[v for v in r if v[-1]])
 a.motion(.025)
 save9('insertion','group name dx dy dz step_mm stations objects near_pairs hits',a.ticks)
 save9('insertion_fail','group name fixed dist_mm overlap_mm3',a.bad)
 print('assembly',len(a.ticks),sum(v[-2]for v in a.ticks),len(a.bad))
 a.bad=[];a.ticks=[]
 t,r=equipment(a)
 for n,p in t.items():a.attach(n,p[0])
 a.parts.update(t)
 seat=[]
 def chk(k,u):
  if near(a.bb[k],a.bb[u])<-1e-7:return
  v=a.shape[k]^a.shape[u];assert v.status()==md.Error.NoError
  seat.append([k,u,v.volume(),int(abs(v.volume())>1e-7)])
 for i,k in enumerate(t):
  st=t[k][-1]
  stationary=a.ints+[m for m in a.added if a.parts[m][-1]<=st]
  if st>255:stationary += [m for m in t if t[m][-1]<min(st,257)]
  for u in stationary+[m for m in list(t)[:i] if t[m][-1]==st]:chk(k,u)
  a.plate(k,t[k][-2],stationary,.025,20,'tool'+str(st))
 for k in a.added:
  _,_,_,v,st=a.parts[k]
  if st>255:a.plate(k,v,[m for m in t if t[m][-1]<min(st,257)],.025,20,'holding')
 for k,p in t.items():
  if p[-1]<257:
   stationary=a.ints+a.added+[m for m in t if t[m][-1]<p[-1]]
   a.plate(k,p[-2],stationary,.025,20,'late_release')
   for u in [m for m in a.added if a.parts[m][-1]>p[-1]]:chk(k,u)
 save9('fixture','group name dx dy dz step_mm stations objects near_pairs hits',a.ticks)
 save9('fixture_fail','group name fixed dist_mm overlap_mm3',a.bad)
 save9('fixture_seated','jig assembly volume_mm3 hit',seat)
 save9('pickup','station name contact_mm2 film_mm3 footprint_mm2',r)
 print('jigs',len(a.ticks),sum(v[-2] for v in a.ticks),len(a.bad),len(seat),[v for v in seat if v[-1]],flush=True)
def deltas(ck,g,b):
 p=load9();inc=[];rows=[]
 env=max(solid(S[4]).decompose(),key=lambda x:x.volume())
 for tag,s in [('neg',-1),('pos',1)]:
  part='piece4_'+tag;film='bondTip_'+tag;old=b[part][0]+b[film][0];new=p[part][0]+p[film][0]
  extra=new-old;loss=old-new
  # Clip co-planar boolean dust to actual rib blank under its two XYZ design limits.
  top=signedbox(69.12,73.55,-7.86,-6.32,1.24,2.32,s)+signedbox(73.55,74.51,-7.37,-6.32,1.24,2.32,s)
  added=max((extra^top).decompose(),key=lambda t:t.volume())
  assert abs((extra-top).volume())<1.e-7 and abs(added.volume()-extra.volume())<1.e-7
  inc.append(added)
  def dist(a):return gap(obj(fm(asmesh(a))),obj(fm(asmesh(env))))
  rows.append([tag,old.volume(),new.volume(),extra.volume(),loss.volume(),(top-env).volume(),dist(top),(loss-env).volume(),dist(max(loss.decompose(),key=lambda t:t.volume())),(p[part][0].volume()-b[part][0].volume())*1.10+(p[film][0].volume()-b[film][0].volume())*1.25])
 save9('material','tag v8_mm3 v9_mm3 extra_mm3 removal_mm3 rib_outside_mm3 blank_surface_distance_mm removal_outside_mm3 removal_surface_distance_mm delta_mass_mg',rows)
 print('material',rows,flush=True)
 return inc
def dynamic():
 ck,g,b=start()
 adds=deltas(ck,g,b)
 names=[n for n in core8(ck)if g[n]!=4 or 'spiral'in n]+[n for n,q in b.items()if q[2]!=4]
 G=np.array([b[n][2] if n in b else g[n]for n in names])
 mesh=[asmesh(b[n][0]) if n in b else ck.t[n] for n in names]
 tree=[fm(m) for m in mesh];active={i:int(n[1])for i,n in enumerate(names)if 'spiral' in n}
 Ap=[obj(fm(asmesh(u)))for u in adds];aa=np.array([asmesh(u).bounds for u in adds])
 a0=aa.mean(1);ae=np.ptp(aa,axis=1)*.5
 bounds=np.array([t.bounds for t in mesh]);c0=bounds.mean(1);e0=np.ptp(bounds,axis=1)*.5
 rows=[];notes=[]
 for ix,q in enumerate(samples()):
  A=frames(q);ts=(np.linalg.inv(A[4])@A)[G];R=ts[:,:3,:3];p=ts[:,:3,3]
  for j,k in active.items():
   t=j7.spiral(k,q[k-2],N=360);c0[j]=t.bounds.mean(0);e0[j]=t.extents/2;mesh[j]=t;tree[j]=fm(t)
  c=(R@c0[:,:,None])[:,:,0]+p;e=(abs(R)@e0[:,:,None])[:,:,0]
  low=np.max(abs(c[None,:,:]-a0[:,None,:])-e[None,:,:]-ae[:,None,:],axis=2)
  ii,jj=np.where(low<=1.0);n=0;hit=0;nearest=[1.,'']
  for i,j in zip(ii,jj):
   nm=names[j];d=gap(Ap[i],obj(tree[j],p[j],R[j]))
   if d<nearest[0]:nearest=[d,('neg' if i==0 else 'pos')+' '+nm]
   if low[i,j]<=1.e-7:
    v=solid(mesh[j]).transform(ts[j,:3]);assert not v.is_empty() and v.status()==md.Error.NoError
    w=adds[i]^v;assert w.status()==md.Error.NoError
    n+=1
    if abs(w.volume())>1.e-7:notes.append([ix,i,nm,w.volume()]);hit+=1
  rows.append([ix,*q,len(names)*2,len(ii),n,hit,*nearest])
 save9('motion','iq mcp side pip dip pairs near_pairs boolean_checks hits min_clip_1mm closest',rows)
 save9('motion_fail','iq side name overlap_mm3',notes)
 print('dynamic',len(rows),sum(r[5]for r in rows),sum(r[6] for r in rows),sum(r[7]for r in rows),len(notes),min(rows,key=lambda r:r[-2]))
if __name__=='__main__':
 if 'assembly' in sys.argv:assembly()
 else:dynamic()
