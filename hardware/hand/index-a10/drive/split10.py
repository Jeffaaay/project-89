"""17 DOFs: 4 joints, 4 rotors, the key, 4 worms, 4 worm end-floats. SI, with scaled angular coordinates."""
from pathlib import Path
import os,sys,csv,subprocess,ctypes as ct,numpy as np,xml.etree.ElementTree as ET
from multiprocessing import Pool
from itertools import product
D=Path(__file__).resolve().parent
A=D.parents[1]/'A09'
sys.path.insert(0,str(A/'key'))
import key9 as k
law=np.loadtxt(A/'alt.csv',delimiter=',')
law[13]=.004
R=np.array([3.875,2.6,2.6,2.6])
def inertia():
 import trimesh as tm
 a=np.load(A.parent/'A07/visual/assembly.npz')
 rows=[]
 for i,nm in enumerate(['L1','L3','L4','L5']):
  p=np.array([[-31.,0,-1.2],[0.,0,0],[37.6,0,0],[67.1,0,0]])[i]+[0,3.4 if i==1 else 0,4.65 if not i else 0 if i==1 else 3.4]
  m=I=0.
  for n in ('worm','wormBack','wormTip','collar1','collar2','spur'):
   n=nm+'_'+n
   u=tm.Trimesh(a[n+'_v'],a[n+'_f'])
   assert u.is_volume,n
   m+=u.volume;I+=u.moment_inertia[0,0]+u.volume*np.sum((u.center_mass-p)[1:]**2)
  rows.append([nm,m*7.8,I*7.8e-12,I*7.8e-12*(13 if i else 20)**2,m*7.8e-6*(R[i]/1000)**2])
 with open(D/'inertia.csv','w',newline='')as f:
  t=csv.writer(f);t.writerow('axis mass_mg J_kgm2 J_along J_float'.split());t.writerows(rows)
 print(rows)
def build(rigid=False):
 import mujoco as mj
 lib=Path(mj.__file__).parent
 a=np.array([np.loadtxt(D/f'flank{i}.csv',skiprows=1,delimiter=',')[:,3:]for i in range(4)])
 assert a.shape==(4,192,12)
 impl='#include <mujoco/mujoco.h>\n#include <math.h>\nstatic const double maps10[4][192][12]={'+','.join('%.16g'%x for x in a.flatten())+'};\n'
 s=(A/'key/engine.c').read_text().replace('trace+21*','trace+29*').replace('mj_step(m,d);','bounds10(m,d);mj_step(m,d);for(int a=0;a<8;a++)z[21+a]=d->qpos[9+a];')
 if rigid:
  s=(D/'stop10.c').read_text()+'\n'+s.replace('bounds10(m,d);mj_step(m,d);','mj_step(m,d);stop10(m,d,z);').replace('trace+29*','trace+31*')
 impl+=(D/'step10.c').read_text()+'\n'+s
 subprocess.run(['gcc','-shared','-O3','-I',lib/'include','-x','c','-','-x','none',lib/'mujoco.dll','-o',D/('rigid10.dll'if rigid else 'press10.dll')],input=impl.encode(),check=True)
def init(rigid=False):
 global go,s,width
 width=31 if rigid else 29
 import strike as s
 k.s=k.c.s=s;k.c.init()
 if not hasattr(s,"unsplit10"):s.unsplit10=s.model
 old=s.unsplit10
 k.c.model.cache_clear()
 inertia0=np.loadtxt(D/'inertia.csv',skiprows=1,delimiter=',',usecols=(3,4))
 def plant(dt,us,F):
  _,xml=old(dt,2.85,F)
  u=ET.fromstring(xml);w=u.find('worldbody');t=u.find('tendon');t.clear()
  contact=dict(limited='false' if rigid else 'true',solreflimit=f'{us*1.e-6:.8g} 1',solimplimit='.995 .999 .00001')
  for a in range(2):
   for i in range(4):
    b=ET.SubElement(w,'body',pos=f'0 0 {9+a*4+i}')
    ET.SubElement(b,'inertial',pos='0 0 0',mass='.001',diaginertia='1e-13 1e-13 1e-13')
    radius=.025/R[i]
    extras=dict(range=f'{-radius} {radius}',**contact)if a else {}
    ET.SubElement(b,'joint',type='hinge',name='wt'[a]+str(i),axis='1 0 0',armature=str(inertia0[i,a]),damping='1e-8' if a else '.000001',**extras)
    fixed=ET.SubElement(t,'fixed',range='-.01 .01',**contact)
    for tag,coef in ([(f'w{i}',1),(f't{i}',1),(s.names[i],-1)]if a else [(f'm{i}',1),(f'w{i}',-1)]):
     ET.SubElement(fixed,'joint',joint=tag,coef=str(coef))
  xml=ET.tostring(u,encoding='unicode')
  return s.mj.MjModel.from_xml_string(xml),xml
 s.model=plant
 go=ct.CDLL(str(D/('rigid10.dll'if rigid else 'press10.dll'))).launch
 go.argtypes=[ct.c_void_p]*7+[ct.c_int]*4+[ct.c_double]*2+[ct.c_int]*2;go.restype=None
 os.chdir(D)
head='load_N bias_deg T_C eta delay_ms dt_us tau_us lead_ms n pass min_depth_mm max_depth_mm max_return_mm min_bottom_ms peak_N other_N W n_press_fail n_return_fail float_excess_um Ipk_A peak_step_deg pre_mm noncontiguous'.split()
def run(args):
 F,b,t,e,l,dt0,us,lead,*save=args
 dt=dt0*1e-6;cy=5;h=round(.001/dt);n0=300*h;N=125*h;hz=8
 mdl=k.c.model(1.,us,dt,F,1);d=s.mj.MjData(mdl)
 if save and isinstance(save[0],float):
  mdl.body_pos[mdl.geom_bodyid[-1],1]+=save[0]*.001
 assert mdl.nq==17 and mdl.ntendon==8 and mdl.joint('key').id==8
 s.mj.mj_forward(mdl,d)
 z=np.empty((N*cy+n0,width));res=k.c.rs(t);rate=s.ratio*s.kt*e;emf=s.ratio*s.kE;p=law.copy();p[13]=lead*.001
 os.chdir(D)
 go(mdl._address,d._address,*[a.ctypes.data for a in (res,rate,emf,p,z)],h,n0,N,cy,hz,np.radians(b),l,1)
 assert np.isfinite(z).all() and abs(d.time-dt*len(z))<1e-5
 if save and isinstance(save[0],float):
  mdl.body_pos[mdl.geom_bodyid[-1],1]-=save[0]*.001
 elif save:
  base=save[0]
  # Preserve actual solver states. Nearest sample is at most half an integration step away.
  j=np.clip(np.rint((.300+np.arange(-72,151)/240)/dt).astype(int)-1,0,len(z)-1)
  np.savez_compressed(D/(base+'.npz'),raw=z[j],monitor=z[h-1::h])
  if base=='active':np.save(D/'all.npy',z)
  if base in ('active','rigid'):
   prefix='' if base=='active'else 'hard_'
   t0=D.parent/'visual'
   out=np.column_stack([z[j,21:25],z[j,25:29]*R])[:,[0,4,1,5,2,6,3,7]]
   np.savetxt(t0/(prefix+'gear.csv'),out,delimiter=',',fmt='%.15g',header='w1_rad,x1_mm,w3_rad,x3_mm,w4_rad,x4_mm,w5_rad,x5_mm',comments='')
   header=(A/'visual/poses.csv').read_text().splitlines()[0]
   np.savetxt(t0/(prefix+'poses.csv'),z[j,:18],delimiter=',',fmt='%.15g',header=header,comments='')
 rr=z[n0:].reshape(cy,N,width);keys=rr[:,:,1];peak=keys.max(1);ret=keys[:,int(.94*N):].max(1);ms=(keys>=9.70).sum(1)*dt*1000
 passed=(peak>=9.70)&(peak<=10.50)&(ms>=5)
 W=np.mean(z[n0:,7:11]**2,axis=0)@res
 drift=(np.max(np.abs(z[:,25:29])*R)-.025)*1000
 peakstep=np.max(abs(np.diff(z[h-1::h,11:15],axis=0)*s.ratio))*180/np.pi
 split=sum((np.diff((r>=9.7).astype(int))==1).sum()>1 for r in keys)
 if width==31:assert z[:,29].max()<32 and z[:,30].max()<1e-10,(z[:,29].max(),z[:,30].max())
 out=[F,b,t,e,l,dt0,us,lead,cy,int(sum(passed&(ret<=.5))),*np.round([min(peak),max(peak),max(ret),min(ms),rr[:,:,2].max(),z[:,16].max(),W,sum(~passed),sum(ret>.5),drift,abs(z[:,7:11]).max(),peakstep,z[:n0,1].max(),split],8)]
 return out+([save[0]] if save and isinstance(save[0],float) else [])
def batch(path,jobs,rigid=False):
 with open(D/(path+'.csv'),'w',newline='') as f,Pool(6,initializer=init,initargs=(rigid,))as pool:
  w=csv.writer(f);w.writerow(head+(['key_height_mm']if path=='mount'else []))
  for row in pool.imap(run,jobs):w.writerow(row);f.flush()
if __name__=='__main__':
 if 'inertia'in sys.argv:inertia()
 if 'build'in sys.argv:build()
 if 'probe'in sys.argv:
  init()
  samples=[]
  for dt,us in [(10,120),(5,60),(2.5,30),(2.5,120),(2.5,60),(2.5,15)]:
   samples.append(run((.80,-.16,60,.65,1,dt,us,4,f't{dt}_{us}')))
  with open(D/'probe.csv','w',newline='')as f:csv.writer(f).writerows([head,*samples])
 if 'grid'in sys.argv:
  batch('grid',product([.5,.6,.65,.70,.75,.8,3.],[-.13,.13],[20,60],[.66,.77],[0,1],[2.5],[60],[4]))
 if 'scene'in sys.argv:
  init();row=run((.8,-.16,60,.65,1,2.5,60,4,'active'))
  with open(D/'scene.csv','w',newline='')as f:csv.writer(f).writerows([head,row])
  print(row)

 if 'impulse' in sys.argv:
  build(True);init(True);row=run((.8,-.16,60,.65,1,2.5,60,4,'rigid'))
  with open(D/'impulse.csv','w',newline='')as f:csv.writer(f).writerows([head,row])
  print(row)
 if 'rigidgrid'in sys.argv:
  batch('rigidgrid',product([.5,.8,3.],[-.13,.13],[20,60],[.66,.77],[0,1],[2.5],[60],[4]),True)

 if 'mount' in sys.argv:
  batch('mount',product([.50,.80],[-.11,.11],[20,60],[.675,.76],[0,1],[2.5],[60],[4],[-.140,0.,.140]))
 if 'hardsteps' in sys.argv:
  batch('hardsteps',product([.80],[-.16],[60],[.65],[1],[10,5,2.5,1.25],[60],[4]),True)
