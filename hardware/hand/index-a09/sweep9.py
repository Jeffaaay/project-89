"""Independent core-to-shell, internal, moving ribbon and fixed-neighbour motion checks.
Replay the transfer ratios using the simulated rotor phases where available.
"""
from full9 import *
from neighbor7 import reference
def sweep(tag):
 a,e=init();b=a.parts
 shells=list(b);nms=shells+a.ints
 n=len(nms)
 group=np.array([b[n][2] if n in b else a.gr[n]for n in nms])
 t=[asmesh(b[k][0])if k in b else a.core.t[k]for k in nms]
 B=[fm(g)for g in t];arr=np.array([g.bounds for g in t])
 c0=arr.mean(1);e0=np.ptp(arr,axis=1)/2
 live=np.array(['spiral'in k for k in nms]);watched=np.array([k not in b and a.core.cc[k]in ('flex','adh','clip','stop','junction','pcb','sensor')for k in nms])
 i,j=np.where(np.triu((group[None,:]!=group[:,None])|live[:,None]|live[None,:],1))
 good=[]
 for d,(ii,jj)in enumerate(zip(i,j)):
  x,y=nms[ii],nms[jj]
  if (x not in b and (skip(x,y) or 'rotorBond' in x+y and x[:3]==y[:3] or 'spiral'in x+y and x[:2]==y[:2])):continue
  good.append(d)
 i=i[good];j=j[good];mon=watched[i]|watched[j]
 def inspect(m,l):return (m.startswith('piece3_') and l.startswith('piece4_'))or(m.startswith('piece4_')and l.startswith('piece3_'))
 rows=[];events=[];witness=[]
 ref=reference()
 nei=[fm(m) for m in ref.values()]
 bn=np.array([m.bounds for m in ref.values()]);cn=bn.mean(1);en=np.ptp(bn,axis=1)/2
 rigid=list(ref)
 Q=fcl.CollisionRequest()
 real=tag in ('real','exact');mode=real or tag=='play'
 track=sample(name=sys.argv[2] if real else 'trace')
 if real:
  from replay9 import derive
  gears,_=derive(track)
  if tag=='exact':gears=np.loadtxt(D/'visual/gear.csv',delimiter=',',skiprows=1)
 angles=samples() if not mode else np.rad2deg(track[:,3:7])
 if mode and tag!='exact':
  np.savetxt(D/'visual'/('poses.csv' if real else 'diagnostic.csv'),track,delimiter=',',fmt='%.10g',header=(D/'key'/'trace.csv').read_text().splitlines()[0],comments='')
  np.savez_compressed(D/'visual'/('rolling.npz' if real else 'diagnostic.npz'),**{'F%d_spiral'%k:np.array([j7.spiral(k,p[k-2]).vertices for p in angles],dtype=np.float32)for k in (2,3,4)})
 for idx,q in enumerate(angles):
  if tag.startswith('grid')and idx%3!=int(tag[-1]):continue
  G=frames(q)
  if mode:
   # replace only the rotor/worm spins, parent joint transformations still follow the mechanism.
   for l,rotor in enumerate(np.rad2deg(track[idx,11:15])):
    h=q.copy();h[l]=rotor
    H=frames(h);base=[0,2,2,3][l]
    G[7+2*l:9+2*l]=(G[base]@np.linalg.inv(H[base]))@H[7+2*l:9+2*l]
    if real:
     h[l]=np.degrees(gears[idx,2*l]);H=frames(h)
     G[8+2*l]=G[base]@np.linalg.inv(H[base])@H[8+2*l]
     G[8+2*l,:3,3]+=G[base,:3,0]*gears[idx,2*l+1]
  T=G[group];R=T[:,:3,:3];P=T[:,:3,3]
  changed={}
  for k in np.flatnonzero(live):
   h=int(nms[k][1]);m=j7.spiral(h,q[h-2],N=360)
   B[k]=fm(m);c0[k]=m.bounds.mean(0);e0[k]=m.extents/2;changed[k]=solid(m)
  c=(R@c0[:,:,None])[:,:,0]+P;rad=(abs(R)@e0[:,:,None])[:,:,0]
  gap0=np.max(abs(c[i]-c[j])-rad[i]-rad[j],axis=1)
  ids=np.flatnonzero((gap0<1e-7)|((gap0<.10)&mon))
  cache={}; hit=seam=probed=fr=0;minv=.1;pair='';nh=0
  def o(h):
   if h not in cache:cache[h]=obj(B[h],P[h],R[h])
   return cache[h]
  def shape(h):
   if h in changed:return changed[h]
   k=nms[h]
   if k in b:return b[k][0]
   return a.core.mesh(k)
  for k in ids:
   u,v=i[k],j[k];x=nms[u];y=nms[v]
   if mon[k]and (live[u]or live[v]or idx%19==0 or idx<16):
    val=gap(o(u),o(v));probed+=1
    if val<minv:minv=val;pair=x+' '+y
    if val>1e-7:continue
   elif not fcl.collide(o(u),o(v),Q,fcl.CollisionResult()):continue
   if inspect(x,y):seam+=1;continue
   trans=np.linalg.inv(T[u])@T[v]
   m1,m2=shape(u),shape(v)
   if m1.is_empty() or m2.is_empty():
    events.append([idx,x,y,'open_mesh',-1]);fr+=1;continue
   ov=m1^m2.transform(trans[:3]);vol=abs(ov.volume())
   assert ov.status()==md.Error.NoError
   events.append([idx,x,y,'vol'if vol>1e-7 else 'touch',vol])
   hit+=int(vol>1e-7)
  near=np.max(abs(c[:,None,:]-cn[None,:,:])-rad[:,None,:]-en[None,:,:],axis=2)
  u,v=np.where(near<1.e-7)
  for h,z in zip(u,v):
   if fcl.collide(o(h),obj(nei[z]),Q,fcl.CollisionResult()):
    nh+=1;witness.append([idx,nms[h],rigid[z]])
  rows.append([idx,*np.round(q,8),len(i),len(ids),probed,minv,pair,hit,fr,seam,len(u),nh])
  if idx%100==0:print(idx,len(rows),len(events),len(witness),flush=True)
 log(tag,'i flex side pip dip candidates narrow measured min_capped_mm pair hits unknown seam_touch neighbour_checked neighbour_surface',rows)
 log(tag+'_events','i a b kind mm3',events);log(tag+'_middle','i a b',witness)
 print(tag,len(rows),sum(r[10]for r in rows),sum(r[11]for r in rows),len(events),min(r[8]for r in rows),flush=True)
if __name__=='__main__':sweep(sys.argv[1])
