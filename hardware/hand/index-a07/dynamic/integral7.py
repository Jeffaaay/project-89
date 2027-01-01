from net7 import *
import manifold3d as md
def combine7(meshes):
 def solidrounded(t):
  v=np.ascontiguousarray(t.vertices,dtype='float64').round(9)
  return md.Manifold(md.Mesh64(v,np.ascontiguousarray(t.faces,dtype='uint64')))
 solid0=md.Manifold.batch_boolean([solidrounded(m)for m in meshes],md.OpType.Add)
 u=solid0.to_mesh64()
 return tm.Trimesh(u.vert_properties[:,:3].copy(),u.tri_verts.copy(),process=False)
def go():
 cu={**load('busCu'),**load('tailCu'),**load('copper')}
 groups={};out={};catalog=[];rows=[]
 for tag,m in cu.items():
  section,net=tag.rsplit('_',1)
  h=section.split('_')[0]
  family=h if h[0]=='X' else 'distal' if h in ['B3','F4']or section.startswith('B2_out')else'proximal'
  key=f'{family}_{net}'
  groups.setdefault(key,[]).append(m)
  rows.append([key,tag])
 for key,items in groups.items():
  body=combine7(items)
  ok=body.is_volume and body.body_count==1
  if not ok:print(key,len(items),body.is_volume,body.body_count,flush=True)
  catalog.append([key,len(items),body.body_count,int(body.is_volume),body.volume,body.volume*.00896])
  out[key]=(0,'cuP'if key.split('_')[-1][0]in'UVW' else 'cuS',body)
 print('sum',len(catalog),sum(r[2]==1 and r[3]for r in catalog),sum(r[5] for r in catalog),flush=True)
 table('unionparts.csv','conductor part',rows);table('union7.csv','conductor n_parts bodies valid mm3 copper_g',catalog)
 write7('continuous',out)
if __name__=='__main__':go()
