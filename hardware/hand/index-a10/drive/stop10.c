/* Operator-split inelastic stops. Free motion from MuJoCo (including key);
   then solve the unilateral box in impulse space before the next sample.
   W = E M^-1 E'; E maps v to [r-w,w+x/R-q,x/R]. Frozen normal,
   current-step free phase for the geometric gap. Only hinges & one slide. */
static double coord(const double *q,int a) {
 int j=a%4;
 return a<4?q[j+4]-q[j+9]:a<8?q[j+9]+q[j+13]-q[j]:q[j+13];
}
static void stop10(mjModel *m,mjData *d,double *z) {
 double raw[12],lo[12],hi[12],bend[12][17]={{0}},lin[12][17];
 int act[12]={0},pick[12],n=0;
 bounds10(m,d);
 for(int i=0;i<12;i++){
  int j=i%4;
  raw[i]=coord(d->qpos,i);
  lo[i]=i<8?m->tendon_range[2*i]:-.025/(j?2.6:3.875);
  hi[i]=i<8?m->tendon_range[2*i+1]:-lo[i];
  if(i<4){bend[i][j+4]=1.;bend[i][j+9]=-1.;}
  else if(i<8){bend[i][j+9]=bend[i][j+13]=1.;bend[i][j]=-1.;}
  else bend[i][j+13]=1.;
  if(raw[i]<lo[i])act[i]=-1;
  else if(raw[i]>hi[i])act[i]=1;
 }
 mj_solveM(m,d,lin[0],bend[0],12);
 double mat[12][13],v[17]={0}; int it;
 for(it=0;it<32;it++){
  n=0;
  for(int i=0;i<12;i++)if(act[i])pick[n++]=i;
  for(int i=0;i<n;i++){
   int a=pick[i];
   for(int j=0;j<n;j++)mat[i][j]=coord(lin[pick[j]],a);
   mat[i][n]=(act[a]<0?lo[a]:hi[a])-raw[a];
  }
  for(int i=0;i<n;i++){
   double inv=1./mat[i][i];
   for(int j=i;j<=n;j++)mat[i][j]*=inv;
   for(int j=0;j<n;j++)if(i!=j){
    double val=mat[j][i];for(int k=i;k<=n;k++)mat[j][k]-=val*mat[i][k];
   }
  }
  for(int j=0;j<17;j++)v[j]=0.;
  int rem=-1;double err=1.e-20;
  for(int i=0;i<n;i++){
   int a=pick[i];
   if(mat[i][n]*act[a]>err){err=mat[i][n]*act[a];rem=a;}
   for(int j=0;j<17;j++)v[j]+=mat[i][n]*lin[a][j];
  }
  if(rem>=0){act[rem]=0;continue;}
  int add=0;
  for(int i=0;i<12;i++)if(!act[i]){
   double y=raw[i]+coord(v,i);
   if(y<lo[i]-1.e-13){act[i]=-1;add++;}
   if(y>hi[i]+1.e-13){act[i]=1;add++;}
  }
  if(!add)break;
 }
 for(int j=0;j<17;j++){d->qpos[j]+=v[j];d->qvel[j]+=v[j]/m->opt.timestep;}
 z[29]=it;z[30]=0.;
 for(int i=0;i<12;i++){
  double val=coord(d->qpos,i);
  z[30]=fmax(z[30],fmax(lo[i]-val,val-hi[i]));
 }
}
