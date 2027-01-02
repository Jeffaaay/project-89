"""Fixed-wrist trials against 3N. No actuator commands are exported."""
import press as a, numpy as np,csv
from scipy.interpolate import CubicSpline
from multiprocessing import Pool
P=a.P
def trial(job):
 name,mu,variant=job
 if name=='A11':
  z=a.run(name,0.,mu,F=variant)
  if variant==.8:
   u=z[120000:,1].reshape(5,-1)
   assert np.all(abs(u.max(1)-[10.01453,10.016,10.018,10.019,10.015])<.01)
 else:
  m=a.copy.copy(a.r.sm.k.c.model(1.,60,2.5e-6,3.,1))
  tab=np.loadtxt(P/(name+'.csv'),delimiter=',',skiprows=1)
  m.body_pos[10]=[0,-(tab[0,2]+3.8)*.001,-np.mean(tab[:,1])*.001]
  if mu is not None:m.geom_condim[:]=3;m.geom_friction[:,0]=mu
  d=a.s.mj.MjData(m);a.s.mj.mj_forward(m,d)
  rate=a.s.ratio*a.s.kt*.65;emf=a.s.ratio*a.s.kE;res=a.r.sm.k.c.rs(60)
  t=np.arange(-300,625)*.001
  pre=a.smooth((t+.300)/.25)[:,None]
  down=a.smooth(t/.18)
  if variant=='fast':
   u=(np.maximum(0,t)*1000%125)*.001
   down=a.smooth(u/.052)-a.smooth((u-.070)/.049)
  h=-2.+12.38*down
  q=CubicSpline(tab[:,0],np.deg2rad(tab[:,3:7]),axis=0)(h)
  feed=np.array([np.interp(h,tab[:,0],tab[:,i]) for i in (17,17,18,19)]).T
  feed[:,1]=0
  ff=feed*a.smooth((h+.22)/.5)[:,None]
  lash=np.array([.010,0,.02365,.02425])*np.tanh(feed*50)
  u=pre*(q+lash)
  v=np.gradient(u,.001,axis=0);acc=np.gradient(v,.001,axis=0)
  kp=np.tile([23.,6,12,12],(925,1))*.4
  kd=np.tile([.21,.039,.064,.06],(925,1))*np.sqrt(.4)
  ia=acc*np.array([.0009,.00015,.00021,.00014])
  p=np.r_[0.,np.column_stack((u,v,ff,kp,kd,ia)).ravel()];z=np.empty((370000,31))
  a.fn(m._address,d._address,*[arr.ctypes.data for arr in (res,rate,emf,p,z)],400,120000,50000,5,8.,np.deg2rad(-.16),1,1)
 u=z[120000:,1].reshape(5,50000)
 ok=(u.max(1)>=9.7)&(u.max(1)<=10.5)&((u>=9.7).sum(1)>=2000)&(u[:,47000:].max(1)<=.5)&(z[120000:,16].reshape(5,-1).max(1)<1e-5)
 return [*job,z[:,1].max(),z[:,16].max(),z[-100000:,18].mean(),z[-100000:,1].min(),z[:,18].max(),int(sum(ok)) if variant!='hold' else '',z[-1,19],z[-1,20]]
if __name__=='__main__':
 cases=[('A11',None,.8),('A11',None,3.)]+[(n,mu,v)for n in ['both','vertical']for mu in [None,.3]for v in ['hold','fast']]
 with Pool(5,initializer=a.init)as pool,(P/'fixed.csv').open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow('pose mu mode_or_A11_load_N depthmax_mm shellpeak_N last250_N last250_min_mm peak_N strikes_of5 fault valid'.split())
  for row in pool.imap(trial,cases):print(row);w.writerow(row)
