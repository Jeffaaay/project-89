from pathlib import Path
import subprocess, ast, numpy as np, mujoco as mj
D=Path(__file__).resolve().parent;W=D.parent
B=W/'A10/bus';M=W/'A10/drive'
def build():
 maps=np.array([np.loadtxt(M/f'flank{i}.csv',skiprows=1,delimiter=',')[:,3:]for i in range(4)])
 assert maps.shape==(4,192,12)
 vals=','.join('%.16g'%x for x in maps.ravel());b=','.join('%.17g'%v for v in np.load(B/'nominal.npy').ravel())
 prefix='#include <mujoco/mujoco.h>\n#include <math.h>\nstatic const double maps10[4][192][12]={'+vals+'};\nstatic const double magnet[4][3][2]={'+b+'};\n'+(M/'step10.c').read_text()+'\n'+(M/'stop10.c').read_text()+'\n'
 source=(W/'A09/key/engine.c').read_text()
 nodes=ast.walk(ast.parse((B/'loop.py').read_text()))
 insert=next(n.value.value for n in nodes if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='insert')
 body=source[source.index('__declspec(dllexport)'):source.index(' double q[4]={0}')]+insert+source[source.index('double *z=trace+21*'):]
 body=body.replace('trace+21*','trace+31*').replace('mj_step(m,d);','mj_step(m,d);stop10(m,d,z);for(int i=0;i<8;i++)z[21+i]=d->qpos[9+i];')
 body=body.replace('z[19]=prev[4];z[20]=prev[5];','z[19]=state.fault;z[20]=state.n;')
 body=body.replace('(void)p;','refdata=p;')
 body=body.replace('if(m->ngeom==7 && id!=5 && cf[0]>.00001)', 'if(m->geom_bodyid[id]!=5 && cf[0]>.00001)')
 body=body.replace("z[18]=1000.;","z[18]=0.;z[2]=0.;").replace('if(cf[0]>.01)z[18]=fmin(z[18],-14.5-1000.*d->contact[k].pos[2]);',"""const mjContact* c=d->contact+k;
    z[2]+=(c->geom[0]==6?1.:-1.)*(cf[0]*c->frame[2]+cf[1]*c->frame[5]+cf[2]*c->frame[8]);
    z[18]+=(c->geom[0]==6?1.:-1.)*(cf[0]*c->frame[1]+cf[1]*c->frame[4]+cf[2]*c->frame[7]);""")
 prefix=prefix.replace('[17]','[18]').replace('j<17','j<18').replace('j+9','j+10').replace('j+13','j+14').replace('[9+i]','[10+i]').replace('[13+i]','[14+i]')
 body=body.replace('d->qpos[9+i]','d->qpos[10+i]').replace('mj_step(m,d);',"""
   if(p[0]>0){
    const double* tr=p+1+24*1675+3*n;
    d->qpos[9]=tr[0];d->qvel[9]=tr[1];m->opt.gravity[1]=-9.80665+tr[2];
   }
   mj_step(m,d);""")
 body=body.replace('refdata=p;',"""refdata=p;
  double pos=0.,vel=0.,acc=0.,start=0.;
 """).replace('d->qpos[9]=tr[0];d->qvel[9]=tr[1];m->opt.gravity[1]=-9.80665+tr[2];',"""if(n>=400*(300+937)){
      if(n==400*(300+937))start=pos;
      double sec=.36,u=fmin(1.,(n-400*(300+937))*.0000025/sec);
      pos=start*(1.-u*u*u*(10.+u*(-15.+6.*u)));vel=-start*30*u*u*(1-u)*(1-u)/sec;
      acc=-start*60*u*(1.-3.*u+2.*u*u)/(sec*sec);
    }else if(p[0]==2 && n>=400*(300+294)){
      if(n%400==0){
       double F=0.;
       for(int k=1;k<=400;k++)F+=trace[31*(n-k)+18]/400.;
       double v=fmax(-.003,fmin(.002,.0018*(3.18-F)+(F<3.015?.00125:0.)));
       acc=fmax(-3.,fmin(3.,1000.*(v-vel)));
      }
      if(pos>.0137 && vel>=0.){vel=0.;acc=0.;}
    }else{pos=tr[0];vel=tr[1];acc=tr[2];}
    d->qpos[9]=pos;d->qvel[9]=vel;m->opt.gravity[1]=-9.80665+acc;
    pos+=(vel+.5*acc*.0000025)*.0000025;vel+=acc*.0000025;""").replace('z[20]=state.n;', 'z[20]=state.n;z[15]=pos;')
 body=body.replace("p[0]==2 &&","p[0]>=2 &&").replace("double v=fmax(-.003", """if(p[0]>=3){
        F=0.;
        for(int l=1201;l<=1600;l++)F+=trace[31*(n-l)+18]/400.;
        F=.02*round((F+(p[0]==3?.05:-.05))/.02);
       }
       double v=fmax(-.003""")
 body=body.replace('z[2]+=cf[0];','').replace('cy==5','(cy==5||cy==11)')
 body=body.replace("start=0.;","start=0.;int landed=0;").replace("if(p[0]>=3){","if(p[0]==3||p[0]==4||p[0]==5||p[0]==6||p[0]==9||p[0]==10){").replace("p[0]==3?.05","(p[0]==3||p[0]==5||p[0]==9)?.05").replace("acc=fmax(-3.","""if(p[0]>=5){
        if(F>=3.07)landed=1;
        v=landed?fmax(-.001,fmin(.001,.00095*(3.20-F))):.00155;
       }
       acc=fmax(-3.""")
 adapter=(B/'adapter.c').read_text().replace('*21+','*31+').replace('[21*j','[31*j')
 kernel=(B/'kernel.c').read_text().replace('s->n>=925','s->n>=1675')
 cmd='servo(t,8.,law,y->r,y->used,s->prev,y->request_A);'
 assert kernel.count(cmd)==1
 kernel=kernel.replace(cmd,"""if(refdata[0]<0) {"""+cmd+"""}
 else{
   const double* b=refdata+1+24*s->n;
   for(int i=0;i<4;i++){
     double v=(y->r[i]-s->prev[i])*1000.;
     s->prev[i]=y->r[i];
     double u=b[i+8]+b[i+12]*(b[i]-y->r[i])+b[i+16]*(b[i+4]-v)+b[i+20];
     y->request_A[i]=sat(u,.25);
   }
 }""")
 prefix=prefix.replace("bounds10(m,d);","""bounds10(m,d);
  // Sensitivity only, in series with the worm. The shrunken lever is q-dependent.
  // Normal frozen over each integration step. Half of total tangential play in mm.
  if(refdata[0]>=8.||refdata[0]==-2.){
   double lever=2.65*fmax(.1,cos(d->qpos[0]-.2617993877991494));
   double half=refdata[refdata[0]==-2.?1:1+24*1675+3*670000]/lever;
   m->tendon_range[8]-=half;m->tendon_range[9]+=half;
  }
 """)
 src='static const double *refdata;\n'+prefix+kernel+'\n'+adapter+'\n'+body
 lib=Path(mj.__file__).parent
 subprocess.run(['gcc','-std=c11','-O3','-I',lib/'include','-I',B,'-shared','-x','c','-','-x','none',lib/'mujoco.dll','-o',D/'combined.dll'],input=src.encode(),check=True,cwd=D)
if __name__=='__main__':build()
