"""Pure viewer helper for internal A11 copper. Poses in degrees, before parent-link transforms."""
from flex11 import *
from functools import lru_cache
import json
@lru_cache(None)
def base():
 return dict(np.load(D/'terminal_overlay.npz'))
def pose(k,q):
 # Follow A08 material station index, retaining taper offsets through motion.
 source=base(); p0,y0,n0=j.strip(k);p,y,n=j.strip(k,q)
 R=np.eye(3);R[:2,:2]=j.rot(q if k==3 else -q)
 R=j.basis(k).T@R@j.basis(k)
 origin=j.piv[k-2]
 z={}
 for net,*_ in j.leads(k):
  for tag in ('in','out','spiral'):
   a=f'F{k}_{tag}_{net}';v=source[a+'_v']
   if tag=='spiral':
    d=v.reshape(-1,4,3)-p0[:,None]
    moved=p[:,None]+(d@y0)[:,:,None]*y+np.sum(d*n0[:,None],axis=2)[:,:,None]*n[:,None]
    moved[0]=v[:4];moved[-1]=(v[-4:]-origin)@R.T+origin
    v=moved.reshape(-1,3)
   elif tag=='out':v=(v-origin)@R.T+origin
   z[a+'_v']=v;z[a+'_f']=source[a+'_f']
 return z
if __name__=='__main__':
 import trimesh as tm
 src=base();rs=[]
 meta=json.loads((A/'copper.json').read_text())
 (D/'terminal_overlay.json').write_text(json.dumps(meta,indent=1))
 bm=[[n[:-2],'bond',int(n[1])-2+int('exit' in n),'fixed'] for n in np.load(D/'bond_partition.npz') if n.endswith('_v')]
 (D/'bond_partition.json').write_text(json.dumps(bm,indent=1))
 for k,(lo,hi) in j.angles.items():
  for q in [lo,0,hi]:
   z=pose(k,q)
   for net,*_ in j.leads(k):
    a=f'F{k}_spiral_{net}'; v=z[a+'_v']
    m=tm.Trimesh(v,z[a+'_f'],process=False)
    assert m.is_volume and m.body_count==1
    orig=src[a+'_v'].reshape(-1,4,3)
    ta=v.reshape(-1,4,3)
    err=max(np.abs(np.linalg.norm(ta[0]-ta[1],axis=1)-np.linalg.norm(orig[0]-orig[1],axis=1)).max(),np.abs(np.linalg.norm(ta[-1]-ta[-2],axis=1)-np.linalg.norm(orig[-1]-orig[-2],axis=1)).max())
    if q==0:assert np.max(abs(v-src[a+'_v']))<1e-8
    assert err<1e-8
    rs.append(dict(k=k,q=q,net=net,watertight=m.is_volume,tab_error_mm=err))
 save('rigid_tabs',rs)
 print('pose',len(rs),max(r['tab_error_mm'] for r in rs))
