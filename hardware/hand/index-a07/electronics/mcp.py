from endpoints import *
import manifold3d as md,trimesh as tm
def rect(x0,x1,y0,y1,z0,z1):
 return md.Manifold.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def box(c,d):return md.Manifold.cube(d,center=True).translate(c)
def disk(a,b,r,h=0):
 o=md.Manifold.cylinder(b-a,r,circular_segments=120)
 if h:o-=md.Manifold.cylinder(b-a+.04,h,circular_segments=120).translate((0,0,-.02))
 return o.rotate((-90,0,0)).translate((-14.5,a,-1.2))
def head():
 parts={}
 def add(tag,kind,g,s):
  assert s.volume()>1e-7 and s.status()==md.Error.NoError,tag
  parts[tag]=(kind,g,'fixed' if not g or tag.endswith('_C1') else 'joint',s)
 for tag,m in specs().items():
  q=m['parts']['C1']
  add(tag+'_C1','cap',m['group'],box(q['center'],q['dims']))
 q=specs()['T2']['parts']['U1']
 add('T2_head','sensor',0,box(q['center'],q['dims']))
 add('T2_pcb','pcb',0,disk(-.74,-.42,2.30,1.22))
 add('T2_seat','film',0,disk(-.42,-.36,2.19,1.51))
 seat=disk(-.36,.12,2.42,1.36)
 beam=rect(-19.72,-16.42,-.36,.12,-2.03,-.37)
 leg=rect(-19.72,-19.10,-2.99,.12,-2.03,-.37)
 add('T2_frame','frame',0,seat+beam+leg)
 add('T2_foot','film',0,rect(-19.72,-19.10,-3.05,-2.99,-2.03,-.37))
 add('T2_mag','mag',1,disk(-2.15,-1.71,1.83,.96))
 add('T2_bond','film',1,disk(-2.20,-2.15,1.33,.99))
 return parts
def main():
 d={};meta=[]
 for n,(k,g,m,s) in head().items():
  a=s.to_mesh64()
  d[n+'_v']=a.vert_properties[:,:3];d[n+'_f']=a.tri_verts
  meta.append([n,k,g,m])
  o=tm.Trimesh(d[n+'_v'],d[n+'_f'],process=False)
  print(n,round(o.volume,5),o.is_volume,len(o.split(only_watertight=False)))
 np.savez(D/'mcp.npz',**d);(D/'mcp.json').write_text(json.dumps(meta,indent=1))
if __name__=='__main__':main()
