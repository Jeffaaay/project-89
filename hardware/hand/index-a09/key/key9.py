"""A09: replay A08 unaltered, add a controller using the same simulated encoders."""
import sys,os,csv,ctypes as ct,subprocess,json,hashlib
from pathlib import Path
from itertools import product
from multiprocessing import Pool
import numpy as np
D=Path(__file__).resolve().parent
E=D.parents[1]/'A08'/'ctrl'
sys.path.insert(0,str(E))
import control as c
from batch import frozen
def build():
 import mujoco as mj
 lib=Path(mj.__file__).parent
 src=(E/'press.c').read_text()
 old=src.replace('command(','old_command(')
 src=old.replace('__declspec(dllexport)',(D/'law.c').read_text()+'\n__declspec(dllexport)').replace('old_command(j*m->opt.timestep','servo(j*m->opt.timestep').replace('prev[4]={0}','prev[16]={0}')
 # Observe contact locations and true loads for audit only. The servo has no access.
 src=src.replace('trace+18*','trace+21*').replace('z[15]=d->qvel[8];','z[15]=d->qvel[8];z[19]=prev[4];z[20]=prev[5];')
 src=src.replace('z[2]=z[16]','z[18]=1000.;z[2]=z[16]').replace('z[2]+=cf[0];','z[2]+=cf[0]; if(cf[0]>.01)z[18]=fmin(z[18],-14.5-1000.*d->contact[k].pos[2]);')
 (D/'engine.c').write_text(src)
 subprocess.run(['gcc','-shared','-O3','-I',lib/'include',D/'engine.c',lib/'mujoco.dll','-o',D/'press9.dll'],check=True)
def init9():
 global go,s
 import strike as s
 c.s=s; c.init();os.chdir(D)
 go=ct.CDLL(str(D/'press9.dll')).launch
 go.argtypes=[ct.c_void_p]*7+[ct.c_int]*4+[ct.c_double]*2+[ct.c_int]*2;go.restype=None
head='case hz F_N bias_deg temp eff gap lat cycles passes first_ok min_mm max_mm return_mm bottom_ms peak_N max_other_N pre_mm pre_N min_x_mm skin_mm Wmean Eprep_J mlo mhi plo phi dlo dhi pk1_A pk3_A pk4_A pk5_A maxstep_deg fail_press fail_ret feedback_max feedback_min'.split()
def run(job):
 idx,hz,F,b,t,e,g,l,cy,p,*opt=job
 dt,save,m,shift=opt or (.0001,None,1.,0.)
 if p is None:
  p0=frozen(hz,1);p=(*p0[:13],p0[-1],-1.,0.,0.,0.)
  n0=int(.09/dt)
 else:
  n0=round(.300/dt)
 mdl=c.model(m,g,dt,F,1);d=s.mj.MjData(mdl)
 body=mdl.geom_bodyid[-1]
 if shift:mdl.body_pos[body,1]+=shift*.001
 orig_damp=mdl.dof_damping[:4].copy()
 if str(idx).startswith('damp'):mdl.dof_damping[:4]*=float(idx[4:])/100
 s.mj.mj_forward(mdl,d)
 h=round(.001/dt);N=round(1/(hz*dt))
 z=np.empty((N*cy+n0,21)); R=c.rs(t);rate=s.ratio*s.kt*e; emf=s.ratio*s.kE;p=np.array(p,float)
 os.chdir(D);go(mdl._address,d._address,*[a.ctypes.data for a in (R,rate,emf,p,z)],h,n0,N,cy,hz,np.radians(b),l,1)
 mdl.dof_damping[:4]=orig_damp
 if shift:mdl.body_pos[body,1]-=shift*.001
 assert np.isfinite(z).all() and abs(d.time-dt*len(z))<1e-5
 if save=='timing':
  runs=z[n0:].reshape(cy,N,21)
  tt=np.array([r[np.flatnonzero(r[:,1]>=9.70)[0],0]*1000 for r in runs])
  releases=[];over=[]
  for r in runs:
   first=np.flatnonzero(r[:,1]>=9.7)[0]
   rel=first+np.flatnonzero(r[first:,1]<=.5)[0]
   releases.append(r[rel,0]*1000)
   over.append(int((r[rel:,1]>=9.7).any()))
  spacing=np.diff(tt)
  return [hz,F,b,t,e,g,l,*np.round(tt,4),*np.round(releases,4),round(min(spacing),4),round(max(spacing),4),round(max(abs(spacing-1000./hz)),4),sum(over)]
 if save:
  head0=open(E/'tracePair.csv').readline().strip()
  np.savetxt(D/save,z[:,:18],delimiter=',',fmt='%.9g',header=head0,comments='')
  np.savetxt(D/('aux_'+save),z[:,[0,18,19,20]],delimiter=',',fmt='%.9g',header='t_s,key_X_mm,feedback,est',comments='')
 rr=z[n0:].reshape(cy,N,21);keys=rr[:,:,1];peak=keys.max(1);ret=keys[:,int(.94*N):].max(1);ms=(keys>=9.70).sum(1)*dt*1000
 press=(peak>=9.70)&(peak<=10.5)&(ms>=5);valid=press&(ret<=.5)
 W=np.mean(z[n0:,7:11]**2,axis=0)@R
 J=np.sum(z[:n0,7:11]**2,axis=0)@R*dt
 q=np.degrees(z[:,[3,5,6]])
 peakstep=np.max(abs(np.diff(z[(n0+h-1)%h::h,11:15],axis=0)*[104,52,52,52]))*180/np.pi
 return [idx,hz,F,b,t,e,g,l,cy,int(sum(valid)),int(valid[0]),*np.round([min(peak),max(peak),max(ret),min(ms),rr[:,:,2].max(),z[:,16].max(),z[:n0,1].max(),z[:n0,2].max(),z[:,18].min(),z[:,17].max(),W,J,*np.array([q.min(0),q.max(0)]).T.flatten(),*abs(z[:,7:11]).max(0),peakstep,sum(~press),sum(ret>.5),z[:,19].max(),z[:,19].min()],6)]
def batch(tag,jobs):
 with (D/(tag+'.csv')).open('w',newline='')as f,Pool(4,initializer=init9)as pool:
  w=csv.writer(f);w.writerow(head)
  for row in pool.imap(run,jobs):w.writerow(row);f.flush()
def policy(m=-.615,p=1.962,m0=-.782,d=.32,h=.09,u=.32,k=14,c=.133,trim=.04,p0=1.91,d0=-.48,dd=.025,lead=100,shift=.005,feedback=0.,extra=0.,w0=.0,w1=.0):
 return (m,p,m0,d,h,u,k,c,trim,p0,d0,dd,lead,shift,feedback,extra,w0,w1)
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 if sys.argv[1]=='probe':
  init9()
  for h,e,v in product([8,4,1],[.64,.8],[.5,.8]):
   r=run(('probe',h,v,-.2,60,e,2.88,1,3,policy(),.0001,f'p{e}_{v}.csv' if h==8 else None,1.,0.))
   print(*np.round(r[9:29],3))
