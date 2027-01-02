"""Test alternative path as a clearance envelope in the stock A11 mechanism. XZ bend, +Y side."""
import numpy as np, csv,json
from pathlib import Path
import trimesh as tm
D=Path(__file__).resolve().parent; W=D.parent
angles=np.loadtxt(W/'A06/aguard.csv',delimiter=',',skiprows=1)
paths=np.load(W/'A06/aguard.npy')
A=np.load(D/'scene.npz');labels=json.loads((D/'links.json').read_text(encoding='utf8'))
pivot=np.array([37.6,0,0])
def band(q,y):
 t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
 norm=np.c_[-t[:,1],t[:,0]]*.0375
 v=np.array([np.c_[q[:,0]+b*norm[:,0],np.full(len(q),y+a*.75),q[:,1]+b*norm[:,1]] for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]]).transpose(1,0,2).reshape(-1,3)+pivot
 i=np.arange(len(v)-4);j=i//4*4+(i+1)%4
 f=np.vstack([np.c_[i,j,j+4],np.c_[i,j+4,i+4],[[0,2,1],[0,3,2]],len(v)-4+np.array([[0,1,2],[0,2,3]])])
 mesh=tm.Trimesh(v,f,process=False);mesh.fix_normals()
 assert mesh.is_volume
 return mesh
def transform(theta):
 return tm.transformations.rotation_matrix(np.deg2rad(theta),[0,1,0],pivot)
if __name__=='__main__':
 groups=tm.collision.CollisionManager()
 obstacles={}
 for n,g in labels.items():
  if n.startswith(('P_L4_','F4_','Cover4_','B2_out','B3_out','X4_busBond')):continue
  v=A[n+'_v']
  if v[:,0].min()>59 or v[:,0].max()<20 or v[:,1].max()<3.9:continue
  assert g[0] in '345' or g.startswith('drive'),(n,g)
  pieces=tm.Trimesh(v,A[n+'_f'],process=True)
  groups.add_object(n,pieces);obstacles[n]=pieces
 print('obstacles',list(obstacles))
 with (D/'route.csv').open('w',newline='')as out:
  w=csv.writer(out);w.writerow(['y_mm','poses','no_cross','radius_ge2p5','both','moving_band_outer_y','contacts'])
  for y in [9.17,8.85,8.55,8.25,8.,7.75,7.5,7.25,7.,6.75,6.5,6.25,6.1,6.,5.75,5.5,5.25,5.,4.8]:
   tags={};clear=passed=0
   for row,q in zip(angles,paths):
    for n in obstacles:
     if labels[n].startswith(('4','5','drive 3')):groups.set_transform(n,transform(row[1]))
    m=band(q,y)
    clash,names=groups.in_collision_single(m,return_names=True)
    for n in names:tags[n]=tags.get(n,0)+1
    clear+=int(not clash);passed+=int(not clash and row[4]>=2.5)
   vals=[y,len(angles),clear,int(sum(angles[:,4]>=2.5)),passed,y+.75,' '.join(f'{n}={tags[n]}' for n in sorted(tags))]
   w.writerow(vals);print(*vals)
