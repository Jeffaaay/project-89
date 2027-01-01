"""Host-only binary-frame replay. Inputs are synthetic observations of a simulated, fixed trajectory."""
from evidence import *
from ctypes import Structure, c_uint8 as u8,c_int8 as i8,c_uint16 as u16,c_uint32 as u32,c_int32 as i32,c_double as dbl,byref
import subprocess,time
U32=2**32
class Setup(Structure):
 _fields_=[('epoch',u32),('raw_zero',u16*4),('motor_sign',i8*4),('joint_sign',i8*4),('calibrated',u8),('known_home',u8),('passive_checks',u8),('delay_ticks',u8),('hiz_readback',u8*4),('previous_count',u8*4)]
class M(Structure):
 _fields_=[('latch',u32),('done',u32),('cs',u8),('bytes',u8),('wire_good',u8),('hi',u8),('lo',u8)]
class Q(Structure):
 _fields_=[('start',u32),('done',u32),('addr7',u8),('trig',u8),('reg',u8),('trigger_count',u8),('result_count',u8),('ack',u8),('trigger',u8*2),('result',u8*8)]
class Frame(Structure):
 _fields_=[('n',u32),('start',u32),('publish',u32),('host_beat',u32),('online',u8),('monitor_valid',u8),('driver_fault',u8),('joint_mask',u8),('max_phase_uA',i32*4),('m',M*4),('q',Q*4)]
class Trace(Structure):
 _fields_=[('fault',u32),('valid',u32),('real_output',u32)]+[(k,dbl*4) for k in ['r','q','used','request_A','mismatch_deg','raw_deg']]
ms=np.array([1,-1,1,1]);js=np.array([-1,-1,1,1]);ratios=np.array([104,52,52,52])
zero=np.array([4109,13557,12663,65473])
epoch=U32-3210000 # exercise clock wrap
def setup():
 a=Setup(epoch,(u16*4)(*zero),(i8*4)(*ms),(i8*4)(*js),15,15,15,1,(u8*4)(*[0x82]*4),(u8*4)(0,0,0,0));return a
def library():
 lib=C.CDLL(str(P/'offline.dll'));lib.sizes.restype=C.c_size_t
 assert all(C.sizeof(T)==lib.sizes(j)for j,T in [(0,Setup),(2,Frame),(3,Trace)])
 lib.step.argtypes=[C.c_void_p,C.POINTER(Frame),C.POINTER(Trace)]
 lib.init.argtypes=[C.c_void_p,C.POINTER(Setup)]
 lib.delta16.argtypes=[u16,u16];lib.delta16.restype=C.c_int
 lib.crc8.argtypes=[C.c_void_p,C.c_size_t];lib.crc8.restype=u8
 return lib
def crc(b):
 # Use the TI Rev C p34 Boolean recurrence as an independent sender, versus C's shift register.
 x=255
 for byte in b:
  d=x^byte
  x=sum(((d&mask).bit_count()&1)<<i for i,mask in enumerate((193,67,71,142,28,56,112,224)))
 return x
def word(a):
 return (a.hi<<8)|a.lo
def setword(a,v):
 a.hi=(v>>8)&255;a.lo=v&255
def frames(z,skew=True):
 field=np.load(P/'nominal.npy')
 N=925;tx=np.array([0,122.5,500,622.5]);done=np.array([1002.5,1260,1517.5,1775])
 t=(z[:,0]+.300)*1e6
 ms_ticks=np.arange(N)*1000
 def pos(i,x):return np.interp(x,t,z[:,i])
 spi=np.column_stack([pos(11+i,ms_ticks+(i*8.3-3 if skew else 0.))for i in range(4)])
 unwrapped=np.rint(spi*ratios*65536/(2*np.pi)).astype(np.int64)
 words=(unwrapped*ms+zero)%65536
 joint_ticks=np.arange(462)[:,None]*2000+tx
 # Trigger after 18 clocks, 70 us wake estimate, sequential 56 us-per-axis centers.
 offsets=np.array([143,199,255])if skew else np.zeros(3)
 bias=np.deg2rad([-.16,0.,.16,-.16])
 B=np.empty((462,4,3));raw=np.empty((462,4))
 for i in range(4):
  q=pos(3+i,joint_ticks[:,i,None]+offsets)+bias[i]
  q*=js[i]
  B[:,i,:]=np.cos(q)*field[i,:,0]+np.sin(q)*field[i,:,1]
  raw[:,i]=np.degrees(pos(3+i,joint_ticks[:,i]+offsets[1])+bias[i])
 adc=np.rint(B*4096/240).astype(int)
 assert np.max(np.abs(adc))<2047
 observed=(Frame*N)()
 # A09 supplies equivalent loaded currents, NOT three actual ADC samples.
 imax=np.max(abs(z[1:,7:11].reshape(N,-1,4)),axis=1)
 for j,x in enumerate(observed):
  x.n=j;x.start=epoch+10000*j;x.publish=x.start+750;x.host_beat=x.start
  x.online=x.monitor_valid=15
  x.max_phase_uA[:]=np.rint(imax[j-1]*1e6).astype(int)if j else [0]*4
  for i,m in enumerate(x.m):
   m.cs=(1,3,4,5)[i];m.bytes=2;m.wire_good=1
   m.latch=x.start+83*i;m.done=m.latch+83;setword(m,int(words[j,i]))
  if j>=2 and not j%2:
   k=j//2-1;x.joint_mask=15
   for i,q in enumerate(x.q):
    q.addr7=0x34+i;q.trig=0x98;q.reg=0x12;q.ack=1
    q.start=x.start-20000+int(tx[i]*10);q.done=x.start-20000+int(done[i]*10)
    q.trigger_count=2;q.result_count=8
    q.trigger[0]=(k%8)<<5;q.trigger[1]=crc(q.trigger[:1])
    for n,v in enumerate(adc[k,i]):
     q.result[2*n]=(v>>4)&255;q.result[2*n+1]=(v<<4)&255
    q.result[6]=(((k+1)%8)<<5)|1;q.result[7]=crc(q.result[:7])
 return observed,unwrapped,raw
def run(lib,stream,config=None):
 s=C.create_string_buffer(lib.sizes(1));out=(Trace*len(stream))()
 c=config or setup();fault=lib.init(s,byref(c))
 if fault:return fault,-1,out
 for j,x in enumerate(stream):
  fault=lib.step(s,byref(x),byref(out[j]))
  if not out[j].valid or fault:
   assert not out[j].real_output and not any(out[j].request_A)
   if j+1<len(stream):
    y=Trace()
    assert lib.step(s,byref(stream[j+1]),byref(y))==fault and not y.valid and not any(y.request_A)
   return fault,j,out
  assert not out[j].real_output and max(abs(i)for i in out[j].request_A)<=.25
 y=Trace();assert lib.step(s,byref(stream[-1]),byref(y))==4096 and not y.valid and not any(y.request_A)
 return 0,len(stream),out
def pack(stream):
 (P/'packets.bin').write_bytes(bytes(stream))
 a=[];b=[]
 for j,x in enumerate(stream):
  a.append(dict(tick=j,start_100ns=x.start,**{'M'+str(w.cs)+'_hex':f'{word(w):04X}'for w in x.m}))
  if x.joint_mask:
   for i,q in enumerate(x.q):
    b.append(dict(tick=j,joint=i+2,start_100ns=q.start,end_100ns=q.done,addr7=hex(q.addr7),trigger_reg=hex(q.trig),trigger_rx=bytes(q.trigger).hex(),data_reg=hex(q.reg),data_rx=bytes(q.result).hex()))
 write('spi',a);write('i2c',b)
def verify(lib,z,skew):
 stream,unwrapped,raw=frames(z,skew)
 status,k,out=run(lib,stream)
 print('Run',skew,status,k)
 assert not status
 cv=lambda n:np.array([list(getattr(v,n))for v in out])
 actual=cv('r');counts=np.rint(actual*ratios*65536/(2*np.pi)).astype(np.int64)
 assert np.array_equal(unwrapped,counts)
 peak=np.max(abs(np.diff(counts,axis=0)),axis=0)
 fresh=np.arange(2,len(stream),2)
 errors=cv('raw_deg')[fresh]-raw
 ilim=z[1::400,7:11]
 assert len(ilim)==925
 delay=cv('used')
 assert np.allclose(delay[1:],cv('q')[:-1],atol=1e-12)
 ref_q=np.zeros_like(delay)
 for j in range(3,925):
  idx=(j-3)//2;reference=z[idx*800+np.array([0,49,200,249]),np.arange(3,7)]
  q=np.degrees(reference)+[-.16,0,.16,-.16]
  ref_q[j]=np.radians(np.rint(q*16)/16)
 times=z[::400,0][:-1]
 # Independent A09 signal audit: invoke only the frozen numerical law with exact supplied pose observations.
 reference=np.empty_like(ilim)
 lib.reference.argtypes=[u32,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
 r=np.ascontiguousarray(z[:-1:400,11:15]);prev=np.zeros(16)
 for j in range(len(stream)):
  lib.reference(j,r[j].ctypes.data,ref_q[j].ctypes.data,prev.ctypes.data,reference[j].ctypes.data)
 assert np.max(abs(reference-ilim))<1e-7, np.max(abs(reference-ilim))
 errI=cv('request_A')-reference
 if skew:
  pack(stream)
  names=['r','used','raw_deg','request_A','mismatch_deg']
  mat=np.column_stack([np.arange(925),times,*[cv(n)for n in names],reference,ilim])
  head=['tick','time_s']+[f'{n}_{a}'for n in names+['ref_A','phys_A']for a in (1,3,4,5)]
  np.savetxt(P/'outputs.csv',mat,delimiter=',',header=','.join(head),comments='',fmt='%.11g')
 arr=[]
 for i,a in enumerate((1,3,4,5)):
  arr.append(dict(skew=int(skew),axis=a,ma_frames=len(stream),joint_frames=len(raw),wraps=sum(abs(np.diff([word(x.m[i])for x in stream]))>32768),peak_step_deg=peak[i]*360/65536,turns_min=counts[:,i].min()/65536,turns_max=counts[:,i].max()/65536,
    adc_peak_deg=max(abs(errors[:,i])),vs_ideal_peak_deg=max(abs(np.degrees(delay[:,i]-ref_q[:,i]))),dual_peak_deg=max(abs(cv('mismatch_deg')[:,i])),peak_A=max(abs(cv('request_A')[:,i])),saturated=int(sum(abs(cv('request_A')[:,i])>=.25)),peak_delta_mA=max(abs(errI[:,i]))*1000,rms_delta_mA=np.sqrt(np.mean(errI[:,i]**2))*1e3,vs_ref_over10mA=int(sum(abs(errI[:,i])>.01)),ideal_vs_applied_mA=max(abs(reference[:,i]-ilim[:,i]))*1000))
 print(arr)
 return arr,stream
def build():
 os.chdir(P)
 subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-pedantic','-O2','-shared','-o','offline.dll','kernel.c','reference.c'],check=True)
if __name__=='__main__':
 pars=derive();calibration();build()
 z=demo(pars);lib=library()
 records=[]
 for skew in [False,True]:
  info,s=verify(lib,z,skew);records+=info
 write('verification',records)
