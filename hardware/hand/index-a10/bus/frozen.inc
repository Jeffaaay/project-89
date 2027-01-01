/* Generated from A09 engine.c and alt.csv. Only advance changed. */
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


static const double params[18]={-0.5875836156206206,2.0,-0.7276596452156081,0.3429642195161432,0.075610926726833,0.25702584950253365,11.093654355965555,0.0869020279776305,0.04,1.9,-0.5,0.1132134323241189,33.01076906733215,0.004,0.35,1.1,0.018,0.0};
