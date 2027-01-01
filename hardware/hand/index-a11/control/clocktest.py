"""Timing sensitivity, single demonstration and selected corners only. Keep plant and ideal A10 sampling."""
from rigid import *
from tracecheck import emit
def test():
 import mujoco as mj
 lib=Path(mj.__file__).parent
 maps=np.array([np.loadtxt(D/f'flank{i}.csv',skiprows=1,delimiter=',')[:,3:]for i in range(4)])
 vals=','.join('%.16g'%x for x in maps.ravel())
 prefix='#include <mujoco/mujoco.h>\n#include <math.h>\nstatic const double maps10[4][192][12]={'+vals+'};\n'+(D/'step10.c').read_text()+'\n'+(D/'stop10.c').read_text()+'\n'
 src=(W/'A09/key/engine.c').read_text().replace('trace+21*','trace+31*').replace('mj_step(m,d);','mj_step(m,d);stop10(m,d,z);for(int a=0;a<8;a++)z[21+a]=d->qpos[9+a];')
 assert src.count('servo(j*m->opt.timestep,')==1
 src=src.replace('servo(j*m->opt.timestep,','servo(j*.0000025,')
 subprocess.run(['gcc','-std=c11','-O3','-I',lib/'include','-shared','-x','c','-','-x','none',lib/'mujoco.dll','-o',P/'clock11.dll'],input=(prefix+src).encode(),check=True,cwd=P)
 sm.init(True)
 model=sm.k.c.model(1.,60,2.5*1e-6,.8,1)
 ref=model.opt.timestep
 def flags(j,h):
  t=j*400*h;ph=max(0.,t+.004);ph-=np.floor(ph*8)/8
  return (int(ph<.001),int(.018<=ph<.046),int(t>=-.02 and ph<.025),int(t+.004>=0),int(t<-.03))
 rows=[]
 for j in range(-300,625):
  a,b=flags(j,ref),flags(j,.0000025)
  if a!=b:rows.append(dict(millisecond=j,plant_dt_hex=ref.hex(),c11_dt_hex=(.0000025).hex(),ideal_flags=str(a),C11_flags=str(b)))
 emit('clock_boundaries.csv',rows)
 v=ct.CDLL(str(P/'clock11.dll')).launch
 v.argtypes=sm.go.argtypes;v.restype=None;sm.go=v
 out=[]
 for case in (shot,(.50,-.13,20,.77,1,2.5,60,4),(.80,.13,60,.66,0,2.5,60,4)):
  r=sm.run(case)
  out.append(dict(zip(sm.head,r)));print(r,flush=True);emit('clock_cases.csv',out)
if __name__=='__main__':test()
