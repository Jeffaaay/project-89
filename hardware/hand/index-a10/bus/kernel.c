#include "kernel.h"
#include <math.h>
#include <string.h>
#include "frozen.inc"
#include "cal.inc"
static const uint8_t ids[]={1,3,4,5};
static const int ms[]={1,-1,1,1},js[]={-1,-1,1,1};
static const int trig[]={0,1225,5000,6225},ready[]={10025,12600,15175,17750};
static const double ratio[]={104.,52.,52.,52.};
static const double pi=3.141592653589793;
size_t sizes(int id){
 switch(id){case 0:return sizeof(struct Setup);case 1:return sizeof(struct Replay);
 case 2:return sizeof(struct OfflineTick);case 3:return sizeof(struct Trace);default:return 0;}
}
int delta16(uint16_t v,uint16_t prev){
 uint16_t x=(uint16_t)(v-prev);
 return x>=32768u?(int)x-65536:(int)x;
}
uint8_t crc8(const uint8_t*x,size_t n){
 uint8_t v=255;
 for(size_t i=0;i<n;i++){
  v^=x[i];
  for(int b=0;b<8;b++)v=(uint8_t)((v<<1)^((v&128)?7:0));
 }
 return v;
}
static uint32_t stop(struct Replay*s,struct Trace*y,uint32_t f){
 s->fault|=f;memset(y,0,sizeof *y);y->fault=s->fault;return s->fault;
}
uint32_t init(struct Replay*s,const struct Setup*p){
 memset(s,0,sizeof *s);
 if(!p||p->calibrated!=15||p->known_home!=15||p->passive_checks!=15||p->delay_ticks>1)return s->fault=CAL;
 s->lag=p->delay_ticks;s->epoch=p->epoch;
 for(int i=0;i<4;i++){
  if(p->motor_sign[i]!=ms[i]||p->joint_sign[i]!=js[i]||p->hiz_readback[i]!=0x82||p->previous_count[i]>7)
    return s->fault=CAL;
  s->last[i]=p->raw_zero[i];s->count[i]=p->previous_count[i];
 }
 return 0;
}
static int near_clock(uint32_t actual,uint32_t want,uint32_t tolerance){
 return actual-want<=tolerance||want-actual<=tolerance;
}
static int angle(int i,const uint8_t*x,double*deg){
 double b[3],u=0,v=0,e2=0;
 for(int k=0;k<3;k++){
  uint16_t word=(uint16_t)(((unsigned)x[2*k]<<8)|x[2*k+1]);
  int value=delta16(word,0);
  if((word&15)!=0||value<=-32768||value>=32752)return FIELD;
  b[k]=value*(240./65536.)-model[i][k][2];
  u+=inverse[i][0][k]*b[k];v+=inverse[i][1][k]*b[k];
 }
 for(int k=0;k<3;k++){double e=b[k]-u*model[i][k][0]-v*model[i][k][1];e2+=e*e;}
 if(fabs(u*u+v*v-1.)>.12||e2>1.)return FIELD;
 *deg=js[i]*atan2(v,u)*180./pi;
 return 0;
}
uint32_t step(struct Replay*s,const struct OfflineTick*x,struct Trace*y){
 memset(y,0,sizeof *y);
 if(s->fault)return stop(s,y,0);
 if(s->n>=925)return stop(s,y,COMPLETE);
 if(!x)return stop(s,y,WIRE);
 if(x->n!=s->n)return stop(s,y,SEQUENCE);
 uint32_t tick=s->epoch+10000u*s->n;
 if(!near_clock(x->start,tick,200)||x->publish-x->start>=10000u||
    x->publish-x->start<332u||x->start-x->host_beat>20000u)return stop(s,y,TIMEOUT);
 if(x->online!=15||x->monitor_valid!=15||x->driver_fault)return stop(s,y,INHIBIT);
 int fresh=s->n>=2&&(s->n%2)==0;
 if(x->joint_mask!=(fresh?15:0))return stop(s,y,WIRE);
 for(int i=0;i<4;i++){
  if(x->max_phase_uA[i]<0||x->max_phase_uA[i]>250000)return stop(s,y,CURRENT);
  const struct SPIFrame*a=x->m+i;
  if(a->cs!=ids[i])return stop(s,y,ROLE);
  if(a->bytes!=2||a->wire_good!=1)return stop(s,y,WIRE);
  if(!near_clock(a->latch,x->start+83u*i,0)||a->done-a->latch!=83u||a->done-x->start>x->publish-x->start)
    return stop(s,y,TIMEOUT);
  uint16_t w=(uint16_t)(((unsigned)a->hi<<8)|a->lo);
  int d=delta16(w,s->last[i]);
  if(d < -23000||d > 23000)return stop(s,y,AMBIGUOUS);
  if(s->n==0&&(d < -90||d>90))return stop(s,y,CAL);
  s->last[i]=w;s->counts[i]+=(int64_t)ms[i]*d;
  y->r[i]=s->counts[i]*(2.*pi)/(65536.*ratio[i]);
 }
 for(int i=0;i<4;i++){
  if(fresh){
   const struct I2CFrame*a=x->q+i;
   if(a->addr7!=0x34+i||a->trig!=0x98||a->reg!=0x12)return stop(s,y,ROLE);
   if(a->trigger_count!=2||a->result_count!=8||a->ack!=1)return stop(s,y,WIRE);
   if((i&&((a->start-x->q[i-1].start)<1225u||(a->start-x->q[i-1].start)>4100u||
          a->done-x->q[i-1].done!=2575u))||(!i&&a->done-x->q[3].start<3800u))
    return stop(s,y,TIMEOUT);
   if(!near_clock(a->start,tick-20000u+trig[i],200)||
      !near_clock(a->done,tick-20000u+ready[i],200)||x->start-a->done>11000u||
      a->done-a->start<(uint32_t)(ready[i]-trig[i]))return stop(s,y,TIMEOUT);
   if(crc8(a->trigger,1)!=a->trigger[1]||crc8(a->result,7)!=a->result[7])return stop(s,y,CRC_ERROR);
   uint8_t prior=a->trigger[0],status=a->result[6];
   if((prior&0x1e)||(status&31)!=1)return stop(s,y,STATUS);
   /* Trigger status can refer to a conversion already underway. Only completed sets advance. */
   if((prior>>5)!=s->count[i]&&(prior>>5)!=(status>>5))return stop(s,y,SEQUENCE);
   if((status>>5)!=((s->count[i]+1)&7))return stop(s,y,SEQUENCE);
   s->count[i]=status>>5;
   if(angle(i,a->result,&y->raw_deg[i]))return stop(s,y,FIELD);
   y->q[i]=round(y->raw_deg[i]*16.)*3.14159265359/(180.*16.);
   /* Compare against the rotor interpolated AT the joint epoch (XYZ midpoint proxy). */
   double fraction=(trig[i]+1990.-83.*i)/10000.;
   double r0=s->past[0][i]+fraction*(s->past[1][i]-s->past[0][i]);
   y->mismatch_deg[i]=r0*180./pi-y->raw_deg[i];
   if(fabs(y->mismatch_deg[i])>(i==0?1.35:2.15))return stop(s,y,DRIFT);
  }else{y->q[i]=s->delayed[i];y->raw_deg[i]=y->q[i]*180./pi;}
  y->used[i]=s->lag?s->delayed[i]:y->q[i];
  s->delayed[i]=y->q[i];
  s->past[0][i]=s->past[1][i];s->past[1][i]=y->r[i];
 }
 double t=((int)s->n-300)*400*.0000025,law[18];
 memcpy(law,params,sizeof law);
 servo(t,8.,law,y->r,y->used,s->prev,y->request_A);
 for(int i=0;i<4;i++)
  if(!isfinite(y->request_A[i])||fabs(y->request_A[i])>.25)return stop(s,y,CURRENT);
 s->n++; y->valid=1; /* Offline telemetry only. Never release an enable. */
 return 0;
}
