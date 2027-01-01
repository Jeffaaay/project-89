/* A10: offline replay API only. No bus, PWM or live driver access.
   All timestamp units are 100 ns on one monotonic local modulo-2^32 clock. */
#ifndef P89_OFFLINE_H
#define P89_OFFLINE_H
#include <stddef.h>
#include <stdint.h>
enum { CAL=1, TIMEOUT=2, ROLE=4, CRC_ERROR=8, STATUS=16, SEQUENCE=32,
  WIRE=64, AMBIGUOUS=128, FIELD=256, DRIFT=512, CURRENT=1024, INHIBIT=2048, COMPLETE=4096 };
struct SPIFrame {uint32_t latch,done;uint8_t cs,bytes,wire_good,hi,lo;};
struct I2CFrame {uint32_t start,done;uint8_t addr7,trig,reg,trigger_count,result_count,ack;
                 uint8_t trigger[2],result[8];};
struct OfflineTick {
 uint32_t n,start,publish,host_beat;
 uint8_t online,monitor_valid,driver_fault,joint_mask;
 int32_t max_phase_uA[4]; /* external, peak magnitude since prior tick, not derived from requests */
 struct SPIFrame m[4];
 struct I2CFrame q[4]; /* group that completed BEFORE the tick */
};
struct Setup {uint32_t epoch;uint16_t raw_zero[4];int8_t motor_sign[4],joint_sign[4];
 uint8_t calibrated,known_home,passive_checks,delay_ticks;
 uint8_t hiz_readback[4],previous_count[4];};
struct Replay {
 uint32_t n,fault,epoch;
 int64_t counts[4]; uint16_t last[4];
 uint8_t count[4],lag;
 double delayed[4],prev[16],past[2][4];
};
struct Trace {
 uint32_t fault,valid,real_output; /* real_output is ALWAYS zero */
 double r[4],q[4],used[4],request_A[4],mismatch_deg[4],raw_deg[4];
};
size_t sizes(int id);
uint32_t init(struct Replay*,const struct Setup*);
uint32_t step(struct Replay*,const struct OfflineTick*,struct Trace*);
uint8_t crc8(const uint8_t*,size_t);
int delta16(uint16_t current,uint16_t previous);
#endif
