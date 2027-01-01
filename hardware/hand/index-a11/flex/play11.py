"""A11 C11 display frames only, quasi-static postprocessing. No fatigue extrapolation."""
from flex11 import *
t=np.loadtxt(Path(__file__).resolve().parents[1]/'control/poses.csv',delimiter=',',skiprows=1)
results=[]
for k in j.angles:
 I,y=h.stiffness(k)
 t0,ds,w=j.prep(k,720)
 q=np.rad2deg(t[:,1+k]);K=np.array([j.solved(k,qq)[2]for qq in q])
 ref=w/ds+.053
 tau=[]
 for qq in q:
  km,kp=(j.solved(k,qq+s*.01)[2] for s in [-1,1])
  tau.append(.5*I*ds*(((kp-ref)**2-(km-ref)**2).sum())/np.radians(.02))
 tau=np.asarray(tau)
 for mode,sel in [('setup+play',t[:,0]>=t[0,0]),('play',t[:,0]>=0)]:
  results.append(dict(k=k,mode=mode,n=sel.sum(),qmin=q[sel].min(),qmax=q[sel].max(),copper_range_pct=100*(.024+abs(y))*np.ptp(K[sel],axis=0).max(),peak_mNm=np.max(abs(tau[sel]))))
save('actual',results)
