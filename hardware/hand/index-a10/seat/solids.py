from seat import *
import trimesh as tm, manifold3d as md
def solid(v,f):
 m=md.Manifold(md.Mesh64(np.asarray(v,float),np.asarray(f,'uint64')))
 assert m.status()==md.Error.NoError
 return m
def asmesh(x):
 q=x.to_mesh64();m=tm.Trimesh(q.vert_properties[:,:3].copy(),q.tri_verts.copy(),process=False)
 assert m.is_volume and m.body_count==1
 return m
def extrude(poly,x,thick):
 h=sh.orient_polygons(poly)
 u=md.CrossSection([np.array(h.exterior.coords[:-1])]).extrude(thick)
 return u.transform(np.array([[0.,0,1.,x],[1.,0,0,0],[0,1.,0,0]]))
def make():
 body=solid(plate['B3_out_pad_v'],plate['B3_out_pad_f'])
 cut=md.Manifold.cube([1.,10.,10.]).translate([48.658,-1,-1])
 f=design('twin',.027,.190)[1];out={};meta=[];rows=[];masks={}
 ref=json.loads((A/'dynamic/busCu.json').read_text())
 for i,n in enumerate(names):
  k='B3_out_pad_'+n
  old=solid(d[k+'_v'],d[k+'_f'])
  if i<8:
   feet=list(f[i].geoms)
   hats=[extrude(z,48.658,.012)for z in feet]
   base=old-cut
   new=base+hats[0]+hats[1]
   t=asmesh(new)
   out[k+'_v']=np.array(t.vertices);out[k+'_f']=np.array(t.faces)
   meta.append(next(z for z in ref if z[0]==k))
   actual=face(t.triangles)
   assert abs(actual.area-f[i].area)<1e-8
   neck=[p.intersection(F[i]).area for p in feet]
   assert min(neck)>.001
   assert abs((new-body).volume())<1e-8
   assert max(abs((u-body).volume())for u in hats)<1e-9
   # Candidate area left insulating by removing the top 12 um of the prior post around the new lands
   mask=(old^cut)-new
   for j,u in enumerate(mask.decompose()):
    if u.volume()<1e-12:continue
    t0=asmesh(u);masks[k+'_'+str(j)+'_v']=np.asarray(t0.vertices);masks[k+'_'+str(j)+'_f']=np.asarray(t0.faces)
  else:new=old;neck=[F[i].area]
  rows.append(dict(net=n,V_before=old.volume(),V_after=new.volume(),connected=int(len(new.decompose())==1),nominal_face_mm2=f[i].area,smallest_foot_mm2=min(neck),off_carrier_mm3=(new-body).volume(),outline_gap=carrier.exterior.distance(f[i])))
 np.savez_compressed(D/'tip10.npz',**out)
 (D/'tip10.json').write_text(json.dumps(meta,indent=1))
 np.savez_compressed(D/'fill10.npz',**masks)
 save('neck',rows)
 print(len(meta),sum(r['V_after']-r['V_before']for r in rows),min(r['smallest_foot_mm2']for r in rows))
if __name__=='__main__':make()
