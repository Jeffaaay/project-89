"""Open-top external transfer nest, keyed to the free negative-Y journals."""
from feed9 import *
def block(x0,x1,y0,y1,z0,z1):
 return md.Manifold.cube((x1-x0,y1-y0,z1-z0)).translate([x0,y0,z0])
def cup(x):
 def rod(yl,yr,r1,r2):return md.Manifold.cylinder(yr-yl,r1,r2,circular_segments=192).rotate([-90,0,0]).translate([x,yl,0])
 return rod(-8.8,-7.46,1.65,1.65)-rod(-7.8,-7.61,.95,.95)-rod(-7.61,-7.45,.95,1.19)
def build(start_x=54):
 left=block(29,79,-14,-11.5,-5,5)+block(35.1,40.1,-11.6,-8.1,-2.2,2.2)+cup(37.6)
 for a,b in [(start_x-1.5,start_x),(72.25,73.75)]:left+=block(a,b,-11.6,-8.55,-4,4)
 for a,b in [(-4.95,-4.012),(4.012,4.95)]:left+=block(52.5,72.6,-11.6,-10.0,a,b)
 slide=block(start_x,72.1,-11.5,-8.55,-4,4)+cup(67.1)
 slide+=block(57,62,-9.8,-8.6,3.9,10)
 relief=md.Manifold.cylinder(5,6.36,circular_segments=256).rotate([0,90,0]).translate([53,0,0])
 for a,b in [(-4.8,-3.0),(3.0,4.8)]:slide+=block(54.5,55.8,-8.6,-3.9,a,b)-relief
 labels={'jig_base':left,'jig_slide':slide}
 out={};meta=[]
 for n,part in labels.items():
  put(n,part);m=s.mesh(n)
  out[n+'_v']=m.vertices;out[n+'_f']=m.faces
  meta.append([n,'bench',0,'external',1,m.volume])
 if start_x==54:np.savez_compressed(E/'tool9.npz',**out);(E/'tool9.json').write_text(json.dumps(meta,indent=2))
 return list(labels)
def jig():
 reg();base,slide=build(53 if "--rejected" in sys.argv else 54);gr=q[197]['fixed']
 rows=[];hits=[]
 def run(n,moving,fixed,offset,h):
  if not moving or not fixed:return
  d=dict(id=n,label='bench',moving=moving,fixed=fixed,start=offset,path='slide')
  result,near,N=s.oldtest(d,h,False)
  errors=[a for a in result if a[-1]in ('blocked','unresolved')]
  if errors:print('blocked',n,errors[:8],flush=True)
  hits.extend(dict(id=n,moving=a[1],fixed=a[2],N=a[3],max_mm3=a[6],flag=a[-1])for a in result)
  rows.append(dict(id=n,moving=len(moving),fixed=len(fixed),positions=N,pairs=near,touches=len(result),fail=len(errors)))
 run('4cup',[base],q[197]['moving'],[0,-10,0],.025)
 run('5cup',[slide],gr,[0,-10,0],.025)
 def off(n):
  if n not in gr+[slide]:return n
  k='pre@'+n
  if k not in s.M:s.M[k]=s.mesh(n).copy().apply_translation([.15,0,0])
  return k
 for i in (197,198,199,207,208,226,226.5):
  d=q[i];m=d['moving'];f=d['fixed']
  mu,fu=[t for t,n in [(base,arm),(slide,tail)] if n in m],[t for t,n in [(base,arm),(slide,tail)] if n in f]
  start=d['start']if i!=226.5 else [.15,0,0]
  for a,b in ((mu,f+fu),(m,fu)):
   if i!=226.5:a,b=list(map(off,a)),list(map(off,b))
   run(i,a,b,start,.005 if i==226.5 else .025)
 run('release',[base,slide],q[226]['moving']+q[226]['fixed'],[0,-10,0],.025)
 prefix='rejected_'if '--rejected' in sys.argv else ''
 save(prefix+'jig',rows)
 if hits:save(prefix+'jig_touch',hits)
 print('jig',len(rows),sum(r['pairs']for r in rows),sum(r['fail']for r in rows))
 print('saddle to barrel',s.gap(s.obj(slide),s.obj('L5_barrel0')))
if __name__=='__main__':jig()
