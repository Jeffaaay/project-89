import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree
pi=np.pi
angles={2:(-60,90),3:(-40,40),4:(-60,120)}
def params(k):
 return (2.80,5.50,(5 if k!=3 else 3),.14)
def wind(k,q,par=None,n=540):
 a,b,turn,h=par or params(k)
 t=np.linspace(0,1,n+1)
 s=np.clip(t,h,1-h);m=(s-.5*h+.5/h*np.sign(t-s)*(2*h*abs(t-s)-abs(t-s)**2))/(1-h)
 def curve(q,u):
  phi=turn*pi+np.radians(q if k==3 else -q)
  p=pi+t*phi
  rr=a+(b-a)*m/(m+np.exp(u)*(1-m))
  return np.array([np.cos(p)*rr,np.sin(p)*rr]).T
 def length(q,u):return np.linalg.norm(np.diff(curve(q,u),axis=0),axis=1).sum()
 q0=np.mean(angles[k]);L=length(q0,0)
 U=brentq(lambda u:length(q,u)-L,-8,8)
 return curve(q,U),L,U
def measure(p):
 a,b=np.diff(p,axis=0)[:-1],np.diff(p,axis=0)[1:]
 k=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)*np.linalg.norm(a+b,axis=1)*.5 / np.maximum(abs(a[:,0]*b[:,1]-b[:,0]*a[:,1]),1.e-13)
 ds=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 i,j=cKDTree(p).query_pairs(2.,output_type='ndarray').T
 u=abs(ds[i]-ds[j])>5
 dist=np.linalg.norm(p[i[u]]-p[j[u]],axis=1)
 return k.min(),np.min(dist,initial=2.)
if __name__=='__main__':
 for k in [2,3,4]:
  for n in (3,5,7):
   for h in [.08,.14,.23]:
    a,b,_,_=params(k)
    try:
     T=[wind(k,q,(a,b,n,h))for q in np.arange(angles[k][0],angles[k][1]+1,10)]
     R=np.min([measure(p)for p,*_ in T],axis=0)
     print(k,n,h,round(T[0][1],3),np.round(R,3),round(max(abs(t[2]) for t in T),2))
    except ValueError:print(k,n,h,'impossible')
