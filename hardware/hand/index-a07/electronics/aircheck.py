from t2mag import *
def exact(at):
 p=np.arange(720)*(2*math.pi/720)
 normal=np.stack([np.cos(p),np.sin(p),np.zeros_like(p)],axis=1)
 z,w=np.polynomial.legendre.leggauss(32)
 H=np.zeros((3,2))
 for R,d in [(1.83,1),(.96,-1)]:
  for zz,weight in zip(z,w):
   r=at-normal*R-[0,0,-1.93+.22*zz]
   H+=d*R*.22*weight*1250/(2*len(p))*((r/np.linalg.norm(r,axis=1)[:,None]**3).T@normal[:,:2])
 return -H
import math
def check():
 solve,field=solver()
 pts=[[.338+.1,1.742,-.99],[.338,1.841,-.99],[.338,1.742,-.99]]
 J=np.array([exact(P)[i]for i,P in enumerate(pts)])
 refs=[]
 for h in [.045,.025,.0175]:
  r,z,w=solve(h=h,ring=1,pm_mu=1,shaft=1,bearing=1)
  m=RectBivariateSpline(r,z,w)
  g=matrix(m,1,1,1,1,0,0,0)
  print(h,'max mT diff',np.max(abs(g-J)),g,J)
  for i in range(3):
   for j in range(2):refs.append([h,i,j,g[i,j],J[i,j],g[i,j]-J[i,j]])
 with open('aircheck.csv','w',newline='')as f:csv.writer(f).writerows([['h','axis','source','FE','surface','diff']]+refs)
 assert np.max(abs(g-J))<.1
if __name__=='__main__':check()
