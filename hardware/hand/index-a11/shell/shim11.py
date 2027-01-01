"""Diagnostic cuts only. Never included in assembly. Reference palm remains a solid envelope."""
from face import *
def experiment(name):
 m=name=='mcp';x,z,y,r=(-14.5,-1.2,-5.2,7.20) if m else (67.1,0,6.,7.)
 a,b=(pair('root1'),H('ref0')) if m else (pair('piece3'),pair('piece4'))
 def band(y):return md.Manifold.cube((64.,.002,32)).translate((x-32,y-.001,z-16))
 seam=band(y)+(band(6.8) if m else md.Manifold())
 def cylinder(g):
  h=g+(.00003 if m else .000251)
  return cut(x,y-h,z,r,h+1.e-6)
 stock=a^b^cylinder(0);mach=a^cylinder(.04)
 po=[x,0,z]
 tr=np.degrees(np.loadtxt(D.parent/'control/poses.csv',skiprows=1,delimiter=',')[:,3 if m else 6])
 v=[]
 for i,q in enumerate(np.r_[tr,np.arange(-60,91)]):
  w=a^rot(b,(-1 if m else 1)*q,po)
  assert w.status()==md.Error.NoError
  v.append([i,q,w.volume(),(w-seam).volume(),(w-stock).volume(),(w-mach).volume(),stock.volume(),mach.volume(),(mach-b).volume()])
 save(name,'i qdeg initial outside_seam only_common pocket40 common_cut pocket_cut outside_mate',v)
 for data in (v[:223],v[223:]):
  x=np.array(data)
  print(name,len(x),x[:,2:].max(0),np.sum(x[:,2:]>1.e-7,0),x[x[:,3]<=1e-7,1].min(),x[x[:,3]<=1e-7,1].max(),flush=True)
if __name__=='__main__':experiment(sys.argv[1])
