from close7 import assembled,samples,frames,fm,obj,solid,md,S,W,tm,j7,asmesh,gap,piv
from pathlib import Path
from scipy.spatial.transform import Rotation
from xml.etree import ElementTree as ET
from functools import lru_cache
from collections import Counter
import numpy as np
import csv,sys,fcl
root=Path(__file__).resolve().parent
def vector(el,name,fallback):return np.fromstring(el.attrib.get(name,fallback),sep=' ')
def transform(el):
 T=np.eye(4);T[:3,3]=1000*vector(el,'pos','0 0 0')
 T[:3,:3]=Rotation.from_quat(np.roll(vector(el,'quat','1 0 0 0'),-1)).as_matrix()
 return T
def reference():
 wrist=ET.parse(W/'mjcf/left.xml').find(".//body[@name='l_wrist']")
 A=np.eye(4);A[:3,:3]=np.array([[0,0,-1],[-1,0,0],[0,1,0]]);A[:3,3]=piv[0]
 F=A@np.linalg.inv(transform(wrist.find("body[@name='l_index_finger_proximal']")))
 out={}
 def read(b,T):
  n=b.attrib['name'];H=T@transform(b)
  m=tm.load_mesh(W/'meshes/left'/(n+'.STL'));m.apply_scale(1000);m.apply_transform(H);m.fix_normals()
  out[n]=m
  for c in b.findall('body'):read(c,H)
 for b in wrist.findall('body'):
  if b.attrib['name'].startswith(('l_index_finger_','l_middle_finger_')):read(b,F)
 delta=[abs(m.bounds-S[i].bounds).max()for i,(n,m)in enumerate(list(out.items())[:5],1)]
 assert max(delta)<1.e-5,delta
 print('reference',delta,flush=True)
 return {n:m for n,m in out.items()if n.startswith('l_middle_finger_')}
def bound(M):
 b=np.array([m.bounds for m in M]);return b.mean(1),np.ptp(b,axis=1)*.5
def body(m):
 s=solid(m)
 if s.is_empty():raise ValueError(m.bounds)
 return max(s.decompose(),key=lambda u:u.volume()) if not m.is_volume else s
def write(name,cols,rows):
 with open(root/(name+'.csv'),'w',newline='')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
Z=reference();B=list(Z.values());L=list(Z);cv,ev=bound(B)
K=[obj(fm(m))for m in B];A=[body(m) for m in B]
def test(mode,Q,limit=None):
 if mode.startswith('raw'):
  keys=['index_prox','index_abd','index_middle','index_distal','index_tip']
  mesh=list(S[1:]);G=np.array([1,2,3,4,4])
 else:
  ck,gr=assembled()
  keys=list(ck.t);mesh=list(ck.t.values());G=np.array([gr[n]for n in keys])
 print('mode',mode,'n',len(keys),'mid',len(B),flush=True)
 c,h=bound(mesh);bv=[fm(m)for m in mesh];sp={i:int(n[1]) for i,n in enumerate(keys) if 'spiral'in n}
 V={};rows=[];dat=[]
 for idx,q in enumerate(Q):
  q=q.copy()
  if limit is not None:q[1]=min(q[1],limit)
  Ts=frames(q)[G];r=Ts[:,:3,:3];d=Ts[:,:3,3]
  ctr=(r@c[...,None])[...,0]+d;ext=(abs(r)@h[...,None])[...,0]
  for i,k in sp.items():ext[i]=10.
  u,v=np.where(np.min(ext[:,None,:]+ev[None,:,:]-abs(ctr[:,None,:]-cv[None,:,:]),axis=2)>-.15)
  done=set();hits=[];rawhit=[];near=.15;npair=''
  for i,j in zip(u,v):
   if i in sp and i not in done:
    k=sp[i];mesh[i]=j7.spiral(k,q[k-2],N=360);bv[i]=fm(mesh[i]);V.pop(i,None);done.add(i)
   o=obj(bv[i],d[i],r[i])
   coll=fcl.collide(o,K[j],fcl.CollisionRequest(),fcl.CollisionResult())
   if coll:rawhit.append(keys[i]+'/'+L[j])
   if not coll and not (np.all(abs(ctr[i]-cv[j])+ext[i]<ev[j]+.001) or np.all(abs(ctr[i]-cv[j])+ev[j]<ext[i]+.001)):
    if mode.startswith('raw'):
     a=gap(o,K[j])
     if a<near:near=a;npair=keys[i]+'/'+L[j]
    continue
   if i not in V:V[i]=body(mesh[i])
   t=V[i].transform(Ts[i,:3])
   z=t^A[j]
   if z.status()!=md.Error.NoError:raise RuntimeError((i,j,idx))
   value=z.volume()
   if value>1.e-7:
    hits.append((keys[i],L[j],value,z))
    dat.append([idx,*q,keys[i],L[j],value,*z.bounding_box()])
  if hits:near=0;npair=''
  vol=sum(z[2]for z in hits)
  if mode.startswith('raw')and len(hits)>1:vol=md.Manifold.batch_boolean([x[3] for x in hits],md.OpType.Add).volume()
  rows.append([idx,*q,len(u),len(rawhit),len(hits),vol,near if mode.startswith('raw') or hits else '',npair,' '.join(n+'/'+m for n,m,*_ in hits)])
  if idx in (15,99,399,576,704):print(mode,idx,'blocked',sum(bool(x[7])for x in rows),'hits',len(dat),'max',max(rows,key=lambda r:r[8])[:9],flush=True)
  if idx in (576,704):
   write('neighbor7_'+mode,'pose mcp abd pip dip near_pairs surface_hits volume_hits overlap_mm3 gap_clip_015mm pair hits',rows)
   write('neighbor7_'+mode+'_pairs','pose mcp abd pip dip moving stationary vol_mm3 xmin ymin zmin xmax ymax zmax',dat)
 print('angles',mode,min([r[2]for r in rows if r[7]],default=None),sum(bool(r[7])for r in rows[528:577]),Counter(r[5] for r in dat),flush=True)
if __name__=='__main__':
 for mode in (sys.argv[1:] or ['raw','built','rawlimit','limit']):
  if mode in ('raw','rawlimit','built','limit'):test(mode,samples(),10 if mode.endswith('limit') else None)

def union_hits():
 data=list(csv.DictReader(open(root/'neighbor7_built_pairs.csv')))
 baseline=list(csv.DictReader(open(root/'neighbor7_raw.csv')))
 ck,gr=assembled();Q=samples()
 rows=[]
 @lru_cache(None)
 def part(n):return body(ck.t[n])
 for idx in sorted(set(int(d['pose']) for d in data),key=lambda j:-float(baseline[j]['overlap_mm3'])):
  t=frames(Q[idx]);nets=[]
  for p in data:
   if int(p['pose'])!=idx:continue
   n=p['moving']
   v=part(n) if 'spiral'not in n else solid(j7.spiral(int(n[1]),Q[idx,int(n[1])-2],N=360))
   nets.append(v.transform(t[gr[n],:3])^A[L.index(p['stationary'])])
  v=md.Manifold.batch_boolean(nets,md.OpType.Add);extra=v
  for i,s in enumerate(S[1:],1):
   extra=extra-body(s).transform(t[min(i,4),:3])
  assert v.status()==md.Error.NoError and extra.status()==md.Error.NoError
    # separate declared shaft bore and recessed seam allowances
  lost=extra
  for j in range(4):
   r0=1.02;h0=[15.65,15.7,15.7,15.7][j]
   tube=md.Manifold.cylinder(h0,r0,circular_segments=96).translate((0,0,-h0*.5))
   if j!=1:tube=tube.rotate((-90,0,0))
   lost=lost-tube.translate(piv[j]).transform(t[j,:3])
  after=lost.volume()
  for j in [1,2]:
   rim=md.Manifold.cylinder(.132 if j==1 else .232,5.99,circular_segments=144).translate((0,0,5.987))
   if j!=1:rim=rim.rotate((-90,0,0))
   lost=lost-rim.translate(piv[j]).transform(t[j,:3])
  rows.append([idx,*Q[idx],float(baseline[idx]['overlap_mm3']),v.volume(),extra.volume(),after,lost.volume()])
  if len(rows)<3 or len(rows)%10==0 or len(rows)==55:
   print('union',len(rows),rows[-1],flush=True)
   write('neighbor7_union','pose mcp abd pip dip stock_mm3 A07_mm3 A07_outside_stock_mm3 outside_after_shaft_mm3 outside_after_seam_mm3',rows)
if __name__=='__main__'and (len(sys.argv)==1 or 'volume' in sys.argv):union_hits()
def reduced():
 m=[fm(t)for t in S[1:]]
 c,h=bound(S[1:]);G=np.array([1,2,3,4,4])
 def distance(q):
  t=frames(q)[G];r=t[:,:3,:3];d=t[:,:3,3]
  ctr=(r@c[...,None])[...,0]+d;ext=(abs(r)@h[...,None])[...,0]
  low=np.linalg.norm(np.maximum(abs(ctr[:,None]-cv[None])-ext[:,None]-ev[None],0.),axis=2)
  best=[1e6,-1,-1]
  for ix in np.argsort(low.ravel()):
   i,j=divmod(int(ix),len(K))
   if low[i,j]>=best[0]:break
   best=min(best,[gap(obj(m[i],d[i],r[i]),K[j]),i+1,j+1])
  return best
 rows=[]
 for idx,q in enumerate(samples()):
  y=q.copy();y[1]=min(y[1],10.)
  rows.append([idx,*y,*distance(y)])
 write('neighbor7_reduced','pose mcp abd pip dip gap_mm index_body middle_body',rows)
 print('worst reduced',min(rows,key=lambda r:r[5]),flush=True)
 ans=[]
 for a in np.arange(0,40.001,.05):
  x=distance([0,a,0,0]);ans.append([a,*x])
 write('neighbor7_yaw','abd gap_mm index_body middle_body',ans)
 print('straight first hits',next((r for r in ans if r[1]<1e-6),None),'no yaw',ans[0],flush=True)
if __name__=='__main__'and (len(sys.argv)==1 or 'reduced'in sys.argv):reduced()
def comparison():
 def data(name):return list(csv.DictReader(open(root/('neighbor7_'+name+'.csv'))))
 a,b,c,d,e=[data(n) for n in ('raw','built','rawlimit','limit','reduced')]
 union={int(r['pose']):r for r in data('union')}
 assert all(len(m)==705 for m in (a,b,c,d,e))and len(union)==sum(int(r['volume_hits'])>0 for r in b)
 rows=[]
 for i,r in enumerate(a):
  orig=int(r['volume_hits'])>0;add=int(b[i]['volume_hits'])>0
  q=[float(r[k])for k in ('mcp','abd','pip','dip')]
  tags=[s.split('/')[0]for s in b[i]['hits'].split()]
  u=union.get(i,{})
  v=[max(0.,float(u.get(k,0)))for k in ('A07_mm3','A07_outside_stock_mm3','outside_after_shaft_mm3','outside_after_seam_mm3')]
  rows.append([i,('corners'if i<16 else 'sobol89'if i<528 else 'movie'if i<577 else 'sobol1701'),*q,int(orig),int(add),int(add and not orig),float(r['overlap_mm3']),*v,int(any(s.startswith(('skin','case','tip'))for s in tags)),int(any('spiral'in s for s in tags)),float(e[i]['abd']),int(int(c[i]['volume_hits'])>0),int(int(d[i]['volume_hits'])>0),float(e[i]['gap_mm'])])
 write('neighbor7','pose split mcp abd pip dip stock_hit A07_hit added_only stock_union_mm3 A07_union_mm3 outside_literal_mm3 after_shaft_mm3 after_seam_mm3 shell_tip_hit spiral_hit clipped_abd clipped_stock_hit clipped_A07_hit clipped_stock_gap_mm',rows)
 for j in [6,7,8,9,10,11,12,13,14,15,17,18]:
  print(j,sum(r[j]>1e-7 for r in rows),max(r[j]for r in rows))
if __name__=='__main__'and(len(sys.argv)==1 or 'compare'in sys.argv):comparison()
