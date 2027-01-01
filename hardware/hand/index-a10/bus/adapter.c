/* Offline virtual sensors. Only this test adapter reads the plant history.
   1 tick of history = 2.5 us. Interpolation always uses completed steps. */
#include "kernel.h"
#include <assert.h>
#include <math.h>
#include <string.h>
static double observed(const double*history,int done,double tick,int column){
 if(tick<=0.)return 0.;
 int j=(int)floor(tick);
 assert(j+1<=done);
 double a=tick-j,prev=j?history[(j-1)*21+column]:0.;
 return prev*(1.-a)+history[j*21+column]*a;
}
static void sample(struct OfflineTick*x,const struct Setup*cfg,const double*history,int done,int tick,int publish_us,double bias){
 static const int trig[]={0,1225,5000,6225},ready[]={10025,12600,15175,17750};
 static const int polarity[]={1,0,-1,1},id[]={1,3,4,5};
 memset(x,0,sizeof *x);
 x->n=tick;x->start=cfg->epoch+10000u*tick;x->publish=x->start+10*publish_us;x->host_beat=x->start;
 x->online=15;x->monitor_valid=15;
 int group=tick/2-1;
 for(int i=0;i<4;i++){
  struct SPIFrame*m=&x->m[i];
  m->cs=id[i];m->bytes=2;m->wire_good=1;
  m->latch=x->start+83*i;m->done=m->latch+83;
  double r=observed(history,done,400.*tick+(83.*i-30.)/25.,11+i);
  int sc=(int)round(r*(i?52.:104.)*65536./6.283185307179586);
  uint16_t w=(uint16_t)(cfg->raw_zero[i]+cfg->motor_sign[i]*sc);
  m->lo=(uint8_t)w;m->hi=(uint8_t)(w>>8);
  if(tick>0){
   double peak=0.;
   for(int j=400*(tick-1);j<400*tick;j++)peak=fmax(peak,fabs(history[21*j+7+i]));
   x->max_phase_uA[i]=(int32_t)round(1.e6*peak);
  }
  if(!tick||tick%2)continue;
  x->joint_mask=15;
  struct I2CFrame*q=&x->q[i];
  q->addr7=0x34+i;q->trig=0x98;q->reg=0x12;q->ack=1;
  q->start=x->start-20000u+trig[i];q->done=x->start-20000u+ready[i];
  q->trigger_count=2;q->result_count=8;
  q->trigger[0]=(group%8)<<5;q->trigger[1]=crc8(q->trigger,1);
  for(int j=0;j<3;j++){
   double t=800.*group+(trig[i]+1430.+560.*j)/25.;
   double a=cfg->joint_sign[i]*(observed(history,done,t,3+i)+bias*polarity[i]);
   double field=magnet[i][j][0]*cos(a)+magnet[i][j][1]*sin(a);
   uint16_t raw=(uint16_t)(16*(int)round(field*4096./240.));
   q->result[2*j]=(uint8_t)(raw>>8);q->result[2*j+1]=(uint8_t)raw;
  }
  q->result[6]=(((group+1)%8)<<5)|1;q->result[7]=crc8(q->result,7);
 }
}
