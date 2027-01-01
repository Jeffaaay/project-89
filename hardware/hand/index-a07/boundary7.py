from motion7 import *
import hashlib
def envelope():
 # outer surface as received, using largest oriented shell for the distal reference in containment (also report raw)
 surf=[solid(s) for s in S]
 surf[4]=max(surf[4].decompose(),key=lambda v:v.volume())
 raw=md.Manifold.batch_boolean(surf,md.OpType.Add)
 cleared=raw
 for j,(p,ax)in enumerate(zip(piv,['y','z','y','y'])):
  tr=np.eye(4);tr[:3,3]=p;tr[:3,:3]=rot('x',90) if ax=='y' else np.eye(3)
  axis=solid(tm.creation.cylinder(radius=1.02,height=[15.65,15.7,15.7,15.7][j],sections=72,transform=tr))
  cleared+=axis
 seam=cleared
 for k in (3,4):
  # only permit transfer through original axial seam in recessed annular volume, not the exterior
  tr=np.eye(4);tr[:3,3]=piv[k-2]
  if k==4:tr[:3,:3]=rot('x',-90)
  # radius 6.0 mm vs joint outer radius 7.0
  seam+=md.Manifold.cylinder(.132 if k==3 else .232,5.99,circular_segments=144).translate((0,0,5.987)).transform(tr[:3,:])
 return surf,raw,cleared,seam
def run():
 ck,grp=model()
 surf,raw,axes,seal=envelope()
 mesh=[obj(fm(asmesh(o))) for o in [raw,axes,seal]+surf]
 records=[]
 for n,m in ck.t.items():
  i=ck.gc[n]
  d=gap(ck.bv(n),mesh[2])
  if n.startswith('case'):continue
  body=ck.mesh(n)
  if body.is_empty():
   print('convex fallback',n,m.bounds);body=solid(m.convex_hull);assert not body.is_empty()
  vals=[]
  for vol in (raw,axes,seal):
   vals.append(max(0.,round((body-vol).volume(),8)))
  own=gap(ck.bv(n),mesh[3+i])
  records.append((n,i,*vals,d,own))
  if vals[-1]>1.e-6 or d<.148:
   print(n,i,vals,round(d,5),np.round((body-seal).bounding_box(),4) if vals[-1]>1.e-6 else '',flush=True)
 with open('containment.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow('part g raw_outside_mm3 after_shaft_mm3 after_seam_mm3 gap_mm own_mm'.split());w.writerows(records)
 print(len(records),'outside',[(sum(r[i]>1e-6 for r in records),sum(r[i] for r in records)) for i in [2,3,4]],'gaps',sorted((round(r[5],4),r[0])for r in records)[:10])
 test=solid(box7(20,0,0,2,1,1))
 assert (test-seal).volume()<1.e-6 and (test.translate((0,8,0))-seal).volume()>.99
if __name__=='__main__':run()
