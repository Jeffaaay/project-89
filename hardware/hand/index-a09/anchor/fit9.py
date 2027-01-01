"""Compare isolated ARM5 face placement vs each rigidly held shell. No local fit implies a blocked full build."""
from anchor9 import *
def paths():
 ck,g,b=start();u=load9();arm=ck.mesh('ARM5_drive');rows=[]
 for code,parts in [('A08',b),('A09',{**b,**u})]:
  for h in [.01,.025,.05,.06,.08,.10,.15]:
   for ix,iy in itertools.product([-1,0,1],repeat=2):
    if not(ix or iy):continue
    a=arm.translate((ix*h,iy*h,0));tree=obj(fm(asmesh(a)))
    for s,face in [(-1,'neg'),(1,'pos')]:
     cand=0;hit=[];minoff=0.
     for p in ['piece4_','bondTip_']:
      m=parts[p+face][0];t=fm(asmesh(m))
      for j in range(50,-1,-1):
       x=np.array((0.,0.,s*j*.025))
       cand+=1
       if j and not fcl.collide(obj(t,x),tree,fcl.CollisionRequest(),fcl.CollisionResult()):continue
       z=(m.translate(x)^a).volume()
       if abs(z)>1e-7:hit=[p+face,abs(x[2]),z];break
      if hit:break
     rows.append([code,h,ix*h,iy*h,face,cand,int(not hit),*(hit if hit else ['',0,0])])
 save9('local_path','model step_mm dx dy face checks pass obstruction first_offset_mm overlap_mm3',rows)
 for code in ['A08','A09']:
  for h in [.01,.025,.05,.06,.08,.10,.15]:
   w=[v for v in rows if v[0]==code and v[1]==h];print(code,h,sum(v[6]for v in w),len(w),sum(v[5]for v in w))
if __name__=='__main__':paths()
