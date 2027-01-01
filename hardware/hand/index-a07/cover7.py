from boundary7 import *
from time import perf_counter
def offset(u,t):
 # approximate crystalline L1 erosion. Inside each plane thinning factor 0.58 to 1.
 return md.Manifold.batch_boolean([u]+[u.translate(tuple(v*t))for v in np.r_[np.eye(3),-np.eye(3)]],md.OpType.Intersect)
def relief(j,lo,hi,r):
 a=np.eye(4);a[:3,:3]=np.eye(3) if j==1 else rot('x',-90)
 a[:3,3]=piv[j]
 return md.Manifold.cylinder(hi-lo,r,circular_segments=144).translate((0,0,lo)).transform(a[:3,:])
def cradles(chk):
 res={};M0=[]
 for i in [1,2,3,4]:
  m=max(solid(S[i]).decompose(),key=lambda m:m.volume())
  t=.185
  core=offset(m,t)
  wall=m-core
  dims=[(-5.2,6.8),(-6.,6.),(-6.,6.),(-6.,6.)]
  for j in range(max(0,i-1),min(4,i+1)):
   l,h=dims[j]
   for sg,stop in [(-1,l),(1,h)]:
    wall-=relief(j,stop-.465,stop+.465,6.12 if j!=3 else 3.1)
   wall-=relief(j,-7.76,7.76,1.94)
  if i==2:wall-=rect(9.94,27.65,-14,14,-14,14)
  if i==3:wall-=rect(51.33,57.79,-14,14,-14,14)
  # socket and shell are integral, split along widest plane
  if i==4:
   # tip and its fork socket are co-formed, retain the factory pad geometry unchanged
   wall=m-(offset(m,.185)^rect(59.9,74.27,-9,9,-15,15))-chk.mesh('ARM5_drive')
   wall-=relief(3,-6.51,-5.51,3.1)
   wall-=relief(3,5.51,6.51,3.1)
   wall-=relief(3,-7.76,7.76,1.94)
   wall-=rect(73.2,75.06,-7.12,-6.19,-1.395,1.395)
   wall=wall-chk.mesh('case4_forkSocket')
   wall=wall-solid(S[5])
  print('wall',i,m.status(),core.status(),wall.status(),wall.num_tri(),np.round(sorted([v.volume()for v in wall.decompose()],reverse=True)[:10],5),flush=True)
  if i==1:
   rr=rect(-26,12,-14,14,-14,0)
  else:rr=rect(-10,98,-14,14,-14,0)
  for k,p in enumerate([wall^rr,wall-rr]):
   nm='skin%d_%d'%(i,k)
   # select actual attached pieces, count stray islands
   pieces=p.decompose()
   print(nm,'pieces',[(round(y.volume(),5),y.status().value) for y in sorted(pieces,key=lambda y:y.volume(),reverse=True)[:6]],flush=True)
   if not p.is_empty():res[nm]=asmesh(p)
 return res
def sweep(chk,parts):
 O={n:obj(fm(m)) for n,m in parts.items()}
 for n,m in parts.items():
  i=int(n[4])
  for k,t in chk.t.items():
   if k.startswith('case4'):continue
   if np.min(np.minimum(m.bounds[1],t.bounds[1])-np.maximum(m.bounds[0],t.bounds[0])) < 1.e-5:continue
   if not fcl.collide(O[n],chk.bv(k),fcl.CollisionRequest(),fcl.CollisionResult()):continue
   h=solid(m)^chk.mesh(k)
   if h.volume()>1.e-7:print('BAD',n,k,round(h.volume(),7),np.round(h.bounding_box(),3),flush=True)
if __name__=='__main__':
 chk,grp=model()
 parts=cradles(chk)
 save7('sleeve7',parts,{n:int(n[4])for n in parts},dict.fromkeys(parts,'skin'))
 sweep(chk,parts)
