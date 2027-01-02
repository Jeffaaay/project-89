"""P89 A11 F4 in millimetres. Arc-length winding illustration, loaded movement via A07 rod."""
import sys
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parent;W=D.parent
(D/'render').mkdir(exist_ok=True)
sys.path.insert(0,str(W/'A11/flex'))
from pose11 import j
from scipy.spatial import cKDTree
P,T,K=j.solved(4,0)
cu=np.load(W/'A11/flex/terminal_overlay.npz')
c=[]
for n,l,*_ in j.leads(4):
 v=cu[f'F4_spiral_{n}_v'].reshape(-1,4,3)[360,:,1]-6.1
 c.append([n,l,float(v.min()),float(v.max())])
z={'P':P,'T':T}
def qpoint(Q):
 p=Q[:,[0,2,1]]-np.array([37.6,0,6.1])
 return p
def keep(s,v,t):
 z[s+'_v']=v
 z[s+'_f']=np.array(t,dtype=np.int32)
clip=j.clip(4,0)
# Actual CAD shown in section. Bisect only for viewing.
import manifold3d as md
h=md.Manifold(md.Mesh64(np.ascontiguousarray(clip.vertices),np.ascontiguousarray(clip.faces,dtype='uint64')))
for k,a in enumerate(h.split_by_plane([1.,0.,0.],34.8)):
 m=a.to_mesh64()
 keep('jaw%d'%k,m.vert_properties[:,[1,2,0]]-[6.1,0,34.8],m.tri_verts)
 print(k,z['jaw%d_v'%k].min(0),z['jaw%d_v'%k].max(0))
m=np.load(W/'A11/flex/bond_partition.npz')
for lab in ['plus','minus']:
 n='F4_entry_'+lab
 keep(lab,m[n+'_v'][:,[1,2,0]]-[6.1,0,34.8],m[n+'_f'])
for i in [0,1]:
 m=j.clip(4,i)
 keep('clip'+str(i),qpoint(m.vertices),m.faces[:,::-1])
def ease(u):return .5-.5*np.cos(np.pi*u)
rows=[]
for i in range(69):
 k=round(720*(i/68*.75+ease(i/68)*.25))
 a=-T[k]
 R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
 path=P[:k+1]@R.T
 point=path[-1]
 tail=point+np.column_stack([np.linspace(0,(720-k)*j.prep(4,720)[1]+.64,722-k)[1:],np.zeros(721-k)])
 p=np.vstack([np.array([-2.8,.64])@R.T,path,tail])
 # Check that the straight tangent tail does not cut through earlier winding, with 1 mm local exemption.
 rem=cKDTree(tail).query(path[:-12])[0].min(initial=50)-.075 if k>12 else 50.
 rows.append([k,a,*point,rem,np.linalg.norm(np.diff(p,axis=0),axis=1).sum()])
 z['wind%d'%i]=p
print('feed',np.array(rows).min(0),np.array(rows).max(0))
z['wind_info']=np.array(rows)
ang=np.r_[100*ease(np.linspace(0,1,25)),100-145*ease(np.linspace(0,1,33))[1:],-45+45*ease(np.linspace(0,1,17))[1:]]
z['angles']=ang
for i,q in enumerate(ang):
 v,e,n=j.strip(4,q)
 z['play%d'%i]=qpoint(v)[:,:2]
np.savez_compressed(D/'motion.npz',**z)
(D/'tracks.json').write_text(json.dumps(c))
print(c)
