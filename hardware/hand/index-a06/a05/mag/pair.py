from pathlib import Path
import numpy as np, scipy.sparse as sp, csv, itertools
from scipy.sparse.linalg import spsolve
D=Path(__file__).resolve().parent

def field(z,R,t,Br=1.25):
    F=lambda v:v/np.hypot(v,R)
    return Br*250*(F(z+t)-F(z))
def solve(h=.055,R=1.34,t=.58,face=1.10,detector=.51,Br=1.25,shaft=1000,bearing=1000,pm_mu=1.05,screen=1000,rscr=4,th=.10,film=0,rad_s=.745,rad_b=2.53,z_b0=2.35,z_b1=3.79,detail=False,other=None,ring=None,single=False):
    grid=lambda a:np.unique(np.round(a,9))
    Rb,tb,fb,brb=(R,t,face,Br) if other is None else other
    r=grid(np.r_[np.arange(0,2.7,h),np.arange(2.7,5.,max(.06,h)),np.arange(5.,8.4,.14),np.geomspace(8.4,40,19),rad_s,rad_b,R,rscr,Rb,.94,.96,1.48,1.83,1.035,2.13,2.6])
    q=grid(np.r_[np.arange(0,2.6,h),np.arange(2.6,4.,max(h,.07)),np.arange(4.,8.4,.14),np.geomspace(8.4,40,19),th/2,np.arange(0,th/2,h/2),face,face+t,face+t+film,z_b0,z_b1,7.2,fb,fb+tb,fb+tb+film,1.13,1.53,1.58,2.02,3.78,5.32,*np.atleast_1d(detector)])
    z=np.r_[-q[:0:-1],q]
    nr,nz=len(r),len(z)
    rr,zz=np.meshgrid(r,z,indexing='ij')
    i=np.arange(nr*nz).reshape(rr.shape)[:-1,:-1].ravel()
    tri=np.concatenate([np.array([i,i+nz,i+nz+1]),np.array([i,i+nz+1,i+1])],axis=1).T
    Rn=rr.ravel()[tri];Zn=zz.ravel()[tri];re=Rn.mean(1);ze=Zn.mean(1);ae=abs(ze)
    pm1=(re<R)&(ze>face)&(ze<face+t)
    pm2=(re<Rb)&(-ze>fb)&(-ze<fb+tb)
    fe=(re<rad_s)&((ze>face+t+film)|(-ze>fb+tb+film))&(ae<7.2)
    brg=(re>rad_s)&(re<rad_b)&(ae>z_b0)&(ae<z_b1)
    plate=(re<rscr)&(ae<th/2)
    if single:
        fe&=ze>0; brg&=ze>0; pm2&=False; screen=1
    mu=np.ones(len(tri));mu[pm1|pm2]=pm_mu;mu[fe]=shaft;mu[brg]=bearing;mu[plate]=screen
    if ring is not None:
        pm1=(re>.96)&(re<1.83)&(ze>1.58)&(ze<2.02);pm2=pm1&False
        mu[:]=1;mu[pm1]=pm_mu
        mu[(re<.94)&(ae<7.8)]=shaft
        mu[(re>=.94)&(re<1.48)&(ae<1.53)]=ring
        mu[(re>=1.48)&(re<2.6)&(ae<1.13)]=ring
        mu[(re>1.035)&(re<2.13)&(ae>3.78)&(ae<5.32)]=bearing
    ar=np.ptp(Rn,axis=1)*np.ptp(Zn,axis=1)*.5
    gr=(np.roll(Zn,-1,axis=1)-np.roll(Zn,1,axis=1))/(2*ar[:,None])
    gz=(np.roll(Rn,1,axis=1)-np.roll(Rn,-1,axis=1))/(2*ar[:,None])
    stiff=(ar*mu*re)[:,None,None]*(gr[:,:,None]*gr[:,None,:]+gz[:,:,None]*gz[:,None,:])
    for k in range(3):
        w=np.full(3,1/6);w[k]=2/3
        stiff+=(ar*mu/(3*(Rn@w)))[:,None,None]*(w[:,None]*w[None,:])
    def excitation(mag,B):
        return np.bincount(tri.ravel(),((ar*B*mag)[:,None]*(gr*re[:,None]+1/3)).ravel(),minlength=nr*nz)
    load=np.stack([excitation(pm1,Br),excitation(pm2,brb)],axis=-1)
    K=sp.coo_matrix((stiff.ravel(),(np.repeat(tri,3,1).ravel(),np.tile(tri,(1,3)).ravel())),shape=(nr*nz,)*2).tocsr()
    free=np.arange(nr*nz).reshape(rr.shape)[1:-1,1:-1].ravel()
    x=np.zeros_like(load);x[free]=spsolve(K[free,:][:,free],load[free])
    u=x[:,0].reshape(rr.shape);u2=x[:,1].reshape(rr.shape)
    mNm=2.5*(x[:,0] @ load[:,1])
    f=1e3*u[1,:]/r[1];f2=1e3*u2[1,:]/r[1]
    if ring is not None:return r,z,u
    def peak(u):
        v=u.ravel()[tri[plate]]
        bx=(v*gr[plate]).sum(1);bz=(v*gz[plate]).sum(1)
        return screen*max(np.hypot(bx,bz).max(),(abs(v).mean(1)/re[plate]).max())
    poly=max(peak(u+u2),peak(u-u2))
    if detail:return r,z,u,u2,poly,mNm
    return np.interp(detector,z,f),np.interp(detector,z,f2),poly
def evaluate(kw):
    a,b,s=solve(**kw)
    return [a,b,abs(a)-abs(b),abs(a)+abs(b),np.degrees(np.arcsin(np.clip(abs(b/a),0,1))),s]
if __name__=='__main__':
    for k in [dict(pm_mu=1,shaft=1,bearing=1,screen=1),dict(screen=1),dict(),dict(shaft=1,bearing=1),dict(shaft=1),dict(R=1.),dict(R=.85),dict(R=1.,shaft=1),dict(R=1.,shaft=1,screen=300),dict(R=1.,shaft=1,screen=100),dict(R=1.,shaft=1,screen=5000)]:
        print(k,np.round(evaluate(k),3),flush=True)
