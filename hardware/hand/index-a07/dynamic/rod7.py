import numpy as np
from scipy.linalg import solve_banded
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent.parent/'A05/flex'))
import spring
from spring import angles,wind
def rot(q):
 return Rotation.from_euler('z',q,degrees=True).as_matrix()[:2,:2]
def tangent(p):
 a=np.diff(p,axis=0)
 return np.unwrap(np.arctan2(a[:,1],a[:,0]))
def prepare(k,par,N,coef):
 q0=np.mean(angles[k]);p,L,_=wind(k,q0,par=par,n=N*4)
 ds=L/N
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 th=np.interp(np.linspace(0,L,N+1),.5*(s[1:]+s[:-1]),tangent(p))
 th[0]=-np.pi*.5
 th[-1]=th[0]+par[2]*np.pi+np.radians(q0 if k==3 else -q0)
 return th,ds,np.diff(th)*coef
def solve(k,q,par,prep):
 th,ds,w=prep
 N=len(w)
 q1=q if k==3 else -q
 target=rot(q1)@[par[1],0]-[-par[0],0]
 th=th+np.linspace(0,th[0]+par[2]*np.pi+np.radians(q1)-th[-1],N+1)
 jac=np.ones((3,N-1))*-1
 la=np.zeros(2)
 for i in range(25):
  c=np.column_stack((np.cos(th),np.sin(th)))
  err=np.sum((c[1:]+c[:-1])*.5*ds,axis=0)-target
  J=ds*np.column_stack((-c[1:-1,1],c[1:-1,0]))
  r=J@la-np.diff(np.diff(th)-w)
  if np.linalg.norm(r)<1e-10 and np.linalg.norm(err)<1e-9:break
  jac[1]=2.-ds*(c[1:-1]@la)
  step=solve_banded((1,1),jac,np.column_stack([r,J]))
  dL=np.linalg.solve(J.T@step[:,1:],err-J.T@step[:,0])
  th[1:-1]-=step[:,0]+step[:,1:]@dL
  la+=dL
 else:raise ValueError('no convergence')
 p=np.vstack((np.zeros(2),np.cumsum((c[1:]+c[:-1])*.5*ds,axis=0)))-[par[0],0]
 return p,th,np.diff(th)/ds
def check(k,q,par,p,ds,K,T=.075):
 # contacts with inner / outer walls, turns, grip
 r=np.linalg.norm(p,axis=1)
 ii,jj=cKDTree(p).query_pairs(1.,output_type='ndarray').T
 u=abs(ii-jj)*ds>5
 mind=np.linalg.norm(p[ii[u]]-p[jj[u]],axis=1).min(initial=1.)-T
 nn=int(np.ceil(.25/ds))
 a=p[nn:]
 b=p[:-nn]@rot(q if k==3 else -q)
 def bd(pt,x0,x1):return np.linalg.norm(np.maximum(0,np.maximum([x0,0]-pt,pt-[x1,.74])),axis=1).min()-.5*T
 grip=min(bd(a,-par[0]-.13,-par[0]+.26),bd(b,par[1]-.13,par[1]+.29))
 return [1/np.max(abs(K)),mind,grip,r.min()-.5*T-2.48,5.99-r.max()-.5*T]
if __name__=='__main__':
 for k,(lo,hi) in angles.items():
  for n in [3,5,7]:
   for co in [0,1,1.2,1.5]:
    par=[2.80,5.50,n,.14]
    prep=prepare(k,par,600,co)
    scans=[];K=[]
    for q in np.linspace(lo,hi,9):
     try:p,t,c=solve(k,q,par,prep)
     except:break
     scans.append(check(k,q,par,p,prep[1],c));K.append(c)
    print(k,n,co,len(K),np.round(np.min(scans,axis=0),3)if K else None,round(np.max(np.ptp(K,axis=0))*2.4,3)if K else None)
