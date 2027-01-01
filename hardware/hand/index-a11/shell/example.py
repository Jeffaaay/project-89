from neighbours import *
import manifold3d as md
def shapes(k,q):
 items=dig[k].pose(q)[3]
 for m,t in zip(dig[k].v,items):
  mesh=m.copy().apply_transform(t);mesh.fix_normals()
  yield mesh
def vis(i,v):
 q=get()[i]
 out={}
 def man(m):
  a=md.Manifold(md.Mesh64(np.ascontiguousarray(m.vertices),np.ascontiguousarray(m.faces,dtype=np.uint64)))
  assert a.status()==md.Error.NoError
  return a
 def store(n,ls):
  M=tm.util.concatenate(ls)
  print(n,np.round(M.bounds,1))
  out[n+'_v']=M.vertices;out[n+'_f']=M.faces
 a=list(shapes('index',q));store('blue',a)
 for c,mov in [('still',0),('moved',v)]:
  b=list(shapes('middle',[mov,0,0,0]));store(c,b)
  d=closest(index.pose(q),middle(mov)[0],20)
  cuts=[man(x)^man(y)for x in a for y in b if (np.minimum(x.bounds[1],y.bounds[1])>np.maximum(x.bounds[0],y.bounds[0])).all()]
  print(i,mov,d,sum(h.volume() for h in cuts))
  if c=='still':
   m=md.Manifold.batch_boolean(cuts,md.OpType.Add).to_mesh64()
   store('hit',[tm.Trimesh(m.vert_properties,m.tri_verts,process=False)])
 for k in ('blue','still','moved','hit'):
  h=man(tm.Trimesh(out[k+'_v'],out[k+'_f'],process=False))
  m=(h ^ md.Manifold.cube([.25,120,120]).translate([32.,-50,-60])).to_mesh64()
  store('sec'+k,[tm.Trimesh(m.vert_properties,m.tri_verts,process=False)])
 np.savez_compressed(D/'example.npz',**out)
if __name__=='__main__':vis(66,-15)
