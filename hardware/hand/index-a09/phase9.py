"""A09 follow-up. Replace equal gaps with a periodic, flank-dependent numerical bound. No controller access to gear phase."""
from pathlib import Path
import sys,subprocess,ctypes as ct,csv,numpy as np
from multiprocessing import Pool
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'key'))
import key9 as k
from test9 import law,product
def make():
 import mujoco as mj
 lib=Path(mj.__file__).parent
 z=np.array([np.loadtxt(P/f'envelope{i}.csv',skiprows=1,delimiter=',')[:,[3,6]]for i in range(4)])
 dat=np.radians(z)*[-1.,1.]
 vals=','.join('%.12g'%x for x in dat.ravel())
 route="""for(int mtr=0;mtr<4;mtr++){
   double phase=d->qpos[mtr]*(mtr?13:20)/3.141592653589793;
   double h=96.*(phase-floor(phase));
   int j0=(int)h; double f=h-j0;
   for(int side=0;side<2;side++){
    m->tendon_range[2*mtr+side]=gapmap[mtr][j0%96][side]*(1.-f)+gapmap[mtr][(j0+1)%96][side]*f;
   }
  }
  mj_step(m,d);"""
 c=(P/'key/engine.c').read_text()
 assert c.count('mj_step(m,d);')==1
 impl='static const double gapmap[4][96][2]={'+vals+'};\n'+c.replace('mj_step(m,d);',route)
 subprocess.run(['gcc','-shared','-O3','-I',lib/'include','-x','c','-','-x','none',lib/'mujoco.dll','-o',P/'phase.dll'],input=impl.encode(),check=True)
def init():
 k.init9()
 fn=ct.CDLL(str(P/'phase.dll')).launch
 fn.argtypes=k.go.argtypes;fn.restype=None;k.go=fn
def run(x):
 b,t,e,l,f,dt,p,fn=x
 return k.run(('phase',8,f,b,t,e,2.85,l,5,p,dt,fn,1.,0.))
if __name__=='__main__':
 alt='alt' if 'alt' in sys.argv else ''
 if alt:law=tuple(float(s) for s in (P/'alt.csv').read_text().strip().split(','))
 if 'build' in sys.argv:make()
 if 'sample' in sys.argv:
  init()
  for h in [1.e-4,5.e-5,2.5e-5]:
   r=run((-.16,60,.65,1,.80,h,law,'phase'+alt+'.csv'if h==.0001 else None))
   print(h,r[:19],flush=True)
 if 'grid'in sys.argv:
  jobs=[(b,t,e,l,f,.0001,law,None)for b,t,e,l,f in product([-.13,.13],[20,60],[.66,.77],[0,1],[.5,.60,.65,.7,.75,.8,3.])]
  with open(P/('phasegrid'+alt+'.csv'),'w',newline='')as f,Pool(4,initializer=init)as pool:
   w=csv.writer(f);w.writerow(k.head[:6]+['lash_map']+k.head[7:])
   for r in pool.imap(run,jobs):r[6]='CAD96';w.writerow(r)
