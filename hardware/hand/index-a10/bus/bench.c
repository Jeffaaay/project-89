/* Offline native benchmark. No access to any communication port. */
#include "kernel.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static int order_doubles(const void*a,const void*b){
 double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);
}
int main(void){
 struct OfflineTick buffer[925];
 struct Setup p={0};
 struct Replay state;
 struct Trace y;
 FILE*f=fopen("packets.bin","rb");
 if(!f||fread(buffer,sizeof(*buffer),925,f)!=925||fgetc(f)!=EOF)return 1;
 fclose(f);
 f=fopen("setup.bin","rb");if(!f||fread(&p,sizeof(p),1,f)!=1)return 1;fclose(f);
 double avg[31];volatile double checksum=0.;
 for(int run=0;run<31;run++){
  clock_t t0=clock();
  for(int j=0;j<128;j++){
   if(init(&state,&p))return 2;
   for(int k=0;k<925;k++){
    if(step(&state,buffer+k,&y)||y.real_output||!y.valid)return 3;
    checksum+=y.request_A[0];
   }
  }
  avg[run]=1.e6*(clock()-t0)/CLOCKS_PER_SEC/128./925.;
 }
 qsort(avg,31,sizeof(double),order_doubles);
 printf("repeats,ticks_per_repeat,min_avg_us,median_avg_us,max_avg_us,check\n31,118400,%g,%g,%g,%.9g\n",avg[0],avg[15],avg[30],checksum);
 return 0;
}
