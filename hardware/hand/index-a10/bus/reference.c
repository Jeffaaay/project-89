/* Test-only oracle: separate translation unit; excluded from the portable core. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "frozen.inc"
void reference(uint32_t n,double *r,double *q,double *prev,double *current){
 double p[18];memcpy(p,params,sizeof p);
 servo(((int)n-300)*400*.0000025,8.,p,r,q,prev,current);
}
