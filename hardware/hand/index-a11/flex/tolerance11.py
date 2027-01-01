"""Robustness probes; not lifetime or adhesive allowables."""
from flex11 import *
import itertools
from scipy.linalg import solve_banded
def perturbed(k,q,N,beta,da,db,sa,sb,dy):
 # Generalised A07 end constraints with independent slope errors in radians.
 t,ds,w=j.prep(k,N,beta)
 s=1 if k==3 else -1
 angle=np.radians(s*q)
 th0=-np.pi/2+da
 theta=j.parameter(k)[2]*np.pi+angle+db-da
 length=N*ds+dy*(angle-np.radians(s*np.mean(j.angles[k]))+db-da)
 wn=w+.053*ds;ds=length/N
 v=j.rot(s*q)
 target=v@[5.5,sb]-[-2.8,sa]
 t=t+np.linspace(da,th0+theta-t[-1],N+1)
 lam=np.zeros(2)
 jac=-np.ones((3,N-1))
 for it in range(30):
  c=np.column_stack([np.cos(t),np.sin(t)])
  err=(c[:-1]+c[1:]).sum(0)*(.5*ds)-target
  J=ds*np.column_stack([-c[1:-1,1],c[1:-1,0]])
  r=J@lam-np.diff(np.diff(t)-wn)
  if np.linalg.norm(r)<1e-10 and np.linalg.norm(err)<1e-9:break
  jac[1]=2-ds*(c[1:-1]@lam)
  B=solve_banded((1,1),jac,np.column_stack([r,J]))
  vlam=np.linalg.solve(J.T@B[:,1:],err-J.T@B[:,0])
  t[1:-1]-=B[:,0]+B[:,1:]@vlam
  lam+=vlam
 else:raise RuntimeError('no convergence')
 p=np.vstack((np.zeros(2),np.cumsum((c[1:]+c[:-1])*.5*ds,axis=0)))+[-2.8,sa]
 K=np.diff(t)/ds
 vals=h.exact(k,q,p,ds,K)
 eig=eigvalsh_tridiagonal(2-ds*(c[1:-1]@lam),-np.ones(N-2),select='i',select_range=(0,0))[0]
 good=np.all(np.array(vals[:5])>=[2.5,.15,.10,0.,0.])and vals[-1] and eig>0
 return dict(k=k,q=q,beta=beta,da_deg=np.degrees(da),db_deg=np.degrees(db),sa_mm=sa,sb_mm=sb,deltaL=length-j.prep(k,N)[1]*N,Rmin=vals[0],turn=vals[1],grip=vals[2],inner=vals[3],outer=vals[4],ok=int(good))
def run():
 rows=[];bounds=[];grip=[];thin=[]
 for k,(lo,hi) in j.angles.items():
  g=max(float(r['shear_MPa'])for r in read(D/'grip.csv')if int(r['k'])==k)
  for G in [1,10,20,50,100,200]:
   dx=.015*g/G
   grip.append(dict(k=k,G_MPa=G,tau_MPa=g,slip_um=1000*dx,tilt_deg=np.degrees(2*dx/.075),friction_per_face_mu02_N=.588*g/.20))
  I,y=h.stiffness(k)
  for desc,slope,translation,betas,yg in [('center',0,0,[.79],y),('stiff',.5,.001,[.79],y),('soft',2,.002,[.79],y),('verysoft',5,.005,[.79],y),('profile',0,0,[.76,.77,.78,.80,.81,.82,.83],y),('combined',.5,.001,[.78,.80],y)]:
   result=[]
   qs=[lo,(lo+hi)*.5,hi]
   for beta,q in itertools.product(betas,qs):
    turns=np.radians(slope)
    zs=[-translation,translation] if translation else [0]
    ts=[-turns,turns] if turns else [0]
    for da,db,aa,bb in itertools.product(ts,ts,zs,zs):
     result.append(dict(case=desc,**perturbed(k,q,720,beta,da,db,aa,bb,yg)))
   rows.extend(result)
   out=dict(k=k,case=desc,n=len(result),passed=sum(r['ok']for r in result),min_gap=min(r['turn']for r in result),min_R=min(r['Rmin']for r in result),min_outer=min(r['outer']for r in result),max_dL=max(abs(r['deltaL'])for r in result))
   print(out,flush=True);bounds.append(out)
  base=next(r for r in read(D/'summary.csv')if r['k']==str(k)and r['N']=='720')
  for t in [.018,.012]:
   a,b=(1.05,.88) if k==4 else (.90,.85)
   z=.006+t/2
   E=107000.
   EA=E*t*(a+b)+1.5*.075*3000
   zn=E*t*z*(a-b)/EA
   bend=E*(a+b)*t*(t**2/12+z**2)+1.5*.075**3/12*3000-EA*zn**2
   thin.append(dict(k=k,t=t,EI=bend,neutral_um=zn*1000,torque_mNm=float(base['tau_mNm'])*bend/I,full_pct=100*(z+t/2+abs(zn))*float(base['max_dK'])))
 save('sensitivity',rows);save('bounds',bounds);save('slip',grip);save('thinner',thin)
if __name__=='__main__':run()
