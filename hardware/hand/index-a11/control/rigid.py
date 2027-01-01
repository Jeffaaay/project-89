"""Read-only A10 rigid plant, A10 raw sensor adapter and frozen 4 ms controller."""
import ast,csv,ctypes as ct,sys,os,subprocess
from pathlib import Path
from itertools import product
from multiprocessing import Pool
import numpy as np
P=Path(__file__).resolve().parent;W=P.parents[1];D=W/'A10/drive';B=W/'A10/bus';V=W/'A10/visual'
sys.path.insert(0,str(D))
import split10 as sm
shot=(.80,-.16,60,.65,1,2.5,60,4)
extra=['ctrl_fault','valid_ticks','max_iter','max_constraint_rad']
def build():
 import mujoco as mj
 lib=Path(mj.__file__).parent
 maps=np.array([np.loadtxt(D/f'flank{i}.csv',skiprows=1,delimiter=',')[:,3:]for i in range(4)])
 assert maps.shape==(4,192,12)
 vals=','.join('%.16g'%x for x in maps.ravel());b=','.join('%.17g'%v for v in np.load(B/'nominal.npy').ravel())
 prefix='#include <mujoco/mujoco.h>\n#include <math.h>\nstatic const double maps10[4][192][12]={'+vals+'};\nstatic const double magnet[4][3][2]={'+b+'};\n'+(D/'step10.c').read_text()+'\n'+(D/'stop10.c').read_text()+'\n'
 source=(W/'A09/key/engine.c').read_text()
 nodes=ast.walk(ast.parse((B/'loop.py').read_text()))
 insert=next(n.value.value for n in nodes if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='insert')
 body=source[:source.index('// Input reference')]+source[source.index('__declspec(dllexport)'):source.index(' double q[4]={0}')]+insert+source[source.index('double *z=trace+21*'):]
 body=body.replace('trace+21*','trace+31*').replace('mj_step(m,d);','mj_step(m,d);stop10(m,d,z);for(int i=0;i<8;i++)z[21+i]=d->qpos[9+i];')
 body=body.replace('z[19]=prev[4];z[20]=prev[5];','z[19]=state.prev[4];z[20]=state.prev[5];diag[0]=state.fault;diag[1]=state.n;')
 adapter=(B/'adapter.c').read_text().replace('*21+','*31+').replace('[21*j','[31*j')
 assert '21'not in adapter and 'servo('not in body and 'old_command'not in body
 src=prefix+adapter+'\n__declspec(dllexport) unsigned int diag[2];\n'+body
 subprocess.run(['gcc','-std=c11','-O3','-I',lib/'include','-I',B,'-shared',B/'kernel.c','-x','c','-','-x','none',lib/'mujoco.dll','-o',P/'rigid11.dll'],input=src.encode(),check=True,cwd=P)
def init():
 global original,real,stats
 sm.init(True);os.chdir(P)
 original=sm.go;dll=ct.CDLL(str(P/'rigid11.dll'))
 real=dll.launch;real.argtypes=original.argtypes;real.restype=None
 stats=(ct.c_uint32*2).in_dll(dll,'diag')
def save(z):
 j=np.clip(np.rint((.300+np.arange(-72,151)/240)/(.0000025)).astype(int)-1,0,len(z)-1)
 raw=z[j,:29];monitor=z[399::400,:29];arr=z[:,:29].copy()
 assert raw.shape==(223,29)and monitor.shape==(925,29)and arr.shape==(370000,29)
 np.save(P/'all.npy',arr)
 np.savez_compressed(P/'active.npz',raw=raw,monitor=monitor)
 np.savez_compressed(P/'stop.npz',iters=z[:,29].astype('uint8'),max_err=z[:,30])
 gear=np.column_stack([raw[:,21:25],raw[:,25:29]*sm.R])[:,[0,4,1,5,2,6,3,7]]
 for name,a in [('gear',gear),('poses',raw[:,:18])]:
  header=(V/(name+'.csv')).read_text().splitlines()[0]
  np.savetxt(P/(name+'.csv'),a,delimiter=',',fmt='%.15g',header=header,comments='')
  b=np.loadtxt(P/(name+'.csv'),skiprows=1,delimiter=',')
  assert np.max(abs(a-b))<1e-11
 assert np.array_equal(np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)[:,0],b[:,0])
 assert np.array_equal(arr[j],raw)and np.array_equal(arr[399::400],monitor)
def call(job):
 mode,args,export=job
 fields=[]
 def hook(*x):
  target=real if mode=='C11'else original
  target(*x)
  z=np.ctypeslib.as_array(ct.cast(x[6],ct.POINTER(ct.c_double)),shape=(370000,31))
  fields.extend([*(list(stats)if mode=='C11'else [0,925]),int(max(z[:,29])),max(z[:,30])])
  if export:
   assert fields[:2]==[0,925]
   save(z)
 sm.go=hook
 try:row=sm.run(args)
 finally:os.chdir(P)
 return [mode,*row,*fields]
def write(tag,data):
 with (P/(tag+'.csv')).open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow(['mode',*sm.head,*extra])
  for line in data:w.writerow(line);fp.flush()
if __name__=='__main__':
 if 'demo'in sys.argv:
  build();init()
  demo=call(('C11',shot,True));print(demo,flush=True);write('demo',[demo])
  ref=call(('ideal',shot,False));print(ref,flush=True)
  assert np.allclose(ref[1:-4],np.loadtxt(D/'impulse.csv',skiprows=1,delimiter=','),atol=1e-7,rtol=0.)
  write('demo',[demo,ref])
 if 'grid'in sys.argv:
  jobs=[(mode,(*p,2.5,60,4),False)for p in product([.5,.8,3.,.6,.65,.7,.75],[-.13,.13],[20,60],[.66,.77],[0,1])for mode in ('C11','ideal')]
  with Pool(int(os.getenv('P89_JOBS','3')),initializer=init)as pp:write('grid',pp.imap(call,jobs))
