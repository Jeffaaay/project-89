"""Read-only adapter to A10/drive's 17 DOFs, built as a separate offline .exe, never writes a DLL."""
from replay import *
import mujoco as mj,ast,inspect
D=P.parent/'drive'
sys.path.insert(0,str(D))
import split10 as sm
def build17():
 maps=np.array([np.loadtxt(D/f'flank{i}.csv',skiprows=1,delimiter=',')[:,3:]for i in range(4)])
 assert maps.shape==(4,192,12)
 vals=','.join('%.16g'%x for x in maps.ravel())
 b=','.join('%.17g'%v for v in np.load(P/'nominal.npy').ravel())
 prefix='#include <mujoco/mujoco.h>\n#include <math.h>\nstatic const double maps10[4][192][12]={'+vals+'};\nstatic const double magnet[4][3][2]={'+b+'};\n'+(D/'step10.c').read_text()
 source=(A/'key/engine.c').read_text().replace('__declspec(dllexport) void launch','static void original')
 source=source.replace('trace+21*','trace+29*').replace('mj_step(m,d);','bounds10(m,d);mj_step(m,d);for(int i=0;i<8;i++)z[21+i]=d->qpos[9+i];')
 nodes=ast.walk(ast.parse((P/'loop.py').read_text()))
 insert=next(n.value.value for n in nodes if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='insert')
 body=source[source.index('static void original'):source.index(' double q[4]={0}')]+insert+source[source.index('double *z=trace+29*'):]
 body=body.replace('static void original','static void closed').replace('z[19]=prev[4];z[20]=prev[5];','z[19]=state.fault;z[20]=state.n;')
 assert 'servo(' not in body and 'old_command' not in body
 adapter=(P/'adapter.c').read_text().replace('*21+','*29+').replace('[21*j','[29*j')
 assert '21' not in adapter
 main=r"""
#include <io.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
int main(int argc,char**argv){
 if(argc!=2)return 2;
 _setmode(_fileno(stdin),_O_BINARY);
 _setmode(_fileno(stdout),_O_BINARY);
 mjModel*m=mj_loadModel("split.mjb",NULL);assert(m&&m->nq==17&&m->ntendon==8);
 mjData*d=mj_makeData(m);mj_forward(m,d);
 double R[4],rate[4],emf[4],params[18];
 if(fread(R,sizeof(double),4,stdin)!=4||fread(rate,sizeof(double),4,stdin)!=4||
    fread(emf,sizeof(double),4,stdin)!=4||fread(params,sizeof(double),18,stdin)!=18)return 3;
 size_t n=370000*29;double*trace=calloc(n,sizeof(double));assert(trace);
 (argv[1][0]=='0'?original:closed)(m,d,R,rate,emf,params,trace,400,120000,50000,5,8.,-.16*3.141592653589793/180.,1,1);
 assert(fabs(d->time-.925)<1.e-6);
 if(fwrite(trace,sizeof(double),n,stdout)!=n)return 4;
 free(trace);mj_deleteData(d);mj_deleteModel(m);return 0;
}
"""
 code='\n'.join([prefix,adapter,source,body,main])
 lib=Path(mj.__file__).parent
 subprocess.run(['gcc','-std=c11','-O3','-I',lib/'include','kernel.c','-x','c','-','-x','none',lib/'mujoco.dll','-o','split_test.exe'],input=code.encode(),cwd=P,check=True)
def main():
 build17();sm.init(False);os.chdir(P)
 mdl=sm.k.c.model(1.,60,2.5*1e-6,.80,1)
 assert mdl.nq==17 and mdl.ntendon==8 and mdl.joint('key').id==8
 mj.mj_saveModel(mdl,str(P/'split.mjb'))
 inp=np.r_[sm.k.c.rs(60),sm.s.ratio*sm.s.kt*.65,sm.s.ratio*sm.s.kE,sm.law].tobytes()
 env=dict(os.environ);env['PATH']=str(Path(mj.__file__).parent)+os.pathsep+env['PATH']
 allrows=[];cycles=[]
 try:
  for n in (0,1):
   def launch(*x):
    assert x[0]==mdl._address
    y=subprocess.run([P/'split_test.exe',str(n)],input=inp,stdout=subprocess.PIPE,cwd=P,env=env,check=True).stdout
    assert len(y)==370000*29*8
    C.memmove(x[6],y,len(y))
    z=np.frombuffer(y,dtype=float).reshape(-1,29)
    if n:
     assert z[-1,20]==925 and not np.any(z[:,19])
     colnames=(A/'key/phasealt.csv').read_text().splitlines()[0]+',w1,w3,w4,w5,t1,t3,t4,t5'
     np.savetxt(P/'split_loop.csv',z[39::40,[*range(18),*range(21,29)]],delimiter=',',header=colnames,comments='',fmt='%.12g')
    for k,r in enumerate(z[120000:].reshape(5,50000,29)):
     q=r[:,1];where=np.flatnonzero(q>=9.70)
     cycles.append(dict(sensor='C11' if n else 'ideal',cycle=k+1,peak_mm=q.max(),bottom_ms=len(where)*.0025,return_mm=q[47000:].max(),hit_ms=(where[0]+1)*.0025 if len(where)else '',peak_N=r[:,2].max(),peak_A=abs(r[:,7:11]).max()))
   sm.go=launch
   # The DLL caller's mjData never advances in this process. The child checks its own time above.
   source=inspect.getsource(sm.run)
   assert source.count(' and abs(d.time-dt*len(z))<1e-5')==1
   source=source.replace(' and abs(d.time-dt*len(z))<1e-5','')
   scope=vars(sm).copy();exec(compile(source,'score17','exec'),scope)
   out=scope['run']((.80,-.16,60,.65,1,2.5,60,4))
   os.chdir(P)
   if not n:assert np.allclose(out,np.loadtxt(D/'scene.csv',skiprows=1,delimiter=','),atol=1e-7,rtol=0.),out
   allrows.append(dict(sensor='C11'if n else 'ideal',**dict(zip(sm.head,out))));print(allrows[-1])
  write('split_summary',allrows);write('split_notes',cycles)
 finally:
  (P/'split.mjb').unlink(missing_ok=True)
if __name__=='__main__':main()
