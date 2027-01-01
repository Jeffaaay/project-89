from pathlib import Path
import numpy as np,sys,os
from itertools import product
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'A08'/'ctrl'))
import cases, strike as s
os.chdir(D)
from scipy.optimize import brentq
def z(x,m,p,d):
 y=np.sin(m)*(.0521)+.0012*(1-np.cos(m))+np.sin(m+p)*.0295
 return y+x
def reach(a,p,d):
 y=np.sin(a)*.0521+.0012*(1-np.cos(a))+np.sin(a+p)*.0295
 x=-.0145+np.cos(a)*.0521+.0012*np.sin(a)+np.cos(a+p)*.0295
 r=a+p+d;v=s.geom.vertices
 yy=-np.cos(r)*v[:,1]-np.sin(r)*v[:,2]
 xx=-np.cos(r)*v[:,2]+np.sin(r)*v[:,1]
 j=yy.argmax()
 return (y+yy[j],x+xx[j],np.cos(a+p)*.0295+xx[j],xx[j])
for p,d in product([1.,1.25,1.5,1.65,1.8,1.9,2.],[-.55,-.3,0.,.3]):
 out=[]
 for Y in [.00894,.01894]:
  try:
   a=brentq(lambda a:reach(a,p,d)[0]-Y,-1.04,.18)
   _,x,L,L2=reach(a,p,d)
   out.append([round(v,2)for v in [a*57.3,x*1.e3,L*1.e3,L2*1e3,.0187/L]])
  except:out.append([])
 print(p,d,*out)
