from solids import *
from stress import expose,new,old
import fcl
from scipy.spatial.transform import Rotation
from collections import defaultdict
def fmodel(t):
 a=fcl.BVHModel();a.beginModel(len(t.vertices),len(t.faces));a.addSubModel(np.asarray(t.vertices,float),np.asarray(t.faces,np.int32));a.endModel();return a
def fobj(m,offset=(0,0,0),angle=0):
 return fcl.CollisionObject(m,fcl.Transform(Rotation.from_euler('x',angle,degrees=True).as_matrix(),np.array(offset,float)))
def gap(a,b):return fcl.distance(a,b,fcl.DistanceRequest(),fcl.DistanceResult())
def test():
 overlay=dict(np.load(D/'tip10.npz'))
 allcu={**dict(d),**dict(np.load(A/'dynamic/copper.npz')),**dict(np.load(A.parent/'A08/rail/overlay.npz')),**overlay}
 grouping=defaultdict(list)
 for row in csv.DictReader((A/'dynamic/unionparts.csv').open(encoding='utf-8-sig')):
  if row['conductor'].startswith('distal_'):grouping[row['conductor']].append(row['part'])
 coll=[];tmodels=[];wire=[]
 for i,n in enumerate(names):
  raw=[]
  for k in grouping['distal_'+n]:
   b=solid(allcu[k+'_v'].round(9),allcu[k+'_f'])
   raw.append(b)
   if k.startswith('B3_out_pad_'):tmodels.append(fmodel(asmesh(b)))
  full=asmesh(md.Manifold.batch_boolean(raw,md.OpType.Add))
  wire.append(fobj(fmodel(full)))
 for i,j in itertools.combinations(range(11),2):
  coll.append(dict(net_a=names[i],net_b=names[j],gap_mm=gap(wire[i],wire[j])))
 print('distal',len(grouping),'min',min(c['gap_mm']for c in coll),flush=True)
 save('cable3d',coll)
 assert len(grouping)==11 and min(c['gap_mm']for c in coll)>0.
 r=[];case=cases(.05,.5)
 # Final seated nearest surface and virtual overtravel through 12 um insulated cap layer.
 for rev,base in [('old',old),('new',new)]:
  p=expose(base)
  pads=[fmodel(asmesh(extrude(g,48.67,.018)))for g in p]
  terms=[fobj(m) for m in tmodels]
  def grid(placed,ts):
   g=np.array([[gap(a,b) for b in ts]for a in placed])
   foreign=g[~np.eye(11,dtype=bool)]
   return np.min(foreign),int(np.sum(foreign<1e-7)),int(np.sum(g.diagonal()<1e-7))
  for depth in [0,5,10,11.9,12,15,18,30,50]:
   wrong=right=0;minimum=1.
   for dy,dz,angle in case:
    pp=[fobj(m,[-depth*.001,dy,dz],angle) for m in pads]
    low,n,l=grid(pp,terms);minimum=min(minimum,low);wrong+=n;right+=l
   r.append(dict(PCB=rev,crush_um=depth,poses=len(case),examined=len(case)*121,wrong=wrong,right=right,min_mm=minimum))
   print(rev,depth,wrong,right,minimum,flush=True)
  if rev=='new':
   paths=[]
   for dx in [0,.15]:
    steps=[(dx,8.25-.025*k)for k in range(331)]
    if dx:steps+=[(.005*k,0)for k in reversed(range(30))]
    for x,y in steps:
     low,n,l=grid([fobj(m,[x,0,0])for m in pads],[fobj(m,[0,y,0])for m in tmodels])
     paths.append(dict(offset_mm=dx,dx=x,y=y,wrong=n,right=l,min_mm=low))
    print('path',dx,len(steps),sum(r['wrong']>0 for r in paths if r['offset_mm']==dx))
   save('path3d',paths)
 save('sidewall',r)
if __name__=='__main__':test()
