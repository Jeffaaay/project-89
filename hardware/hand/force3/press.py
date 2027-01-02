from pathlib import Path
import os,sys,ctypes as ct,copy,csv
from multiprocessing import Pool
from itertools import product
import numpy as np

P=Path(__file__).resolve().parent;W=P.parent
sys.path.insert(0,str(W/'A11/control'))
import rigid as r
def init():
 global fn,s
 r.init();s=r.sm.s
 fn=ct.CDLL(str(P/'combined.dll')).launch;fn.argtypes=r.real.argtypes;fn.restype=None
 old=s.model
 def base(*args):
  m,xml=old(*args)
  loc=xml.index('<geom name="face"')
  xml=xml[:loc]+'<joint name="stage" type="slide" axis="0 1 0" armature="1e6"/>'+xml[loc:]
  return m,xml
 s.model=base
 r.sm.k.c.model.cache_clear()
def smooth(x):
 t=np.clip(x,0,1)
 return t**3*(10-15*t+6*t**2)
def stage(length,sec,start=0):
 x=np.clip((np.arange(-120000,550000)*2.5e-6-start)/sec,0,1.)
 return length*.001*np.column_stack((smooth(x),30*x*x*(x-1)**2/sec,60*x*(1.-3.*x+2.*x*x)/sec**2))
def program(mode):
 if mode=='A11':return np.array([-1.])
 t=np.arange(-300,1375)*.001;pre=smooth((t+.300)/.25)[:,None]
 q=np.tile(np.deg2rad([73.,0.,10.,1.]),(1675,1))
 ff=np.zeros_like(q);gain=.46;a=pre*q
 v=np.gradient(a,.001,axis=0);acc=np.gradient(v,.001,axis=0)
 kp=np.tile([23.,6,12,12],(1675,1))*gain
 kd=np.tile([.21,.039,.064,.06],(1675,1))*np.sqrt(gain)
 ia=v*np.array([.0029,.014,.014,.014])+acc*np.array([.0009,.00015,.00021,.00014])
 path=stage(3.5,.14)+stage(9.42,.164,.13)
 if mode=='open':path=stage(3.5,.16)+stage(9.66,.217,.146)
 if mode=='replay':
  # Same motion as feedback run at nominal mu=0.3, eta=0.65, dz=0.
  # C records end-of-step position. Reconstruct the piecewise-constant acceleration.
  raw=np.load(P/'path.npy')
  n=400*594;end=400*1237
  pos,vel=path[n,:2]
  vel=0.;pos=.01292
  for k in range(n,end,400):
   ac=2e6*(raw[k+399]-pos-.001*vel)
   u=np.arange(400)*2.5e-6
   path[k:k+400]=np.column_stack((pos+vel*u+.5*ac*u*u,vel+ac*u,u*0+ac))
   vel+=.001*ac;pos=raw[k+399]
 code={'settle+':5.,'settle-':6.,'settle':7.,'sense':2.,'plus':3.,'minus':4.,'open':1.,'replay':1.}[mode]
 return np.r_[code,np.column_stack((a,v,ff,kp,kd,ia)).ravel(),path.ravel()]
def run(mode='sense',dz=0.,mu=.3,eta=.65,T=60,bias=-.16,delay=1,F=3.):
 code=None
 if isinstance(mode,tuple):
  code,gap=mode;mode='A11'if code==-2 else float(gap)
 m=copy.copy(r.sm.k.c.model(1.,60,2.5e-6,F,1))
 assert m.joint('stage').id==9 and m.nv==18 and m.geom_bodyid[6]==10
 if mode!='A11':m.body_pos[10]=[0,-(111.8+dz)*.001,-.020]
 if mu is not None:m.geom_condim[:]=3;m.geom_friction[:,0]=mu
 d=s.mj.MjData(m);s.mj.mj_forward(m,d)
 rate=s.ratio*s.kt*eta;emf=s.ratio*s.kE;res=r.sm.k.c.rs(T)
 cy=5 if mode=='A11'else 11
 p=program(mode if not isinstance(mode,float)else 'settle')
 if isinstance(mode,float):p[0]=8. if code is None else code;p=np.r_[p,mode*.5]
 if code==-2:p=np.array([-2.,gap*.5])
 z=np.empty((120000+50000*cy,31))
 fn(m._address,d._address,*[a.ctypes.data for a in (res,rate,emf,p,z)],400,120000,50000,cy,8.,np.deg2rad(bias),delay,1)
 assert np.isfinite(z).all()
 return z
def grid():
 for mode in ['open','sense','replay']:
  for height,mu,eta in product([-.1,0.,.1],[.15,.3,.7],[.65,.77]):
   yield (mode,height,mu,eta,60,-.16,1)
 for mu in [None,.02,.05,.08,.1,.12,.14]:
  yield ('sense',0.,mu,.65,60,-.16,1)
 for dz in [-.3,-.2,.2,.3,.5]:
  yield ('sense',dz,.3,.65,60,-.16,1)
 for dz in [-.1,.1]:
  yield ('sense',dz,.3,.60,20,.13,0)
def summarize(job):
 z=run(*job)
 mode,dz,mu,eta,T,bias,delay=job
 h=z[380000:480000]  # 0.65 to 0.90 s, 2.5 microseconds/step
 hold=h[:,18].reshape(25,4000).mean(1)
 lo=hold.min();hi=hold.max();peak=z[:,18].max()
 good=(lo>=3. and hi<=3.5 and h[:,1].min()>=9.7 and z[:,1].max()<=10.5 and
  z[:120000,1].max()<.5 and z[-12000:,1].max()<.5 and z[:,16].max()<.00001 and
  abs(z[:,7:11]).max()<=.2500001 and not z[:,19].max() and z[-1,20]==1675 and z[:,30].max()<1e-10)
 watts=np.mean(np.square(h[:,7:11])@r.sm.k.c.rs(T))
 if dz==0. and mu==.3 and eta==.65:
  np.save(P/(mode+'.npy'),z[399::400])
  np.save(P/(mode+'-ms.npy'),z.reshape(-1,400,31).mean(1))
 return [*job,int(good),lo,hi,h[:,18].mean(),peak,z[z[:,18].argmax(),0],h[:,1].min(),z[:,1].max(),z[-12000:,1].max(),z[:,16].max(),h[:,2].mean(),max(z[:,15])*1000,z[:,17].max(),abs(z[:,7:11]).max(),*abs(h[:,7:11]).max(0),watts,z[:,19].max(),z[-1,20],z[:,30].max(),np.min(z[:120000,1]),z[:120000,1].max()]
if __name__=='__main__':
 header='mode dz_mm mu eta T_C bias_deg lag_ms pass min10_N max10_N mean_N peak_N tpeak_s depthmin_mm depthmax_mm return_mm shellpeak_N shear_N travel_mm overlap_mm Ipeak_A MCP_A side_A PIP_A DIP_A hold_I2R_W fault ticks error_rad premin_mm premax_mm'
 if 'low'in sys.argv:
  cases=[(n,0.,m,e,60,-.16,1)for n,m,e in product(['sense','settle'],[.15,.3,.7],[.29,.30,.45,.52])]
  cases += [(n,d,.3,e,60,-.16,1) for n,d,e in product(['settle+','settle-'],[-.1,0.,.1],[.30,.45,.52])]
  out='low.csv'
 elif 'settle'in sys.argv:
  cases=[(n,d,m,.65,60,-.16,1)for n,d,m in product(['settle+','settle-'],[-.1,0.,.1],[.15,.3,.7])]
  cases += [('settle',d,m,e,60,-.16,1)for d,m,e in product([-.1,0.,.1],[.15,.3,.7],[.65,.77])]
  cases += [(n,0.,.3,.77,60,-.16,1)for n in ('settle+','settle-')]
  out='settle.csv'
 elif 'sensor'in sys.argv:
  cases=[(n,d,m,.65,60,-.16,1)for n,d,m in product(['plus','minus'],[-.1,0.,.1],[.15,.3,.7])]
  out='sensor.csv'
 elif 'path'in sys.argv:
  init();np.save(P/'path.npy',run()[:,15]);sys.exit()
 elif 'replay'in sys.argv:
  cases=[r for r in grid()if r[0]=='replay']
  out='match.csv'
 else:
  cases=[r for r in grid()if r[0]!='replay']
  out='grid.csv'
 with Pool(8,initializer=init)as pool,(P/out).open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow(header.split())
  for row in pool.imap(summarize,cases,chunksize=1):
   w.writerow(['%.10g'%x if isinstance(x,float)else x for x in row]);fp.flush()
 print('Done',flush=True)
