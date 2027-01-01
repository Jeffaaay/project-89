"""Alternate end remap within original clip. Only writes local overlays. mm."""
from flex11 import *
import trimesh as tm, manifold3d as md, itertools
from local7 import fm,obj,gap,solid
from net7 import parea
from functools import partial
d=.100;coef=.90
def yt(t):return d+coef*t
rho=1.72e-5
def build(k,o,net,l,a,W,off,w):
 x,t,f,z=j.notes(k,o)
 s=(1 if l=='P'else -1)*(-1 if o else 1)
 c=j.centers[k]+a;cf=f+z*(.015 if l=='P' else -.015)
 a0=(.026 if s>0 else .092);lay=x+(.166 if s>0 else .084)
 y=.6+z*off
 v=x+s*.015
 u,u1=yt(a0),yt(y)
 b=partial(j.b,k)
 r=w/2
 via=b(v,lay,u-.015,u+.015,c-r,c+r)
 rise=b(lay-.009,lay+.009,min(u-.015,u1-coef*r),max(u+.015,u1+coef*r),c-r,c+r)
 z0=j.centers[k]+z*.755
 z1=f-z*.032
 # A common sheared fanout plane gives ordered conductors without squeezing one edge net.
 across=np.array([j.pt(k,lay,U,C)for U,C in [(u1,c),(u1,z0),(y,z1),(y,cf)]])
 dw=j.basis(k)[1]*r*np.array([coef,coef,1.,1.])[:,None]
 cross=j.mesh(across,dw,j.basis(k)[0]*.009)
 out=b(t,lay,y-r,y+r,cf-.009,cf+.009)
 m=j.combine(via,rise,cross,out)
 assert m.is_volume and m.body_count==1
 dz=abs(z1-z0);dy=abs(y-u1)
 # Current follows projection with a pessimistic minimum width for the tilted section.
 Radd=rho/.018*((u-a0)/W+(abs(u-u1)-abs(a0-y)+abs(z0-c)*(1/coef-1)+((dz**2+dy**2)/dz/coef-dz))/w)
 return m,u-a0,Radd,coef*w*dz/np.hypot(dz,dy)
def tv(cu,n):return tm.Trimesh(cu[n+'_v'],cu[n+'_f'],process=False)
def candidate():
 cu=getCu();bus=dict(np.load(A/'busCu.npz'))
 newer={};xtra=[];bonds={};checks=[]
 for k in j.angles:
  for n,l,a,W0,off,w in j.leads(k):
   sc=f'F{k}_spiral_{n}';s=tv(cu,sc).copy()
   for o,tag in enumerate(['in','out']):
    name=f'F{k}_{tag}_{n}'
    term,L,R,wmin=build(k,o,n,l,a,W0,off,w)
    newer[name]=term
    s.vertices.reshape(-1,4,3)[-1 if o else 0]+=L*j.basis(k)[1]
    bn=[{2:'B0_palm_',3:'B1_roof_',4:'B2_out_'},{2:'B1_elbow_',3:'B2_in_',4:'B3_out_'}][o][k]+n
    plane=j.piv[k-2,0]+j.notes(k,o)[1]
    ol=(solid(term)^solid(s)).volume()
    ar=parea(term,tv(bus,bn),0,plane)
    xtra.append(dict(k=k,name=name,net=n,layer=l,tab_add_mm=L,Radd_ohm=R,min_equiv_w=wmin,join_mm3=ol,bus_area_mm2=ar))
    assert ar>1e-7 and ol>1e-8
   assert s.is_volume and s.body_count==1
   assert np.array_equal(s.vertices.reshape(-1,4,3)[1:-1],cu[sc+'_v'].reshape(-1,4,3)[1:-1])
   newer[sc]=s
  for o,tag in enumerate(['entry','exit']):
   clip=j.clip(k,o);x=j.notes(k,o)[0];c=j.centers[k]
   for direction in (-1,1):
    tooth=j.b(k,x+direction*.0375,x+direction*.0525,.21,.63,c-.70,c+.70)
    name=f'F{k}_{tag}_'+('plus' if direction>0 else 'minus')
    bonds[name]=tooth
    uncovered=(solid(tooth)-solid(clip)).volume()
    T=obj(fm(tooth))
    dist=min(gap(T,obj(fm(m))) for n,m in newer.items() if n.startswith(f'F{k}_'))
    checks.append(dict(part=name,clip=f'F{k}_{tag}',face_mm2=tooth.volume/.015,vol_mm3=tooth.volume,outside_mm3=uncovered,min_Cu_gap_mm=dist))
    assert abs(uncovered)<1e-9 and dist>0
  housing=md.Manifold.batch_boolean([solid(m) for m in (j.spiral(k),j.clip(k,0),j.clip(k,1))],md.OpType.Add)
  for n,m in newer.items():
   if not n.startswith(f'F{k}_'):continue
   g=solid(m)-housing
   assert abs(g.volume())<1e-8 and g.status()==md.Error.NoError,(n,g.volume())
 for tag,items in [('bond_partition',bonds),('terminal_overlay',newer)]:
  np.savez_compressed(D/(tag+'.npz'),**{n+sub:v for n,m in items.items() for sub,v in [('_v',m.vertices),('_f',m.faces)]})
 save('bond',checks);save('terminals',xtra)
 print('joins',len(xtra),min(x['join_mm3'] for x in xtra),min(x['bus_area_mm2'] for x in xtra),'bond',min(x['min_Cu_gap_mm']for x in checks),flush=True)
 verify={**newer,**{n[:-2]:tv(bus,n[:-2])for n in bus if n.endswith('_v')}}
 models={n:obj(fm(m))for n,m in verify.items()}
 bounds={n:m.bounds for n,m in verify.items()}
 near=[];count=0
 for n,m in itertools.combinations(verify,2):
  if not (n in newer or m in newer): continue
  count+=1
  b0,b1=bounds[n];b2,b3=bounds[m]
  if np.any(np.maximum(b0-b3,b2-b1)>.06):continue
  dd=gap(models[n],models[m])
  if dd>.06:continue
  same=n.rsplit('_',1)[1]==m.rsplit('_',1)[1]
  near.append(dict(a=n,b=m,d_mm=dd,same=same))
 save('local_net',near)
 bad=[x for x in near if not x['same']and x['d_mm']<.01199]
 print('pairs',count,'near',len(near),'bad',len(bad),bad[:2],'min',min(x['d_mm']for x in near if not x['same']))
 assert not bad
if __name__=='__main__':candidate()
