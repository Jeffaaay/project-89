from rod7 import angles,prepare,solve,rot,D
import numpy as np
import trimesh as tm
from functools import lru_cache
import json,csv
B=D.parent.parent/'A05'
piv=np.array([[-14.5,0,-1.2],[0.,0,0],[37.6,0.,0.],[67.1,0.,0.]])
centers={2:-5.20,3:6.10,4:6.10}
width=1.50
thick=.075
tab=.64
def basis(k):return np.eye(3)[[0,1,2] if k==3 else [0,2,1]]
def pt(k,x,v,c):return piv[k-2]+np.array([x,v,c])@basis(k)
def box(p,q):
 p,q=np.asarray(p),np.asarray(q)
 return tm.creation.box(abs(q-p)).apply_translation((p+q)*.5)
def b(k,x,u,v,w,c,d):return box(pt(k,x,v,c),pt(k,u,w,d))
def combine(*mesh):
 import manifold3d as md
 def solid(t):return md.Manifold(md.Mesh64(np.ascontiguousarray(t.vertices,dtype='float64'),np.ascontiguousarray(t.faces,dtype='uint64')))
 u=md.Manifold.batch_boolean([solid(m)for m in mesh],md.OpType.Add).to_mesh64()
 return tm.Trimesh(u.vert_properties[:,:3].copy(),u.tri_verts.copy(),process=False)
def mesh(P,DW,DN):
 q=np.array([P-DW-DN,P+DW-DN,P+DW+DN,P-DW+DN]).transpose(1,0,2).reshape(-1,3)
 ii=np.arange(len(q)-4);jj=ii//4*4+(ii+1)%4
 ff=np.vstack([np.array([ii,jj,jj+4]).T,np.array([ii,jj+4,ii+4]).T,[[0,2,1],[0,3,2]],np.array([[0,1,2],[0,2,3]])+len(q)-4])
 m=tm.Trimesh(q,ff,process=False)
 if m.volume<0:m.invert()
 return m
def parameter(k):return (2.80,5.50,3 if k==3 else 5,.14)
@lru_cache(None)
def prep(k,N,co=.79):return prepare(k,parameter(k),N,co)
def solved(k,q,N=720,co=.79):return solve(k,q,parameter(k),prep(k,N,co))
def strip(k,q=0,N=720,co=.79):
 p,t,_=solved(k,q,N,co)
 r=rot(q if k==3 else -q)
 s=np.vstack(([-2.8,tab],p,r@[5.5,tab]))
 e=basis(k)
 t=np.r_[t[0],t,t[-1]]
 dn=np.column_stack([-np.sin(t),np.cos(t)])@e[:2]
 v=s@e[:2]+centers[k]*e[2]+piv[k-2]
 return v,e[2],dn
def spiral(k,q=0,N=720):
 p,u,v=strip(k,q,N)
 return mesh(p,u*.75,v*.0375)
def notes(k,o):
 face=({2:-3.9,3:7.27,4:5.235} if not o else {2:-6.55,3:5.235,4:7.065})[k]
 z=1 if face>centers[k] else -1
 xm=5.50 if o else -2.80
 t=5.79 if o else -2.77
 return xm,t,face,z
def leads(k):
 for layer in ['P','S']:
  power=layer=='P'
  if power:
   names=[p+str(j) for j in ([5] if k==4 else [3,4,5])for p in 'UVW']
   W,T,w,t=(.35,.475,.3,.39) if k==4 else (.10,.15,.08,.125)
  else:
   names='SCLK GND 3V3 MISO CS5 MOSI SDA SCL'.split()if k==4 else 'SCLK GND 3V3 MISO CS3 CS4 CS5 MOSI SDA SCL'.split()
   W,T,w,t=(.11,.17,.095625,.140625)if k==4 else(.085,.135,.0675,.1125)
  for i,n in enumerate(names):
   j=i-(len(names)-1)/2
   yield n,layer,-T*j,W,t*j,w
def pins():
 with open(D/'terminals.csv','w',newline='')as f:
  wr=csv.writer(f);wr.writerow('joint out name layer x y z dx dy dz ywidth zwidth'.split())
  for k in centers:
   for o in (0,1):
    xm,t,face,z=notes(k,o)
    for n,l,a,W,off,w in leads(k):
     pos=pt(k,t,.6+z*off,face+z*(.015 if l=='P' else -.015))
     wr.writerow([k,o,n,l,*pos,1 if o else -1,0,0,*(np.array([0,w,.018])@basis(k))[1:]])
def clip(k,o):
 x,t,face,z=notes(k,o); c=centers[k]
 h=x+.29 if o else x+.26
 return combine(b(k,x+.0375,h,0,1.2,c-z*.75,face+z*.055),b(k,x-.132,x-.0375,.08,.64,c-.75,c+.75),b(k,x-.132,h,.64,.74,c-.75,c+.75),b(k,t,h,0,1.2,c+z*.810,face+z*.055) if o==0 else b(k,x+.030,h,0,1.2,c+z*.81,face+z*.055))
def trim4(t):
 import manifold3d as md
 def cast(m):return md.Manifold(md.Mesh64(np.ascontiguousarray(m.vertices,dtype='float64'),np.ascontiguousarray(m.faces,dtype='uint64')))
 u=(cast(t)-cast(box([44.10,7.22,-.10],[44.90,8.,1.30]))).to_mesh64()
 return tm.Trimesh(u.vert_properties[:,:3].copy(),u.tri_verts.copy(),process=False)
def seats():
 src=np.load(B/'flex/pads.npz')
 def old(n):return tm.Trimesh(src[n+'_v'],src[n+'_f'],process=False)
 return {'P_L2_in':(0,'clip',combine(box([-20,-3.8625,-1.16],[-17.27,-3.73,-.09]),box([-17.27,-3.845,-1.16],[-17.08,-3.73,-.09]))),
 'P_L2_out':(1,'clip',box([-8.94,-7.14,-1.40],[-8.715,-6.57,-1.20])),
 'P_L3_in':(1,'clip',old('P_L3_in')),
 'P_L3_out':(2,'clip',combine(box([5.79,.02,5.08],[7.05,1.18,5.1975]),box([5.56,.02,5.08],[5.79,1.18,5.18]))),
 'P_L4_in':(2,'clip',combine(box([30.55,5.08,.02],[34.83,5.1975,1.18]),box([34.83,5.08,.02],[35.04,5.18,1.18]))),
 'P_L4_out':(3,'clip',trim4(old('P_L4_out')))}
def parts(q=(0,0,0),N=720):
 results=seats()
 for k in centers:
  results[f'F{k}_spiral']=(k-2,'flex',spiral(k,q[k-2],N))
  for o,label in enumerate(['entry','exit']):results[f'F{k}_'+label]=(k-2+o,'clip',clip(k,o))
 return results
def write7(path,items):
 store={};meta=[]
 for n,(g,c,m)in items.items():
  assert m.is_volume,n
  store[n+'_v']=m.vertices;store[n+'_f']=m.faces
  meta.append([n,c,g,'moving' if 'spiral' in n else 'fixed'])
 np.savez_compressed(D/(path+'.npz'),**store)
 json.dump(meta,open(D/(path+'.json'),'w'),indent=1)
if __name__=='__main__':
 pins();write7('dynamic',parts())
