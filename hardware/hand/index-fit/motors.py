"""A11 sensitivity only. No motor activation, no firmware change. Keep 0.25 A bound and 6/12 V supply."""
import sys,csv,os,numpy as np
from multiprocessing import Pool
from pathlib import Path
P=Path(__file__).resolve().parent
W=P.parent
sys.path.insert(0,str(W/'A11/control'))
import rigid as r
def init():
 global kt0,ke0,R0
 r.init()
 s=r.sm.s; kt0=s.kt.copy();ke0=s.kE.copy();R0=r.sm.k.c.rs
def run(arg):
 label,k,wire,F,*corner=arg
 bias,T,eta,delay=corner or (-.16,60,.65,1)
 s=r.sm.s
 k=np.array([1.,1.,k,k])
 s.kt=kt0*k;s.kE=ke0*k
 def resist(T):
  rw=np.array([2.97,1.75,1.75,1.75])*(1+.00393*(T-20))
  return rw*k*k+.19+(R0(T)-rw-.19)*np.array([1,1,wire,wire])
 r.sm.k.c.rs=resist
 row=r.call(('C11',(F,bias,T,eta,delay,2.5,60,4),False))
 print(label,F,row[10],row[11:13],'fault',row[-4],flush=True)
 return [label,k[-1],wire]+row
def rpm():
 a=np.load(W/'A11/control/all.npy',mmap_mode='r');dt=np.median(np.diff(a[:,0]))
 assert np.isclose(dt,2.5e-6)
 v=a[120000:];t=v[:,0]
 R=[104,52,52,52]
 rpm=np.abs(np.diff(v[:,11:15],axis=0))*R*60/(2*np.pi*dt)
 out=np.degrees(np.abs(np.diff(v[:,3:7],axis=0)))/dt
 print('speed 5 press rpm peak',rpm.max(0),'rms',np.sqrt(np.mean(rpm*rpm,axis=0)),'joint deg/s',out.max(0))
 byms=abs(np.diff(v[::400,11:15],axis=0))*R*60/(2*np.pi*400*dt)
 print('rpm peak 1ms',byms.max(0),'current rms',np.sqrt(np.mean(v[:,7:11]**2,0)))
 print('p99 vel',np.percentile(rpm,99,axis=0))
if __name__=='__main__':
 rpm()
 jobs=[(n,k,rw,f) for n,k,rw in [('A11',1,1),('short',1,.30),('turn15',1.5,1),('turn20',2.,1),('both',2.,.30)] for f in [.8,1.,1.2,1.5,2.,3.]]
 if 'corners' in sys.argv:
  from itertools import product
  jobs=[(n,k,1.,1.,*z) for n,k in [('A11',1.),('turn20',2.)] for z in product([-.13,.13],[20,60],[.66,.77],[0,1])]
 with Pool(4,initializer=init) as pp,(P/('corner.csv' if 'corners' in sys.argv else 'motors.csv')).open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow(['case','kt_scale','lead_fraction','mode',*r.sm.head,*r.extra])
  for row in pp.imap(run,jobs):w.writerow(row);fp.flush()
