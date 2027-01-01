#include <mujoco/mujoco.h>
#include <math.h>
static double sat(double x,double b){return fmax(-b,fmin(b,x));}
// Input reference is in output-equivalent rotor radians. Only encoder angles reach feedback.
static void old_command(double t, double hz, double *p, double *r, double *q, double *prev, double *I){
 t+=p[13]; double dn=fmin(.160,p[3]/hz), hold=p[4]/hz,up=fmin(.14,p[5]/hz);
 double a=fmax(0.,t); a-=floor(a*hz)/hz;
 double side=(a<dn+hold)?1.:-1.;
 double speed=side>0?1./dn:-1./up;
 double x=fmin(1.,fmax(0.,side>0?a/dn:1.-(a-dn-hold)/up));
 double u=x*x*x*(10.+x*(-15.+6.*x)),v=30*x*x*(1-x)*(1-x)*speed;
 double start[4]={p[2],0,p[9],p[10]},end[4]={p[0],0,p[1],p[10]+p[11]};
 double K[4]={p[6],.85,2.1,1.3},C[4]={p[7],.004,.008,.006};
 double gain[4]={.405,.08,.08,.08},sign[4]={1.,0.,1.,1.};
 for(int i=0;i<4;i++){
  double span=end[i]-start[i],ref=start[i]+span*u;
  if(i==2 && t>=0 && a<dn+hold){
   if(p[12]>0.)ref=start[i]+span*fmin(1.,u+p[12]*a);
  }
  double meas=round(r[i]*(i?52.:104.)*4096/6.28318530718)*6.28318530718/(4096*(i?52.:104.));
  double vel=(meas-prev[i])*1000.;
  prev[i]=meas;
  double goal=ref-sign[i]*.02356*(2*u-1);
  double trim=sat(goal-q[i],.010)*p[8];
  I[i]=sat((K[i]*(ref-meas+trim)+C[i]*(span*v-vel))/gain[i],.25);
 }
}
static double smooth(double a){
 a=fmax(0,fmin(1,a)); return a*a*a*(10+a*(-15+6*a));
}
static void servo(double t,double hz,double *p,double*r,double*q,double*prev,double*I){
 if(p[14]<0){old_command(t,hz,p,r,q,prev,I);return;}
 double z[14];for(int i=0;i<14;i++)z[i]=p[i];
 if(t<-.030){
  z[2]*=smooth((t+.300)/.195);
  z[9]*=smooth((t+.265)/.220);
  z[10]*=smooth((t+.300)/.155);
 }
 double a=fmax(0,t+p[13]);a-=floor(a*hz)/hz;
 if(a<.001) prev[4]=0;
 if(a>=.018 && a<.046){
  double diff=p[1]-.02356-q[2];
  prev[4]=.75*prev[4]+.25*sat(diff-.123,.08)*p[14];
 }
 z[0]+=prev[4];
 double meas=round(r[0]*104.*4096./6.28318530718)*6.28318530718/(4096.*104.);
 double velocity=(meas-prev[0])*1000.;
 old_command(t,hz,z,r,q,prev,I);
 if(p[15]>0 && t>=-.02 && a<.025){
  double approach=meas-q[0];
  if(approach<p[16]){
   double cap=sat(.12*(p[15]-velocity),.25);
   I[0]=fmin(I[0],cap);
  }
 }
 prev[5]=meas-q[0];
}

__declspec(dllexport) void launch(mjModel* m,mjData*d,double*R,double*rate,double*emf,double*p,
 double*trace,int h,int n0,int N,int cy,double hz,double bias,int delay,int pair){
 double q[4]={0},qold[4]={0},prev[16]={0},I[4]={0},pol[4]={1.,0.,-1.,1.};
 int slot=-1;double pend=0.;
 double next[4]={0},last[4]={0};
 const double trigger_us[4]={0.,122.5,500.,622.5};
 const double ready_us[4]={1002.5,1260.,1517.5,1775.};
 for(int j=-n0;j<N*cy;j++){
  if(pair){
   int nj=((j%(2*h))+2*h)%(2*h);
   double us=nj*1000.0/h;
   double step_us=1000.0/h;
   for(int i=0;i<4;i++){
    if(us>=trigger_us[i] && us-step_us<trigger_us[i]){
     double d0=(us-trigger_us[i])/step_us;
     double interp=d->qpos[i]*(1.-d0)+last[i]*d0;
     next[i]=round((interp+pol[i]*bias)*180./3.14159265359*16.)*3.14159265359/(180.*16.);
    }
    if(us>=ready_us[i] && us-step_us<ready_us[i]) q[i]=next[i];
    last[i]=d->qpos[i];
   }
  }else if((j+n0)%(h/2)==0){
   if(slot>=0) q[slot]=pend;
   slot=((j+n0)/(h/2))%4;
   pend=round((d->qpos[slot]+pol[slot]*bias)*180./3.14159265359*16.)*3.14159265359/(180.*16.);
  }
  if(j%h==0){
   servo(j*m->opt.timestep,hz,p,d->qpos+4,delay?qold:q,prev,I);
   for(int i=0;i<4;i++)qold[i]=q[i];
  }
  double *z=trace+21*(j+n0);
  for(int i=0;i<4;i++){
   double lim=fmax(0.,(i?6.:12.)-fabs(d->qvel[i+4])*emf[i])/R[i];
   z[7+i]=sat(I[i],lim); d->qfrc_applied[i+4]=rate[i]*z[7+i];
  }
  mj_step(m,d);
  z[0]=(j+1)*m->opt.timestep; z[1]=d->qpos[8]*1000;z[18]=1000.;z[2]=z[16]=z[17]=0.;
  if(d->ncon){
   double cf[6];
   for (int k=0;k<d->ncon;k++){
    mj_contactForce(m,d,k,cf);z[2]+=cf[0]; if(cf[0]>.01)z[18]=fmin(z[18],-14.5-1000.*d->contact[k].pos[2]);
    int id=d->contact[k].geom[0]<d->contact[k].geom[1]?d->contact[k].geom[0]:d->contact[k].geom[1];
    if(m->ngeom==7 && id!=5 && cf[0]>.00001) z[16]+=cf[0];
    z[17]=fmax(z[17],-d->contact[k].dist*1000.);
   }
  }
  for(int i=0;i<4;i++){z[3+i]=d->qpos[i];z[11+i]=d->qpos[i+4];}
  z[15]=d->qvel[8];z[19]=prev[4];z[20]=prev[5];
 }
}
