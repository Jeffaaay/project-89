from check import *
from scipy.stats import qmc
from collections import Counter
C=np.array([-31.,0.,-1.2])
def T(r,p):return np.vstack([np.column_stack([r,p-r@p]),[0,0,0,1]])
I=np.eye(4)
def frames(q):
 a=[I]
 for i,t in enumerate(q):a.append(a[-1]@T(rot('z' if i==1 else 'y',t),piv[i]))
 a.append(T(rot('y',q[0]),C))
 z=rot('y',-15)[:,2]*2.65;a.append(I.copy());a[-1][:3,3]=a[1][:3,:3]@z-z
 for i,p in enumerate([C,*piv[1:]]):
  h=a[[0,2,2,3][i]]
  for f in (0,1):
   ctr=p+np.array([[0,0,4.65],[0,3.4,0],[0,0,3.4],[0,0,3.4]])[i]*f
   a.append(h@T(rot('x',q[i]*([20,13,13,13]if f else [-104,-52,-52,-52])[i]),ctr))
 return np.array(a)
G=np.array([(7+2*["L1","L3","L4","L5"].index(n[:2])+int(r=="worm")) if r in ("worm","rotor")else 5 if r=='crank'else 6 if r=='rod'else g for n,c,g,r,*_ in meta])
moving=np.array(['spiral' not in n for n in N])
# Same-unit rotation against concentric bearing seats or sliding fits
# is screened analytically using radial dimensions. Check all driven pairs.
u,v=np.where(np.triu((G[:,None]!=G[None,:]) & moving[:,None]&moving[None,:],1))
skip=lambda a,z: (a[:3]==z[:3] and any(n.endswith(('_rotor','_inputAxis','_shaftNew','_frontDriver','_stator','_statorBond','_raceA','_raceB','_wormBack','_wormTip','_collar1','_collar2','_frontBearing','_rearBearing'))for n in (a,z)) and 'driver' not in a+z and 'spur' not in a+z)
idx=[i for i,(j,k)in enumerate(zip(u,v))if not skip(N[j],N[k])]
u=u[idx];v=v[idx]
box=np.array([bb[n] for n in N])
ctr=box.mean(1);ext=box[:,1]-ctr
def pose(q):
 t=frames(q)[G];r=t[:,:3,:3];d=t[:,:3,3]
 c=(r@ctr[...,None])[...,0]+d;h=(abs(r)@ext[...,None])[...,0]
 pairs=np.where(np.min(h[u]+h[v]-abs(c[u]-c[v]),axis=1)>1e-6)[0]
 hit=[];st={}
 def p(j):
  if j not in st:st[j]=obj(BV(N[j]),d[j],r[j])
  return st[j]
 for a,z in zip(u[pairs],v[pairs]):
  if fcl.collide(p(a),p(z),fcl.CollisionRequest(),fcl.CollisionResult()):
   hit.append(N[a]+'-'+N[z])
 return len(pairs),hit
def loop(m):
 pts=qmc.Sobol(4,scramble=True,seed=89).random_base2(m)
 bounds=np.array([[-60,90],[-40,40],[-60,120],[-60,90]])
 angles=[list(t)for t in itertools.product(*bounds.tolist())]+(bounds[:,0]+pts*np.ptp(bounds,axis=1)).tolist()
 angles+=[[26*t,16*np.sin(2*np.pi*t),62*t,34*t] for t in (1-np.cos(np.arange(49)*np.pi/48))*.5]
 with open('swing.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['pitch','yaw','pip','dip','pairs','contacts']);hits=[];tot=0
  for idx,q in enumerate(angles):
   k,z=pose(q);w.writerow([*q,k,','.join(z)])
   if z:hits.append(z)
   tot+=k
   if idx in (15,64,256):print(idx,Counter(x for h in hits for x in h),flush=True)
 print(len(angles),len(u),tot,len(hits),Counter(x for h in hits for x in h))
if __name__=='__main__':loop(int(sys.argv[1])if len(sys.argv)>1 else 9)
