"""Thin-slice quadrature including the 0.000250 mm axial registration offset."""
import sys,csv
sys.dont_write_bytecode=True
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import numpy as np
from alignment import loadstep

import shapely as sh
from shapely.affinity import rotate
def sections(k):
 v,f=loadstep(k)
 a=v[f].copy()
 # Sort each triangle low, mid, high; linearly intersect the two edges at constant y.
 b=np.take_along_axis(a,np.argsort(a[:,:,1],axis=1)[:,:,None],axis=1)
 def calc(y):
  t=b[(b[:,0,1]<y)&(b[:,2,1]>=y)]
  def hit(a,b):
   s=(y-a[:,1])/(b[:,1]-a[:,1])
   return (a+s[:,None]*(b-a))[:,[0,2]]
  first=hit(t[:,0],t[:,2])
  second=hit(np.where((t[:,1,1]<y)[:,None],t[:,1],t[:,0]),np.where((t[:,1,1]<y)[:,None],t[:,2],t[:,1]))
  lines=sh.linestrings(np.stack([first,second],axis=1).round(7))
  pol=list(sh.polygonize(sh.get_parts(sh.node(sh.multilinestrings(lines)))).geoms)
  return sh.symmetric_difference_all([sh.Polygon(p.exterior)for p in pol]) if pol else sh.Polygon()
 return calc

def quadrature(A,B,p,angles,limits,orders):
 a=sections(A);b=sections(B);rows=[]
 for n in orders:
  u,w=np.polynomial.legendre.leggauss(n)
  mat=np.zeros((len(angles),len(limits)-1))
  for i,(a0,b0) in enumerate(zip(limits,limits[1:])):
   for y,weight in zip((a0+b0)/2+u*(b0-a0)/2,w*(b0-a0)/2):
    fixed=a(y);dynamic=b(y)
    for j,d in enumerate(angles):
     mat[j,i]+=fixed.intersection(rotate(dynamic,-d,origin=p)).area*weight
  for j,d in enumerate(angles):
   seam=sum(mat[j,i]for i,l in enumerate(limits[:-1])if A==5 and abs(l-5.999750015105)<1e-9)
   total=float(mat[j].sum())
   rows.append(dict(fixed=A,moved=B,order=n,planes=(len(limits)-1)*n,deg=d,seat=seam,offseat=total-seam,total=total))
   print(n,A,d,round(seam,7),round(total-seam,7),round(total,7),flush=True)
 return rows
def midplane():
 y=(5.999750015105+6.)/2
 a=sections(5)(y);b=sections(22)(y)
 with open(P/'midplane.csv','w',newline='')as out:
  w=csv.writer(out);w.writerow(['deg','mm2'])
  for d in range(-60,91):w.writerow([d,a.intersection(rotate(b,-d,origin=(67.1,0))).area])
if __name__=='__main__':
 root=bool(len(sys.argv)>1)
 if not root:
  midplane()
  rows=quadrature(5,22,(67.1,0.),[-60,-36,-35,-34,0,78,79,80,89,90],
   [-8,-6.000249984895,-6,-4,-3.3,-1.,0.,1.,3.3,4.,5.1,5.19975003,5.5,5.8,5.999750015105,6.,7.999750015105],[8,16,32])
 else:
  rows=quadrature(0,6,(-14.5,-1.2),[-60,-58,-57,0,78,79,90],[-8.2,-8.,-7.,-6.,-5.2,-3.5,-1.,0.,1.,3.5,6.8,7.5,8.,8.2],[8,16])
 with open(P/('mcp.csv' if root else 'dip.csv'),'w',newline='')as o:
  f=csv.DictWriter(o,fieldnames=rows[0]);f.writeheader();f.writerows(rows)
