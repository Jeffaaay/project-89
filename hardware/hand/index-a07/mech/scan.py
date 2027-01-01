from sequence import *
def full():
 load()
 for name in ['../dynamic/dynamic','../fixed','../electronics/mcp']:
  x=np.load(name+'.npz')
  for r in json.load(open(name+'.json')):
   Z[r[0]]=x
   if 'dynamic' not in name:parts[r[0]]=r
 for n in parts:
  if '_Tcap' not in n:continue
  u=2 if n.startswith('X3') else 1
  v=bb(n).mean(axis=0);e=bb(n)[1]-bb(n)[0]
  # stop becomes bent tab after board insertion; use upright blank of equal volume.
  large=((v[0]-dict(X3=0,X4=37.6,X5=67.1)[n[:2]])>0)
  L,R=bb(n)[:,0]
  cut=md.Manifold.cube([.26,300.,300.]).translate((R-.26 if large else L,-150,-150))
  post=V(n)^cut
  block=bb(n)[0].copy()
  if large:block[0]=R-.26
  block[u]=bb(n)[1,u]-.015
  size=e.copy();size[0]=.26;size[u]=.015+(V(n).volume()-post.volume())/(.26*e[3-u])
  p=post+md.Manifold.cube(size).translate(block)
  f=p.to_mesh64();M[n+'straight']=tm.Trimesh(f.vert_properties[:,:3],f.tri_verts)
 for i in (0,1):
  n='Rivet_'+str(i)
  x,_,z=bb(n).mean(axis=0)
  def rod(a,b,r):
   v=md.Manifold.cylinder(b-a,r,circular_segments=120).rotate((-90,0,0)).translate((x,a,z)).to_mesh64()
   return tm.Trimesh(v.vert_properties[:,:3],v.tri_verts)
  for inner in [False,True]:
   t=rod(2.2 if inner else 2.2-.14*(.714/.522)**2,4.18+.13*(.72/.522)**2,.522)
   t=t+rod(3.,3.15,.71)
   if inner:t=t+rod(2.06,2.20,.714)
   M[n+str(int(inner))]=t
def cycle(d,step,debug=False):
 g=d['start'];st=np.array(g);n=int(round(np.linalg.norm(st)/step));ix=np.argmax(abs(st))
 ts=np.linspace(1,0,n+1)[:,None]*st
 if debug:ts=tfilt(ts)
 ff=[];fit=[];total=0
 for seed in d['moving']:
  a=seed+{'form_inside':'0','form_outside':'1'}.get(d['path'],'') if seed.startswith('Rivet') else seed
  ja=bb(a)
  for b in d['fixed']:
   if '_Tcap' in b and d['label']=='joint sensor onto ledge':b=b+'straight'
   jb=bb(b)
   if np.any((np.minimum(ja[1]+np.maximum(0.,st),jb[1])-np.maximum(ja[0]+np.minimum(st,0.),jb[0]))<1e-7): continue
   ov=np.minimum(ja[1]+ts,jb[1])-np.maximum(ja[0]+ts,jb[0])
   ind=np.nonzero((ov>1.e-7).all(axis=1))[0]
   for j in ind:
    t=ts[j];total+=1
    if not fcl.collide(tr(a,t),obj(b),fcl.CollisionRequest(),fcl.CollisionResult()):continue
    v=None
    if all(not V(w).is_empty() for w in (a,b)):v=float((V(a).translate(t)^V(b)).volume())
    ff.append([a,b,round(np.linalg.norm(t),6),v]);break
 if ff:print(d['id'],d['label'],d['start'],len(ff),ff,flush=True)
 return ff,total
if __name__=='__main__':
 full();r=steps()
 Path('preview.json').write_text(json.dumps(r,indent=1))
 for d in r:
  if d['path']!='preformed':cycle(d,.25)
