"""Use the original phase-dependent digital plant. Sensor histories alone feed the C controller."""
from replay import *
def build_loop():
 import mujoco as mj
 source=(A/'key/engine.c').read_text()
 route=(A/'phase9.py').read_text().split('route="""')[1].split('"""')[0]
 z=np.array([np.loadtxt(A/f'envelope{i}.csv',skiprows=1,delimiter=',')[:,[3,6]]for i in range(4)])
 vals=','.join('%.12g'%x for x in (np.radians(z)*[-1.,1.]).ravel())
 b=','.join('%.17g'%v for v in np.load('nominal.npy').ravel())
 insert="""
 struct Setup cfg={.epoch=4291757296u,.raw_zero={4109,13557,12663,65473},.motor_sign={1,-1,1,1},.joint_sign={-1,-1,1,1},
   .calibrated=15,.known_home=15,.passive_checks=15,.delay_ticks=(uint8_t)delay,.hiz_readback={130,130,130,130}};
 struct Replay state;struct Trace o;struct OfflineTick x;
 init(&state,&cfg);
 const int publish_us=75;
 double I[4]={0.};
 assert(h==400&&n0==120000&&N==50000&&cy==5&&hz==8.&&pair==1);
 (void)p;
 for(int j=-n0;j<N*cy;j++){
  int n=j+n0;
  if(n%h==publish_us*2/5){
    sample(&x,&cfg,trace,n,n/h,publish_us,bias);
    step(&state,&x,&o);
    assert(!o.real_output);
    memcpy(I,o.request_A,sizeof I);
  }
  """
 body=source[:source.index('// Input reference')]+source[source.index('__declspec(dllexport)'):source.index(' double q[4]={0}')]+insert+source[source.index('double *z=trace+21*'):]
 body=body.replace('mj_step(m,d);',route).replace('z[19]=prev[4];z[20]=prev[5];','z[19]=state.fault;z[20]=state.n;')
 src='static const double gapmap[4][96][2]={'+vals+'};\nstatic const double magnet[4][3][2]={'+b+'};\n#include "adapter.c"\n'+body
 assert 'servo(' not in src and 'old_command' not in src
 lib=Path(mj.__file__).parent
 subprocess.run(['gcc','-std=c11','-O2','-I',lib/'include','-shared','kernel.c','-x','c','-','-x','none',lib/'mujoco.dll','-o','plant.dll'],input=src.encode(),check=True)
def run_loop():
 import phase9 as sim
 pars=np.fromstring((A/'alt.csv').read_text(),sep=',');pars[13]=.004
 sim.init();orig=sim.k.go
 dll=C.CDLL(str(P/'plant.dll')).launch;dll.argtypes=orig.argtypes;dll.restype=None
 store=[]
 def hook(*x):
  dll(*x)
  store.append(np.ctypeslib.as_array(C.cast(x[6],C.POINTER(C.c_double)),shape=(370000,21)).copy())
 sim.k.go=hook
 try:
  result=sim.run((-.16,60,.65,1,.80,.0000025,pars,None))
 finally:sim.k.go=orig;os.chdir(P)
 z=store[0]
 assert len(store)==1
 r=dict(zip(sim.k.head[:6]+['gap_label']+sim.k.head[7:-2]+['ticks','fault'],result[:6]+['CAD96']+result[7:-2]+[int(z[-1,20]),int(z[-1,19])]))
 write('loop_summary',[r])
 cols=(A/'key/phasealt.csv').read_text().splitlines()[0]
 np.savetxt('loop.csv',z[39::40,:18],delimiter=',',header=cols,comments='',fmt='%.12g')
 notes=[]
 for i,a in enumerate(z[120000:].reshape(5,50000,21)):
  pos=a[:,1];down=np.flatnonzero(pos>=9.7)
  notes.append(dict(cycle=i+1,peak_mm=max(pos),bottom_ms=len(down)*.0025,ret_mm=max(pos[47000:]),first_ms=(down[0]+1)*.0025 if len(down)else '',peak_N=max(a[:,2]),peak_A=max(abs(a[:,7:11]).flatten()),fault=max(a[:,19])))
 write('loop_notes',notes);print(r)
if __name__=='__main__':
 build_loop();run_loop()
