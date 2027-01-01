from pathlib import Path
import sys
D7=Path(__file__).resolve().parent
orig=D7.parent/'A05';sys.path.insert(0,str(orig))
from swing import *
os.chdir(D7)
S=hand()
def asmesh(s):
 a=s.to_mesh64()
 return tm.Trimesh(a.vert_properties[:,:3].copy(),a.tri_verts.copy(),process=False)
def box7(x,y,z,l,w,h):
 return tm.creation.box([l,w,h]).apply_translation([x,y,z])
def save7(d,m,g,c,r=None):
 data={}
 for n,o in m.items():data[n+'_v']=o.vertices;data[n+'_f']=o.faces
 np.savez(str(d)+'.npz',**data)
 json.dump([[n,c[n],g[n],(r or {}).get(n,'fixed')] for n in m],open(str(d)+'.json','w'),indent=1)
if __name__=='__main__':
 for i,s in enumerate(S): print('Shell',i,len(s.faces),s.is_volume,s.bounds.round(3).tolist(),solid(s).status())
 for (n,c,g,r,*_),i in zip(meta,G):
  if len(sys.argv)>1 and not any(q.lower() in n.lower() or str(q)==('g'+str(i)) for q in sys.argv[1:]):continue
  print(n,c,i,','.join(['%.3f'%x for x in bb[n].flatten()]))
