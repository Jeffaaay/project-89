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
