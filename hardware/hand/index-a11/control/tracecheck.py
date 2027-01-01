"""Cross-check sampled states and replay with an independent virtual frame generator on fixed history."""
import csv,sys,ctypes as ct
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;T=P.parents[1]/'A10'
sys.path.insert(0,str(T/'bus'));import replay as prev
def emit(name,rows):
 with (P/name).open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def verify():
 A=np.load(P/'active.npz');z=np.load(P/'all.npy')
 assert z.shape==(370000,29) and np.isfinite(z).all()
 j=np.clip(np.rint((.300+np.arange(-72,151)/240)/(.0000025)).astype(int)-1,0,len(z)-1)
 a=A['raw']
 assert np.array_equal(z[j],a) and np.array_equal(z[399::400],A['monitor'])
 assert np.array_equal(a[:,0],np.load(T/'drive/rigid.npz')['raw'][:,0])
 for key,goal in [('poses',a[:,:18]),('gear',np.stack([a[:,21:25],a[:,25:29]*[3.875,2.6,2.6,2.6]],axis=-1).reshape(223,8))]:
  f=P/(key+'.csv')
  assert f.read_text().splitlines()[0]==(T/'visual'/f.name).read_text().splitlines()[0]
  assert np.allclose(np.loadtxt(f,delimiter=',',skiprows=1),goal,atol=1e-11,rtol=0.)
 notes=[];energy=[]
 for i,r in enumerate(z[120000:].reshape(5,50000,29)):
  d=r[:,1];hi=np.flatnonzero(d>=9.70);lo=hi[0]+np.flatnonzero(d[hi[0]:]<=.5)[0];pk=np.argmax(r[:,2])
  # Only an order-of-magnitude test: 9.70 mm crossing to nominal 10 mm, SI.
  # Based on A07 strike.py (43 g slider with gravity compensation).
  start=hi[0];end=np.flatnonzero(d>=10.)[0];x=d[start]/1.e3
  need=.8*.46*(.01-x)+.5*(.54*.8/.01)*(.01**2-x*x)
  kinetic=.5*.043*r[start,15]**2
  energy.append(dict(cycle=i+1,gate_mm=d[start],speed_mps=r[start,15],
   kinetic_mJ=kinetic*1000,spring_work_to_10mm_mJ=need*1000,
   ratio_kinetic_to_spring=kinetic/need,first10_ms=(end+1)*.0025,
   at10_speed_mps=r[end,15],force_at_10_N=r[end,2]))
  notes.append(dict(cycle=i+1,hit_ms=(hi[0]+1)*.0025,first_release_ms=(lo+1)*.0025,peak_mm=max(d),bottom_ms=len(hi)*.0025,return_mm=max(d[47000:]),peak_N=max(r[:,2]),peak_time_ms=(np.argmax(r[:,2])+1)*.0025,at_peak_depth_mm=d[pk],at_peak_velocity_mps=r[pk,15],approach_peak_N=max(r[:hi[0],2]),bottom_peak_N=max(r[hi,2]),bottom_mean_N=np.mean(r[hi,2]),onset_velocity_mps=r[hi[0],15],nonpad_N=max(r[:,16]),skin_mm=max(r[:,17]),min_contact_x_mm=min(r[:,18]),min_mm=min(d),repeat=int(np.any(d[lo:]>=9.7))))
 emit('notes.csv',notes);emit('momentum.csv',energy)
 h=np.vstack([np.r_[-.3,np.zeros(28)],z]);lib=prev.library()
 lib.reference.argtypes=[ct.c_uint32,ct.c_void_p,ct.c_void_p,ct.c_void_p,ct.c_void_p]
 base_q=np.zeros((925,4));base_r=np.ascontiguousarray(h[:-1:400,11:15]);state=np.zeros(16)
 nominal=np.zeros((925,4))
 for n in range(925):
  if n>=3:
   k=(n-3)//2
   base_q[n]=np.rint((np.degrees(h[k*800+np.array([0,49,200,249]),np.arange(3,7)])+[-.16,0,.16,-.16])*16)*np.pi/2880
  lib.reference(n,base_r[n].ctypes.data,base_q[n].ctypes.data,state.ctypes.data,nominal[n].ctypes.data)
 report=[]
 for measured in (False,True):
  frames,counts,truth=prev.frames(h,measured)
  fault,n,out=prev.run(lib,frames)
  assert n==925 and not fault
  grab=lambda tag:np.array([list(getattr(row,tag))for row in out])
  q,r,u,e,deg=[grab(tag)for tag in ['used','r','request_A','mismatch_deg','raw_deg']]
  assert np.array_equal(counts,np.rint(r*prev.ratios*65536/(2*np.pi)).astype(int))
  diff=abs(u-z[30::400,7:11])
  if measured:
   assert diff.max()<1e-8,diff.max()
   np.savetxt(P/'feedback.csv',np.column_stack([np.arange(925),r,q,u,nominal,e]),delimiter=',',fmt='%.12g',header='tick,'+','.join(k+str(i)for k in ('r_rad','q_rad','req_A','ideal_A','offset_deg')for i in (1,3,4,5)),comments='')
  for i,axis in enumerate([1,3,4,5]):
   x=abs(nominal[:,i]-u[:,i])*1000
   report.append(dict(skew=int(measured),motor=axis,motor_count=925,joint_count=len(truth),wraps=sum(abs(np.diff([prev.word(t.m[i])for t in frames]))>32768),max_phase_error_deg=max(abs(e[:,i])),max_sensor_error_deg=max(abs(deg[2::2,i]-truth[:,i])),max_vs_ideal_deg=np.degrees(max(abs(q[:,i]-base_q[:,i]))),max_vs_ideal_mA=max(x),rms_vs_ideal_mA=np.sqrt(np.mean(x*x)),max_vs_applied_A=max(diff[:,i]),saturated=int(sum(abs(u[:,i])>=.25))))
 emit('source_errors.csv',report);print(report[-4:])
if __name__=='__main__':verify()
