"""Rigid registration of frame from two coaxial R7 hand axes. No scale fit."""
from pathlib import Path
import numpy as np, csv
D=Path(__file__).resolve().parent
a=np.loadtxt(D/'cyl.csv',delimiter=',',skiprows=1)
def pick(num,r,i=0):
 rows=a[(a[:,0]==num)&(np.abs(a[:,1]-r)<.00001)]
 return rows[np.argsort(-rows[:,2])][i]
def basis():
 row=pick(4,7.5);x=-row[-3:]
 v=pick(4,7.,2);y=v[-3:]
 P=v[3:6]-row[3:6]
 c=row[3:6]+(P@x)*x
 z=np.cross(x,y);R=np.stack([x,y,z])
 assert np.max(abs(np.eye(3)-R@R.T))<1e-9
 return R,c-37.6*x
mat,org=basis()
def local(x):return (x-org)@mat.T
def loadstep(k):
 v=np.load(D/(str(k)+'.npz'))
 return local(v['v']),v['f']
IDs=(0,6,4,5,22,23)
if __name__=='__main__':
 print(mat,org)
 for j,k in enumerate(IDs):
  vv,_=loadstep(k);print(k,'bbox',np.r_[vv.min(0),vv.max(0)].round(4))
  if k==0:continue
  for v in a[(a[:,0]==k)&(a[:,1]>6.999)&(a[:,1]<8.001)&(a[:,2]>17)][:3]:
   print(k,round(v[1],4),local(v[3:6]).round(4),(mat@v[-3:]).round(3))
