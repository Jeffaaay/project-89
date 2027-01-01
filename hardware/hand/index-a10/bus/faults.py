"""Fault injection on copies of the exact byte stream. All faults latch until fresh validated setup."""
from replay import *
from itertools import combinations
def tests():
 lib=library();data=(P/'packets.bin').read_bytes()
 stream=lambda:(Frame*925).from_buffer_copy(data)
 ref=stream();assert not run(lib,ref)[0]
 flags=['OK','CAL','TIMEOUT','ROLE','CRC','STATUS','SEQUENCE','WIRE','AMBIGUOUS','FIELD','DRIFT','CURRENT','INHIBIT','END']
 result=[]
 def check(tag,expect,when,mutate):
  a=stream();cfg=setup()
  mutate(a,cfg)
  f,j,out=run(lib,a,cfg)
  assert expect==f,(tag,f,j,expect)
  assert j>=when or j==-1
  result.append(dict(test=tag,applied_tick=when,first_blocked_tick=j if f else '',reaction_tick_delta=(j-when)if f else '',fault=flags[f.bit_length()],latched=int(f!=0),inhibited_real_output=1,expected=int(expect==f)))
 def once(tag,expect,fn,n=340):check(tag,expect,n,lambda a,c:fn(a[n]))
 def cal(tag,fn):check(tag,1,-1,lambda a,c:fn(c))
 def fix(q):q.result[7]=crc(q.result[:7])
 def status(q,x):q.result[6]^=x;fix(q)
 def field(q,v):q.result[:6]=v;fix(q)
 def delay(x,d):
  x.start+=d;x.publish+=d;x.host_beat+=d
  for m in x.m:m.latch+=d;m.done+=d
 def drift(a,j,deg,n=340,ramp=True):
  F=np.load(P/'nominal.npy')[j];inv=np.linalg.pinv(F)
  for t in range(n,925,2):
   q=a[t].q[j];v=np.frombuffer(bytes(q.result[:6]),dtype='>i2')*(240./65536.)
   u=inv@v;rad=np.arctan2(u[1],u[0])+np.radians(deg*min(1.,(t-n+2)/60 if ramp else 1.))
   b=F@np.array([np.cos(rad),np.sin(rad)])
   field(q,np.asarray(16*np.rint(b*4096/240),dtype='>i2').tobytes())
 for i in range(4):
  cal('bad_MISO_readback_'+str(i),lambda c:c.hiz_readback.__setitem__(i,2))
  cal('wrong_MA_polarity_'+str(i),lambda c:c.motor_sign.__setitem__(i,-ms[i]))
  cal('wrong_joint_polarity_'+str(i),lambda c:c.joint_sign.__setitem__(i,-js[i]))
  once('SPI_timeout_'+str(i),64,lambda x:setattr(x.m[i],'wire_good',0))
  once('SPI_short_'+str(i),64,lambda x:setattr(x.m[i],'bytes',1))
  once('SPI_half_turn_'+str(i),128,lambda x:setword(x.m[i],word(ref[339].m[i])+32768))
  once('I2C_no_ack_'+str(i),64,lambda x:setattr(x.q[i],'ack',0))
  once('I2C_short_'+str(i),64,lambda x:setattr(x.q[i],'result_count',7))
  once('I2C_early_read_'+str(i),2,lambda x:setattr(x.q[i],'done',x.q[i].done-1))
  once('I2C_bad_trigger_crc_'+str(i),8,lambda x:x.q[i].trigger.__setitem__(1,x.q[i].trigger[1]^1))
  once('I2C_bad_result_crc_'+str(i),8,lambda x:x.q[i].result.__setitem__(0,x.q[i].result[0]^8))
  once('T_status_POR_'+str(i),16,lambda x:status(x.q[i],16))
  once('T_status_diag_'+str(i),16,lambda x:status(x.q[i],2))
  once('T_not_ready_'+str(i),16,lambda x:status(x.q[i],1))
  once('T_count_stale_'+str(i),32,lambda x:status(x.q[i],32))
  once('T_zero_field_'+str(i),256,lambda x:field(x.q[i],bytes(6)))
  once('T_fullscale_'+str(i),256,lambda x:field(x.q[i],bytes.fromhex('7ff000000000')))
  once('T_wrong_ADC_mode_'+str(i),256,lambda x:field(x.q[i],bytes.fromhex('001100100010')))
  once('current_250001uA_'+str(i),1024,lambda x:x.max_phase_uA.__setitem__(i,250001))
  once('phase_monitor_missing_'+str(i),2048,lambda x:setattr(x,'monitor_valid',15^(1<<i)))
  once('driver_fault_'+str(i),2048,lambda x:setattr(x,'driver_fault',1<<i))
  check('joint_drift_6deg_'+str(i),512,340,lambda a,c:drift(a,i,6))
  check('MISO_stuck_active_'+str(i),512 if i!=1 else 0,340,lambda a,c:[setword(a[t].m[i],word(ref[339].m[i]))for t in range(340,925)])
 for i,j in combinations(range(4),2):
  once(f'CS_swap_{i}_{j}',4,lambda x:setattr(x.m[i],'cs',x.m[j].cs))
  once(f'ADDR_swap_{i}_{j}',4,lambda x:setattr(x.q[i],'addr7',x.q[j].addr7))
 cal('unknown_turn_at_restart',lambda c:setattr(c,'known_home',0))
 cal('CRC_startup_not_verified',lambda c:setattr(c,'passive_checks',0))
 cal('offset_not_calibrated',lambda c:setattr(c,'calibrated',0))
 check('false_zero_offset',1,0,lambda a,c:c.raw_zero.__setitem__(2,zero[2]+101))
 once('I2C_group_missing',64,lambda x:setattr(x,'joint_mask',7))
 once('I2C_register_mismatch',4,lambda x:setattr(x.q[0],'reg',19))
 once('first_TMAG_bad_CRC',8,lambda x:x.q[1].trigger.__setitem__(1,x.q[1].trigger[1]^1),2)
 once('I2C_duplicate_group_odd_tick',64,lambda x:setattr(x,'joint_mask',15),341)
 once('clock_drift21us',2,lambda x:delay(x,210))
 once('sequence_drop',32,lambda x:setattr(x,'n',341))
 once('duplicate_control_tick',32,lambda x:setattr(x,'n',339))
 once('ADC_negative_sentinel',1024,lambda x:x.max_phase_uA.__setitem__(0,-1))
 once('host_stale_2000p1us',2,lambda x:setattr(x,'host_beat',x.start-20001))
 once('late_output_1ms',2,lambda x:setattr(x,'publish',x.start+10000))
 once('disconnected_external_board',2048,lambda x:setattr(x,'online',0))
 once('truncated_batch_time',2,lambda x:setattr(x.m[0],'done',x.m[0].latch+80))
 once('prior_counter_corrupt',32,lambda x:(x.q[0].trigger.__setitem__(0,x.q[0].trigger[0]^128),x.q[0].trigger.__setitem__(1,crc(x.q[0].trigger[:1]))))
 once('untagged_SPI_payload_swapped_M1_M4',128,lambda x:(setword(x.m[0],word(ref[340].m[2])),setword(x.m[2],word(ref[340].m[0]))))
 once('untagged_TMAG_payload_swap_T2_T4',512,lambda x:(x.q[0].result.__setitem__(slice(None),ref[340].q[2].result[:]),x.q[2].result.__setitem__(slice(None),ref[340].q[0].result[:])))
 # Expected silent examples. SPI words have no identity/checksum; q and r cannot expose common-mode errors.
 check('undetectable_small_joint_drift',0,340,lambda a,c:drift(a,1,.25))
 once('untagged_one_LSB',0,lambda x:setword(x.m[0],word(x.m[0])^1))
 once('aliased_full_turn',0,lambda x:setword(x.m[0],word(x.m[0])+65536))
 # A false phase-current report cannot prove an actual sub-ms overload.
 once('unreported_overload',0,lambda x:x.max_phase_uA.__setitem__(0,0))
 # CRC vectors from SLYS053C page 34
 vectors=[]
 for s,v in [('00',243),('ff',0),('80',122),('4c',16),('e0',93),('00000000',209),('ffffffff',15)]:
  b=bytes.fromhex(s);assert crc(b)==v==lib.crc8(b,len(b));vectors.append(dict(input=s,expected=v,python_crc=crc(b),c_crc=v))
 # Exhaustive single-bit flips for both lengths for 4 actual records (320 cases).
 flips=[]
 for i,q in enumerate(ref[340].q):
  for r,blob in [('98',q.trigger),('12',q.result)]:
   for bit in range(8*len(blob)):
    a=bytearray(blob);a[bit//8]^=1<<(bit%8)
    ok=lib.crc8(bytes(a[:-1]),len(a)-1)!=a[-1];assert ok
    flips.append(dict(channel=i+2,pointer=r,bit=bit,detected=int(ok)))
 write('crc_vectors',vectors);write('crc_flips',flips)
 assert all(lib.delta16((u+4091)%65536,4091)==((u+32768)%65536)-32768 for u in range(65536))
 write('faults',result)
 print(len(result),len(flips),[a['test']for a in result if not a['latched']])
if __name__=='__main__':
 build();tests()
