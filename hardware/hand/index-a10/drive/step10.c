/* Signed, periodic coordinates. No gear-map inputs to the controller. */
static void bounds10(mjModel *m, mjData *d) {
 const double pi=3.141592653589793;
 for (int i=0;i<4;i++){
  double phase[2]={d->qpos[9+i]*(i?52.:104.)*(i?12.:15.)/(2*pi), d->qpos[i]*(i?13.:20.)/pi};
  double shift=fmin(4.,fmax(0.,2.+d->qpos[13+i]*(i?2.6:3.875)/.0125));
  int ia=(int)shift; if(ia>=4)ia=3;
  for(int h=0;h<2;h++){
   double u=192.*(phase[h]-floor(phase[h]));int a=(int)u;double dp=u-a;
   int slot=h?ia+1:0;
   double dx=h?shift-ia:0.;
   const double *v0=maps10[i][a%192]+2*slot,*v1=maps10[i][(a+1)%192]+2*slot;
   for(int flank=0;flank<2;flank++){
    double l0=(1.-dx)*v0[flank]+dx*v0[2+flank];
    double l1=(1.-dx)*v1[flank]+dx*v1[2+flank];
    m->tendon_range[2*(4*h+i)+flank]=(1.-dp)*l0+dp*l1;
   }
  }
 }
}
